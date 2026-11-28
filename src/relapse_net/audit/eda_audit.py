#!/usr/bin/env python3
"""Read-only forensic provenance, deduplication, and quality EDA across DS0001-DS0003."""

from __future__ import annotations

import csv
import gzip
import json
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
RAW_ROOT = ROOT / "03_Datasets" / "raw"
MANIFEST_ROOT = ROOT / "03_Datasets" / "manifests"
REPORT_ROOT = ROOT / "03_Datasets" / "reports"

NULL_STRS = {"", "NA", "na", "N/A", "NaN", "nan", "NULL", "null", "Not Available", "[Not Available]", "[Not Applicable]"}


def clean_series(s: pd.Series) -> pd.Series:
    return s.astype(str).str.strip().replace({v: np.nan for v in NULL_STRS})


def load_cbioportal_tsv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, sep="\t", comment="#", dtype=str, keep_default_na=False)


def inspect_omics_tsv(path: Path, is_cna: bool = False) -> dict[str, Any]:
    """Stream TSV omics matrix once: inspect gene symbols, sample IDs, NaNs, and value ranges without bloating RAM."""
    genes: list[str] = []
    dup_genes = 0
    seen_genes: set[str] = set()
    nan_count = 0
    total_vals = 0
    cols_all_nan = 0
    rows_gt50_nan = 0
    cna_vals: Counter[str] = Counter()
    min_v = float("inf")
    max_v = float("-inf")

    with path.open("r", encoding="utf-8", errors="replace") as f:
        header = []
        for line in f:
            if line.startswith("#"):
                continue
            header = line.rstrip("\r\n").split("\t")
            break
        sample_ids = header[2:] if len(header) > 2 else []
        col_nan = np.zeros(len(sample_ids), dtype=np.int64)
        for line in f:
            if not line.strip():
                continue
            parts = line.rstrip("\r\n").split("\t")
            g = parts[0].strip()
            if g in seen_genes:
                dup_genes += 1
            elif g:
                seen_genes.add(g)
            genes.append(g)
            vals = parts[2:]
            row_nans = 0
            for idx, v in enumerate(vals):
                total_vals += 1
                vs = v.strip()
                if vs in NULL_STRS:
                    nan_count += 1
                    row_nans += 1
                    col_nan[idx] += 1
                else:
                    if is_cna and len(cna_vals) < 30:
                        cna_vals[vs] += 1
                    try:
                        fv = float(vs)
                        if np.isnan(fv):
                            nan_count += 1
                            row_nans += 1
                            col_nan[idx] += 1
                        else:
                            if fv < min_v:
                                min_v = fv
                            if fv > max_v:
                                max_v = fv
                    except ValueError:
                        nan_count += 1
                        row_nans += 1
                        col_nan[idx] += 1
            if len(sample_ids) > 0 and row_nans / len(sample_ids) > 0.50:
                rows_gt50_nan += 1
        n_rows = len(genes)
        if n_rows > 0:
            cols_all_nan = int(np.sum(col_nan == n_rows))
        n_samples = len(sample_ids)

    return {
        "file": path.name,
        "gene_rows": len(genes),
        "unique_nonempty_genes": len(seen_genes),
        "duplicate_or_blank_gene_rows": len(genes) - len(seen_genes),
        "dup_gene_symbol_count": dup_genes,
        "sample_cols": n_samples,
        "unique_sample_cols": len(set(sample_ids)),
        "sample_ids": sample_ids,
        "genes": seen_genes,
        "total_cells": total_vals,
        "nan_cells": nan_count,
        "nan_pct": round(100.0 * nan_count / total_vals, 4) if total_vals else 0.0,
        "gene_rows_gt50pct_nan": rows_gt50_nan,
        "sample_cols_100pct_nan": cols_all_nan,
        "min_val": None if min_v == float("inf") else round(min_v, 4),
        "max_val": None if max_v == float("-inf") else round(max_v, 4),
        "top_cna_levels": dict(cna_vals.most_common(10)) if is_cna else {},
    }


def summarize_clinical(df: pd.DataFrame, numeric_cols: list[str], cat_cols: list[str]) -> dict[str, Any]:
    out: dict[str, Any] = {"rows": len(df), "cols": list(df.columns), "missingness": {}}
    for c in df.columns:
        s = clean_series(df[c])
        miss = int(s.isna().sum())
        out["missingness"][c] = {"missing": miss, "pct": round(100.0 * miss / len(df), 2) if len(df) else 0.0}

    out["numeric_summary"] = {}
    for c in numeric_cols:
        if c not in df.columns:
            continue
        s_raw = clean_series(df[c])
        s_num = pd.to_numeric(s_raw, errors="coerce")
        non_num = int((~s_raw.isna() & s_num.isna()).sum())
        valid = s_num.dropna()
        out["numeric_summary"][c] = {
            "n_valid": int(len(valid)),
            "non_numeric_artifacts": non_num,
            "n_le_zero": int((valid <= 0).sum()),
            "n_lt_zero": int((valid < 0).sum()),
            "min": round(float(valid.min()), 4) if len(valid) else None,
            "q25": round(float(valid.quantile(0.25)), 4) if len(valid) else None,
            "median": round(float(valid.median()), 4) if len(valid) else None,
            "q75": round(float(valid.quantile(0.75)), 4) if len(valid) else None,
            "max": round(float(valid.max()), 4) if len(valid) else None,
        }

    out["categorical_summary"] = {}
    for c in cat_cols:
        if c not in df.columns:
            continue
        s = clean_series(df[c]).fillna("<MISSING>")
        out["categorical_summary"][c] = {k: int(v) for k, v in s.value_counts().items()}
    return out


