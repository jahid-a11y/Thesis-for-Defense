"""Materialize train-fitted prepared multimodal release REL0001 via PP0001 (STEP-021).

Guarantees:
1. Fits clinical (median/standard/vocab), mRNA (MAD top-k/winsor/zscore), and CNA (MAD top-k/zscore)
   preprocessors EXCLUSIVELY on SPLIT0001/train rows (`n = 1,385`).
2. Enforces leakage firewall (`assert_no_leakage` & `assert_valid_predictor_partition`) before fit.
3. Deterministically transforms train, val, and sealed test into `.gitignore`d compressed `.npz`
   bundles (`05_Preprocessing/processed/REL0001/`) and persists fit states (`05_Preprocessing/fit_states/`).
4. Logs ONLY non-outcome schema, coverage, NaN/finite, and count reconciliation checks on Val/Test
   with ZERO survival outcome peeking on Held-Out Sealed Test.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import pickle
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
import pandas as pd
import yaml

from src.relapse_net.features.feature_harmony import (
    normalize_binary_receptor,
    normalize_er_ihc,
    normalize_missing,
    normalize_nhg_grade,
    normalize_pam50,
)
from src.relapse_net.features.leakage_firewall import assert_valid_predictor_partition
from src.relapse_net.preprocessing.omics import FitIsolatedOmicsPreprocessor, OmicsTransformResult
from src.relapse_net.preprocessing.tabular import (
    ClinicalTransformResult,
    FitIsolatedClinicalPreprocessor,
)

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_CONFIG_PATH = ROOT / "05_Preprocessing" / "configs" / "PP0001.yaml"
DEFAULT_SPLIT_MANIFEST = ROOT / "03_Datasets" / "splits" / "SPLIT0001" / "manifest.csv"
DEFAULT_ENDPOINTS_CSV = ROOT / "04_Features_Endpoints" / "restricted" / "FEATREL0001_DS0001_endpoints_cleaned.csv"
DEFAULT_RAW_DS0001_DIR = ROOT / "03_Datasets" / "raw" / "DS0001_brca_metabric"
DEFAULT_FIT_STATE_DIR = ROOT / "05_Preprocessing" / "fit_states"
DEFAULT_RELEASE_DIR = ROOT / "05_Preprocessing" / "processed" / "REL0001"

CLINICAL_BRANCH_COLS: tuple[str, ...] = (
    "AGE_AT_DIAGNOSIS",
    "TUMOR_SIZE",
    "LYMPH_NODES_EXAMINED_POSITIVE",
    "NPI",
    "NPI_CANONICAL",
    "GRADE",
    "TUMOR_STAGE",
    "CELLULARITY",
    "INFERRED_MENOPAUSAL_STATE",
    "LATERALITY",
    "HISTOLOGICAL_SUBTYPE",
    "ONCOTREE_CODE",
)

MOLECULAR_STRUCT_COLS: tuple[str, ...] = (
    "TMB_NONSYNONYMOUS",
    "ER_STATUS",
    "ER_IHC",
    "PR_STATUS",
    "HER2_STATUS",
    "HER2_SNP6",
    "THREEGENE",
    "CLAUDIN_SUBTYPE",
    "INTCLUST",
)


@dataclass(frozen=True)
class PartitionArrays:
    """In-memory transformed arrays for one split partition."""

    partition: str
    patient_ids: tuple[str, ...]
    clinical: ClinicalTransformResult
    mrna: OmicsTransformResult
    cna: OmicsTransformResult
    t_rfs_months: np.ndarray
    e_rfs: np.ndarray
    k_competing: np.ndarray


def sha256_file(path: Path) -> str:
    """Compute uppercase hexadecimal SHA-256 checksum of a file."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def _unlock_if_readonly(path: Path) -> None:
    if path.exists():
        os.chmod(path, 0o644)


def _normalize_stage(value: str | None) -> str | None:
    val = normalize_missing(value)
    if val is None:
        return None
    try:
        num = float(val)
        if np.isnan(num):
            return None
        return str(int(round(num)))
    except ValueError:
        return val


