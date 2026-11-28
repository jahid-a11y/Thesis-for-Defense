"""Tier 3-5 Deep Multimodal/Unimodal Optuna tuning, multi-seed early stopping & XAI telemetry (STEP-028)."""

from __future__ import annotations

import random
import time
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
import optuna
import torch

from src.relapse_net.data.release_loader import EventStratifiedBatchSampler, PartitionData
from src.relapse_net.eval.calibration import CensoringKM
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
from src.relapse_net.training.eval_suite import compute_fast_val_objective, evaluate_survival_predictions
from src.relapse_net.training.smoke_recovery import save_checkpoint
from src.relapse_net.xai.shap_faithfulness import (
    compute_attention_collapse_metrics,
    compute_branch_attribution_share,
    extract_branch_gradient_attributions,
    sample_train_background,
)


def set_deterministic_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.use_deterministic_algorithms(True, warn_only=True)


def _slice_tensors(t_dict: Mapping[str, torch.Tensor], idx: list[int]) -> dict[str, torch.Tensor]:
    idx_t = torch.as_tensor(idx, dtype=torch.long, device=t_dict["numeric"].device)
    return {k: v.index_select(0, idx_t) for k, v in t_dict.items()}


def _build_neural_model(
    *,
    manifest: Mapping[str, Any],
    mrna_dim: int,
    cna_dim: int,
    architecture_mode: str,
    tokenizer_mode: str,
    missing_policy: str,
    loss_family: str,
    n_bins: int,
    num_causes: int,
    params: Mapping[str, Any],
    device: str | torch.device,
) -> MultimodalSurvivalNet:
    schema = manifest["schema"]
    cat_names = schema["categorical_feature_names"]
    vocab_map = schema["categorical_vocab_sizes"]
    n_clin_num = int(schema.get("n_clin_num", 5))
    n_mol_num = int(schema.get("n_mol_num", 1))
    n_clin_cat = int(schema.get("n_clin_cat", 7))
    clin_vocabs = [int(vocab_map[c]) for c in cat_names[:n_clin_cat]]
    mol_vocabs = [int(vocab_map[c]) for c in cat_names[n_clin_cat:]]
    if loss_family == "cox_ph":
        out_dim = 1
    elif loss_family == "logistic_hazard":
        out_dim = int(n_bins)
    elif loss_family in ("deephit_single", "deephit_competing"):
        eff_causes = 1 if loss_family == "deephit_single" else int(num_causes)
        out_dim = eff_causes * int(n_bins) + 1
    else:
        raise ValueError(f"Unsupported neural loss_family: {loss_family}")

    return MultimodalSurvivalNet(
        clin_cat_vocab_sizes=clin_vocabs,
        mol_cat_vocab_sizes=mol_vocabs,
        n_clin_num=n_clin_num,
        n_mol_num=n_mol_num,
        mrna_dim=mrna_dim,
        cna_dim=cna_dim,
        d_model=int(params.get("d_model", 64)),
        n_heads=4,
        omics_hidden_dim=int(params.get("omics_hidden_dim", 128)),
        n_omics_tokens=4,
        tokenizer_mode=tokenizer_mode,  # type: ignore[arg-type]
        missing_policy=missing_policy,  # type: ignore[arg-type]
        architecture_mode=architecture_mode,  # type: ignore[arg-type]
        out_dim=out_dim,
        omics_in_dropout=float(params.get("omics_in_dropout", 0.5)),
        omics_hidden_dropout=float(params.get("omics_hidden_dropout", 0.35)),
        attn_dropout=float(params.get("attn_dropout", 0.2)),
        head_dropout=float(params.get("head_dropout", 0.3)),
    ).to(device)


