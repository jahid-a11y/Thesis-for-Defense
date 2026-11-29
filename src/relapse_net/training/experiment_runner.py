"""Resumable STEP-028 config-driven experiment orchestrator & leaderboard aggregator."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
import torch

from src.relapse_net.configs.validate_config import validate_experiment_config_file
from src.relapse_net.data.release_loader import load_rel0001_partitions
from src.relapse_net.eval.calibration import fit_censoring_km
from src.relapse_net.training.classical_runner import run_ipcw_binary_suite, tune_and_run_classical_survival
from src.relapse_net.training.neural_runner import tune_and_run_neural_survival


def _aggregate_seed_metrics(seed_results: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Compute exact mean +/- SD across multi-seed evaluation dictionaries."""
    scalar_keys = [
        "harrell_c",
        "uno_ipcw_c",
        "antolini_td_c",
        "composite_uno_ibs",
        "ibs",
        "bss_ibs",
        "calibration_slope",
        "oe_ratio_60m",
        "d_cal_p_value",
        "train_seconds",
        "param_count",
        "gate_mean",
        "grad_ratio_clin_vs_mol",
    ]
    agg: dict[str, Any] = {"n_seeds": len(seed_results)}
    for k in scalar_keys:
        vals = [float(r[k]) for r in seed_results if k in r and r[k] is not None and np.isfinite(float(r[k]))]
        if vals:
            agg[f"{k}_mean"] = float(np.mean(vals))
            agg[f"{k}_std"] = float(np.std(vals, ddof=1)) if len(vals) > 1 else 0.0

    for h_key in ("36m", "60m", "120m"):
        aucs = [
            float(r["auc_by_horizon"][h_key])
            for r in seed_results
            if h_key in r.get("auc_by_horizon", {}) and np.isfinite(float(r["auc_by_horizon"][h_key]))
        ]
        if aucs:
            agg[f"auc_{h_key}_mean"] = float(np.mean(aucs))
            agg[f"auc_{h_key}_std"] = float(np.std(aucs, ddof=1)) if len(aucs) > 1 else 0.0
        if all(h_key in r.get("ipcw_binary", {}) for r in seed_results):
            f1s = [float(r["ipcw_binary"][h_key]["f1"]) for r in seed_results]
            rocs = [float(r["ipcw_binary"][h_key]["roc_auc"]) for r in seed_results]
            agg[f"ipcw_{h_key}_roc_mean"] = float(np.mean(rocs))
            agg[f"ipcw_{h_key}_f1_mean"] = float(np.mean(f1s))

    # Mean modality attribution share when available
    if all("branch_attribution_share" in r for r in seed_results):
        share_keys = list(seed_results[0]["branch_attribution_share"].keys())
        agg["branch_attribution_share_mean"] = {
            sk: float(np.mean([r["branch_attribution_share"][sk] for r in seed_results]))
            for sk in share_keys
        }
    return agg


def _resolve_parent_best_params(work_dir: Path, config_path: Path, parent_exp_id: str | None) -> dict[str, Any] | None:
    if not parent_exp_id:
        return None
    for cand in (
        work_dir / parent_exp_id / f"{parent_exp_id}_summary.json",
        config_path.parents[1] / parent_exp_id / f"{parent_exp_id}_val_summary.json",
    ):
        if cand.is_file():
            data = json.loads(cand.read_text(encoding="utf-8"))
            arms = data.get("arms", {})
            if "primary" in arms and "best_params" in arms["primary"]:
                return dict(arms["primary"]["best_params"])
    return None


def run_experiment_bundle(
    config_path: Path,
    release_dir: Path,
    work_dir: Path,
    *,
    device: str | torch.device | None = None,
    overwrite: bool = False,
) -> dict[str, Any]:
    """Execute one immutable STEP-027 EXP#### config strictly on Train+Val (zero Test access)."""
    cfg = validate_experiment_config_file(config_path, strict_official=True)
    if not cfg.get("evaluation", {}).get("zero_test_access", False):
        raise PermissionError(f"{config_path} does not assert evaluation.zero_test_access=true.")

    exp_id = str(cfg["experiment_id"])
    exp_dir = work_dir / exp_id
    exp_dir.mkdir(parents=True, exist_ok=True)
    summary_path = exp_dir / f"{exp_id}_summary.json"
    if summary_path.is_file() and not overwrite:
        return json.loads(summary_path.read_text(encoding="utf-8"))

    if device is None:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    use_cuda = str(device).startswith("cuda")

    data_map, manifest = load_rel0001_partitions(
        release_dir,
        partitions=("train", "val"),
        expected_manifest_sha256=cfg.get("manifest_sha256"),
    )
    tr, va = data_map["train"], data_map["val"]
    censoring_km = fit_censoring_km(tr.t_rfs, tr.e_rfs)

    model_cfg = cfg["model"]
    loss_family = str(model_cfg["loss_family"])
    parent_params = _resolve_parent_best_params(work_dir, config_path, model_cfg.get("parent_experiment"))

    summary: dict[str, Any] = {
        "experiment_id": exp_id,
        "candidate_id": model_cfg["candidate_id"],
        "tier": model_cfg.get("tier", ""),
        "fusion_type": model_cfg["fusion_type"],
        "release_id": cfg["release_id"],
        "zero_test_access": True,
        "device": str(device),
        "gpu_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU",
        "arms": {},
    }

    if loss_family == "ipcw_binary":
        summary["arms"]["primary"] = run_ipcw_binary_suite(
            cfg=cfg, tr=tr, va=va, manifest=manifest, censoring_km=censoring_km
        )
    elif loss_family in ("classical_cox", "classical_rsf", "xgboost_cox"):
        opt_info, seed_res, preds = tune_and_run_classical_survival(
            cfg=cfg, tr=tr, va=va, manifest=manifest, censoring_km=censoring_km,
            cached_best_params=parent_params, use_cuda=use_cuda,
        )
        np.savez_compressed(exp_dir / f"{exp_id}_primary_val_preds.npz", **preds)
        summary["arms"]["primary"] = {
            "loss_family": loss_family,
            "best_params": opt_info["best_params"],
            "n_trials_completed": len(opt_info["trials"]),
            "aggregate": _aggregate_seed_metrics(seed_res),
            "seed_runs": seed_res,
        }
    else:
        arms_to_run: list[dict[str, Any]] = [
            {
                "name": "primary",
                "loss_family": loss_family,
                "architecture_mode": model_cfg["architecture_mode"],
                "tokenizer_mode": model_cfg.get("tokenizer_mode", "plr"),
                "missing_policy": model_cfg.get("missing_policy", "mask_key"),
            }
        ]
        for sec in model_cfg.get("secondary_arms", []):
            arms_to_run.append({
                "name": str(sec["name"]),
                "loss_family": str(sec.get("loss_family", loss_family)),
                "architecture_mode": str(sec.get("architecture_mode", model_cfg["architecture_mode"])),
                "tokenizer_mode": str(sec.get("tokenizer_mode", model_cfg.get("tokenizer_mode", "plr"))),
                "missing_policy": str(sec.get("missing_policy", model_cfg.get("missing_policy", "mask_key"))),
            })

        for arm in arms_to_run:
            arm_name = arm["name"]
            arm_cache_path = exp_dir / f"{exp_id}_{arm_name}_arm.json"
            if arm_cache_path.is_file() and not overwrite:
                summary["arms"][arm_name] = json.loads(arm_cache_path.read_text(encoding="utf-8"))
                continue

            opt_info, seed_res, preds = tune_and_run_neural_survival(
                cfg=cfg, tr=tr, va=va, manifest=manifest, censoring_km=censoring_km,
                work_dir=exp_dir, device=device, override_params=parent_params,
                loss_family_override=arm["loss_family"],
                architecture_override=arm["architecture_mode"],
                tokenizer_override=arm["tokenizer_mode"],
                missing_policy_override=arm["missing_policy"],
                sub_label=arm_name,
            )
            np.savez_compressed(exp_dir / f"{exp_id}_{arm_name}_val_preds.npz", **preds)
            arm_payload = {
                "loss_family": arm["loss_family"],
                "architecture_mode": arm["architecture_mode"],
                "tokenizer_mode": arm["tokenizer_mode"],
                "missing_policy": arm["missing_policy"],
                "best_params": opt_info["best_params"],
                "n_trials_completed": len(opt_info["trials"]),
                "aggregate": _aggregate_seed_metrics(seed_res),
                "seed_runs": seed_res,
            }
            arm_cache_path.write_text(json.dumps(arm_payload, indent=2) + "\n", encoding="utf-8")
            summary["arms"][arm_name] = arm_payload

    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def run_experiment_matrix(
    config_paths: Sequence[Path],
    release_dir: Path,
    work_dir: Path,
    *,
    device: str | torch.device | None = None,
    overwrite: bool = False,
) -> dict[str, Any]:
    """Execute sequential EXP#### bundles cleanly and write consolidated Val leaderboard CSV/JSON."""
    work_dir.mkdir(parents=True, exist_ok=True)
    summaries: list[dict[str, Any]] = []
    leaderboard_rows: list[dict[str, Any]] = []

    for cpath in config_paths:
        res = run_experiment_bundle(cpath, release_dir, work_dir, device=device, overwrite=overwrite)
        summaries.append(res)
        for arm_name, arm in res.get("arms", {}).items():
            agg = arm.get("aggregate")
            if not agg:
                continue
            leaderboard_rows.append({
                "experiment_id": res["experiment_id"],
                "arm": arm_name,
                "candidate_id": res["candidate_id"],
                "tier": res["tier"],
                "loss_family": arm.get("loss_family", ""),
                "n_seeds": agg.get("n_seeds", 0),
                "uno_c_mean": agg.get("uno_ipcw_c_mean", float("nan")),
                "uno_c_std": agg.get("uno_ipcw_c_std", 0.0),
                "harrell_c_mean": agg.get("harrell_c_mean", float("nan")),
                "ctd_mean": agg.get("antolini_td_c_mean", float("nan")),
                "ibs_mean": agg.get("ibs_mean", float("nan")),
                "ibs_std": agg.get("ibs_std", 0.0),
                "bss_ibs_mean": agg.get("bss_ibs_mean", float("nan")),
                "cal_slope_mean": agg.get("calibration_slope_mean", float("nan")),
                "gate_mean": agg.get("gate_mean_mean", float("nan")),
                "grad_clin_mol_mean": agg.get("grad_ratio_clin_vs_mol_mean", float("nan")),
                "param_count": agg.get("param_count_mean", 0),
            })

    if leaderboard_rows:
        csv_path = work_dir / "s11_val_leaderboard.csv"
        fieldnames = list(leaderboard_rows[0].keys())
        with csv_path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(leaderboard_rows)

    bundle = {"experiments": summaries, "leaderboard": leaderboard_rows}
    (work_dir / "s11_val_summary.json").write_text(json.dumps(bundle, indent=2) + "\n", encoding="utf-8")
    return bundle
