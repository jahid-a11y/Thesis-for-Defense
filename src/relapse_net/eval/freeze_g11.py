"""STEP-031 G11 model selection, Train/Val threshold freeze & tamper-evident test guard."""

from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import pickle
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

from src.relapse_net.configs.validate_config import validate_experiment_config_file
from src.relapse_net.data.release_loader import PartitionData, load_rel0001_partitions
from src.relapse_net.eval.calibration import censoring_survival_at, fit_censoring_km, ipcw_brier_and_ibs
from src.relapse_net.eval.metrics import build_ipcw_binary_targets, ipcw_binary_metrics, uno_ipcw_c_index
from src.relapse_net.models.classical_baselines import ClassicalSurvivalComparator, IPCWBinaryComparator
from src.relapse_net.training.audit_g10 import _recompute_neural_val_predictions
from src.relapse_net.training.neural_runner import _build_neural_model
from src.relapse_net.training.smoke_recovery import load_and_verify_checkpoint, sha256_file
from src.relapse_net.training.tabular_features import fit_tabular_transforms

# Core architecture, loss, data, and evaluation modules that must stay bit-immutable post-G11.
FROZEN_CORE_MODULES: tuple[str, ...] = (
    "src/relapse_net/data/release_loader.py",
    "src/relapse_net/models/multimodal_survival.py",
    "src/relapse_net/models/classical_baselines.py",
    "src/relapse_net/losses/survival_losses.py",
    "src/relapse_net/eval/metrics.py",
    "src/relapse_net/eval/calibration.py",
    "src/relapse_net/eval/stats_tests.py",
    "09_Evaluation/protocol.md",
    "09_Evaluation/xai_protocol.md",
    "05_Preprocessing/configs/PP0001.yaml",
)

# Pre-registered 7 paired Holm-Bonferroni comparators against MODEL0013 (protocol.md §3.2)
PLANNED_SEVEN_COMPARATORS: tuple[str, ...] = (
    "MODEL0001",
    "MODEL0002",
    "MODEL0003",
    "MODEL0004",
    "MODEL0005",
    "MODEL0009",
    "MODEL0011",
)


def _compute_tertiles_and_youden(
    *,
    tr: PartitionData,
    va: PartitionData,
    tr_risk: np.ndarray,
    va_surv: np.ndarray,
    horizons: Sequence[float],
    ckm: Any,
) -> tuple[list[float], dict[str, dict[str, Any]]]:
    """Compute Train predicted risk tertiles and Val IPCW Youden binary cutoffs without touching Test."""
    q33, q67 = [float(v) for v in np.quantile(np.asarray(tr_risk, dtype=np.float64), [1.0 / 3.0, 2.0 / 3.0])]
    tr_strata = {
        "low": int(np.sum(tr_risk <= q33)),
        "intermediate": int(np.sum((tr_risk > q33) & (tr_risk <= q67))),
        "high": int(np.sum(tr_risk > q67)),
    }
    g_fn = lambda t_q: censoring_survival_at(ckm, t_q)
    thresholds: dict[str, dict[str, Any]] = {}
    for k, h in enumerate(horizons):
        valid, y_bin, w_va = build_ipcw_binary_targets(va.t_rfs, va.e_rfs, float(h), g_fn)
        probs = 1.0 - np.asarray(va_surv[:, k], dtype=np.float64)
        bm = ipcw_binary_metrics(y_bin, probs[valid], sample_weight=w_va, threshold=None)
        thresholds[f"{int(h)}m"] = {
            "youden_threshold": float(bm["threshold"]),
            "val_ipcw_roc_auc": float(bm["roc_auc"]),
            "val_ipcw_f1": float(bm["f1"]),
            "n_val_included": int(np.sum(valid)),
            "train_tertile_counts": tr_strata,
        }
    return [q33, q67], thresholds