def _make_adamw_optimizer(model: MultimodalSurvivalNet, params: Mapping[str, Any]) -> torch.optim.AdamW:
    lr = float(params.get("lr", 5e-4))
    wd = float(params.get("weight_decay", 1e-2))
    omics_mult = float(params.get("omics_wd_mult", 1.0))

    omics_decay: list[torch.nn.Parameter] = []
    other_decay: list[torch.nn.Parameter] = []
    no_decay: list[torch.nn.Parameter] = []
    omics_prefixes = ("mrna_enc.", "cna_enc.")
    for name, p in model.named_parameters():
        if not p.requires_grad:
            continue
        if p.ndim < 2 or name.endswith(".bias") or "norm" in name:
            no_decay.append(p)
        elif name.startswith(omics_prefixes):
            omics_decay.append(p)
        else:
            other_decay.append(p)

    groups = []
    if other_decay:
        groups.append({"params": other_decay, "weight_decay": wd})
    if omics_decay:
        groups.append({"params": omics_decay, "weight_decay": wd * omics_mult})
    if no_decay:
        groups.append({"params": no_decay, "weight_decay": 0.0})
    return torch.optim.AdamW(groups, lr=lr)


def _predict_neural_survival(
    *,
    model: MultimodalSurvivalNet,
    tr: PartitionData,
    tr_t: Mapping[str, torch.Tensor],
    va_t: Mapping[str, torch.Tensor],
    loss_family: str,
    horizons: Sequence[float],
    time_grid: np.ndarray | None,
    n_bins: int,
    num_causes: int,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, BreslowBaselineHazard | None, Any, dict[str, Any]]:
    """Run eval-mode inference emitting `(tr_risk, va_risk, va_surv_h, breslow, va_out, cr_extra)`."""
    model.eval()
    with torch.no_grad():
        tr_out = model(
            tr_t["numeric"], tr_t["missing_flags"], tr_t["categorical_ids"],
            tr_t["mrna"], tr_t["cna"], tr_t["mrna_mask"], tr_t["cna_mask"],
        )
        va_out = model(
            va_t["numeric"], va_t["missing_flags"], va_t["categorical_ids"],
            va_t["mrna"], va_t["cna"], va_t["mrna_mask"], va_t["cna_mask"],
        )

    cr_extra: dict[str, Any] = {}
    if loss_family == "cox_ph":
        tr_risk = tr_out.logits.squeeze(-1).detach().cpu().numpy().astype(np.float32)
        va_risk = va_out.logits.squeeze(-1).detach().cpu().numpy().astype(np.float32)
        breslow = fit_breslow_baseline_hazard(tr_risk, tr.t_rfs, tr.e_rfs)
        va_surv = predict_survival_from_breslow(va_risk, breslow, horizons)
        return tr_risk, va_risk, va_surv, breslow, va_out, cr_extra

    assert time_grid is not None
    knots = time_grid[1:]
    if loss_family == "logistic_hazard":
        tr_s = logistic_hazard_survival(tr_out.logits)
        va_s = logistic_hazard_survival(va_out.logits)
        tr_risk = (-np.trapezoid(tr_s, knots, axis=1)).astype(np.float32)
        va_risk = (-np.trapezoid(va_s, knots, axis=1)).astype(np.float32)
        va_surv = interpolate_survival_at_horizons(va_s, time_grid, horizons)
        return tr_risk, va_risk, va_surv, None, va_out, cr_extra

    eff_causes = 1 if loss_family == "deephit_single" else int(num_causes)
    _, tr_cif = deephit_cif(tr_out.logits, num_bins=n_bins, num_causes=eff_causes)
    _, va_cif = deephit_cif(va_out.logits, num_bins=n_bins, num_causes=eff_causes)
    tr_cif1 = tr_cif[:, 0, :].detach().cpu().numpy()
    va_cif1 = va_cif[:, 0, :].detach().cpu().numpy()
    tr_risk = np.trapezoid(tr_cif1, knots, axis=1).astype(np.float32)
    va_risk = np.trapezoid(va_cif1, knots, axis=1).astype(np.float32)
    va_surv = interpolate_survival_at_horizons(np.clip(1.0 - va_cif1, 1e-6, 1.0), time_grid, horizons)
    if eff_causes > 1:
        va_cif2 = va_cif[:, 1, :].detach().cpu().numpy()
        cr_extra = {
            "mean_cause1_relapse_cif_end": float(np.mean(va_cif1[:, -1])),
            "mean_cause2_compdeath_cif_end": float(np.mean(va_cif2[:, -1])),
            "max_total_cif": float(np.max(va_cif[:, :, -1].sum(dim=-1).cpu().numpy())),
        }
    return tr_risk, va_risk, va_surv, None, va_out, cr_extra


def _train_neural_single_seed(
    *,
    manifest: Mapping[str, Any],
    tr: PartitionData,
    va: PartitionData,
    tr_t: Mapping[str, torch.Tensor],
    va_t: Mapping[str, torch.Tensor],
    architecture_mode: str,
    tokenizer_mode: str,
    missing_policy: str,
    loss_family: str,
    n_bins: int,
    num_causes: int,
    params: Mapping[str, Any],
    horizons: Sequence[float],
    censoring_km: CensoringKM,
    seed: int,
    max_epochs: int,
    patience: int,
    device: str | torch.device,
    time_grid: np.ndarray | None,
    tr_idx_t: torch.Tensor | None,
    tr_ev_t: torch.Tensor | None,
    tr_k_t: torch.Tensor | None,
    collect_full_eval: bool = False,
    ckpt_path: Path | None = None,
    lineage: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    set_deterministic_seed(seed)
    model = _build_neural_model(
        manifest=manifest,
        mrna_dim=int(tr.mrna.shape[1]),
        cna_dim=int(tr.cna.shape[1]),
        architecture_mode=architecture_mode,
        tokenizer_mode=tokenizer_mode,
        missing_policy=missing_policy,
        loss_family=loss_family,
        n_bins=n_bins,
        num_causes=num_causes,
        params=params,
        device=device,
    )
    opt = _make_adamw_optimizer(model, params)
    eff_bs = min(int(params.get("batch_size", 256)), tr.n_samples)
    sampler = EventStratifiedBatchSampler(tr.e_rfs, batch_size=eff_bs, seed=seed, min_events_per_batch=2)
    alpha_rank = float(params.get("alpha_rank", 0.1))
    sigma_rank = float(params.get("sigma_rank", 0.1))
    eff_causes = 1 if loss_family == "deephit_single" else int(num_causes)

    best_score = -1e9
    best_epoch = 0
    best_state: dict[str, torch.Tensor] | None = None
    no_improve = 0
    last_train_loss = float("nan")
    t0 = time.perf_counter()

    for ep in range(1, int(max_epochs) + 1):
        model.train()
        ep_losses: list[float] = []
        for batch_idx in sampler:
            b = _slice_tensors(tr_t, batch_idx)
            opt.zero_grad()
            out = model(
                b["numeric"], b["missing_flags"], b["categorical_ids"],
                b["mrna"], b["cna"], b["mrna_mask"], b["cna_mask"],
            )
            if loss_family == "cox_ph":
                loss = cox_partial_log_likelihood(out.logits.squeeze(-1), b["t_rfs"], b["e_rfs"])
            elif loss_family == "logistic_hazard":
                idx_tensor = torch.as_tensor(batch_idx, dtype=torch.long, device=device)
                assert tr_idx_t is not None and tr_ev_t is not None
                loss = logistic_hazard_nll(out.logits, tr_idx_t[idx_tensor], tr_ev_t[idx_tensor])
            else:
                idx_tensor = torch.as_tensor(batch_idx, dtype=torch.long, device=device)
                assert tr_idx_t is not None and tr_k_t is not None
                targets_k = tr_ev_t[idx_tensor] if loss_family == "deephit_single" else tr_k_t[idx_tensor]
                assert targets_k is not None
                loss = deephit_loss(
                    out.logits, tr_idx_t[idx_tensor], targets_k,
                    num_causes=eff_causes, alpha_rank=alpha_rank, sigma_rank=sigma_rank,
                )
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            ep_losses.append(float(loss.item()))
        last_train_loss = float(np.mean(ep_losses))

        # Early stopping evaluated strictly on Val composite (Uno C - 0.5*IBS)
        try:
            _, va_risk, va_surv, _, _, _ = _predict_neural_survival(
                model=model, tr=tr, tr_t=tr_t, va_t=va_t, loss_family=loss_family,
                horizons=horizons, time_grid=time_grid, n_bins=n_bins, num_causes=eff_causes,
            )
            c_uno, ibs, comp = compute_fast_val_objective(
                train_durations=tr.t_rfs, train_events=tr.e_rfs,
                eval_durations=va.t_rfs, eval_events=va.e_rfs,
                eval_risk=va_risk, eval_surv_horizons=va_surv,
                horizons=horizons, censoring_km=censoring_km,
            )
        except Exception:
            comp = -1e8

        if best_state is None or comp > best_score + 1e-5:
            best_score = float(comp)
            best_epoch = ep
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
            no_improve = 0
        else:
            no_improve += 1
        if no_improve >= int(patience):
            break

    train_seconds = time.perf_counter() - t0
    assert best_state is not None
    model.load_state_dict({k: v.to(device) for k, v in best_state.items()})
    tr_risk, va_risk, va_surv, breslow, va_out, cr_extra = _predict_neural_survival(
        model=model, tr=tr, tr_t=tr_t, va_t=va_t, loss_family=loss_family,
        horizons=horizons, time_grid=time_grid, n_bins=n_bins, num_causes=eff_causes,
    )
    c_uno, ibs, comp = compute_fast_val_objective(
        train_durations=tr.t_rfs, train_events=tr.e_rfs,
        eval_durations=va.t_rfs, eval_events=va.e_rfs,
        eval_risk=va_risk, eval_surv_horizons=va_surv,
        horizons=horizons, censoring_km=censoring_km,
    )
    if not collect_full_eval:
        return {"uno_ipcw_c": c_uno, "ibs": ibs, "composite": comp, "best_epoch": best_epoch}

    metrics = evaluate_survival_predictions(
        train_durations=tr.t_rfs, train_events=tr.e_rfs, train_risk=tr_risk,
        eval_durations=va.t_rfs, eval_events=va.e_rfs, eval_risk=va_risk,
        eval_surv_horizons=va_surv, horizons=horizons, censoring_km=censoring_km,
    )
    metrics["seed"] = int(seed)
    metrics["best_epoch"] = int(best_epoch)
    metrics["epochs_trained"] = int(ep)
    metrics["last_train_loss"] = float(last_train_loss)
    metrics["train_seconds"] = float(train_seconds)
    metrics["param_count"] = int(sum(p.numel() for p in model.parameters() if p.requires_grad))
    if cr_extra:
        metrics["competing_risk"] = cr_extra

    # Modality balance & attention telemetry (RQ2 / RQ3)
    if va_out.fusion.gate_g is not None:
        g_vals = va_out.fusion.gate_g.detach().cpu().numpy()
        metrics["gate_mean"] = float(np.mean(g_vals))
        metrics["gate_std"] = float(np.std(g_vals))
    if va_out.fusion.attn_cm is not None and va_out.fusion.attn_mc is not None:
        metrics["attention_collapse"] = compute_attention_collapse_metrics(
            va_out.fusion.attn_cm.detach().cpu().numpy(), va_out.fusion.attn_mc.detach().cpu().numpy()
        )

    # One gradient ratio diagnostic pass & Train-only attribution share
    if architecture_mode not in ("clinical_only", "molecular_only"):
        model.zero_grad()
        diag_out = model(
            tr_t["numeric"][:64], tr_t["missing_flags"][:64], tr_t["categorical_ids"][:64],
            tr_t["mrna"][:64], tr_t["cna"][:64], tr_t["mrna_mask"][:64], tr_t["cna_mask"][:64],
        )
        diag_out.logits.sum().backward()
        metrics["grad_ratio_clin_vs_mol"] = compute_branch_gradient_ratio(model)
        model.zero_grad()

        bg_idx = sample_train_background(tr, n_bg=min(256, tr.n_samples), seed=seed)
        bg_t = _slice_tensors(tr_t, bg_idx.tolist())
        va_sub_t = _slice_tensors(va_t, list(range(min(64, va.n_samples))))
        target_fn = (
            (lambda lg: lg.squeeze(-1)) if loss_family == "cox_ph"
            else (lambda lg: lg.mean(dim=-1))
        )
        attrs = extract_branch_gradient_attributions(model, va_sub_t, bg_t, target_fn=target_fn, n_steps=8)
        metrics["branch_attribution_share"] = compute_branch_attribution_share(attrs)

    ckpt_sha = None
    ckpt_bytes = 0
    if ckpt_path is not None:
        ckpt_sha = save_checkpoint(
            ckpt_path, model=model, optimizer=opt, epoch=best_epoch,
            breslow=breslow, time_grid=time_grid, val_metrics=metrics, lineage=lineage,
        )
        ckpt_bytes = int(ckpt_path.stat().st_size)
    metrics["ckpt_sha256"] = ckpt_sha
    metrics["ckpt_bytes"] = ckpt_bytes
    return {"metrics": metrics, "tr_risk": tr_risk, "va_risk": va_risk, "va_surv": va_surv}


def _suggest_neural_params(trial: optuna.Trial, loss_family: str) -> dict[str, Any]:
    """Shared UD13 Optuna search space identical across Tiers 3, 4, and 5."""
    params: dict[str, Any] = {
        "d_model": int(trial.suggest_categorical("d_model", [32, 64, 128])),
        "omics_hidden_dim": int(trial.suggest_categorical("omics_hidden_dim", [64, 128, 256])),
        "omics_in_dropout": trial.suggest_float("omics_in_dropout", 0.4, 0.7),
        "omics_hidden_dropout": trial.suggest_float("omics_hidden_dropout", 0.2, 0.5),
        "attn_dropout": trial.suggest_float("attn_dropout", 0.1, 0.3),
        "head_dropout": trial.suggest_float("head_dropout", 0.2, 0.5),
        "lr": trial.suggest_float("lr", 1e-4, 2e-3, log=True),
        "weight_decay": trial.suggest_float("weight_decay", 1e-3, 5e-2, log=True),
        "omics_wd_mult": float(trial.suggest_categorical("omics_wd_mult", [1.0, 2.0, 5.0])),
        "batch_size": int(trial.suggest_categorical("batch_size", [256, 512])),
    }
    if loss_family in ("deephit_single", "deephit_competing"):
        params["alpha_rank"] = float(trial.suggest_categorical("alpha_rank", [0.0, 0.1, 0.2]))
        params["sigma_rank"] = float(trial.suggest_categorical("sigma_rank", [0.05, 0.1, 0.25]))
    return params


def tune_and_run_neural_survival(
    *,
    cfg: Mapping[str, Any],
    tr: PartitionData,
    va: PartitionData,
    manifest: Mapping[str, Any],
    censoring_km: CensoringKM,
    work_dir: Path,
    device: str | torch.device,
    cached_best_params: dict[str, Any] | None = None,
    override_params: Mapping[str, Any] | None = None,
    loss_family_override: str | None = None,
    architecture_override: str | None = None,
    tokenizer_override: str | None = None,
    missing_policy_override: str | None = None,
    sub_label: str = "primary",
) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, np.ndarray]]:
    """Run equal-budget Optuna tuning on Val and K-seed evaluation with SHA-256 checkpoints."""
    model_cfg = cfg["model"]
    train_cfg = cfg["training"]
    horizons = [float(h) for h in cfg["evaluation"]["horizons_months"]]
    architecture_mode = str(architecture_override or model_cfg["architecture_mode"])
    tokenizer_mode = str(tokenizer_override or model_cfg.get("tokenizer_mode", "plr"))
    missing_policy = str(missing_policy_override or model_cfg.get("missing_policy", "mask_key"))
    loss_family = str(loss_family_override or model_cfg["loss_family"])
    n_bins = int(model_cfg.get("n_bins", 20))
    num_causes = 1 if loss_family == "deephit_single" else int(model_cfg.get("num_causes", 2))
    max_epochs = int(train_cfg.get("max_epochs", 120))
    patience = int(train_cfg.get("patience", 20))
    seeds = [int(s) for s in train_cfg["seeds"]]
    n_trials = int(train_cfg.get("n_trials", 25))

    tr_t = tr.to_torch_dict(device)
    va_t = va.to_torch_dict(device)
    time_grid: np.ndarray | None = None
    tr_idx_t = tr_ev_t = tr_k_t = None
    if loss_family != "cox_ph":
        time_grid = make_quantile_time_grid(tr.t_rfs, tr.e_rfs, n_bins=n_bins)
        tr_idx, tr_ev = discretize_survival_targets(tr.t_rfs, tr.e_rfs, time_grid)
        tr_idx_t = torch.as_tensor(tr_idx, dtype=torch.long, device=device)
        tr_ev_t = torch.as_tensor(tr_ev, dtype=torch.long, device=device)
        tr_k_t = tr_t["k_competing"]

    trial_history: list[dict[str, Any]] = []
    if override_params is not None:
        best_params = dict(override_params)
    elif cached_best_params is not None:
        best_params = dict(cached_best_params)
    elif n_trials > 0:
        optuna.logging.set_verbosity(optuna.logging.WARNING)
        study = optuna.create_study(direction="maximize", sampler=optuna.samplers.TPESampler(seed=42))

        def _objective(trial: optuna.Trial) -> float:
            cand = _suggest_neural_params(trial, loss_family)
            res = _train_neural_single_seed(
                manifest=manifest, tr=tr, va=va, tr_t=tr_t, va_t=va_t,
                architecture_mode=architecture_mode, tokenizer_mode=tokenizer_mode,
                missing_policy=missing_policy, loss_family=loss_family,
                n_bins=n_bins, num_causes=num_causes, params=cand,
                horizons=horizons, censoring_km=censoring_km, seed=42,
                max_epochs=max_epochs, patience=patience, device=device,
                time_grid=time_grid, tr_idx_t=tr_idx_t, tr_ev_t=tr_ev_t, tr_k_t=tr_k_t,
                collect_full_eval=False,
            )
            trial_history.append({"trial": trial.number, **res, "params": cand})
            return float(res["composite"])

        study.optimize(_objective, n_trials=n_trials)
        best_params = dict(study.best_trial.params)
    else:
        best_params = dict(model_cfg.get("fixed_params", {}))

    seed_results: list[dict[str, Any]] = []
    pred_arrays: dict[str, np.ndarray] = {}
    ckpt_dir = work_dir / "checkpoints"
    for s in seeds:
        ckpt_path = ckpt_dir / f"CKPT_{cfg['experiment_id']}_{sub_label}_seed{s}_best.pt"
        out = _train_neural_single_seed(
            manifest=manifest, tr=tr, va=va, tr_t=tr_t, va_t=va_t,
            architecture_mode=architecture_mode, tokenizer_mode=tokenizer_mode,
            missing_policy=missing_policy, loss_family=loss_family,
            n_bins=n_bins, num_causes=num_causes, params=best_params,
            horizons=horizons, censoring_km=censoring_km, seed=s,
            max_epochs=max_epochs, patience=patience, device=device,
            time_grid=time_grid, tr_idx_t=tr_idx_t, tr_ev_t=tr_ev_t, tr_k_t=tr_k_t,
            collect_full_eval=True,
            ckpt_path=ckpt_path,
            lineage={"experiment_id": cfg["experiment_id"], "sub_label": sub_label, "seed": s, "release_id": manifest["release_id"]},
        )
        seed_results.append(out["metrics"])
        pred_arrays[f"seed_{s}_tr_risk"] = out["tr_risk"]
        pred_arrays[f"seed_{s}_va_risk"] = out["va_risk"]
        pred_arrays[f"seed_{s}_va_surv"] = out["va_surv"]

    return {"best_params": best_params, "trials": trial_history}, seed_results, pred_arrays