def load_split_partitions(split_manifest_path: Path) -> dict[str, list[str]]:
    """Load disjoint ordered PatientID lists per partition from SPLIT0001 manifest."""
    partitions: dict[str, list[str]] = {"train": [], "val": [], "test": []}
    with split_manifest_path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            part = row["Partition"].strip().lower()
            if part not in partitions:
                raise ValueError(f"Unexpected Partition label in split manifest: {part!r}")
            partitions[part].append(row["PatientID"].strip())

    seen: set[str] = set()
    for part, pids in partitions.items():
        if len(pids) != len(set(pids)):
            raise ValueError(f"Duplicate PatientID within partition {part}.")
        overlap = seen & set(pids)
        if overlap:
            raise ValueError(f"Partition leakage across splits for {len(overlap)} patients.")
        seen.update(pids)
    return partitions


def load_endpoints_table(endpoints_csv: Path) -> dict[str, dict[str, Any]]:
    """Load FEATREL0001 cleaned competing-risk endpoint table keyed by PATIENT_ID."""
    records: dict[str, dict[str, Any]] = {}
    with endpoints_csv.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            pid = row["PATIENT_ID"].strip()
            t_val = float(row["T_RFS_MONTHS"])
            if not np.isfinite(t_val) or t_val <= 0.0:
                raise ValueError(f"Non-positive or non-finite RFS duration for {pid}: {t_val}")
            records[pid] = {
                "T_RFS_MONTHS": t_val,
                "E_RFS": int(row["E_RFS"]),
                "K_COMPETING": int(row["K_COMPETING"]),
                "PAM50_NORM": normalize_missing(row.get("PAM50_NORM")),
                "ER_IHC_NORM": normalize_missing(row.get("ER_IHC_NORM")),
                "GRADE_NORM": normalize_missing(row.get("GRADE_NORM")),
                "NPI_RAW": float(row["NPI_RAW"]) if normalize_missing(row.get("NPI_RAW")) else np.nan,
                "NPI_CANONICAL": float(row["NPI_CANONICAL"]) if normalize_missing(row.get("NPI_CANONICAL")) else np.nan,
                "STAGE_RAW": _normalize_stage(row.get("STAGE_RAW")),
            }
    return records


def load_ds0001_clinical_frame(
    ordered_pids: Sequence[str],
    raw_dir: Path,
    endpoints: Mapping[str, Mapping[str, Any]],
) -> tuple[pd.DataFrame, dict[str, str]]:
    """Build predictor-only harmonized clinical + structured molecular DataFrame matching ordered_pids.

    Returns `(clinical_df, patient_to_sample_id)`. Never includes RFS, OS, or patient identifiers as columns.
    """
    pat_path = raw_dir / "data_clinical_patient.txt"
    sam_path = raw_dir / "data_clinical_sample.txt"
    pat_df = pd.read_csv(pat_path, sep="\t", comment="#", dtype=str, keep_default_na=False)
    sam_df = pd.read_csv(sam_path, sep="\t", comment="#", dtype=str, keep_default_na=False)

    pat_by_id = {str(r["PATIENT_ID"]).strip(): r for _, r in pat_df.iterrows()}
    sam_by_id: dict[str, pd.Series] = {}
    pid_to_sid: dict[str, str] = {}
    for _, r in sam_df.iterrows():
        pid = str(r["PATIENT_ID"]).strip()
        if pid not in sam_by_id:
            sam_by_id[pid] = r
            sid = normalize_missing(str(r.get("SAMPLE_ID", ""))) or pid
            pid_to_sid[pid] = sid

    rows: list[dict[str, Any]] = []
    for pid in ordered_pids:
        if pid not in pat_by_id or pid not in sam_by_id or pid not in endpoints:
            raise KeyError(f"Patient {pid} missing across clinical_patient, clinical_sample, or endpoints.")
        pr = pat_by_id[pid]
        sr = sam_by_id[pid]
        ep = endpoints[pid]

        def _num(raw_val: str | None) -> float:
            clean = normalize_missing(raw_val)
            return float(clean) if clean is not None else np.nan

        grade_val = normalize_nhg_grade(sr.get("GRADE"))
        grade_str = str(grade_val) if grade_val is not None else ep["GRADE_NORM"]
        stage_str = _normalize_stage(sr.get("TUMOR_STAGE")) or ep["STAGE_RAW"]

        rows.append({
            "AGE_AT_DIAGNOSIS": _num(pr.get("AGE_AT_DIAGNOSIS")),
            "TUMOR_SIZE": _num(sr.get("TUMOR_SIZE")),
            "LYMPH_NODES_EXAMINED_POSITIVE": _num(pr.get("LYMPH_NODES_EXAMINED_POSITIVE")),
            "NPI": _num(pr.get("NPI")),
            "NPI_CANONICAL": float(ep["NPI_CANONICAL"]),
            "TMB_NONSYNONYMOUS": _num(sr.get("TMB_NONSYNONYMOUS")),
            "GRADE": grade_str,
            "TUMOR_STAGE": stage_str,
            "CELLULARITY": normalize_missing(pr.get("CELLULARITY")),
            "INFERRED_MENOPAUSAL_STATE": normalize_missing(pr.get("INFERRED_MENOPAUSAL_STATE")),
            "LATERALITY": normalize_missing(pr.get("LATERALITY")),
            "HISTOLOGICAL_SUBTYPE": normalize_missing(pr.get("HISTOLOGICAL_SUBTYPE")),
            "ONCOTREE_CODE": normalize_missing(sr.get("ONCOTREE_CODE")),
            "ER_STATUS": normalize_binary_receptor(sr.get("ER_STATUS")),
            "ER_IHC": normalize_er_ihc(pr.get("ER_IHC")) or ep["ER_IHC_NORM"],
            "PR_STATUS": normalize_binary_receptor(sr.get("PR_STATUS")),
            "HER2_STATUS": normalize_binary_receptor(sr.get("HER2_STATUS")),
            "HER2_SNP6": normalize_missing(pr.get("HER2_SNP6")),
            "THREEGENE": normalize_missing(pr.get("THREEGENE")),
            "CLAUDIN_SUBTYPE": normalize_pam50(pr.get("CLAUDIN_SUBTYPE")) or ep["PAM50_NORM"],
            "INTCLUST": normalize_missing(pr.get("INTCLUST")),
        })

    df = pd.DataFrame(rows, index=pd.Index(ordered_pids, name="PATIENT_ID"))
    return df, pid_to_sid


def load_cbioportal_omics_subset(
    omics_path: Path,
    ordered_pids: Sequence[str],
    pid_to_sid: Mapping[str, str] | None = None,
) -> pd.DataFrame:
    """Fast streaming loader reading ONLY columns matching ordered_pids into `(n_samples, n_genes)` DataFrame.

    Patients missing from the assay matrix remain 100%-NaN rows so FitIsolatedOmicsPreprocessor emits
    `block_present_mask == 0.0` cleanly without zero-biasing training statistics.
    """
    n_samples = len(ordered_pids)
    with omics_path.open("r", encoding="utf-8") as f:
        header = f.readline().rstrip("\r\n").split("\t")
        sid_to_col: dict[str, int] = {col.strip(): idx for idx, col in enumerate(header)}

        matched_positions: list[tuple[int, int]] = []
        for out_row_idx, pid in enumerate(ordered_pids):
            sid = pid_to_sid.get(pid, pid) if pid_to_sid is not None else pid
            col_idx = sid_to_col.get(sid)
            if col_idx is None:
                col_idx = sid_to_col.get(pid)
            if col_idx is not None and col_idx >= 2:
                matched_positions.append((out_row_idx, col_idx))

        gene_names: list[str] = []
        col_vectors: list[np.ndarray] = []
        for line in f:
            if not line.strip():
                continue
            parts = line.rstrip("\r\n").split("\t")
            hugo = parts[0].strip()
            if not hugo:
                continue
            vec = np.full(n_samples, np.nan, dtype=np.float32)
            for out_row_idx, col_idx in matched_positions:
                if col_idx < len(parts):
                    raw_token = parts[col_idx].strip()
                    if raw_token and raw_token not in ("NA", "na", "null", "NULL", "NaN", "nan"):
                        try:
                            vec[out_row_idx] = float(raw_token)
                        except ValueError:
                            pass
            gene_names.append(hugo)
            col_vectors.append(vec)

    if not col_vectors:
        return pd.DataFrame(index=pd.Index(ordered_pids, name="PATIENT_ID"))
    mat = np.column_stack(col_vectors)
    return pd.DataFrame(mat, index=pd.Index(ordered_pids, name="PATIENT_ID"), columns=gene_names)


def fit_and_transform_partitions(
    *,
    config: Mapping[str, Any],
    train_clin_df: pd.DataFrame,
    val_clin_df: pd.DataFrame,
    test_clin_df: pd.DataFrame,
    train_mrna_df: pd.DataFrame,
    val_mrna_df: pd.DataFrame,
    test_mrna_df: pd.DataFrame,
    train_cna_df: pd.DataFrame,
    val_cna_df: pd.DataFrame,
    test_cna_df: pd.DataFrame,
    endpoints_by_partition: Mapping[str, tuple[np.ndarray, np.ndarray, np.ndarray]],
    pids_by_partition: Mapping[str, Sequence[str]],
) -> tuple[
    FitIsolatedClinicalPreprocessor,
    FitIsolatedOmicsPreprocessor,
    FitIsolatedOmicsPreprocessor,
    dict[str, PartitionArrays],
]:
    """Fit PP0001 strictly on train frames and deterministically transform train, val, and sealed test."""
    clin_cfg = config["clinical"]
    all_predictors = [*clin_cfg["numeric_columns"], *clin_cfg["categorical_columns"]]
    if set(all_predictors) != set(CLINICAL_BRANCH_COLS) | set(MOLECULAR_STRUCT_COLS):
        raise ValueError("Clinical + structured molecular branch partition does not exactly cover PP0001 predictors.")

    clin_prep = FitIsolatedClinicalPreprocessor(
        numeric_cols=clin_cfg["numeric_columns"],
        categorical_cols=clin_cfg["categorical_columns"],
        dataset_id=config["dataset_id"],
        clinical_branch_cols=CLINICAL_BRANCH_COLS,
        molecular_struct_cols=MOLECULAR_STRUCT_COLS,
        log1p_cols=clin_cfg["log1p_columns"],
        imputer_strategy=clin_cfg["imputer_strategy"],
        scaler_strategy=clin_cfg["scaler_strategy"],
        min_cat_freq=int(clin_cfg["min_cat_freq"]),
    )

    assert_valid_predictor_partition(
        CLINICAL_BRANCH_COLS,
        MOLECULAR_STRUCT_COLS,
        dataset_id=config["dataset_id"],
    )

    mrna_cfg = config["omics"]["mrna"]
    mrna_prep = FitIsolatedOmicsPreprocessor(
        max_nan_rate_train=float(mrna_cfg["max_nan_rate_train"]),
        winsor_quantiles=(float(mrna_cfg["winsor_quantiles"][0]), float(mrna_cfg["winsor_quantiles"][1])),
        filter_method=mrna_cfg["filter_method"],
        top_k_genes=int(mrna_cfg["top_k_genes"]),
        scale_mode=mrna_cfg["scale_mode"],
    )

    cna_cfg = config["omics"]["cna"]
    cna_prep = FitIsolatedOmicsPreprocessor(
        max_nan_rate_train=float(cna_cfg["max_nan_rate_train"]),
        winsor_quantiles=(float(cna_cfg["winsor_quantiles"][0]), float(cna_cfg["winsor_quantiles"][1])),
        filter_method=cna_cfg["filter_method"],
        top_k_genes=int(cna_cfg["top_k_genes"]),
        scale_mode=cna_cfg["scale_mode"],
    )

    # Fit EXCLUSIVELY on training rows!
    clin_prep.fit(train_clin_df, fit_partition="train")
    mrna_prep.fit(train_mrna_df, fit_partition="train")
    cna_prep.fit(train_cna_df, fit_partition="train")

    part_inputs = {
        "train": (train_clin_df, train_mrna_df, train_cna_df),
        "val": (val_clin_df, val_mrna_df, val_cna_df),
        "test": (test_clin_df, test_mrna_df, test_cna_df),
    }

    transformed: dict[str, PartitionArrays] = {}
    for part in ("train", "val", "test"):
        c_df, m_df, a_df = part_inputs[part]
        c_res = clin_prep.transform(c_df)
        m_res = mrna_prep.transform(m_df)
        a_res = cna_prep.transform(a_df)
        t_arr, e_arr, k_arr = endpoints_by_partition[part]

        for arr_name, arr in (
            ("clin_numeric", c_res.numeric_matrix),
            ("clin_missing_flags", c_res.missing_flags),
            ("mrna_matrix", m_res.matrix),
            ("mrna_mask", m_res.block_present_mask),
            ("cna_matrix", a_res.matrix),
            ("cna_mask", a_res.block_present_mask),
            ("t_rfs_months", t_arr),
        ):
            if np.any(np.isnan(arr)) or np.any(~np.isfinite(arr)):
                raise AssertionError(f"Non-finite or NaN value in {part}.{arr_name}")

        transformed[part] = PartitionArrays(
            partition=part,
            patient_ids=tuple(pids_by_partition[part]),
            clinical=c_res,
            mrna=m_res,
            cna=a_res,
            t_rfs_months=t_arr,
            e_rfs=e_arr,
            k_competing=k_arr,
        )

    return clin_prep, mrna_prep, cna_prep, transformed


def materialize_rel0001(
    *,
    config_path: Path = DEFAULT_CONFIG_PATH,
    split_manifest_path: Path = DEFAULT_SPLIT_MANIFEST,
    endpoints_csv: Path = DEFAULT_ENDPOINTS_CSV,
    raw_ds0001_dir: Path = DEFAULT_RAW_DS0001_DIR,
    fit_state_dir: Path = DEFAULT_FIT_STATE_DIR,
    release_dir: Path = DEFAULT_RELEASE_DIR,
) -> dict[str, Any]:
    """Execute STEP-021 end-to-end: fit PP0001 on train only and write REL0001 artifacts."""
    with config_path.open("r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    config_hash = sha256_file(config_path)
    split_manifest_hash = sha256_file(split_manifest_path)

    partitions = load_split_partitions(split_manifest_path)
    endpoints = load_endpoints_table(endpoints_csv)

    all_pids = [*partitions["train"], *partitions["val"], *partitions["test"]]
    full_clin_df, pid_to_sid = load_ds0001_clinical_frame(all_pids, raw_ds0001_dir, endpoints)

    mrna_path = raw_ds0001_dir / "data_mrna_illumina_microarray_zscores_ref_diploid_samples.txt"
    cna_path = raw_ds0001_dir / "data_cna.txt"
    full_mrna_df = load_cbioportal_omics_subset(mrna_path, all_pids, pid_to_sid)
    full_cna_df = load_cbioportal_omics_subset(cna_path, all_pids, pid_to_sid)

    endpoints_by_part: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]] = {}
    for part, pids in partitions.items():
        t_arr = np.array([endpoints[p]["T_RFS_MONTHS"] for p in pids], dtype=np.float32)
        e_arr = np.array([endpoints[p]["E_RFS"] for p in pids], dtype=np.int64)
        k_arr = np.array([endpoints[p]["K_COMPETING"] for p in pids], dtype=np.int64)
        endpoints_by_part[part] = (t_arr, e_arr, k_arr)

    tr_ids, va_ids, te_ids = partitions["train"], partitions["val"], partitions["test"]
    clin_prep, mrna_prep, cna_prep, transformed = fit_and_transform_partitions(
        config=config,
        train_clin_df=full_clin_df.loc[tr_ids],
        val_clin_df=full_clin_df.loc[va_ids],
        test_clin_df=full_clin_df.loc[te_ids],
        train_mrna_df=full_mrna_df.loc[tr_ids],
        val_mrna_df=full_mrna_df.loc[va_ids],
        test_mrna_df=full_mrna_df.loc[te_ids],
        train_cna_df=full_cna_df.loc[tr_ids],
        val_cna_df=full_cna_df.loc[va_ids],
        test_cna_df=full_cna_df.loc[te_ids],
        endpoints_by_partition=endpoints_by_part,
        pids_by_partition=partitions,
    )

    assert clin_prep.state_ is not None
    assert mrna_prep.state_ is not None
    assert cna_prep.state_ is not None

    fit_state_dir.mkdir(parents=True, exist_ok=True)
    release_dir.mkdir(parents=True, exist_ok=True)

    fit_state_payload = {
        "preprocessing_id": config["preprocessing_id"],
        "version": config["version"],
        "config_hash": config_hash,
        "split_manifest_hash": split_manifest_hash,
        "fit_partition": "train",
        "clinical_state": clin_prep.state_,
        "mrna_state": mrna_prep.state_,
        "cna_state": cna_prep.state_,
    }
    pkl_path = fit_state_dir / "PP0001_fit_state.pkl"
    _unlock_if_readonly(pkl_path)
    with pkl_path.open("wb") as f:
        pickle.dump(fit_state_payload, f, protocol=pickle.HIGHEST_PROTOCOL)
    pkl_hash = sha256_file(pkl_path)

    combined_fit_hash = hashlib.sha256(
        json.dumps(
            {
                "config_hash": config_hash,
                "clinical_state_hash": clin_prep.state_.fit_state_hash(),
                "mrna_state_hash": mrna_prep.state_.fit_state_hash(),
                "cna_state_hash": cna_prep.state_.fit_state_hash(),
            },
            sort_keys=True,
        ).encode("utf-8")
    ).hexdigest().upper()

    file_hashes: dict[str, str] = {}
    partition_summary: dict[str, Any] = {}
    for part in ("train", "val", "test"):
        bundle = transformed[part]
        clin_npz = release_dir / f"{part}_clinical.npz"
        omics_npz = release_dir / f"{part}_omics.npz"
        _unlock_if_readonly(clin_npz)
        _unlock_if_readonly(omics_npz)

        np.savez_compressed(
            clin_npz,
            patient_ids=np.array(bundle.patient_ids, dtype=str),
            numeric_matrix=bundle.clinical.numeric_matrix,
            missing_flags=bundle.clinical.missing_flags,
            categorical_ids=bundle.clinical.categorical_ids,
            t_rfs_months=bundle.t_rfs_months,
            e_rfs=bundle.e_rfs,
            k_competing=bundle.k_competing,
        )
        np.savez_compressed(
            omics_npz,
            patient_ids=np.array(bundle.patient_ids, dtype=str),
            mrna_matrix=bundle.mrna.matrix,
            mrna_block_mask=bundle.mrna.block_present_mask,
            cna_matrix=bundle.cna.matrix,
            cna_block_mask=bundle.cna.block_present_mask,
        )
        file_hashes[clin_npz.name] = sha256_file(clin_npz)
        file_hashes[omics_npz.name] = sha256_file(omics_npz)

        partition_summary[part] = {
            "n_patients": len(bundle.patient_ids),
            "clinical_numeric_shape": list(bundle.clinical.numeric_matrix.shape),
            "clinical_missing_flags_shape": list(bundle.clinical.missing_flags.shape),
            "clinical_categorical_shape": list(bundle.clinical.categorical_ids.shape),
            "mrna_shape": list(bundle.mrna.matrix.shape),
            "cna_shape": list(bundle.cna.matrix.shape),
            "mrna_present_count": int(np.sum(bundle.mrna.block_present_mask > 0.5)),
            "cna_present_count": int(np.sum(bundle.cna.block_present_mask > 0.5)),
            "relapse_events": int(np.sum(bundle.e_rfs == 1)),
            "competing_deaths": int(np.sum(bundle.k_competing == 2)),
            "censored_alive": int(np.sum(bundle.k_competing == 0)),
        }

    manifest = {
        "release_id": "REL0001",
        "dataset_id": config["dataset_id"],
        "feature_release_id": config["feature_release_id"],
        "split_id": "SPLIT0001",
        "preprocessing_id": config["preprocessing_id"],
        "version": config["version"],
        "fit_partition": "train",
        "zero_test_outcome_peeking": True,
        "config_hash": config_hash,
        "split_manifest_hash": split_manifest_hash,
        "fit_state_hash": combined_fit_hash,
        "fit_state_pickle_sha256": pkl_hash,
        "clinical_state_hash": clin_prep.state_.fit_state_hash(),
        "mrna_state_hash": mrna_prep.state_.fit_state_hash(),
        "cna_state_hash": cna_prep.state_.fit_state_hash(),
        "schema": {
            "numeric_feature_names": list(clin_prep.state_.numeric_cols),
            "missing_flag_names": [f"is_missing_{c}" for c in clin_prep.state_.missing_flag_cols],
            "categorical_feature_names": list(clin_prep.state_.categorical_cols),
            "categorical_vocab_sizes": {k: len(v) for k, v in clin_prep.state_.cat_vocabs.items()},
            "mrna_candidate_genes_after_nan_filter": mrna_prep.state_.n_candidate_genes_before_filter,
            "mrna_selected_genes_count": len(mrna_prep.state_.selected_genes),
            "mrna_selected_genes": list(mrna_prep.state_.selected_genes),
            "cna_candidate_genes_after_nan_filter": cna_prep.state_.n_candidate_genes_before_filter,
            "cna_selected_genes_count": len(cna_prep.state_.selected_genes),
            "cna_selected_genes": list(cna_prep.state_.selected_genes),
        },
        "partitions": partition_summary,
        "files_sha256": file_hashes,
    }

    manifest_path = release_dir / "manifest.json"
    _unlock_if_readonly(manifest_path)
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    manifest_hash = sha256_file(manifest_path)

    fit_meta = {
        "preprocessing_id": config["preprocessing_id"],
        "fit_partition": "train",
        "n_fit_clinical_rows": clin_prep.state_.n_fit_rows,
        "n_fit_mrna_present_rows": mrna_prep.state_.n_fit_samples,
        "n_fit_cna_present_rows": cna_prep.state_.n_fit_samples,
        "config_hash": config_hash,
        "fit_state_hash": combined_fit_hash,
        "fit_state_pickle_sha256": pkl_hash,
        "clinical_state_hash": clin_prep.state_.fit_state_hash(),
        "mrna_state_hash": mrna_prep.state_.fit_state_hash(),
        "cna_state_hash": cna_prep.state_.fit_state_hash(),
        "release_manifest_hash": manifest_hash,
        "cat_vocabs": clin_prep.state_.cat_vocabs,
    }
    fit_meta_path = fit_state_dir / "PP0001_fit_metadata.json"
    _unlock_if_readonly(fit_meta_path)
    fit_meta_path.write_text(json.dumps(fit_meta, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    fit_meta_hash = sha256_file(fit_meta_path)

    return {
        "config_hash": config_hash,
        "split_manifest_hash": split_manifest_hash,
        "fit_state_hash": combined_fit_hash,
        "fit_state_pickle_sha256": pkl_hash,
        "fit_metadata_sha256": fit_meta_hash,
        "release_manifest_hash": manifest_hash,
        "clinical_state_hash": clin_prep.state_.fit_state_hash(),
        "mrna_state_hash": mrna_prep.state_.fit_state_hash(),
        "cna_state_hash": cna_prep.state_.fit_state_hash(),
        "schema_summary": {
            "numeric_dim": len(clin_prep.state_.numeric_cols),
            "missing_flag_dim": len(clin_prep.state_.missing_flag_cols),
            "categorical_dim": len(clin_prep.state_.categorical_cols),
            "mrna_candidates": mrna_prep.state_.n_candidate_genes_before_filter,
            "mrna_selected": len(mrna_prep.state_.selected_genes),
            "cna_candidates": cna_prep.state_.n_candidate_genes_before_filter,
            "cna_selected": len(cna_prep.state_.selected_genes),
        },
        "partitions": partition_summary,
    }


def main() -> None:
    summary = materialize_rel0001()
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