def _freeze_classical_survival_model(
    *,
    exp_id: str,
    model_id: str,
    summary: Mapping[str, Any],
    tr: PartitionData,
    va: PartitionData,
    manifest: Mapping[str, Any],
    horizons: Sequence[float],
    ckm: Any,
    out_dir: Path,
) -> dict[str, Any]:
    """Deterministically fit Tier-1 classical comparator on Train only, verify Val, & save SHA-256 .pkl."""
    cfg_backend_map = {
        "EXP0001": ("lifelines_cox", "clinical"),
        "EXP0002": ("coxnet", "multimodal"),
        "EXP0003": ("rsf", "multimodal"),
        "EXP0004": ("xgboost_cox", "multimodal"),
    }
    backend, fmode = cfg_backend_map[exp_id]
    arm = summary["arms"]["primary"]
    bp = dict(arm["best_params"])
    svd_k = int(bp.pop("omics_svd_k", 0)) if fmode != "clinical" else 0
    tab_state = fit_tabular_transforms(
        tr, manifest, omics_svd_k=svd_k, scale_multimodal=(fmode != "clinical"), seed=42
    )
    x_tr = tab_state.transform_clinical(tr, manifest) if fmode == "clinical" else tab_state.transform_multimodal(tr, manifest)
    x_va = tab_state.transform_clinical(va, manifest) if fmode == "clinical" else tab_state.transform_multimodal(va, manifest)

    seeds = [int(sr["seed"]) for sr in arm["seed_runs"]]
    fitted_models: list[tuple[int, ClassicalSurvivalComparator]] = []
    tr_risks, va_risks, va_survs = [], [], []
    for s in seeds:
        kw = dict(bp, seed=s)
        if backend == "coxnet":
            kw["alphas"] = [float(kw.pop("alpha", 0.05))]
        if backend == "xgboost_cox":
            kw["device"] = "cpu"
        comp = ClassicalSurvivalComparator(backend, **kw).fit(x_tr, tr.t_rfs, tr.e_rfs)
        fitted_models.append((s, comp))
        tr_r, _ = comp.predict(x_tr, horizons)
        va_r, va_s = comp.predict(x_va, horizons)
        tr_risks.append(tr_r)
        va_risks.append(va_r)
        va_survs.append(va_s)

    tr_risk_ens = np.mean(np.stack(tr_risks, axis=0), axis=0)
    va_risk_ens = np.mean(np.stack(va_risks, axis=0), axis=0)
    va_surv_ens = np.mean(np.stack(va_survs, axis=0), axis=0)
    ens_uno = uno_ipcw_c_index(tr.t_rfs, tr.e_rfs, va.t_rfs, va.e_rfs, va_risk_ens)
    ens_ibs = float(ipcw_brier_and_ibs(tr.t_rfs, tr.e_rfs, va.t_rfs, va.e_rfs, va_surv_ens, horizons, censoring_km=ckm)["ibs"])
    tertiles, bin_thresh = _compute_tertiles_and_youden(
        tr=tr, va=va, tr_risk=tr_risk_ens, va_surv=va_surv_ens, horizons=horizons, ckm=ckm
    )

    out_dir.mkdir(parents=True, exist_ok=True)
    pkl_path = out_dir / f"{model_id}_{exp_id}_{backend}_frozen.pkl"
    bundle = {
        "model_id": model_id,
        "experiment_id": exp_id,
        "backend": backend,
        "feature_mode": fmode,
        "best_params": dict(arm["best_params"]),
        "tab_state": tab_state,
        "seed_models": fitted_models,
    }
    with pkl_path.open("wb") as f:
        pickle.dump(bundle, f, protocol=pickle.HIGHEST_PROTOCOL)

    return {
        "model_id": model_id,
        "experiment_id": exp_id,
        "arm": "primary",
        "kind": f"classical_{backend}",
        "seeds": seeds,
        "artifact_paths": [pkl_path],
        "artifact_sha256": {pkl_path.name: sha256_file(pkl_path)},
        "val_ens_uno_c": float(ens_uno),
        "val_ens_ibs": float(ens_ibs),
        "train_risk_tertiles": tertiles,
        "val_binary_thresholds": bin_thresh,
    }


def _freeze_ipcw_binary_suite(
    *,
    exp_dir: Path,
    tr: PartitionData,
    va: PartitionData,
    manifest: Mapping[str, Any],
    horizons: Sequence[float],
    ckm: Any,
    out_dir: Path,
) -> dict[str, Any]:
    """Fit & serialize frozen Tier-2 Proposal IPCW binary comparators (LR/RF/SVM/XGB) with Val Youden thresholds."""
    sum_data = json.loads((exp_dir / "EXP0005_val_summary.json").read_text(encoding="utf-8"))
    families = sum_data["arms"]["primary"]["families"]
    g_fn = lambda t_q: censoring_survival_at(ckm, t_q)

    tab_cache: dict[int, Any] = {}
    frozen_fams: dict[str, Any] = {}
    thresh_summary: dict[str, dict[str, Any]] = {}
    for fam, hmap in families.items():
        frozen_fams[fam] = {}
        thresh_summary[fam] = {}
        for h in horizons:
            h_key = f"{int(h)}m"
            hobj = hmap.get(h_key, {})
            if "best_params" not in hobj:
                continue
            bp = dict(hobj["best_params"])
            svd_k = int(bp.get("omics_svd_k", 0))
            if svd_k not in tab_cache:
                tab_cache[svd_k] = fit_tabular_transforms(
                    tr, manifest, omics_svd_k=svd_k, scale_multimodal=True, seed=42
                )
            st = tab_cache[svd_k]
            x_tr = st.transform_multimodal(tr, manifest)
            x_va = st.transform_multimodal(va, manifest)
            tr_valid, y_tr_b, w_tr = build_ipcw_binary_targets(tr.t_rfs, tr.e_rfs, float(h), g_fn)
            va_valid, y_va_b, w_va = build_ipcw_binary_targets(va.t_rfs, va.e_rfs, float(h), g_fn)

            kw = {k: v for k, v in bp.items() if k != "omics_svd_k"}
            seeds = [int(sr["seed"]) for sr in hobj["seed_runs"]]
            seed_clfs: list[tuple[int, IPCWBinaryComparator]] = []
            prob_list: list[np.ndarray] = []
            for s in seeds:
                clf = IPCWBinaryComparator(fam, horizon_months=float(h), seed=s, **kw).fit(
                    x_tr[tr_valid], y_tr_b, w_tr
                )
                seed_clfs.append((s, clf))
                prob_list.append(clf.predict_proba(x_va[va_valid]))
            ens_prob = np.mean(np.stack(prob_list, axis=0), axis=0)
            bm = ipcw_binary_metrics(y_va_b, ens_prob, sample_weight=w_va, threshold=None)
            frozen_fams[fam][h_key] = {"svd_k": svd_k, "best_params": bp, "seed_clfs": seed_clfs}
            thresh_summary[fam][h_key] = {
                "youden_threshold": float(bm["threshold"]),
                "val_ipcw_roc_auc": float(bm["roc_auc"]),
                "val_ipcw_f1": float(bm["f1"]),
            }

    out_dir.mkdir(parents=True, exist_ok=True)
    pkl_path = out_dir / "EXP0005_ipcw_binary_frozen.pkl"
    with pkl_path.open("wb") as f:
        pickle.dump({"tab_states": tab_cache, "families": frozen_fams}, f, protocol=pickle.HIGHEST_PROTOCOL)
    return {
        "experiment_id": "EXP0005",
        "artifact_path": pkl_path,
        "artifact_sha256": sha256_file(pkl_path),
        "thresholds": thresh_summary,
    }


def _freeze_neural_model(
    *,
    root: Path,
    model_row: Mapping[str, str],
    artifacts_runs_dir: Path,
    tr: PartitionData,
    va: PartitionData,
    manifest: Mapping[str, Any],
    ckm: Any,
) -> dict[str, Any]:
    """Verify neural CKPT SHA-256s and compute Train risk tertiles & Val Youden cutoffs without touching Test."""
    model_id = model_row["ModelID"]
    exp_id = model_row["ExperimentID"]
    summary = json.loads((root / "07_Experiments" / exp_id / f"{exp_id}_val_summary.json").read_text(encoding="utf-8"))
    cfg = validate_experiment_config_file(root / "07_Experiments" / exp_id / "config.yaml", strict_official=True)
    horizons = [float(h) for h in cfg["evaluation"]["horizons_months"]]
    n_bins = int(cfg["model"].get("n_bins", 20))
    num_causes = int(cfg["model"].get("num_causes", 2))

    # Derive arm name cleanly from EvaluationIDs (`EVAL_VAL_<EXPID>_<ARM>`)
    arm_name = model_row["EvaluationIDs"].replace(f"EVAL_VAL_{exp_id}_", "")
    arm = summary["arms"][arm_name]
    loss_f = str(arm["loss_family"])
    eff_causes = 1 if loss_f == "deephit_single" else num_causes

    tr_t = tr.to_torch_dict("cpu")
    va_t = va.to_torch_dict("cpu")
    mrna_dim, cna_dim = int(tr.mrna.shape[1]), int(tr.cna.shape[1])

    tr_risks, va_risks, va_survs = [], [], []
    ckpt_paths: list[Path] = []
    ckpt_hashes: dict[str, str] = {}
    seeds = [int(sr["seed"]) for sr in arm["seed_runs"]]
    for sr in arm["seed_runs"]:
        seed = int(sr["seed"])
        logged_sha = str(sr["ckpt_sha256"]).upper()
        ckpt_p = artifacts_runs_dir / exp_id / "checkpoints" / f"CKPT_{exp_id}_{arm_name}_seed{seed}_best.pt"
        actual_sha = sha256_file(ckpt_p)
        if actual_sha != logged_sha:
            raise ValueError(f"Checksum mismatch on {ckpt_p}: {actual_sha} != {logged_sha}")
        fresh = _build_neural_model(
            manifest=manifest, mrna_dim=mrna_dim, cna_dim=cna_dim,
            architecture_mode=str(arm["architecture_mode"]),
            tokenizer_mode=str(arm["tokenizer_mode"]),
            missing_policy=str(arm["missing_policy"]),
            loss_family=loss_f,
            n_bins=n_bins, num_causes=eff_causes, params=arm["best_params"], device="cpu",
        )
        info = load_and_verify_checkpoint(
            ckpt_p, expected_sha256=logged_sha, model=fresh, device="cpu", restore_rng=False
        )
        tr_r, _ = _recompute_neural_val_predictions(
            model=fresh, va_t=tr_t, loss_family=loss_f, horizons=horizons,
            n_bins=n_bins, num_causes=eff_causes, breslow=info["breslow"], time_grid=info["time_grid"],
        )
        va_r, va_s = _recompute_neural_val_predictions(
            model=fresh, va_t=va_t, loss_family=loss_f, horizons=horizons,
            n_bins=n_bins, num_causes=eff_causes, breslow=info["breslow"], time_grid=info["time_grid"],
        )
        tr_risks.append(tr_r)
        va_risks.append(va_r)
        va_survs.append(va_s)
        ckpt_paths.append(ckpt_p)
        ckpt_hashes[ckpt_p.relative_to(root).as_posix()] = actual_sha

    tr_risk_ens = np.mean(np.stack(tr_risks, axis=0), axis=0)
    va_risk_ens = np.mean(np.stack(va_risks, axis=0), axis=0)
    va_surv_ens = np.mean(np.stack(va_survs, axis=0), axis=0)
    ens_uno = uno_ipcw_c_index(tr.t_rfs, tr.e_rfs, va.t_rfs, va.e_rfs, va_risk_ens)
    ens_ibs = float(ipcw_brier_and_ibs(tr.t_rfs, tr.e_rfs, va.t_rfs, va.e_rfs, va_surv_ens, horizons, censoring_km=ckm)["ibs"])
    tertiles, bin_thresh = _compute_tertiles_and_youden(
        tr=tr, va=va, tr_risk=tr_risk_ens, va_surv=va_surv_ens, horizons=horizons, ckm=ckm
    )
    return {
        "model_id": model_id,
        "experiment_id": exp_id,
        "arm": arm_name,
        "kind": f"neural_{loss_f}",
        "checkpoint_ids": model_row["CheckpointID"],
        "seeds": seeds,
        "artifact_paths": ckpt_paths,
        "artifact_sha256": ckpt_hashes,
        "val_ens_uno_c": float(ens_uno),
        "val_ens_ibs": float(ens_ibs),
        "train_risk_tertiles": tertiles,
        "val_binary_thresholds": bin_thresh,
    }


def _inspect_sealed_test_custody(release_dir: Path, manifest: Mapping[str, Any]) -> dict[str, Any]:
    """Audit Sealed Test archive byte hashes & timestamps ONLY (strictly zero array/outcome decoding)."""
    custody: dict[str, Any] = {}
    for fname in ("test_clinical.npz", "test_omics.npz"):
        fpath = release_dir / fname
        if not fpath.is_file():
            raise FileNotFoundError(f"Missing Sealed Test archive for custody audit: {fpath}")
        actual_sha = sha256_file(fpath)
        expected_sha = str(manifest["files_sha256"][fname]).upper()
        if actual_sha != expected_sha:
            raise ValueError(f"Sealed Test archive tampered prior to G11! {fname}: {actual_sha} != {expected_sha}")
        st = fpath.stat()
        custody[fname] = {
            "sha256": actual_sha,
            "bytes": int(st.st_size),
            "mtime_utc": dt.datetime.fromtimestamp(st.st_mtime, tz=dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "matches_rel0001_manifest": True,
        }
    return custody


def build_step031_g11_freeze(
    *,
    root: Path,
    release_dir: Path,
    artifacts_runs_dir: Path,
    classical_freeze_dir: Path,
    primary_model_id: str = "MODEL0013",
    freeze_date: str = "2026-11-29",
) -> dict[str, Any]:
    """Execute STEP-031 model/threshold/custody freeze into 09_Evaluation/freeze.json & freeze.md."""
    # Strictly load ONLY train and val — zero Sealed Test reading allowed during STEP-031!
    dmap, manifest = load_rel0001_partitions(release_dir, partitions=("train", "val"))
    tr, va = dmap["train"], dmap["val"]
    ckm = fit_censoring_km(tr.t_rfs, tr.e_rfs)
    ref_cfg_p = root / "07_Experiments" / "EXP0010" / "config.yaml"
    if ref_cfg_p.is_file():
        ref_cfg = validate_experiment_config_file(ref_cfg_p, strict_official=True)
        horizons = [float(h) for h in ref_cfg["evaluation"]["horizons_months"]]
    else:
        horizons = [36.0, 60.0, 120.0]

    # Audit untouched Sealed Test custody using raw-byte SHA-256 & stat() only
    test_custody = _inspect_sealed_test_custody(release_dir, manifest)

    with (root / "06_Models" / "model_registry.csv").open("r", encoding="utf-8", newline="") as f:
        model_rows = list(csv.DictReader(f))

    frozen_models: dict[str, Any] = {}
    file_hashes: dict[str, str] = {
        "05_Preprocessing/processed/REL0001/manifest.json": sha256_file(release_dir / "manifest.json"),
        "05_Preprocessing/processed/REL0001/train_clinical.npz": sha256_file(release_dir / "train_clinical.npz"),
        "05_Preprocessing/processed/REL0001/train_omics.npz": sha256_file(release_dir / "train_omics.npz"),
        "05_Preprocessing/processed/REL0001/val_clinical.npz": sha256_file(release_dir / "val_clinical.npz"),
        "05_Preprocessing/processed/REL0001/val_omics.npz": sha256_file(release_dir / "val_omics.npz"),
        "05_Preprocessing/processed/REL0001/test_clinical.npz": test_custody["test_clinical.npz"]["sha256"],
        "05_Preprocessing/processed/REL0001/test_omics.npz": test_custody["test_omics.npz"]["sha256"],
    }
    for rel_p in FROZEN_CORE_MODULES:
        fp = root / rel_p
        if fp.is_file():
            file_hashes[rel_p] = sha256_file(fp)

    for row in model_rows:
        mid = row["ModelID"]
        eid = row["ExperimentID"]
        if row["CheckpointID"] == "InMemory_Classical":
            exp_sum = json.loads((root / "07_Experiments" / eid / f"{eid}_val_summary.json").read_text(encoding="utf-8"))
            m_info = _freeze_classical_survival_model(
                exp_id=eid, model_id=mid, summary=exp_sum, tr=tr, va=va,
                manifest=manifest, horizons=horizons, ckm=ckm, out_dir=classical_freeze_dir,
            )
            for ap in m_info["artifact_paths"]:
                rel = ap.relative_to(root).as_posix() if ap.is_relative_to(root) else str(ap)
                file_hashes[rel] = m_info["artifact_sha256"][ap.name]
        else:
            m_info = _freeze_neural_model(
                root=root, model_row=row, artifacts_runs_dir=artifacts_runs_dir,
                tr=tr, va=va, manifest=manifest, ckm=ckm,
            )
            file_hashes.update(m_info["artifact_sha256"])

        m_serial = {k: v for k, v in m_info.items() if k != "artifact_paths"}
        m_serial["artifact_rel_paths"] = [
            ap.relative_to(root).as_posix() if ap.is_relative_to(root) else str(ap) for ap in m_info["artifact_paths"]
        ]
        frozen_models[mid] = m_serial

    ipcw_bin = _freeze_ipcw_binary_suite(
        exp_dir=root / "07_Experiments" / "EXP0005",
        tr=tr, va=va, manifest=manifest, horizons=horizons, ckm=ckm, out_dir=classical_freeze_dir,
    )
    bin_rel = ipcw_bin["artifact_path"].relative_to(root).as_posix() if ipcw_bin["artifact_path"].is_relative_to(root) else str(ipcw_bin["artifact_path"])
    file_hashes[bin_rel] = ipcw_bin["artifact_sha256"]

    freeze_payload = {
        "freeze_id": "G11_FREEZE_REL0001_v1",
        "freeze_date": freeze_date,
        "zero_test_access_verified": True,
        "selection_criterion": "Highest Val 5-seed mean & ensemble Uno IPCW C-index across G10-verified candidates, validated under STEP-030 PP0002/TxSens/Stage0-3/Stress suites",
        "primary_proposed_model_id": primary_model_id,
        "secondary_proposed_model_ids": ["MODEL0014", "MODEL0015", "MODEL0016"],
        "planned_seven_comparators": list(PLANNED_SEVEN_COMPARATORS),
        "all_frozen_model_ids": list(frozen_models.keys()),
        "horizons_months": horizons,
        "release_id": "REL0001",
        "pp0001_fit_state_hash": manifest["fit_state_hash"],
        "test_custody": test_custody,
        "frozen_models": frozen_models,
        "frozen_ipcw_binary": {
            "experiment_id": "EXP0005",
            "artifact_rel_path": bin_rel,
            "artifact_sha256": ipcw_bin["artifact_sha256"],
            "thresholds": ipcw_bin["thresholds"],
        },
        "verified_file_sha256": file_hashes,
    }

    eval_dir = root / "09_Evaluation"
    eval_dir.mkdir(parents=True, exist_ok=True)
    freeze_json_p = eval_dir / "freeze.json"
    freeze_json_p.write_text(json.dumps(freeze_payload, indent=2) + "\n", encoding="utf-8")
    freeze_payload["freeze_json_sha256"] = sha256_file(freeze_json_p)

    # Write human-auditable 09_Evaluation/freeze.md
    prim = frozen_models[primary_model_id]
    p_tert = prim["train_risk_tertiles"]
    p_th = prim["val_binary_thresholds"]
    h_keys = [f"{int(h)}m" for h in horizons]
    p_th_str = ", ".join(f"`{hk} = {p_th[hk]['youden_threshold']:.6f}`" for hk in h_keys)
    h_hdr = " / ".join(h_keys)
    md_lines = [
        "# STEP-031 Pre-Test Cryptographic Freeze (`G11` Lock Record)\n\n",
        "- **Freeze ID:** `G11_FREEZE_REL0001_v1`\n",
        f"- **Freeze Date:** `{freeze_date}` (strictly prior to `STEP-032` `Sealed Test` access)\n",
        "- **Zero Test Access Verified:** `true` (`REL0001/test_*.npz` inspected strictly via raw SHA-256 byte digest & OS file metadata only)\n",
        f"- **Selected Primary Proposed Winner:** **`{primary_model_id}`** (`EXP0010:primary` `MC0013 CrossAttnGate_DeepSurv`, `CKPT0041–CKPT0045`, Val 5-Seed Ensemble `Uno C = {prim['val_ens_uno_c']:.4f}`, `IBS = {prim['val_ens_ibs']:.4f}`)\n",
        "- **Pre-Registered 7 Holm-Bonferroni Comparators:** `MODEL0001`, `MODEL0002`, `MODEL0003`, `MODEL0004`, `MODEL0005`, `MODEL0009`, `MODEL0011` (`+ MODEL0006–0008, 0010, 0012, 0014–0019` & `EXP0005 LR/RF/SVM/XGB`)\n",
        f"- **Machine-Verified Hash Manifest:** [freeze.json](./freeze.json) (`SHA-256: {freeze_payload['freeze_json_sha256']}`)\n\n",
        "---\n\n",
        "## 1. Frozen `Train` Risk-Group Tertiles & `Val` Binary Operating Thresholds (Zero `Test` Tuning)\n\n",
        f"- **`{primary_model_id}` Frozen `Train` Risk Tertiles (`n=1,385`):** `q33.33 = {p_tert[0]:.6f}`, `q66.67 = {p_tert[1]:.6f}` (`Low <= {p_tert[0]:.4f} < Intermediate <= {p_tert[1]:.4f} < High`)\n",
        f"- **`{primary_model_id}` Frozen `Val` IPCW Youden Thresholds (`1 - S_ens(t*)`):** {p_th_str}\n\n",
        f"| ModelID | Exp:Arm | Val Ens Uno C | Val Ens IBS | Train Tertile q33.33 / q66.67 | Val Youden τ ({h_hdr}) |\n",
        "|---|---|---:|---:|---|---|\n",
    ]
    for mid, mobj in frozen_models.items():
        t0, t1 = mobj["train_risk_tertiles"]
        bt = mobj["val_binary_thresholds"]
        bt_str = " / ".join(f"{bt[hk]['youden_threshold']:.4f}" for hk in h_keys)
        md_lines.append(
            f"| `{mid}` | `{mobj['experiment_id']}:{mobj['arm']}` | `{mobj['val_ens_uno_c']:.4f}` | `{mobj['val_ens_ibs']:.4f}` | "
            f"`{t0:.5f} / {t1:.5f}` | `{bt_str}` |\n"
        )

    md_lines.extend([
        "\n## 2. Frozen `EXP0005` Tier-2 IPCW Binary Thresholds (`Val` Youden `J`)\n\n",
        "| Family | " + " | ".join(f"{hk} τ (AUC / F1)" for hk in h_keys) + " |\n",
        "|---|" + "|".join(["---"] * len(h_keys)) + "|\n",
    ])
    for fam, hmap in ipcw_bin["thresholds"].items():
        cells = [
            (
                f"`{hmap[hk]['youden_threshold']:.4f}` (`{hmap[hk]['val_ipcw_roc_auc']:.3f}`/`{hmap[hk]['val_ipcw_f1']:.3f}`)"
                if hk in hmap
                else "`N/A`"
            )
            for hk in h_keys
        ]
        md_lines.append(f"| `{fam}` | " + " | ".join(cells) + " |\n")

    md_lines.extend([
        "\n## 3. Untouched `Sealed Test` Custody Log & Cryptographic Hashes (`OS §7.1`)\n\n",
        f"- **`REL0001/manifest.json` SHA-256:** `{file_hashes['05_Preprocessing/processed/REL0001/manifest.json']}`\n",
        f"- **`PP0001` Fit-State SHA-256:** `{manifest['fit_state_hash']}`\n",
        f"- **`REL0001/test_clinical.npz` Custody:** `SHA-256 = {test_custody['test_clinical.npz']['sha256']}` | `Bytes = {test_custody['test_clinical.npz']['bytes']}` | `mtime_utc = {test_custody['test_clinical.npz']['mtime_utc']}` (matches `G08` manifest cleanly)\n",
        f"- **`REL0001/test_omics.npz` Custody:** `SHA-256 = {test_custody['test_omics.npz']['sha256']}` | `Bytes = {test_custody['test_omics.npz']['bytes']}` | `mtime_utc = {test_custody['test_omics.npz']['mtime_utc']}` (matches `G08` manifest cleanly)\n",
        f"- **`protocol.md` / `xai_protocol.md` SHA-256:** `{file_hashes.get('09_Evaluation/protocol.md', 'N/A')[:16]}...` / `{file_hashes.get('09_Evaluation/xai_protocol.md', 'N/A')[:16]}...`\n",
        f"- **Total Verified Immutable Files Locked (`REL0001` + `75` `.pt` + `5` Classical `.pkl` + Core Code/Protocols):** **`{len(file_hashes)}`** files.\n",
    ])
    (eval_dir / "freeze.md").write_text("".join(md_lines), encoding="utf-8")
    return freeze_payload


def verify_g11_freeze_before_test(
    *,
    root: Path,
    freeze_json_path: Path,
    require_g11_pass: bool = True,
) -> dict[str, Any]:
    """Fail closed before STEP-032 Test inference if G11 is unsigned or any frozen hash fails."""
    if not freeze_json_path.is_file():
        raise FileNotFoundError(f"Missing STEP-031 freeze record: {freeze_json_path}")
    freeze_data = json.loads(freeze_json_path.read_text(encoding="utf-8"))

    if require_g11_pass:
        gates_p = root / "01_Project_Management" / "gates.csv"
        if not gates_p.is_file():
            raise FileNotFoundError(f"Missing gate registry: {gates_p}")
        with gates_p.open("r", encoding="utf-8", newline="") as f:
            g11_rows = [r for r in csv.DictReader(f) if r.get("GateID") == "G11"]
        if not g11_rows or g11_rows[-1].get("Outcome") != "PASS":
            raise PermissionError("Sealed Test access blocked: Gate G11 has not passed in 01_Project_Management/gates.csv.")

    for rel_or_abs, expected_sha in freeze_data["verified_file_sha256"].items():
        p = Path(rel_or_abs)
        target = p if p.is_absolute() else (root / p)
        if not target.is_file():
            raise FileNotFoundError(f"Frozen G11 artifact missing: {target}")
        actual = sha256_file(target)
        if actual != str(expected_sha).upper():
            raise ValueError(f"G11 freeze hash mismatch on {rel_or_abs}: {actual} != {expected_sha}")

    return freeze_data