def audit_cbioportal_cohort(
    ds_id: str,
    folder: str,
    mrna_file: str,
    cna_file: str,
    num_cols: list[str],
    cat_cols: list[str],
    signature_cols: list[str],
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    d = RAW_ROOT / folder
    pat = load_cbioportal_tsv(d / "data_clinical_patient.txt")
    sam = load_cbioportal_tsv(d / "data_clinical_sample.txt")

    pat_ids = clean_series(pat["PATIENT_ID"])
    sam_pat_ids = clean_series(sam["PATIENT_ID"])
    sam_ids = clean_series(sam["SAMPLE_ID"])
    merged = pat.merge(sam, on="PATIENT_ID", how="outer", suffixes=("_pat", "_sam"))

    # Duplicate / near-duplicate signature check (excluding IDs)
    avail_sig = [c for c in signature_cols if c in merged.columns]
    sig_df = merged[avail_sig].copy()
    for c in avail_sig:
        sig_df[c] = clean_series(sig_df[c]).fillna("<NA>")
    exact_row_dups = int(merged.duplicated(subset=[c for c in merged.columns if c not in {"PATIENT_ID", "SAMPLE_ID"}]).sum())
    sig_dup_groups = int(sig_df.duplicated(keep=False).sum())

    mrna_info = inspect_omics_tsv(d / mrna_file, is_cna=False)
    cna_info = inspect_omics_tsv(d / cna_file, is_cna=True)
    mrna_sids = set(mrna_info["sample_ids"])
    cna_sids = set(cna_info["sample_ids"])
    clin_sids = set(sam_ids.dropna())

    clin_summary = summarize_clinical(merged, num_cols, cat_cols)

    # Restricted patient linkage table (never committed to Git)
    patient_rows: list[dict[str, Any]] = []
    for _, row in merged[["PATIENT_ID", "SAMPLE_ID"]].iterrows():
        pid = str(row["PATIENT_ID"]).strip()
        sid = str(row["SAMPLE_ID"]).strip()
        patient_rows.append({
            "DatasetID": ds_id,
            "PATIENT_ID": pid,
            "SAMPLE_ID": sid,
            "HasClinicalPatient": pid in set(pat_ids.dropna()),
            "HasClinicalSample": sid in clin_sids,
            "HasMRNA": sid in mrna_sids,
            "HasCNA": sid in cna_sids,
            "CompleteClinMRNACNA": (sid in clin_sids) and (sid in mrna_sids) and (sid in cna_sids),
        })

    n_complete_mrna = len(clin_sids & mrna_sids)
    n_complete_cna = len(clin_sids & cna_sids)
    n_complete_all = len(clin_sids & mrna_sids & cna_sids)

    report = {
        "dataset_id": ds_id,
        "patient_rows": len(pat),
        "unique_patient_ids": int(pat_ids.nunique()),
        "sample_rows": len(sam),
        "unique_sample_ids": int(sam_ids.nunique()),
        "multi_sample_patients": int((sam["PATIENT_ID"].value_counts() > 1).sum()),
        "pat_vs_sam_id_diff": {
            "in_patient_only": len(set(pat_ids.dropna()) - set(sam_pat_ids.dropna())),
            "in_sample_only": len(set(sam_pat_ids.dropna()) - set(pat_ids.dropna())),
        },
        "merged_rows": len(merged),
        "exact_feature_row_dups_ex_ids": exact_row_dups,
        "signature_cols_checked": avail_sig,
        "rows_in_identical_clinical_signature_groups": sig_dup_groups,
        "clinical_summary": clin_summary,
        "mrna_info": {k: v for k, v in mrna_info.items() if k not in {"sample_ids", "genes"}},
        "cna_info": {k: v for k, v in cna_info.items() if k not in {"sample_ids", "genes"}},
        "modality_intersections": {
            "clin_samples": len(clin_sids),
            "mrna_samples": len(mrna_sids),
            "cna_samples": len(cna_sids),
            "clin_and_mrna": n_complete_mrna,
            "clin_and_cna": n_complete_cna,
            "clin_and_mrna_and_cna": n_complete_all,
            "mrna_only_not_in_clin": len(mrna_sids - clin_sids),
            "cna_only_not_in_clin": len(cna_sids - clin_sids),
        },
    }
    report["_genes_mrna"] = mrna_info["genes"]
    report["_genes_cna"] = cna_info["genes"]
    report["_samples_mrna"] = mrna_sids
    report["_samples_cna"] = cna_sids
    report["_merged_df"] = merged
    return report, patient_rows


def parse_geo_series_matrix(path: Path, platform_name: str) -> pd.DataFrame:
    titles: list[str] = []
    gsms: list[str] = []
    char_rows: list[list[str]] = []
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.rstrip("\r\n")
            if line.startswith("!Sample_title\t"):
                titles = [x.strip('"') for x in line.split("\t")[1:]]
            elif line.startswith("!Sample_geo_accession\t"):
                gsms = [x.strip('"') for x in line.split("\t")[1:]]
            elif line.startswith("!Sample_characteristics_ch1\t"):
                char_rows.append([x.strip('"') for x in line.split("\t")[1:]])
    recs: list[dict[str, str]] = []
    for i in range(len(gsms)):
        row: dict[str, str] = {"GEO_GSM": gsms[i], "SAMPLE_TITLE": titles[i] if i < len(titles) else "", "PLATFORM": platform_name}
        for crow in char_rows:
            if i < len(crow) and ":" in crow[i]:
                k, v = crow[i].split(":", 1)
                row[k.strip()] = v.strip()
        recs.append(row)
    return pd.DataFrame(recs)


def audit_scanb(folder: str) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    d = RAW_ROOT / folder
    df1 = parse_geo_series_matrix(d / "GSE96058-GPL11154_series_matrix.txt.gz", "GPL11154_HiSeq2000")
    df2 = parse_geo_series_matrix(d / "GSE96058-GPL18573_series_matrix.txt.gz", "GPL18573_NextSeq500")
    clin = pd.concat([df1, df2], ignore_index=True)

    ex_path = d / "GSE96058_gene_expression_3273_samples_and_136_replicates_transformed.csv.gz"
    nan_cells = 0
    total_cells = 0
    genes: set[str] = set()
    gene_rows = 0
    rows_gt50_nan = 0
    min_v = float("inf")
    max_v = float("-inf")
    with gzip.open(ex_path, "rt", encoding="utf-8", errors="replace", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        expr_cols = [h.strip() for h in header[1:]]
        for r in reader:
            if not r:
                continue
            gene_rows += 1
            g = r[0].strip()
            if g:
                genes.add(g)
            vals = r[1:]
            r_nan = 0
            for v in vals:
                total_cells += 1
                vs = v.strip()
                if vs in NULL_STRS:
                    nan_cells += 1
                    r_nan += 1
                else:
                    try:
                        fv = float(vs)
                        if np.isnan(fv):
                            nan_cells += 1
                            r_nan += 1
                        else:
                            if fv < min_v:
                                min_v = fv
                            if fv > max_v:
                                max_v = fv
                    except ValueError:
                        nan_cells += 1
                        r_nan += 1
            if vals and r_nan / len(vals) > 0.50:
                rows_gt50_nan += 1

    repl_cols = [c for c in expr_cols if c.endswith("repl")]
    base_expr_cols = [c for c in expr_cols if not c.endswith("repl")]
    repl_roots = {c[:-4] for c in repl_cols}
    clin_titles = set(clin["SAMPLE_TITLE"].dropna())
    expr_set = set(base_expr_cols)

    clin_summary = summarize_clinical(
        clin,
        ["age at diagnosis", "tumor size", "overall survival days"],
        ["PLATFORM", "lymph node group", "lymph node status", "nhg", "er status", "pgr status", "her2 status", "ki67 status", "pam50 subtype", "overall survival event", "endocrine treated", "chemo treated"],
    )

    patient_rows: list[dict[str, Any]] = []
    for _, row in clin.iterrows():
        t = str(row["SAMPLE_TITLE"]).strip()
        patient_rows.append({
            "DatasetID": "DS0003",
            "PATIENT_ID": t,
            "GEO_GSM": str(row["GEO_GSM"]).strip(),
            "PLATFORM": str(row["PLATFORM"]).strip(),
            "HasExprBase": t in expr_set,
            "HasTechnicalReplicateCol": t in repl_roots,
            "ReplicateColName": f"{t}repl" if t in repl_roots else "",
        })

    # Convert days to months summary for comparison
    os_days = pd.to_numeric(clean_series(clin["overall survival days"]), errors="coerce")
    os_months = os_days / 30.4375

    report = {
        "dataset_id": "DS0003",
        "gpl11154_rows": len(df1),
        "gpl18573_rows": len(df2),
        "total_series_matrix_rows": len(clin),
        "unique_sample_titles": int(clin["SAMPLE_TITLE"].nunique()),
        "unique_scanb_external_ids": int(clin["scan-b external id"].nunique()) if "scan-b external id" in clin.columns else None,
        "expr_total_cols": len(expr_cols),
        "expr_base_cols": len(base_expr_cols),
        "expr_replicate_cols": len(repl_cols),
        "overlap_clin_vs_base_expr": len(clin_titles & expr_set),
        "in_clin_only": len(clin_titles - expr_set),
        "in_base_expr_only": len(expr_set - clin_titles),
        "repl_roots_matching_clin": len(repl_roots & clin_titles),
        "expr_gene_rows": gene_rows,
        "expr_unique_genes": len(genes),
        "expr_nan_cells": nan_cells,
        "expr_nan_pct": round(100.0 * nan_cells / total_cells, 4) if total_cells else 0.0,
        "expr_rows_gt50pct_nan": rows_gt50_nan,
        "expr_min": None if min_v == float("inf") else round(min_v, 4),
        "expr_max": None if max_v == float("-inf") else round(max_v, 4),
        "os_months_median": round(float(os_months.median()), 2),
        "os_months_q25": round(float(os_months.quantile(0.25)), 2),
        "os_months_q75": round(float(os_months.quantile(0.75)), 2),
        "os_days_le_zero": int((os_days <= 0).sum()),
        "clinical_summary": clin_summary,
        "_genes_mrna": genes,
    }
    return report, patient_rows


def main() -> int:
    REPORT_ROOT.mkdir(parents=True, exist_ok=True)
    MANIFEST_ROOT.mkdir(parents=True, exist_ok=True)

    print("Running forensic EDA on DS0001 (METABRIC)...", flush=True)
    ds1, pat1 = audit_cbioportal_cohort(
        "DS0001",
        "DS0001_brca_metabric",
        "data_mrna_illumina_microarray_zscores_ref_diploid_samples.txt",
        "data_cna.txt",
        ["AGE_AT_DIAGNOSIS", "NPI", "LYMPH_NODES_EXAMINED_POSITIVE", "TUMOR_SIZE", "TMB_NONSYNONYMOUS", "RFS_MONTHS", "OS_MONTHS"],
        ["SEX", "COHORT", "TUMOR_STAGE", "GRADE", "CELLULARITY", "ER_STATUS", "ER_IHC", "PR_STATUS", "HER2_STATUS", "HER2_SNP6", "CLAUDIN_SUBTYPE", "THREEGENE", "INTCLUST", "CHEMOTHERAPY", "HORMONE_THERAPY", "RADIO_THERAPY", "BREAST_SURGERY", "INFERRED_MENOPAUSAL_STATE", "HISTOLOGICAL_SUBTYPE", "RFS_STATUS", "OS_STATUS", "VITAL_STATUS", "SAMPLE_TYPE"],
        ["AGE_AT_DIAGNOSIS", "NPI", "TUMOR_SIZE", "OS_MONTHS", "RFS_MONTHS", "INTCLUST", "CLAUDIN_SUBTYPE"],
    )
    # METABRIC competing-risk cross-tab (RFS_STATUS vs VITAL_STATUS / OS_STATUS)
    m1 = ds1["_merged_df"]
    rfs = clean_series(m1["RFS_STATUS"]).fillna("<MISSING>")
    vs = clean_series(m1["VITAL_STATUS"]).fillna("<MISSING>")
    os_s = clean_series(m1["OS_STATUS"]).fillna("<MISSING>")
    ct_rfs_vs = pd.crosstab(rfs, vs).to_dict()
    ct_rfs_os = pd.crosstab(rfs, os_s).to_dict()
    ds1["competing_risk_crosstab_rfs_vs_vital"] = {str(k): {str(k2): int(v2) for k2, v2 in v.items()} for k, v in ct_rfs_vs.items()}
    ds1["competing_risk_crosstab_rfs_vs_os"] = {str(k): {str(k2): int(v2) for k2, v2 in v.items()} for k, v in ct_rfs_os.items()}

    # Count complete-case Clinical + mRNA + CNA + RFS(T>0) in METABRIC
    has_rfs_valid = clean_series(m1["RFS_STATUS"]).notna() & (pd.to_numeric(clean_series(m1["RFS_MONTHS"]), errors="coerce") > 0)
    rfs_sids = set(clean_series(m1.loc[has_rfs_valid, "SAMPLE_ID"]).dropna())
    ds1["modality_intersections"]["rfs_valid_t_gt_0"] = len(rfs_sids)
    ds1["modality_intersections"]["complete_rfs_mrna_cna"] = len(rfs_sids & ds1["_samples_mrna"] & ds1["_samples_cna"])

    print("Running forensic EDA on DS0002 (TCGA-BRCA PanCancer 2018)...", flush=True)
    ds2, pat2 = audit_cbioportal_cohort(
        "DS0002",
        "DS0002_brca_tcga_pancan_2018",
        "data_mrna_seq_v2_rsem_zscores_ref_diploid_samples.txt",
        "data_cna.txt",
        ["AGE", "ANEUPLOIDY_SCORE", "TMB_NONSYNONYMOUS", "MSI_SCORE_MANTIS", "MSI_SENSOR_SCORE", "PFS_MONTHS", "DFS_MONTHS", "DSS_MONTHS", "OS_MONTHS"],
        ["SEX", "SUBTYPE", "AJCC_PATHOLOGIC_TUMOR_STAGE", "PATH_T_STAGE", "PATH_N_STAGE", "PATH_M_STAGE", "GRADE", "HISTORY_NEOADJUVANT_TRTYN", "RADIATION_THERAPY", "NEW_TUMOR_EVENT_AFTER_INITIAL_TREATMENT", "PFS_STATUS", "DFS_STATUS", "DSS_STATUS", "OS_STATUS", "SAMPLE_TYPE", "ONCOTREE_CODE"],
        ["AGE", "AJCC_PATHOLOGIC_TUMOR_STAGE", "OS_MONTHS", "PFS_MONTHS", "SUBTYPE", "TMB_NONSYNONYMOUS"],
    )
    m2 = ds2["_merged_df"]
    has_pfs_valid = clean_series(m2["PFS_STATUS"]).notna() & (pd.to_numeric(clean_series(m2["PFS_MONTHS"]), errors="coerce") > 0)
    has_dfs_valid = clean_series(m2["DFS_STATUS"]).notna() & (pd.to_numeric(clean_series(m2["DFS_MONTHS"]), errors="coerce") > 0)
    pfs_sids = set(clean_series(m2.loc[has_pfs_valid, "SAMPLE_ID"]).dropna())
    dfs_sids = set(clean_series(m2.loc[has_dfs_valid, "SAMPLE_ID"]).dropna())
    ds2["modality_intersections"]["pfs_valid_t_gt_0"] = len(pfs_sids)
    ds2["modality_intersections"]["complete_pfs_mrna_cna"] = len(pfs_sids & ds2["_samples_mrna"] & ds2["_samples_cna"])
    ds2["modality_intersections"]["dfs_valid_t_gt_0"] = len(dfs_sids)
    ds2["modality_intersections"]["complete_dfs_mrna_cna"] = len(dfs_sids & ds2["_samples_mrna"] & ds2["_samples_cna"])

    print("Running forensic EDA on DS0003 (SCAN-B GSE96058)...", flush=True)
    ds3, pat3 = audit_scanb("DS0003_scanb_gse96058")

    # Cross-cohort gene symbol overlaps
    g1_m = ds1["_genes_mrna"]
    g1_c = ds1["_genes_cna"]
    g2_m = ds2["_genes_mrna"]
    g2_c = ds2["_genes_cna"]
    g3_m = ds3["_genes_mrna"]

    cross = {
        "mrna_ds1_metabric": len(g1_m),
        "mrna_ds2_tcga": len(g2_m),
        "mrna_ds3_scanb": len(g3_m),
        "mrna_ds1_inter_ds2": len(g1_m & g2_m),
        "mrna_ds1_inter_ds3": len(g1_m & g3_m),
        "mrna_all3_inter": len(g1_m & g2_m & g3_m),
        "cna_ds1_metabric": len(g1_c),
        "cna_ds2_tcga": len(g2_c),
        "cna_ds1_inter_ds2": len(g1_c & g2_c),
        "ds1_mrna_inter_ds1_cna": len(g1_m & g1_c),
        "ds2_mrna_inter_ds2_cna": len(g2_m & g2_c),
    }

    # Write restricted patient manifests (*patients* is gitignored)
    for dsid, rows, cols in [
        ("DS0001", pat1, ["DatasetID", "PATIENT_ID", "SAMPLE_ID", "HasClinicalPatient", "HasClinicalSample", "HasMRNA", "HasCNA", "CompleteClinMRNACNA"]),
        ("DS0002", pat2, ["DatasetID", "PATIENT_ID", "SAMPLE_ID", "HasClinicalPatient", "HasClinicalSample", "HasMRNA", "HasCNA", "CompleteClinMRNACNA"]),
        ("DS0003", pat3, ["DatasetID", "PATIENT_ID", "GEO_GSM", "PLATFORM", "HasExprBase", "HasTechnicalReplicateCol", "ReplicateColName"]),
    ]:
        p = MANIFEST_ROOT / f"{dsid}_patients.csv"
        with p.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)

    for obj in (ds1, ds2, ds3):
        for k in list(obj.keys()):
            if k.startswith("_"):
                del obj[k]

    summary = {"DS0001": ds1, "DS0002": ds2, "DS0003": ds3, "cross_cohort_gene_overlaps": cross}
    out_json = REPORT_ROOT / "step013_eda_metrics.json"
    out_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"[OK] Saved aggregate EDA metrics to {out_json.relative_to(ROOT)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
