"""Checkpoint serialization with SHA-256 verification & STEP-026 EXP0000_SMOKE diagnostic runner."""

from __future__ import annotations

import copy
import hashlib
import json
import random
from pathlib import Path
from typing import Any, Mapping

import numpy as np
import torch

from src.relapse_net.data.release_loader import (
    EventStratifiedBatchSampler,
    PartitionData,
    load_rel0001_partitions,
)
from src.relapse_net.eval.calibration import ipcw_brier_and_ibs
from src.relapse_net.eval.metrics import harrell_c_index, uno_ipcw_c_index
from src.relapse_net.losses.survival_losses import (
    BreslowBaselineHazard,
    cox_partial_log_likelihood,
    deephit_cif,
    deephit_loss,
    discretize_survival_targets,
    fit_breslow_baseline_hazard,
    interpolate_survival_at_horizons,
    logistic_hazard_nll,
    logistic_hazard_survival,
    make_quantile_time_grid,
    predict_survival_from_breslow,
)
from src.relapse_net.models.multimodal_survival import (
    MultimodalSurvivalNet,
    compute_branch_gradient_ratio,
)
from src.relapse_net.xai.shap_faithfulness import (
    compute_attention_collapse_metrics,
    compute_branch_attribution_share,
    extract_branch_gradient_attributions,
    sample_train_background,
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def _capture_rng_states(include_cuda: bool = False) -> dict[str, Any]:
    np_st = np.random.get_state()
    state_dict: dict[str, Any] = {
        "torch_cpu": torch.get_rng_state(),
        "python_random": json.dumps(random.getstate()),
        "numpy_state": {
            "algo": str(np_st[0]),
            "keys": np_st[1].tolist(),
            "pos": int(np_st[2]),
            "has_gauss": int(np_st[3]),
            "cached_gaussian": float(np_st[4]),
        },
    }
    if include_cuda and torch.cuda.is_available():
        state_dict["torch_cuda"] = torch.cuda.get_rng_state_all()
    return state_dict


def _restore_rng_states(rng_states: Mapping[str, Any]) -> None:
    if "torch_cpu" in rng_states:
        torch.set_rng_state(rng_states["torch_cpu"].cpu())
    if "python_random" in rng_states:
        parsed = json.loads(rng_states["python_random"])
        random.setstate((parsed[0], tuple(parsed[1]), parsed[2]))
    if "numpy_state" in rng_states:
        ns = rng_states["numpy_state"]
        np.random.set_state((ns["algo"], np.array(ns["keys"], dtype=np.uint32), ns["pos"], ns["has_gauss"], ns["cached_gaussian"]))
    if "torch_cuda" in rng_states and torch.cuda.is_available():
        torch.cuda.set_rng_state_all([t.cpu() for t in rng_states["torch_cuda"]])


def save_checkpoint(
    path: Path,
    *,
    model: torch.nn.Module,
    optimizer: torch.optim.Optimizer,
    epoch: int,
    scheduler: Any = None,
    breslow: BreslowBaselineHazard | None = None,
    time_grid: np.ndarray | None = None,
    val_metrics: Mapping[str, Any] | None = None,
    lineage: Mapping[str, Any] | None = None,
    capture_rng: bool = True,
) -> str:
    """Persist weights_only-safe checkpoint payload (including Breslow & RNG states) and return SHA-256."""
    path.parent.mkdir(parents=True, exist_ok=True)
    payload: dict[str, Any] = {
        "epoch": int(epoch),
        "model_state_dict": model.state_dict(),
        "optimizer_state_dict": optimizer.state_dict(),
        "scheduler_state_dict": scheduler.state_dict() if scheduler is not None else None,
        "breslow_baseline": (
            {"unique_times": breslow.unique_times.tolist(), "cum_hazard": breslow.cum_hazard.tolist()}
            if breslow is not None
            else None
        ),
        "discrete_time_grid": time_grid.tolist() if time_grid is not None else None,
        "val_metrics": dict(val_metrics or {}),
        "lineage": dict(lineage or {}),
        "rng_states": _capture_rng_states(include_cuda=True) if capture_rng else None,
    }
    torch.save(payload, path)
    return sha256_file(path)


def load_and_verify_checkpoint(
    path: Path,
    *,
    expected_sha256: str,
    model: torch.nn.Module,
    optimizer: torch.optim.Optimizer | None = None,
    scheduler: Any = None,
    device: str | torch.device = "cpu",
    restore_rng: bool = True,
) -> dict[str, Any]:
    """Verify SHA-256 strictly before loading tensors cleanly with weights_only=True."""
    actual_sha = sha256_file(path)
    if actual_sha != expected_sha256.upper():
        raise ValueError(f"Checkpoint SHA-256 mismatch on {path.name}: {actual_sha} != {expected_sha256.upper()}")

    payload = torch.load(path, map_location=device, weights_only=True)
    model.load_state_dict(payload["model_state_dict"])
    if optimizer is not None and payload.get("optimizer_state_dict") is not None:
        optimizer.load_state_dict(payload["optimizer_state_dict"])
    if scheduler is not None and payload.get("scheduler_state_dict") is not None:
        scheduler.load_state_dict(payload["scheduler_state_dict"])
    if restore_rng and payload.get("rng_states") is not None:
        _restore_rng_states(payload["rng_states"])

    breslow_obj = None
    if payload.get("breslow_baseline") is not None:
        b = payload["breslow_baseline"]
        breslow_obj = BreslowBaselineHazard(
            unique_times=np.asarray(b["unique_times"], dtype=np.float64),
            cum_hazard=np.asarray(b["cum_hazard"], dtype=np.float64),
        )
    grid_arr = np.asarray(payload["discrete_time_grid"], dtype=np.float64) if payload.get("discrete_time_grid") is not None else None
    return {
        "sha256": actual_sha,
        "bytes": int(path.stat().st_size),
        "epoch": int(payload["epoch"]),
        "breslow": breslow_obj,
        "time_grid": grid_arr,
        "val_metrics": payload.get("val_metrics", {}),
        "lineage": payload.get("lineage", {}),
    }


def _set_deterministic_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.use_deterministic_algorithms(True, warn_only=True)


def _batch_slice(t_dict: Mapping[str, torch.Tensor], idx: list[int]) -> dict[str, torch.Tensor]:
    idx_t = torch.as_tensor(idx, dtype=torch.long, device=t_dict["numeric"].device)
    return {k: v.index_select(0, idx_t) for k, v in t_dict.items()}


def _build_smoke_model(
    manifest: Mapping[str, Any],
    *,
    mrna_dim: int,
    cna_dim: int,
    out_dim: int,
    omics_dropout: float = 0.4,
    head_dropout: float = 0.2,
    device: str | torch.device = "cpu",
) -> MultimodalSurvivalNet:
    cat_names = manifest["schema"]["categorical_feature_names"]
    vocab_map = manifest["schema"]["categorical_vocab_sizes"]
    clin_vocabs = [int(vocab_map[c]) for c in cat_names[:7]]
    mol_vocabs = [int(vocab_map[c]) for c in cat_names[7:]]
    return MultimodalSurvivalNet(
        clin_cat_vocab_sizes=clin_vocabs,
        mol_cat_vocab_sizes=mol_vocabs,
        n_clin_num=5,
        n_mol_num=1,
        mrna_dim=mrna_dim,
        cna_dim=cna_dim,
        d_model=64,
        n_heads=4,
        omics_hidden_dim=128,
        n_omics_tokens=4,
        architecture_mode="cross_attn_gated",
        out_dim=out_dim,
        omics_in_dropout=omics_dropout,
        omics_hidden_dropout=omics_dropout * 0.8,
        attn_dropout=0.1,
        head_dropout=head_dropout,
    ).to(device)


def run_smoke_and_recovery(
    release_dir: Path,
    work_dir: Path,
    *,
    seed: int = 42,
    device: str | torch.device | None = None,
    tiny_n: int = 64,
    batch_size: int = 256,
) -> dict[str, Any]:
    """Execute STEP-026 EXP0000_SMOKE strictly on Train & Val:

    1. Load verified `train` & `val` ONLY (`0` access to sealed `test`).
    2. Tiny-subset (`<=64` patients) memorization sanity confirming loss drop + non-zero dual gradients.
    3. Mid-run checkpoint save -> interruption -> SHA-256 verify -> reload -> uninterrupted parity test.
    4. Multi-head finite forward/backward check across DeepSurv+Breslow, LogisticHazard, & DeepHit CR (K=2).
    5. Train-only SHAP/IG background & Val monotonic survival S(t) verification.
    """
    if device is None:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    work_dir.mkdir(parents=True, exist_ok=True)

    data_map, manifest = load_rel0001_partitions(release_dir, partitions=("train", "val"))
    tr, va = data_map["train"], data_map["val"]
    mrna_dim, cna_dim = int(tr.mrna.shape[1]), int(tr.cna.shape[1])

    tr_t = tr.to_torch_dict(device)
    va_t = va.to_torch_dict(device)

    # 1. Tiny-subset memorization sanity check (on <=64 train patients with zero dropout/weight decay)
    _set_deterministic_seed(seed)
    n_tiny = min(tiny_n, tr.n_samples)
    ev_pos = np.where(tr.e_rfs > 0)[0][: max(4, n_tiny // 2)]
    ce_pos = np.where(tr.e_rfs == 0)[0][: max(4, n_tiny - len(ev_pos))]
    tiny_idx = np.concatenate([ev_pos, ce_pos]).tolist()
    tiny_t = _batch_slice(tr_t, tiny_idx)

    tiny_model = _build_smoke_model(manifest, mrna_dim=mrna_dim, cna_dim=cna_dim, out_dim=1, omics_dropout=0.0, head_dropout=0.0, device=device)
    tiny_opt = torch.optim.AdamW(tiny_model.parameters(), lr=2e-3, weight_decay=0.0)
    tiny_losses: list[float] = []
    grad_ratios: list[float] = []
    tiny_model.train()
    for step in range(30):
        tiny_opt.zero_grad()
        out = tiny_model(
            tiny_t["numeric"], tiny_t["missing_flags"], tiny_t["categorical_ids"],
            tiny_t["mrna"], tiny_t["cna"], tiny_t["mrna_mask"], tiny_t["cna_mask"],
        )
        loss = cox_partial_log_likelihood(out.logits.squeeze(-1), tiny_t["t_rfs"], tiny_t["e_rfs"])
        loss.backward()
        if step == 0:
            grad_ratios.append(compute_branch_gradient_ratio(tiny_model))
        tiny_opt.step()
        tiny_losses.append(float(loss.item()))

    if not (tiny_losses[-1] < tiny_losses[0] * 0.70 and grad_ratios[0] > 0.0):
        raise AssertionError(f"Tiny-subset overfit failed: init={tiny_losses[0]:.4f}, end={tiny_losses[-1]:.4f}, grad_ratio={grad_ratios[0]}")

    # 2. Mid-run checkpoint save -> simulated interruption -> SHA-256 restore -> parity check
    eff_bs = min(batch_size, tr.n_samples)
    ckpt_dir = work_dir / "checkpoints"
    ckpt_path = ckpt_dir / "CKPT_SMOKE_EXP0000_MID_ep02.pt"

    def _run_epochs(model_obj, opt_obj, sampler_obj, start_ep: int, end_ep: int, stop_after_ep: int | None = None):
        hist = []
        for ep in range(start_ep, end_ep + 1):
            model_obj.train()
            ep_losses = []
            for batch_idx in sampler_obj:
                b = _batch_slice(tr_t, batch_idx)
                opt_obj.zero_grad()
                out = model_obj(
                    b["numeric"], b["missing_flags"], b["categorical_ids"],
                    b["mrna"], b["cna"], b["mrna_mask"], b["cna_mask"],
                )
                loss = cox_partial_log_likelihood(out.logits.squeeze(-1), b["t_rfs"], b["e_rfs"])
                loss.backward()
                torch.nn.utils.clip_grad_norm_(model_obj.parameters(), 1.0)
                opt_obj.step()
                ep_losses.append(float(loss.item()))
            hist.append(float(np.mean(ep_losses)))
            if stop_after_ep is not None and ep == stop_after_ep:
                break
        return hist

    # Run A: uninterrupted epochs 1..4
    _set_deterministic_seed(seed)
    ref_model = _build_smoke_model(manifest, mrna_dim=mrna_dim, cna_dim=cna_dim, out_dim=1, device=device)
    ref_opt = torch.optim.AdamW(ref_model.parameters(), lr=5e-4, weight_decay=1e-2)
    ref_sampler = EventStratifiedBatchSampler(tr.e_rfs, batch_size=eff_bs, seed=seed, min_events_per_batch=2)
    ref_hist = _run_epochs(ref_model, ref_opt, ref_sampler, 1, 4)

    # Run B: train 1..2 -> save checkpoint w/ Breslow & RNG -> clear memory -> reload & resume 3..4
    _set_deterministic_seed(seed)
    rec_model = _build_smoke_model(manifest, mrna_dim=mrna_dim, cna_dim=cna_dim, out_dim=1, device=device)
    rec_opt = torch.optim.AdamW(rec_model.parameters(), lr=5e-4, weight_decay=1e-2)
    rec_sampler = EventStratifiedBatchSampler(tr.e_rfs, batch_size=eff_bs, seed=seed, min_events_per_batch=2)
    hist_pre = _run_epochs(rec_model, rec_opt, rec_sampler, 1, 2)

    rec_model.eval()
    with torch.no_grad():
        va_eta_before_save = rec_model(
            va_t["numeric"], va_t["missing_flags"], va_t["categorical_ids"],
            va_t["mrna"], va_t["cna"], va_t["mrna_mask"], va_t["cna_mask"],
        ).logits.squeeze(-1).detach().cpu().numpy()
        tr_eta_mid = rec_model(
            tr_t["numeric"], tr_t["missing_flags"], tr_t["categorical_ids"],
            tr_t["mrna"], tr_t["cna"], tr_t["mrna_mask"], tr_t["cna_mask"],
        ).logits.squeeze(-1).detach().cpu().numpy()
    breslow_mid = fit_breslow_baseline_hazard(tr_eta_mid, tr.t_rfs, tr.e_rfs)
    surv_mid_before = predict_survival_from_breslow(va_eta_before_save, breslow_mid, [36.0, 60.0])
    ckpt_sha = save_checkpoint(
        ckpt_path, model=rec_model, optimizer=rec_opt, epoch=2, breslow=breslow_mid,
        lineage={"experiment_id": "EXP0000", "run_id": "RUN0001_SMOKE", "release_id": manifest["release_id"]},
    )

    # Simulate fresh process restore after crash/timeout
    del rec_model, rec_opt
    restored_model = _build_smoke_model(manifest, mrna_dim=mrna_dim, cna_dim=cna_dim, out_dim=1, device=device)
    restored_opt = torch.optim.AdamW(restored_model.parameters(), lr=5e-4, weight_decay=1e-2)
    restored_info = load_and_verify_checkpoint(
        ckpt_path, expected_sha256=ckpt_sha, model=restored_model, optimizer=restored_opt, device=device,
    )
    restored_model.eval()
    with torch.no_grad():
        va_eta_after_restore = restored_model(
            va_t["numeric"], va_t["missing_flags"], va_t["categorical_ids"],
            va_t["mrna"], va_t["cna"], va_t["mrna_mask"], va_t["cna_mask"],
        ).logits.squeeze(-1).detach().cpu().numpy()
    surv_mid_after = predict_survival_from_breslow(va_eta_after_restore, restored_info["breslow"], [36.0, 60.0])
    reload_pred_diff = float(np.max(np.abs(va_eta_before_save - va_eta_after_restore)))
    reload_surv_diff = float(np.max(np.abs(surv_mid_before - surv_mid_after)))
    if reload_pred_diff > 1e-6 or reload_surv_diff > 1e-6:
        raise AssertionError(f"Reloaded checkpoint predictions drifted: pred_diff={reload_pred_diff}, surv_diff={reload_surv_diff}")

    # Restore sampler epoch counter to ep=2 cleanly before resuming 3..4
    rec_sampler.epoch = 2
    hist_post = _run_epochs(restored_model, restored_opt, rec_sampler, 3, 4)

    with torch.no_grad():
        ref_w = ref_model.head[-1].weight.detach().cpu()
        res_w = restored_model.head[-1].weight.detach().cpu()
        max_resume_weight_diff = float(torch.max(torch.abs(ref_w - res_w)).item())

    tol = 5e-3 if str(device).startswith("cuda") else 1e-6
    if max_resume_weight_diff > tol:
        raise AssertionError(f"Checkpoint resume diverged from uninterrupted run: max_diff={max_resume_weight_diff} > {tol}")

    # 3. Validate DeepSurv + Breslow S(t), Val Metrics, Attention Collapse & Train-only SHAP hook
    restored_model.eval()
    with torch.no_grad():
        tr_eta = restored_model(
            tr_t["numeric"], tr_t["missing_flags"], tr_t["categorical_ids"],
            tr_t["mrna"], tr_t["cna"], tr_t["mrna_mask"], tr_t["cna_mask"],
        ).logits.squeeze(-1).cpu().numpy()
        va_out = restored_model(
            va_t["numeric"], va_t["missing_flags"], va_t["categorical_ids"],
            va_t["mrna"], va_t["cna"], va_t["mrna_mask"], va_t["cna_mask"],
        )
        va_eta = va_out.logits.squeeze(-1).cpu().numpy()

    breslow = fit_breslow_baseline_hazard(tr_eta, tr.t_rfs, tr.e_rfs)
    horizons = [36.0, 60.0, 120.0]
    va_surv = predict_survival_from_breslow(va_eta, breslow, horizons)
    assert np.all((va_surv > 0.0) & (va_surv <= 1.0)) and np.all(np.diff(va_surv, axis=1) <= 1e-6)

    c_har = harrell_c_index(va.t_rfs, va.e_rfs, va_eta)
    c_uno = uno_ipcw_c_index(tr.t_rfs, tr.e_rfs, va.t_rfs, va.e_rfs, va_eta, tau=120.0)
    brier_res = ipcw_brier_and_ibs(tr.t_rfs, tr.e_rfs, va.t_rfs, va.e_rfs, va_surv, horizons)

    assert va_out.fusion.attn_cm is not None and va_out.fusion.attn_mc is not None
    attn_stats = compute_attention_collapse_metrics(
        va_out.fusion.attn_cm.cpu().numpy(), va_out.fusion.attn_mc.cpu().numpy()
    )
    assert attn_stats["max_row_stochastic_error"] < 1e-5

    bg_idx = sample_train_background(tr, n_bg=min(64, tr.n_samples), seed=seed)
    bg_t = _batch_slice(tr_t, bg_idx.tolist())
    va_sub_t = _batch_slice(va_t, list(range(min(16, va.n_samples))))
    ig_attrs = extract_branch_gradient_attributions(
        restored_model, va_sub_t, bg_t, target_fn=lambda logits: logits.squeeze(-1), n_steps=6,
    )
    branch_share = compute_branch_attribution_share(ig_attrs)

    # 4. Discrete LogisticHazard (M=12) + Competing-Risk DeepHit (K=2) 2-epoch finite smoke checks
    n_bins = 12
    grid = make_quantile_time_grid(tr.t_rfs, tr.e_rfs, n_bins=n_bins)
    tr_idx, tr_ev_bin = discretize_survival_targets(tr.t_rfs, tr.e_rfs, grid)
    tr_idx_t = torch.as_tensor(tr_idx, dtype=torch.long, device=device)
    tr_ev_t = torch.as_tensor(tr_ev_bin, dtype=torch.long, device=device)
    tr_k_t = tr_t["k_competing"]

    lh_model = _build_smoke_model(manifest, mrna_dim=mrna_dim, cna_dim=cna_dim, out_dim=n_bins, device=device)
    lh_opt = torch.optim.AdamW(lh_model.parameters(), lr=5e-4, weight_decay=1e-2)
    lh_loss_val = 0.0
    lh_model.train()
    for batch_idx in EventStratifiedBatchSampler(tr.e_rfs, batch_size=eff_bs, seed=seed, min_events_per_batch=2):
        idx_tensor = torch.as_tensor(batch_idx, dtype=torch.long, device=device)
        b = _batch_slice(tr_t, batch_idx)
        lh_opt.zero_grad()
        logits = lh_model(b["numeric"], b["missing_flags"], b["categorical_ids"], b["mrna"], b["cna"], b["mrna_mask"], b["cna_mask"]).logits
        loss = logistic_hazard_nll(logits, tr_idx_t[idx_tensor], tr_ev_t[idx_tensor])
        loss.backward()
        lh_opt.step()
        lh_loss_val = float(loss.item())
    lh_model.eval()
    with torch.no_grad():
        va_lh_logits = lh_model(va_t["numeric"], va_t["missing_flags"], va_t["categorical_ids"], va_t["mrna"], va_t["cna"], va_t["mrna_mask"], va_t["cna_mask"]).logits
        va_lh_surv = interpolate_survival_at_horizons(logistic_hazard_survival(va_lh_logits), grid, horizons)
        assert np.all((va_lh_surv > 0.0) & (va_lh_surv <= 1.0))

    dh_model = _build_smoke_model(manifest, mrna_dim=mrna_dim, cna_dim=cna_dim, out_dim=2 * n_bins + 1, device=device)
    dh_opt = torch.optim.AdamW(dh_model.parameters(), lr=5e-4, weight_decay=1e-2)
    dh_loss_val = 0.0
    dh_model.train()
    for batch_idx in EventStratifiedBatchSampler(tr.e_rfs, batch_size=eff_bs, seed=seed, min_events_per_batch=2):
        idx_tensor = torch.as_tensor(batch_idx, dtype=torch.long, device=device)
        b = _batch_slice(tr_t, batch_idx)
        dh_opt.zero_grad()
        logits = dh_model(b["numeric"], b["missing_flags"], b["categorical_ids"], b["mrna"], b["cna"], b["mrna_mask"], b["cna_mask"]).logits
        loss = deephit_loss(logits, tr_idx_t[idx_tensor], tr_k_t[idx_tensor], num_causes=2, alpha_rank=0.1, sigma_rank=0.1)
        loss.backward()
        dh_opt.step()
        dh_loss_val = float(loss.item())
    dh_model.eval()
    with torch.no_grad():
        va_dh_logits = dh_model(va_t["numeric"], va_t["missing_flags"], va_t["categorical_ids"], va_t["mrna"], va_t["cna"], va_t["mrna_mask"], va_t["cna_mask"]).logits
        _, cif = deephit_cif(va_dh_logits, num_bins=n_bins, num_causes=2)
        max_cif_sum = float(cif[:, :, -1].sum(dim=-1).max().item())
        assert max_cif_sum <= 1.0 + 1e-4

    summary = {
        "experiment_id": "EXP0000_SMOKE",
        "status": "diagnostic_smoke_only_non_reportable",
        "device": str(device),
        "cuda_available": bool(torch.cuda.is_available()),
        "gpu_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU",
        "zero_test_access": True,
        "tiny_overfit": {
            "n_patients": n_tiny,
            "loss_step0": tiny_losses[0],
            "loss_step29": tiny_losses[-1],
            "grad_ratio_clin_vs_mol": grad_ratios[0],
        },
        "checkpoint_recovery": {
            "ckpt_file": ckpt_path.name,
            "ckpt_sha256": ckpt_sha,
            "ckpt_bytes": restored_info["bytes"],
            "breslow_present": restored_info["breslow"] is not None,
            "reload_pred_max_diff": reload_pred_diff,
            "reload_surv_max_diff": reload_surv_diff,
            "ref_losses": ref_hist,
            "resumed_losses": hist_pre + hist_post,
            "max_resume_weight_diff": max_resume_weight_diff,
        },
        "deepsurv_val_smoke": {
            "harrell_c": c_har,
            "uno_ipcw_c": c_uno,
            "ibs": float(brier_res["ibs"]),
            "bss_ibs": float(brier_res["bss_ibs"]),
            "attn_max_row_err": attn_stats["max_row_stochastic_error"],
            "attn_norm_entropy_cm": attn_stats["norm_entropy_cm"],
            "branch_attribution_share": branch_share,
        },
        "discrete_heads_smoke": {
            "logistic_hazard_final_loss": lh_loss_val,
            "deephit_k2_final_loss": dh_loss_val,
            "deephit_k2_max_total_cif": max_cif_sum,
        },
    }
    summary_path = work_dir / "EXP0000_SMOKE_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary
