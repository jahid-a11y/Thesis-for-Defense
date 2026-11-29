"""STEP-030 sensitivity & robustness suites: EXP0015 (PP0002), EXP0016 (TxSens), EXP0017 (T0/Stage3), EXP0018 (Missing/BlockDrop)."""

from __future__ import annotations

import csv
import hashlib
import json
import zipfile
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
import pandas as pd
import torch
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import IterativeImputer, KNNImputer

from src.relapse_net.configs.validate_config import validate_experiment_config_file
from src.relapse_net.data.release_loader import PartitionData, load_rel0001_partitions
from src.relapse_net.eval.calibration import CensoringKM, fit_censoring_km, ipcw_brier_and_ibs
from src.relapse_net.eval.metrics import harrell_c_index, uno_ipcw_c_index
from src.relapse_net.eval.stats_tests import paired_bootstrap_delta_p
from src.relapse_net.features.feature_harmony import (
    normalize_binary_receptor,
    normalize_er_ihc,
    normalize_missing,
    normalize_nhg_grade,
    normalize_pam50,
)
from src.relapse_net.losses.survival_losses import fit_breslow_baseline_hazard, predict_survival_from_breslow
from src.relapse_net.models.classical_baselines import ClassicalSurvivalComparator
from src.relapse_net.preprocessing.materialize_release import (
    CLINICAL_BRANCH_COLS,
    MOLECULAR_STRUCT_COLS,
    _normalize_stage,
    load_cbioportal_omics_subset,
    load_ds0001_clinical_frame,
    load_endpoints_table,
    load_split_partitions,
    sha256_file,
)
from src.relapse_net.preprocessing.omics import FitIsolatedOmicsPreprocessor
from src.relapse_net.preprocessing.tabular import FitIsolatedClinicalPreprocessor
from src.relapse_net.training.audit_g10 import _compute_val_logit60_slope, _recompute_neural_val_predictions
from src.relapse_net.training.experiment_runner import _aggregate_seed_metrics
from src.relapse_net.training.neural_runner import _build_neural_model, tune_and_run_neural_survival
from src.relapse_net.training.smoke_recovery import load_and_verify_checkpoint
from src.relapse_net.training.tabular_features import fit_tabular_transforms

TREATMENT_SENSITIVITY_COLS: tuple[str, ...] = (
    "CHEMOTHERAPY",
    "HORMONE_THERAPY",
    "RADIO_THERAPY",
    "BREAST_SURGERY",
)


def apply_clinical_missingness(
    va: PartitionData,
    *,
    mechanism: str,
    rate: float,
    seed: int = 42,
    n_clin_num: int = 5,
    n_clin_cat: int = 7,
) -> tuple[PartitionData, np.ndarray]:
    """Corrupt clinical Modality A features strictly on Val under MCAR, MAR, or MNAR.

    Returns `(corrupted_PartitionData, num_mask_bool_n_by_nclin)` so classical imputers use the exact same mask.
    """
    rng = np.random.default_rng(seed)
    n = va.n_samples
    if mechanism == "mcar":
        p_num = np.full((n, n_clin_num), rate, dtype=np.float64)
        p_cat = np.full((n, n_clin_cat), rate, dtype=np.float64)
    elif mechanism == "mar":
        # Depend cleanly on fully observed patient baseline covariates (AGE col 0 / ER_STATUS col 7)
        high_age = (va.numeric[:, 0] > float(np.median(va.numeric[:, 0]))).astype(np.float64)
        mult = np.where(high_age > 0.5, 1.5, 0.5)[:, None]
        p_num = np.clip(rate * mult, 0.02, 0.90) * np.ones((1, n_clin_num))
        p_cat = np.clip(rate * mult, 0.02, 0.90) * np.ones((1, n_clin_cat))
    elif mechanism == "mnar":
        # Preferentially mask high-burden tail (positive lymph nodes col 2 / NPI col 3)
        high_risk = ((va.numeric[:, 2] > 0.5) | (va.numeric[:, 3] > 0.5)).astype(np.float64)
        base_mult = np.where(high_risk > 0.5, 2.2, 0.45)
        scale = rate / max(float(np.mean(base_mult)), 1e-6)
        probs = np.clip(base_mult * scale, 0.02, 0.92)[:, None]
        p_num = probs * np.ones((1, n_clin_num))
        p_cat = probs * np.ones((1, n_clin_cat))
    else:
        raise ValueError(f"Unsupported missingness mechanism: {mechanism}")

    mask_num = rng.random((n, n_clin_num)) < p_num
    mask_cat = rng.random((n, n_clin_cat)) < p_cat

    num_new = va.numeric.copy()
    miss_new = va.missing_flags.copy()
    cat_new = va.categorical_ids.copy()

    num_new[:, :n_clin_num][mask_num] = 0.0
    miss_new[:, :n_clin_num][mask_num] = 1.0
    cat_new[:, :n_clin_cat][mask_cat] = 0  # <MISSING> token ID = 0

    corrupted = PartitionData(
        partition=va.partition,
        patient_ids=va.patient_ids,
        numeric=num_new,
        missing_flags=miss_new,
        categorical_ids=cat_new,
        mrna=va.mrna,
        mrna_mask=va.mrna_mask,
        cna=va.cna,
        cna_mask=va.cna_mask,
        t_rfs=va.t_rfs,
        e_rfs=va.e_rfs,
        k_competing=va.k_competing,
    )
    return corrupted, mask_num


def apply_omics_block_dropout(va: PartitionData, mode: str) -> PartitionData:
    """Zero entire mRNA and/or CNA blocks and flip `*_block_mask` to 0.0 (GAP0005)."""
    mrna = va.mrna.copy()
    mrna_m = va.mrna_mask.copy()
    cna = va.cna.copy()
    cna_m = va.cna_mask.copy()
    if mode in ("mrna_drop", "dual_omics_drop"):
        mrna.fill(0.0)
        mrna_m.fill(0.0)
    if mode in ("cna_drop", "dual_omics_drop"):
        cna.fill(0.0)
        cna_m.fill(0.0)
    return PartitionData(
        partition=va.partition,
        patient_ids=va.patient_ids,
        numeric=va.numeric,
        missing_flags=va.missing_flags,
        categorical_ids=va.categorical_ids,
        mrna=mrna,
        mrna_mask=mrna_m,
        cna=cna,
        cna_mask=cna_m,
        t_rfs=va.t_rfs,
        e_rfs=va.e_rfs,
        k_competing=va.k_competing,
    )


def _eval_survival_brief(
    tr: PartitionData,
    va: PartitionData,
    va_risk: np.ndarray,
    va_surv: np.ndarray,
    ckm: CensoringKM,
    horizons: Sequence[float] = (36.0, 60.0, 120.0),
) -> tuple[float, float, float]:
    c_har = harrell_c_index(va.t_rfs, va.e_rfs, va_risk)
    c_uno = uno_ipcw_c_index(tr.t_rfs, tr.e_rfs, va.t_rfs, va.e_rfs, va_risk, tau=max(horizons))
    ibs = float(ipcw_brier_and_ibs(tr.t_rfs, tr.e_rfs, va.t_rfs, va.e_rfs, va_surv, horizons, censoring_km=ckm)["ibs"])
    return float(c_har), float(c_uno), ibs


def run_exp0018_missingness_stress(
    *,
    root: Path,
    artifacts_runs_dir: Path,
    release_dir: Path,
    model_exp_arms: Sequence[tuple[str, str, str]] = (
        ("MODEL0013", "EXP0010", "primary"),
        ("MODEL0018", "EXP0014", "primary"),
        ("MODEL0019", "EXP0014", "gated_learnable_token"),
        ("MODEL0009", "EXP0008", "primary"),
        ("MODEL0011", "EXP0009", "primary"),
    ),
    corrupt_seeds: Sequence[int] = (42, 101, 202),
    rates: Sequence[float] = (0.175, 0.350, 0.525),
) -> dict[str, Any]:
    """Run EXP0018 missingness & block-dropout stress suite cleanly on Val without Test access."""
    data_map, manifest = load_rel0001_partitions(release_dir, partitions=("train", "val"))
    tr, va = data_map["train"], data_map["val"]
    ckm = fit_censoring_km(tr.t_rfs, tr.e_rfs)
    mrna_dim, cna_dim = int(va.mrna.shape[1]), int(va.cna.shape[1])

    # 1. Load pre-trained G10 neural checkpoints into memory cleanly
    loaded_models: dict[str, list[tuple[torch.nn.Module, Any, Any, str, int, int, list[float]]]] = {}
    for model_id, exp_id, arm_name in model_exp_arms:
        cfg = validate_experiment_config_file(root / "07_Experiments" / exp_id / "config.yaml", strict_official=True)
        summary = json.loads((artifacts_runs_dir / exp_id / f"{exp_id}_summary.json").read_text(encoding="utf-8"))
        arm = summary["arms"][arm_name]
        best_p = arm["best_params"]
        loss_f = str(arm["loss_family"])
        arch_m = str(arm["architecture_mode"])
        tok_m = str(arm["tokenizer_mode"])
        miss_p = str(arm["missing_policy"])
        n_bins = int(cfg["model"].get("n_bins", 20))
        num_causes = int(cfg["model"].get("num_causes", 2))
        horizons = [float(h) for h in cfg["evaluation"]["horizons_months"]]

        seed_items = []
        for sr in arm["seed_runs"]:
            s = int(sr["seed"])
            ckpt_p = artifacts_runs_dir / exp_id / "checkpoints" / f"CKPT_{exp_id}_{arm_name}_seed{s}_best.pt"
            m = _build_neural_model(
                manifest=manifest, mrna_dim=mrna_dim, cna_dim=cna_dim,
                architecture_mode=arch_m, tokenizer_mode=tok_m, missing_policy=miss_p,
                loss_family=loss_f, n_bins=n_bins, num_causes=num_causes, params=best_p, device="cpu",
            )
            info = load_and_verify_checkpoint(
                ckpt_p, expected_sha256=str(sr["ckpt_sha256"]), model=m, device="cpu", restore_rng=False
            )
            seed_items.append((m, info["breslow"], info["time_grid"], loss_f, n_bins, num_causes, horizons))
        loaded_models[model_id] = seed_items

    # 2. Prepare Train-fitted MICE (IterativeImputer) & KNN baselines for RSF (EXP0003) on corrupted clinical inputs
    rsf_sum = json.loads((artifacts_runs_dir / "EXP0003" / "EXP0003_summary.json").read_text(encoding="utf-8"))
    rsf_params = dict(rsf_sum["arms"]["primary"]["best_params"])
    rsf_svd_k = int(rsf_params.pop("omics_svd_k", 32))
    tab_state = fit_tabular_transforms(tr, manifest, omics_svd_k=rsf_svd_k, scale_multimodal=True, seed=42)
    x_tr_rsf = tab_state.transform_multimodal(tr, manifest)
    rsf_model = ClassicalSurvivalComparator("rsf", seed=42, **rsf_params).fit(x_tr_rsf, tr.t_rfs, tr.e_rfs)

    tr_clin_num = tr.numeric[:, :5].astype(np.float64)
    mice_imp = IterativeImputer(max_iter=15, random_state=42).fit(tr_clin_num)
    knn_imp = KNNImputer(n_neighbors=5).fit(tr_clin_num)

    # 3. Construct exact Val stress scenarios
    records: list[dict[str, Any]] = []
    scenarios: list[tuple[str, list[tuple[PartitionData, np.ndarray | None]]]] = [("clean", [(va, None)])]
    for mech in ("mcar", "mar", "mnar"):
        for r in rates:
            pairs = [apply_clinical_missingness(va, mechanism=mech, rate=r, seed=cs) for cs in corrupt_seeds]
            scenarios.append((f"{mech}_{int(round(r * 1000))}permille", pairs))
    for bmode in ("mrna_drop", "cna_drop", "dual_omics_drop"):
        scenarios.append((bmode, [(apply_omics_block_dropout(va, bmode), None)]))

    clean_ref: dict[str, tuple[float, float]] = {}
    for scen_name, items in scenarios:
        for model_id, seed_items in loaded_models.items():
            unos, ibss = [], []
            for va_pert, _ in items:
                pert_t = va_pert.to_torch_dict("cpu")
                for m, bres, tgrid, lf, nb, nc, hs in seed_items:
                    r_vec, s_mat = _recompute_neural_val_predictions(
                        model=m, va_t=pert_t, loss_family=lf, horizons=hs,
                        n_bins=nb, num_causes=nc, breslow=bres, time_grid=tgrid,
                    )
                    _, u, b = _eval_survival_brief(tr, va_pert, r_vec, s_mat, ckm, hs)
                    unos.append(u)
                    ibss.append(b)
            u_m, b_m = float(np.mean(unos)), float(np.mean(ibss))
            if scen_name == "clean":
                clean_ref[model_id] = (u_m, b_m)
            base_u, base_b = clean_ref[model_id]
            records.append({
                "model_id": model_id, "scenario": scen_name,
                "uno_c_mean": u_m, "uno_c_std": float(np.std(unos)),
                "delta_uno_c": u_m - base_u, "ibs_mean": b_m, "delta_ibs": b_m - base_b,
            })

        # Evaluate classical RSF native (zero-filled) vs Train-MICE vs Train-KNN clinical imputation
        if items[0][1] is not None or scen_name == "clean":
            for strat, imp_obj in (("RSF_Zero", None), ("RSF_MICE", mice_imp), ("RSF_KNN", knn_imp)):
                if scen_name == "clean" and strat != "RSF_Zero":
                    continue
                unos, ibss = [], []
                for va_pert, mask_num in items:
                    part_eval = va_pert
                    if imp_obj is not None and mask_num is not None:
                        raw_nan = va_pert.numeric[:, :5].copy().astype(np.float64)
                        raw_nan[mask_num] = np.nan
                        rec_num = va_pert.numeric.copy()
                        rec_num[:, :5] = imp_obj.transform(raw_nan).astype(np.float32)
                        part_eval = PartitionData(
                            va_pert.partition, va_pert.patient_ids, rec_num, va_pert.missing_flags,
                            va_pert.categorical_ids, va_pert.mrna, va_pert.mrna_mask,
                            va_pert.cna, va_pert.cna_mask, va_pert.t_rfs, va_pert.e_rfs, va_pert.k_competing,
                        )
                    x_ev = tab_state.transform_multimodal(part_eval, manifest)
                    r_vec, s_mat = rsf_model.predict(x_ev, [36.0, 60.0, 120.0])
                    _, u, b = _eval_survival_brief(tr, part_eval, r_vec, s_mat, ckm, [36.0, 60.0, 120.0])
                    unos.append(u)
                    ibss.append(b)
                u_m, b_m = float(np.mean(unos)), float(np.mean(ibss))
                if scen_name == "clean":
                    clean_ref["RSF_Zero"] = (u_m, b_m)
                base_u, base_b = clean_ref["RSF_Zero"]
                records.append({
                    "model_id": strat, "scenario": scen_name,
                    "uno_c_mean": u_m, "uno_c_std": float(np.std(unos)),
                    "delta_uno_c": u_m - base_u, "ibs_mean": b_m, "delta_ibs": b_m - base_b,
                })

    return {"records": records}


def run_exp0017_boundary_sensitivity(
    *,
    root: Path,
    artifacts_runs_dir: Path,
    release_dir: Path,
    endpoints_csv: Path,
    raw_ds0001_dir: Path,
) -> dict[str, Any]:
    """Run EXP0017 endpoint boundary sensitivity: Val Stage 0-3 exclusion + DS0001 T=0 eps=0.01 audit."""
    data_map, _ = load_rel0001_partitions(release_dir, partitions=("train", "val"))
    tr, va = data_map["train"], data_map["val"]
    ckm = fit_censoring_km(tr.t_rfs, tr.e_rfs)
    endpoints = load_endpoints_table(endpoints_csv)

    # 1. Stage 0-3 subset on Train & Val ONLY
    va_stage = np.array([endpoints[str(p)]["STAGE_RAW"] or "" for p in va.patient_ids])
    tr_stage = np.array([endpoints[str(p)]["STAGE_RAW"] or "" for p in tr.patient_ids])
    keep_va = va_stage != "4"
    keep_tr = tr_stage != "4"
    n_stage4_tr = int(np.sum(~keep_tr))
    n_stage4_va = int(np.sum(~keep_va))

    stage_results: list[dict[str, Any]] = []
    for exp_id, arm_name, label in (
        ("EXP0001", "primary", "MC0001_ClinCox"),
        ("EXP0003", "primary", "MC0003_RSF"),
        ("EXP0008", "primary", "MC0011_EarlyConcat"),
        ("EXP0009", "primary", "MC0012_LateFusion"),
        ("EXP0010", "primary", "MC0013_CrossAttnGate"),
        ("EXP0011", "primary", "MC0014_LogisticHazard"),
    ):
        npz_p = artifacts_runs_dir / exp_id / f"{exp_id}_{arm_name}_val_preds.npz"
        with np.load(npz_p, allow_pickle=False) as z:
            seeds = sorted({int(k.split("_")[1]) for k in z.files if k.endswith("_va_risk")})
            mean_r = np.mean(np.stack([z[f"seed_{s}_va_risk"] for s in seeds], axis=0), axis=0)
            mean_s = np.mean(np.stack([z[f"seed_{s}_va_surv"] for s in seeds], axis=0), axis=0)
        c_all = uno_ipcw_c_index(tr.t_rfs, tr.e_rfs, va.t_rfs, va.e_rfs, mean_r, tau=120.0)
        ibs_all = float(ipcw_brier_and_ibs(tr.t_rfs, tr.e_rfs, va.t_rfs, va.e_rfs, mean_s, [36.0, 60.0, 120.0], censoring_km=ckm)["ibs"])
        c_st3 = uno_ipcw_c_index(
            tr.t_rfs[keep_tr], tr.e_rfs[keep_tr], va.t_rfs[keep_va], va.e_rfs[keep_va], mean_r[keep_va], tau=120.0
        )
        ckm3 = fit_censoring_km(tr.t_rfs[keep_tr], tr.e_rfs[keep_tr])
        ibs_st3 = float(
            ipcw_brier_and_ibs(tr.t_rfs[keep_tr], tr.e_rfs[keep_tr], va.t_rfs[keep_va], va.e_rfs[keep_va], mean_s[keep_va], [36.0, 60.0, 120.0], censoring_km=ckm3)["ibs"]
        )
        stage_results.append({
            "model": label,
            "val_all_uno_c": c_all,
            "val_stage0_3_uno_c": c_st3,
            "delta_uno_c": c_st3 - c_all,
            "val_all_ibs": ibs_all,
            "val_stage0_3_ibs": ibs_st3,
            "delta_ibs": ibs_st3 - ibs_all,
        })

    # 2. Audit exact 3 T_RFS==0 recurred records in raw DS0001 (n=1975 -> 1978 sensitivity note)
    pat_df = pd.read_csv(raw_ds0001_dir / "data_clinical_patient.txt", sep="\t", comment="#", dtype=str, keep_default_na=False)
    pat_df["RFS_MO_NUM"] = pd.to_numeric(pat_df["RFS_MONTHS"], errors="coerce")
    zero_rec = pat_df[(pat_df["RFS_MO_NUM"] == 0.0) & (pat_df["RFS_STATUS"].str.startswith("1"))]
    return {
        "n_train_stage4_excluded": n_stage4_tr,
        "n_val_stage4_excluded": n_stage4_va,
        "val_n_all": int(va.n_samples),
        "val_n_stage0_3": int(np.sum(keep_va)),
        "stage0_3_comparison": stage_results,
        "raw_ds0001_t0_recurred_count": int(len(zero_rec)),
        "t0_recurred_eps001_cohort_total": int(1975 + len(zero_rec)),
    }


def materialize_step030_trainval_releases(
    *,
    root: Path,
    out_dir: Path,
    zip_out_path: Path,
) -> dict[str, Any]:
    """Materialize strictly Train+Val-only releases for EXP0015 (PP0002) and EXP0016 (REL0001_TxSens)."""
    base_cfg_path = root / "05_Preprocessing" / "configs" / "PP0001.yaml"
    import yaml
    base_cfg = yaml.safe_load(base_cfg_path.read_text(encoding="utf-8"))
    partitions = load_split_partitions(root / "03_Datasets" / "splits" / "SPLIT0001" / "manifest.csv")
    endpoints = load_endpoints_table(root / "04_Features_Endpoints" / "restricted" / "FEATREL0001_DS0001_endpoints_cleaned.csv")
    raw_dir = root / "03_Datasets" / "raw" / "DS0001_brca_metabric"

    # Strictly load ONLY train + val patients (ZERO sealed test access!)
    tr_ids, va_ids = partitions["train"], partitions["val"]
    tv_pids = [*tr_ids, *va_ids]
    clin_df, pid_to_sid = load_ds0001_clinical_frame(tv_pids, raw_dir, endpoints)

    # Append raw treatment sensitivity columns strictly for REL0001_TxSens
    pat_df = pd.read_csv(raw_dir / "data_clinical_patient.txt", sep="\t", comment="#", dtype=str, keep_default_na=False)
    pat_map = {str(r["PATIENT_ID"]).strip(): r for _, r in pat_df.iterrows()}
    tx_df = pd.DataFrame(
        {col: [normalize_missing(pat_map[p].get(col)) for p in tv_pids] for col in TREATMENT_SENSITIVITY_COLS},
        index=clin_df.index,
    )

    mrna_df = load_cbioportal_omics_subset(raw_dir / "data_mrna_illumina_microarray_zscores_ref_diploid_samples.txt", tv_pids, pid_to_sid)
    cna_df = load_cbioportal_omics_subset(raw_dir / "data_cna.txt", tv_pids, pid_to_sid)

    ep_tv = {
        "train": (
            np.array([endpoints[p]["T_RFS_MONTHS"] for p in tr_ids], dtype=np.float32),
            np.array([endpoints[p]["E_RFS"] for p in tr_ids], dtype=np.int64),
            np.array([endpoints[p]["K_COMPETING"] for p in tr_ids], dtype=np.int64),
        ),
        "val": (
            np.array([endpoints[p]["T_RFS_MONTHS"] for p in va_ids], dtype=np.float32),
            np.array([endpoints[p]["E_RFS"] for p in va_ids], dtype=np.int64),
            np.array([endpoints[p]["K_COMPETING"] for p in va_ids], dtype=np.int64),
        ),
    }

    specs = [
        {"name": "PP0002_iter_quantile_4096", "imp": "iterative_ridge", "sc": "quantile", "top_k": 4096, "tx": False},
        {"name": "PP0002_knn_std_2048", "imp": "knn", "sc": "standard", "top_k": 2048, "tx": False},
        {"name": "PP0002_median_std_1024", "imp": "median", "sc": "standard", "top_k": 1024, "tx": False},
        {"name": "REL0001_TxSens", "imp": "median", "sc": "standard", "top_k": 4096, "tx": True},
    ]

    out_dir.mkdir(parents=True, exist_ok=True)
    summary_map: dict[str, Any] = {}
    with zipfile.ZipFile(zip_out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for sp in specs:
            rdir = out_dir / sp["name"]
            rdir.mkdir(parents=True, exist_ok=True)
            if sp["tx"]:
                clin_cols = [*CLINICAL_BRANCH_COLS, *TREATMENT_SENSITIVITY_COLS]
                cat_cols = [c for c in [*base_cfg["clinical"]["categorical_columns"][:7], *TREATMENT_SENSITIVITY_COLS, *base_cfg["clinical"]["categorical_columns"][7:]]]
                full_clin = pd.concat([clin_df, tx_df], axis=1)
                n_clin_cat = 7 + len(TREATMENT_SENSITIVITY_COLS)
            else:
                clin_cols = CLINICAL_BRANCH_COLS
                cat_cols = list(base_cfg["clinical"]["categorical_columns"])
                full_clin = clin_df
                n_clin_cat = 7

            clin_prep = FitIsolatedClinicalPreprocessor(
                numeric_cols=base_cfg["clinical"]["numeric_columns"],
                categorical_cols=cat_cols,
                dataset_id="DS0001",
                clinical_branch_cols=clin_cols,
                molecular_struct_cols=MOLECULAR_STRUCT_COLS,
                log1p_cols=base_cfg["clinical"]["log1p_columns"],
                imputer_strategy=sp["imp"],
                scaler_strategy=sp["sc"],
                min_cat_freq=int(base_cfg["clinical"]["min_cat_freq"]),
                allow_treatment_sensitivity=bool(sp["tx"]),
            ).fit(full_clin.loc[tr_ids], fit_partition="train")

            mrna_prep = FitIsolatedOmicsPreprocessor(
                max_nan_rate_train=0.20, winsor_quantiles=(0.001, 0.999),
                filter_method="mad", top_k_genes=int(sp["top_k"]), scale_mode="zscore",
            ).fit(mrna_df.loc[tr_ids], fit_partition="train")

            cna_prep = FitIsolatedOmicsPreprocessor(
                max_nan_rate_train=0.20, winsor_quantiles=(0.0, 1.0),
                filter_method="mad", top_k_genes=int(sp["top_k"]), scale_mode="zscore",
            ).fit(cna_df.loc[tr_ids], fit_partition="train")

            files_sha: dict[str, str] = {}
            part_arrays: dict[str, PartitionData] = {}
            for part_name, p_ids in (("train", tr_ids), ("val", va_ids)):
                c_res = clin_prep.transform(full_clin.loc[p_ids])
                m_res = mrna_prep.transform(mrna_df.loc[p_ids])
                a_res = cna_prep.transform(cna_df.loc[p_ids])
                t_a, e_a, k_a = ep_tv[part_name]
                cp = rdir / f"{part_name}_clinical.npz"
                op = rdir / f"{part_name}_omics.npz"
                np.savez_compressed(
                    cp, patient_ids=np.array(p_ids, dtype=str), numeric_matrix=c_res.numeric_matrix,
                    missing_flags=c_res.missing_flags, categorical_ids=c_res.categorical_ids,
                    t_rfs_months=t_a, e_rfs=e_a, k_competing=k_a,
                )
                np.savez_compressed(
                    op, patient_ids=np.array(p_ids, dtype=str), mrna_matrix=m_res.matrix,
                    mrna_block_mask=m_res.block_present_mask, cna_matrix=a_res.matrix, cna_block_mask=a_res.block_present_mask,
                )
                files_sha[cp.name] = sha256_file(cp)
                files_sha[op.name] = sha256_file(op)
                zf.write(cp, f"{sp['name']}/{cp.name}")
                zf.write(op, f"{sp['name']}/{op.name}")
                part_arrays[part_name] = PartitionData(
                    part_name, np.array(p_ids), c_res.numeric_matrix, c_res.missing_flags, c_res.categorical_ids,
                    m_res.matrix, m_res.block_present_mask, a_res.matrix, a_res.block_present_mask, t_a, e_a, k_a,
                )

            manifest_obj = {
                "release_id": sp["name"],
                "zero_test_access": True,
                "schema": {
                    "n_clin_num": 5,
                    "n_mol_num": 1,
                    "n_clin_cat": n_clin_cat,
                    "numeric_feature_names": list(clin_prep.state_.numeric_cols),  # type: ignore[union-attr]
                    "categorical_feature_names": list(clin_prep.state_.categorical_cols),  # type: ignore[union-attr]
                    "categorical_vocab_sizes": {k: len(v) for k, v in clin_prep.state_.cat_vocabs.items()},  # type: ignore[union-attr]
                },
                "files_sha256": files_sha,
            }
            m_p = rdir / "manifest.json"
            m_p.write_text(json.dumps(manifest_obj, indent=2) + "\n", encoding="utf-8")
            zf.write(m_p, f"{sp['name']}/manifest.json")

            # Also run Tier 1 Classical RSF + XGBoost-Cox Val comparison cleanly on Train -> Val
            st_tab = fit_tabular_transforms(part_arrays["train"], manifest_obj, omics_svd_k=32, scale_multimodal=True, seed=42)
            x_tr = st_tab.transform_multimodal(part_arrays["train"], manifest_obj)
            x_va = st_tab.transform_multimodal(part_arrays["val"], manifest_obj)
            ckm_sp = fit_censoring_km(part_arrays["train"].t_rfs, part_arrays["train"].e_rfs)
            rsf = ClassicalSurvivalComparator("rsf", n_estimators=200, min_samples_leaf=25, seed=42).fit(x_tr, part_arrays["train"].t_rfs, part_arrays["train"].e_rfs)
            r_rsf, s_rsf = rsf.predict(x_va, [36.0, 60.0, 120.0])
            _, uno_rsf, ibs_rsf = _eval_survival_brief(part_arrays["train"], part_arrays["val"], r_rsf, s_rsf, ckm_sp)
            summary_map[sp["name"]] = {
                "manifest_sha256": hashlib.sha256(m_p.read_bytes()).hexdigest().upper(),
                "n_clin_cat": n_clin_cat,
                "top_k": sp["top_k"],
                "tier1_rsf_val_uno_c": uno_rsf,
                "tier1_rsf_val_ibs": ibs_rsf,
            }
    return summary_map


def run_step030_kaggle_matrix(
    *,
    repo_root: Path,
    input_root: Path,
    out_dir: Path,
    device: str | torch.device | None = None,
    overwrite: bool = False,
) -> dict[str, Any]:
    """Execute EXP0015 (PP0002 variants) and EXP0016 (REL0001_TxSens) on Kaggle GPU with EXP0010 hparams."""
    if device is None:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    out_dir.mkdir(parents=True, exist_ok=True)
    work_runs = out_dir / "step030_runs"
    work_runs.mkdir(parents=True, exist_ok=True)

    # Hard block any accidental sealed Test file in Kaggle input directory
    if any("test" in p.name.lower() for p in input_root.rglob("*.npz")):
        raise PermissionError(f"Sealed Test archive detected inside {input_root}; aborting STEP-030.")

    variant_to_exp = {
        "PP0002_iter_quantile_4096": "EXP0015",
        "PP0002_knn_std_2048": "EXP0015",
        "PP0002_median_std_1024": "EXP0015",
        "REL0001_TxSens": "EXP0016",
    }

    # Load expected manifest SHA-256 hashes & EXP0010 winning Val hyperparameters
    exp10_sum = json.loads((repo_root / "07_Experiments" / "EXP0010" / "EXP0010_val_summary.json").read_text(encoding="utf-8"))
    exp10_best = dict(exp10_sum["arms"]["primary"]["best_params"])
    expected_hashes: dict[str, str] = {}
    for eid, fname in (("EXP0015", "EXP0015_tier1_and_release_summary.json"), ("EXP0016", "EXP0016_tier1_and_release_summary.json")):
        fpath = repo_root / "07_Experiments" / eid / fname
        if fpath.is_file():
            for vname, vobj in json.loads(fpath.read_text(encoding="utf-8")).items():
                expected_hashes[vname] = str(vobj["manifest_sha256"]).upper()

    found_dirs: dict[str, Path] = {}
    for mp in input_root.rglob("manifest.json"):
        vname = mp.parent.name
        if vname in variant_to_exp:
            found_dirs[vname] = mp.parent
    missing = [k for k in variant_to_exp if k not in found_dirs]
    if missing:
        raise FileNotFoundError(f"Missing STEP-030 sensitivity datasets under {input_root}: {missing}")

    import csv

    variants_summary: dict[str, Any] = {}
    leaderboard: list[dict[str, Any]] = []
    for vname, exp_id in variant_to_exp.items():
        vdir = work_runs / vname
        vdir.mkdir(parents=True, exist_ok=True)
        cache_p = vdir / f"{vname}_summary.json"
        if cache_p.is_file() and not overwrite:
            v_res = json.loads(cache_p.read_text(encoding="utf-8"))
            variants_summary[vname] = v_res
            leaderboard.append(v_res["leaderboard_row"])
            continue

        cfg = validate_experiment_config_file(repo_root / "07_Experiments" / exp_id / "config.yaml", strict_official=True)
        data_map, manifest = load_rel0001_partitions(
            found_dirs[vname], partitions=("train", "val"), expected_manifest_sha256=expected_hashes.get(vname)
        )
        tr, va = data_map["train"], data_map["val"]
        ckm = fit_censoring_km(tr.t_rfs, tr.e_rfs)

        _, seed_res, preds = tune_and_run_neural_survival(
            cfg=cfg, tr=tr, va=va, manifest=manifest, censoring_km=ckm,
            work_dir=vdir, device=device, override_params=exp10_best, sub_label=vname,
        )
        np.savez_compressed(vdir / f"{vname}_val_preds.npz", **preds)
        agg = _aggregate_seed_metrics(seed_res)
        row = {
            "experiment_id": exp_id,
            "variant": vname,
            "n_clin_cat": int(manifest["schema"].get("n_clin_cat", 7)),
            "mrna_dim": int(tr.mrna.shape[1]),
            "n_seeds": int(agg["n_seeds"]),
            "uno_c_mean": float(agg["uno_ipcw_c_mean"]),
            "uno_c_std": float(agg["uno_ipcw_c_std"]),
            "harrell_c_mean": float(agg["harrell_c_mean"]),
            "ibs_mean": float(agg["ibs_mean"]),
            "oe60_mean": float(agg.get("oe_ratio_60m_mean", float("nan"))),
            "dcal_p_mean": float(agg.get("d_cal_p_value_mean", float("nan"))),
            "gate_mean": float(agg.get("gate_mean_mean", float("nan"))),
            "grad_clin_mol_mean": float(agg.get("grad_ratio_clin_vs_mol_mean", float("nan"))),
        }
        v_res = {"variant": vname, "experiment_id": exp_id, "best_params": exp10_best, "aggregate": agg, "seed_runs": seed_res, "leaderboard_row": row}
        cache_p.write_text(json.dumps(v_res, indent=2) + "\n", encoding="utf-8")
        variants_summary[vname] = v_res
        leaderboard.append(row)

    csv_path = out_dir / "step030_kaggle_leaderboard.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(leaderboard[0].keys()))
        w.writeheader()
        w.writerows(leaderboard)
    out_payload = {"device": str(device), "zero_test_access": True, "variants": variants_summary, "leaderboard": leaderboard}
    (out_dir / "step030_kaggle_results.json").write_text(json.dumps(out_payload, indent=2) + "\n", encoding="utf-8")
    return out_payload


def audit_step030_kaggle_results(
    *,
    root: Path,
    kaggle_out_dir: Path,
    sensitivity_releases_dir: Path,
    exp10_ref_dir: Path,
    exp10_ref_release_dir: Path,
    n_bootstrap: int = 1000,
    tol: float = 1e-4,
    backup_name: str = "08_Checkpoints/results.zip",
    owner: str = "Jahidul Islam",
    audit_date: str = "2026-11-29",
) -> dict[str, Any]:
    """Verify 20 STEP-030 checkpoints on CPU, compute Val ensembles/bootstrap, and finalize EXP0015/EXP0016 outputs."""
    res_path = kaggle_out_dir / "step030_kaggle_results.json"
    kaggle_res = json.loads(res_path.read_text(encoding="utf-8"))

    ref_rel_map, _ = load_rel0001_partitions(exp10_ref_release_dir, partitions=("train", "val"))
    tr_ref, va_ref = ref_rel_map["train"], ref_rel_map["val"]
    with np.load(exp10_ref_dir / "EXP0010_primary_val_preds.npz", allow_pickle=False) as ref_npz:
        risk_keys = [k for k in sorted(ref_npz.files) if k.endswith("_va_risk")]
        surv_keys = [k.replace("_va_risk", "_va_surv") for k in risk_keys]
        ref_risk = np.mean(np.stack([ref_npz[k] for k in risk_keys], axis=0), axis=0)
        ref_surv = np.mean(np.stack([ref_npz[k] for k in surv_keys], axis=0), axis=0)
    first_exp = next(iter(kaggle_res["variants"].values()))["experiment_id"]
    first_cfg = validate_experiment_config_file(root / "07_Experiments" / str(first_exp) / "config.yaml", strict_official=True)
    ref_horizons = [float(h) for h in first_cfg["evaluation"]["horizons_months"]]
    ref_uno_ens = uno_ipcw_c_index(tr_ref.t_rfs, tr_ref.e_rfs, va_ref.t_rfs, va_ref.e_rfs, ref_risk)
    ref_ibs_ens = float(ipcw_brier_and_ibs(tr_ref.t_rfs, tr_ref.e_rfs, va_ref.t_rfs, va_ref.e_rfs, ref_surv, ref_horizons)["ibs"])

    exp_variant_audits: dict[str, dict[str, Any]] = {"EXP0015": {}, "EXP0016": {}}
    ckpt_audit_rows: list[dict[str, Any]] = []

    for vname, vobj in kaggle_res["variants"].items():
        exp_id = str(vobj["experiment_id"])
        cfg_path = root / "07_Experiments" / exp_id / "config.yaml"
        cfg = validate_experiment_config_file(cfg_path, strict_official=True)
        cfg_sha = hashlib.sha256(cfg_path.read_bytes()).hexdigest().upper()
        horizons = [float(h) for h in cfg["evaluation"]["horizons_months"]]

        dmap, manifest = load_rel0001_partitions(sensitivity_releases_dir / vname, partitions=("train", "val"))
        tr, va = dmap["train"], dmap["val"]
        if not (np.array_equal(va.t_rfs, va_ref.t_rfs) and np.array_equal(va.e_rfs, va_ref.e_rfs)):
            raise ValueError(f"Validation target mismatch between {vname} and reference REL0001")

        va_t = va.to_torch_dict("cpu")
        mrna_dim, cna_dim = int(va.mrna.shape[1]), int(va.cna.shape[1])
        ckm = fit_censoring_km(tr.t_rfs, tr.e_rfs)
        best_params = vobj["best_params"]

        n_bins = int(cfg["model"].get("n_bins", 20))
        num_causes = int(cfg["model"].get("num_causes", 2))
        npz_path = kaggle_out_dir / "step030_runs" / vname / f"{vname}_val_preds.npz"
        risks, survs = [], []
        max_rdiff, max_sdiff = 0.0, 0.0
        with np.load(npz_path, allow_pickle=False) as npz_preds:
            for sr in vobj["seed_runs"]:
                seed = int(sr["seed"])
                ckpt_p = kaggle_out_dir / "step030_runs" / vname / "checkpoints" / f"CKPT_{exp_id}_{vname}_seed{seed}_best.pt"
                actual_sha = sha256_file(ckpt_p)
                if actual_sha != str(sr["ckpt_sha256"]).upper():
                    raise ValueError(f"Checksum mismatch on {ckpt_p}: {actual_sha} != {sr['ckpt_sha256']}")

                arch_m = str(cfg["model"].get("architecture_mode", "cross_attn_gated"))
                tok_m = str(cfg["model"].get("tokenizer_mode", "plr"))
                miss_p = str(cfg["model"].get("missing_policy", "mask_key"))
                loss_f = str(cfg["model"].get("loss_family", "cox_ph"))
                fresh_model = _build_neural_model(
                    manifest=manifest, mrna_dim=mrna_dim, cna_dim=cna_dim,
                    architecture_mode=arch_m,
                    tokenizer_mode=tok_m,
                    missing_policy=miss_p,
                    loss_family=loss_f,
                    n_bins=n_bins, num_causes=num_causes, params=best_params, device="cpu",
                )
                info = load_and_verify_checkpoint(
                    ckpt_p, expected_sha256=actual_sha, model=fresh_model, device="cpu", restore_rng=False
                )
                re_risk, re_surv = _recompute_neural_val_predictions(
                    model=fresh_model, va_t=va_t, loss_family=loss_f,
                    horizons=horizons, n_bins=n_bins, num_causes=num_causes, breslow=info["breslow"], time_grid=info["time_grid"],
                )
                saved_risk, saved_surv = npz_preds[f"seed_{seed}_va_risk"], npz_preds[f"seed_{seed}_va_surv"]
                rdiff = float(np.max(np.abs(re_risk - saved_risk)))
                sdiff = float(np.max(np.abs(re_surv - saved_surv)))
                if sdiff > tol or not np.allclose(re_risk, saved_risk, rtol=tol, atol=tol):
                    raise AssertionError(f"Reload drift on {ckpt_p.name}: risk_diff={rdiff}, surv_diff={sdiff}")
                max_rdiff, max_sdiff = max(max_rdiff, rdiff), max(max_sdiff, sdiff)
                risks.append(saved_risk)
                survs.append(saved_surv)

                rel_ckpt = ckpt_p.relative_to(root).as_posix() if ckpt_p.is_relative_to(root) else str(ckpt_p)
                ckpt_audit_rows.append({
                    "experiment_id": exp_id,
                    "variant": vname,
                    "seed": seed,
                    "epoch": int(info["epoch"]),
                    "config_hash": cfg_sha,
                    "source_commit": "6e2f9e4",
                    "artifact_path": rel_ckpt,
                    "sha256": actual_sha,
                    "bytes": int(info["bytes"]),
                    "risk_diff": rdiff,
                    "surv_diff": sdiff,
                })

        ens_risk = np.mean(np.stack(risks, axis=0), axis=0)
        ens_surv = np.mean(np.stack(survs, axis=0), axis=0)
        ens_uno = uno_ipcw_c_index(tr.t_rfs, tr.e_rfs, va.t_rfs, va.e_rfs, ens_risk)
        ens_harrell = harrell_c_index(va.t_rfs, va.e_rfs, ens_risk)
        ens_ibs = float(ipcw_brier_and_ibs(tr.t_rfs, tr.e_rfs, va.t_rfs, va.e_rfs, ens_surv, horizons, censoring_km=ckm)["ibs"])
        ens_slope = _compute_val_logit60_slope(va.t_rfs, va.e_rfs, ens_surv)

        p_uno = paired_bootstrap_delta_p(
            va.e_rfs,
            lambda idx, tr=tr, va=va, er=ens_risk: uno_ipcw_c_index(tr.t_rfs, tr.e_rfs, va.t_rfs[idx], va.e_rfs[idx], er[idx]),
            lambda idx: uno_ipcw_c_index(tr_ref.t_rfs, tr_ref.e_rfs, va_ref.t_rfs[idx], va_ref.e_rfs[idx], ref_risk[idx]),
            n_boot=n_bootstrap, seed=42,
        )
        p_ibs = paired_bootstrap_delta_p(
            va.e_rfs,
            lambda idx, tr=tr, va=va, es=ens_surv: float(ipcw_brier_and_ibs(tr.t_rfs, tr.e_rfs, va.t_rfs[idx], va.e_rfs[idx], es[idx], horizons)["ibs"]),
            lambda idx: float(ipcw_brier_and_ibs(tr_ref.t_rfs, tr_ref.e_rfs, va_ref.t_rfs[idx], va_ref.e_rfs[idx], ref_surv[idx], horizons)["ibs"]),
            n_boot=n_bootstrap, seed=42,
        )

        exp_variant_audits[exp_id][vname] = {
            "experiment_id": exp_id,
            "variant": vname,
            "manifest_sha256": str(manifest.get("manifest_sha256", "")),
            "n_clin_cat": int(manifest["schema"].get("n_clin_cat", 7)),
            "mrna_dim": mrna_dim,
            "aggregate": vobj["aggregate"],
            "ensemble": {
                "uno_c": float(ens_uno),
                "harrell_c": float(ens_harrell),
                "ibs": float(ens_ibs),
                "logit60_slope": float(ens_slope),
            },
            "paired_vs_exp0010": {
                "delta_uno_c": float(p_uno["delta_point"]),
                "uno_ci_low": float(p_uno["ci_low"]),
                "uno_ci_high": float(p_uno["ci_high"]),
                "uno_p_value": float(p_uno["p_value"]),
                "delta_ibs": float(p_ibs["delta_point"]),
                "ibs_p_value": float(p_ibs["p_value"]),
            },
            "max_risk_diff": float(max_rdiff),
            "max_surv_diff": float(max_sdiff),
        }

    # Write sanitized EXP0015 & EXP0016 summaries, observations.md, and updated run_manifest.json
    for exp_id in ("EXP0015", "EXP0016"):
        exp_dir = root / "07_Experiments" / exp_id
        vmap = exp_variant_audits[exp_id]
        summary_out = {
            "experiment_id": exp_id,
            "device": kaggle_res.get("device", "cuda"),
            "zero_test_access": True,
            "n_bootstrap": n_bootstrap,
            "variants": vmap,
        }
        (exp_dir / f"{exp_id}_val_summary.json").write_text(json.dumps(summary_out, indent=2) + "\n", encoding="utf-8")

        rm_path = exp_dir / "run_manifest.json"
        if rm_path.is_file():
            rm = json.loads(rm_path.read_text(encoding="utf-8"))
        else:
            rm = {"experiment_id": exp_id}
        rm.update({
            "source_commit": "6e2f9e4",
            "device": kaggle_res.get("device", "cuda"),
            "zero_test_access": True,
            "status": "Completed_Val_Sensitivity",
            "val_summary_file": f"{exp_id}_val_summary.json",
        })
        rm_path.write_text(json.dumps(rm, indent=2) + "\n", encoding="utf-8")

        title = "Preprocessing Ablations (`PP0002`)" if exp_id == "EXP0015" else "Treatment Confounding Sensitivity (`REL0001_TxSens`)"
        obs_lines = [
            f"# Observations — `{exp_id}` {title} (`Val` Only, `STEP-030`)\n\n",
            f"- **Device / Release Policy:** `{kaggle_res.get('device', 'cuda')}` / `zero_test_access: true` (Parent Baseline: `EXP0010` `MODEL0013` `Ens Uno C = {ref_uno_ens:.4f}`, `IBS = {ref_ibs_ens:.4f}`)\n\n",
            "| Variant | `n_cat` / `genes` | Mean Uno C ± SD | Ens Uno C | Ens IBS | Logit60 Slope | Δ Uno C vs `EXP0010` (95% CI, p) | Max Reload Diff |\n",
            "|---|---|---:|---:|---:|---:|---|---:|\n",
        ]
        for vname, rec in vmap.items():
            agg = rec["aggregate"]
            ens = rec["ensemble"]
            pv = rec["paired_vs_exp0010"]
            obs_lines.append(
                f"| `{vname}` | `{rec['n_clin_cat']}` / `{rec['mrna_dim']}` | "
                f"`{agg['uno_ipcw_c_mean']:.4f} ± {agg['uno_ipcw_c_std']:.4f}` | "
                f"`{ens['uno_c']:.4f}` | `{ens['ibs']:.4f}` | `{ens['logit60_slope']:.3f}` | "
                f"`{pv['delta_uno_c']:+.4f}` (`[{pv['uno_ci_low']:+.4f}, {pv['uno_ci_high']:+.4f}]`, `p={pv['uno_p_value']:.4f}`) | "
                f"`{max(rec['max_risk_diff'], rec['max_surv_diff']):.2e}` |\n"
            )
        (exp_dir / "observations.md").write_text("".join(obs_lines), encoding="utf-8")

    # Update checkpoint_registry.csv cleanly (idempotent by artifact_path)
    ckpt_reg = root / "08_Checkpoints" / "checkpoint_registry.csv"
    if ckpt_reg.is_file():
        with ckpt_reg.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            fieldnames = list(reader.fieldnames or [])
            existing_rows = list(reader)
        existing_paths = {r["ArtifactPath"] for r in existing_rows}
        max_num = max(
            (int(r["CheckpointID"].replace("CKPT", "")) for r in existing_rows if r["CheckpointID"].startswith("CKPT")),
            default=0,
        )
        for cr in ckpt_audit_rows:
            if cr["artifact_path"] in existing_paths:
                continue
            max_num += 1
            existing_rows.append({
                "CheckpointID": f"CKPT{max_num:04d}",
                "ExperimentID": cr["experiment_id"],
                "RunID": f"RUN{int(cr['experiment_id'].replace('EXP', '')):04d}",
                "EpochStep": f"ep{cr['epoch']:02d}",
                "Role": "best_val",
                "StateComponents": "model;optimizer;breslow_baseline;rng_states;lineage",
                "ConfigHash": cr["config_hash"],
                "ModelHash": cr["source_commit"],
                "ArtifactPath": cr["artifact_path"],
                "SHA256": cr["sha256"],
                "Bytes": str(cr["bytes"]),
                "BackupPath": backup_name,
                "RestoreEvidence": f"sha256_ok;risk_diff={cr['risk_diff']:.2e};surv_diff={cr['surv_diff']:.2e}",
                "Owner": owner,
                "Version": "v1.0.0",
                "Status": "Verified_STEP030_Reload",
                "Created": audit_date,
                "Updated": audit_date,
                "EvidencePath": f"07_Experiments/{cr['experiment_id']}/observations.md",
            })
        with ckpt_reg.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fieldnames)
            w.writeheader()
            w.writerows(existing_rows)

    return {
        "n_ckpts_verified": len(ckpt_audit_rows),
        "max_reload_diff": max((max(r["risk_diff"], r["surv_diff"]) for r in ckpt_audit_rows), default=0.0),
        "experiments": exp_variant_audits,
        "checkpoint_rows": ckpt_audit_rows,
    }

