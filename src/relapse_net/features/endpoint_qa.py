"""Reverse-KM censoring QA, Aalen-Johansen CIF & FEATREL restricted exporter (STEP-017 / STEP-018)."""

from __future__ import annotations

import csv
import hashlib
from collections import defaultdict
from pathlib import Path
from typing import Iterable, Sequence

from .endpoint_builder import (
    build_metabric_endpoints,
    build_scanb_os_endpoints,
    build_tcga_endpoints,
)
from .feature_harmony import (
    compute_canonical_npi,
    ln_count_to_npi_stage,
    normalize_er_ihc,
    normalize_missing,
    normalize_nhg_grade,
    normalize_pam50,
    scanb_ln_group_to_npi_stage,
)
from .leakage_firewall import assert_valid_predictor_partition

ROOT = Path(__file__).resolve().parents[3]

DS0001_CLINICAL_PRIMARY = [
    "AGE_AT_DIAGNOSIS",
    "TUMOR_SIZE",
    "LYMPH_NODES_EXAMINED_POSITIVE",
    "NPI",
    "GRADE",
    "TUMOR_STAGE",
    "CELLULARITY",
    "INFERRED_MENOPAUSAL_STATE",
    "LATERALITY",
    "HISTOLOGICAL_SUBTYPE",
    "ONCOTREE_CODE",
]
DS0001_STRUCT_MOL = [
    "ER_STATUS",
    "ER_IHC",
    "PR_STATUS",
    "HER2_STATUS",
    "HER2_SNP6",
    "THREEGENE",
    "CLAUDIN_SUBTYPE",
    "INTCLUST",
    "TMB_NONSYNONYMOUS",
]
DS0002_CLINICAL_PRIMARY = [
    "AGE",
    "AJCC_PATHOLOGIC_TUMOR_STAGE",
    "PATH_T_STAGE",
    "PATH_N_STAGE",
    "PATH_M_STAGE",
    "ONCOTREE_CODE",
    "ICD_10",
]
DS0002_STRUCT_MOL = [
    "SUBTYPE",
    "TMB_NONSYNONYMOUS",
    "ANEUPLOIDY_SCORE",
    "TBL_SCORE",
    "MSI_SCORE_MANTIS",
    "MSI_SENSOR_SCORE",
]
DS0003_CLINICAL_PRIMARY = [
    "age at diagnosis",
    "tumor size",
    "lymph node group",
    "lymph node status",
    "nhg",
]
DS0003_STRUCT_MOL = [
    "er status",
    "pgr status",
    "her2 status",
    "ki67 status",
    "pam50 subtype",
]


def reverse_km_quantiles(
    durations: Sequence[float],
    events: Sequence[int],
) -> tuple[float | None, float | None, float | None]:
    """Compute exact Reverse Kaplan-Meier follow-up quartiles (Q25, Median, Q75)."""
    at_risk = len(durations)
    by_t: dict[float, list[int]] = defaultdict(lambda: [0, 0])
    for t, e in zip(durations, events):
        if e == 0:
            by_t[t][0] += 1
        else:
            by_t[t][1] += 1
    s = 1.0
    q25 = med = q75 = None
    for t in sorted(by_t):
        d_cens, d_real = by_t[t]
        if at_risk > 0 and d_cens > 0:
            s *= 1.0 - d_cens / at_risk
        if q25 is None and s <= 0.75:
            q25 = t
        if med is None and s <= 0.50:
            med = t
        if q75 is None and s <= 0.25:
            q75 = t
        at_risk -= d_cens + d_real
    return q25, med, q75


def km_cumulative_incidence(
    durations: Sequence[float],
    events: Sequence[int],
    horizons: Iterable[float] = (36.0, 60.0, 120.0),
) -> dict[int, float]:
    """Compute standard single-event Kaplan-Meier cumulative incidence 1 - S(t)."""
    at_risk = len(durations)
    by_t: dict[float, list[int]] = defaultdict(lambda: [0, 0])
    for t, e in zip(durations, events):
        if e == 1:
            by_t[t][0] += 1
        else:
            by_t[t][1] += 1
    s = 1.0
    out: dict[int, float] = {}
    times = sorted(by_t)
    idx = 0
    for h in sorted(horizons):
        while idx < len(times) and times[idx] <= h:
            d, c = by_t[times[idx]]
            if at_risk > 0 and d > 0:
                s *= 1.0 - d / at_risk
            at_risk -= d + c
            idx += 1
        out[int(h)] = round(1.0 - s, 4)
    return out


def aalen_johansen_cif(
    durations: Sequence[float],
    competing_events: Sequence[int],
    horizons: Iterable[float] = (36.0, 60.0, 120.0),
) -> dict[int, tuple[float, float]]:
    """Compute non-parametric Aalen-Johansen CIF for Event 1 (relapse) vs Event 2 (competing death)."""
    at_risk = len(durations)
    by_t: dict[float, list[int]] = defaultdict(lambda: [0, 0, 0])
    for t, k in zip(durations, competing_events):
        by_t[t][k] += 1
    s_overall = 1.0
    cif1 = 0.0
    cif2 = 0.0
    out: dict[int, tuple[float, float]] = {}
    times = sorted(by_t)
    idx = 0
    for h in sorted(horizons):
        while idx < len(times) and times[idx] <= h:
            c0, e1, e2 = by_t[times[idx]]
            if at_risk > 0:
                cif1 += s_overall * (e1 / at_risk)
                cif2 += s_overall * (e2 / at_risk)
                s_overall *= 1.0 - (e1 + e2) / at_risk
            at_risk -= c0 + e1 + e2
            idx += 1
        out[int(h)] = (round(cif1, 4), round(cif2, 4))
    return out


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def export_restricted_featrel_manifests(root: Path = ROOT) -> dict[str, dict[str, str | int]]:
    """Verify leakage firewall, reconcile all cohorts, and write restricted manifests under .gitignore."""
    fw_csv = root / "04_Features_Endpoints/leakage_firewall.csv"
    assert_valid_predictor_partition(DS0001_CLINICAL_PRIMARY, DS0001_STRUCT_MOL, dataset_id="DS0001", firewall_csv=fw_csv)
    assert_valid_predictor_partition(DS0002_CLINICAL_PRIMARY, DS0002_STRUCT_MOL, dataset_id="DS0002", firewall_csv=fw_csv)
    assert_valid_predictor_partition(DS0003_CLINICAL_PRIMARY, DS0003_STRUCT_MOL, dataset_id="DS0003", firewall_csv=fw_csv)

    out_dir = root / "04_Features_Endpoints/restricted"
    out_dir.mkdir(parents=True, exist_ok=True)

    raw_dir = root / "03_Datasets/raw"

    # --- DS0001 METABRIC ---
    ds1_dir = raw_dir / "DS0001_brca_metabric"
    with (ds1_dir / "data_mrna_illumina_microarray_zscores_ref_diploid_samples.txt").open(encoding="utf-8") as f:
        m1_ids = set(f.readline().rstrip("\n").split("\t")[2:])
    with (ds1_dir / "data_cna.txt").open(encoding="utf-8") as f:
        c1_ids = set(f.readline().rstrip("\n").split("\t")[2:])
    ds1_omics_ids = m1_ids & c1_ids
    res1 = build_metabric_endpoints(
        ds1_dir / "data_clinical_patient.txt",
        eligible_ids=ds1_omics_ids,
        clinical_sample_path=ds1_dir / "data_clinical_sample.txt",
        zero_time_policy="exclude_primary",
    )
    with (ds1_dir / "data_clinical_patient.txt").open(encoding="utf-8") as f:
        p1 = {r["PATIENT_ID"]: r for r in csv.DictReader((l for l in f if not l.startswith("#")), delimiter="\t")}
    with (ds1_dir / "data_clinical_sample.txt").open(encoding="utf-8") as f:
        s1 = {r["PATIENT_ID"]: r for r in csv.DictReader((l for l in f if not l.startswith("#")), delimiter="\t")}

    ds1_out = out_dir / "FEATREL0001_DS0001_endpoints_cleaned.csv"
    with ds1_out.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["PATIENT_ID", "T_RFS_MONTHS", "E_RFS", "K_COMPETING", "PAM50_NORM", "ER_IHC_NORM", "GRADE_NORM", "NPI_RAW", "NPI_CANONICAL", "STAGE_RAW"])
        for rec in res1.records:
            pr, sr = p1[rec.patient_id], s1[rec.patient_id]
            sz = normalize_missing(sr.get("TUMOR_SIZE"))
            ln = normalize_missing(pr.get("LYMPH_NODES_EXAMINED_POSITIVE"))
            gr = normalize_nhg_grade(sr.get("GRADE"))
            npi_can = compute_canonical_npi(
                float(sz) if sz is not None else None,
                ln_count_to_npi_stage(float(ln)) if ln is not None else None,
                gr,
            )
            w.writerow([
                rec.patient_id, f"{rec.duration_months:.6f}", rec.event, rec.competing_event,
                normalize_pam50(pr.get("CLAUDIN_SUBTYPE")) or "",
                normalize_er_ihc(pr.get("ER_IHC")) or "",
                gr if gr is not None else "",
                normalize_missing(pr.get("NPI")) or "",
                f"{npi_can:.4f}" if npi_can is not None else "",
                normalize_missing(sr.get("TUMOR_STAGE")) or "",
            ])

    # --- DS0002 TCGA Option A (1016) + sensitivity flag ---
    ds2_dir = raw_dir / "DS0002_brca_tcga_pancan_2018"
    with (ds2_dir / "data_mrna_seq_v2_rsem_zscores_ref_diploid_samples.txt").open(encoding="utf-8") as f:
        m2_ids = {x[:12] for x in f.readline().rstrip("\n").split("\t")[2:]}
    with (ds2_dir / "data_cna.txt").open(encoding="utf-8") as f:
        c2_ids = {x[:12] for x in f.readline().rstrip("\n").split("\t")[2:]}
    res2_a = build_tcga_endpoints(ds2_dir / "data_clinical_patient.txt", eligible_ids=m2_ids & c2_ids, endpoint="PFS", cohort_mode="option_a_clean")
    res2_f = build_tcga_endpoints(ds2_dir / "data_clinical_patient.txt", eligible_ids=m2_ids & c2_ids, endpoint="PFS", cohort_mode="full_sensitivity")
    opt_a_ids = {r.patient_id for r in res2_a.records}
    ds2_out = out_dir / "FEATREL0002_DS0002_endpoints_cleaned.csv"
    with ds2_out.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["PATIENT_ID", "T_PFS_MONTHS", "E_PFS", "K_COMPETING", "PAM50_NORM", "IN_UD04_OPTION_A_1016"])
        for rec in res2_f.records:
            w.writerow([
                rec.patient_id, f"{rec.duration_months:.6f}", rec.event, rec.competing_event,
                normalize_pam50(rec.subtype) or "", 1 if rec.patient_id in opt_a_ids else 0,
            ])

    # --- DS0003 SCAN-B 3273 ---
    ds3_dir = raw_dir / "DS0003_scanb_gse96058"
    res3 = build_scanb_os_endpoints([
        ds3_dir / "GSE96058-GPL11154_series_matrix.txt.gz",
        ds3_dir / "GSE96058-GPL18573_series_matrix.txt.gz",
    ])
    ds3_out = out_dir / "FEATREL0003_DS0003_endpoints_cleaned.csv"
    with ds3_out.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["SAMPLE_TITLE", "T_OS_MONTHS", "E_OS", "PAM50_NORM"])
        for rec in res3.records:
            w.writerow([rec.patient_id, f"{rec.duration_months:.6f}", rec.event, normalize_pam50(rec.subtype) or ""])

    return {
        "FEATREL0001": {"dataset": "DS0001", "n": res1.retained_count, "path": str(ds1_out.relative_to(root).as_posix()), "sha256": sha256_file(ds1_out)},
        "FEATREL0002": {"dataset": "DS0002", "n": res2_a.retained_count, "path": str(ds2_out.relative_to(root).as_posix()), "sha256": sha256_file(ds2_out)},
        "FEATREL0003": {"dataset": "DS0003", "n": res3.retained_count, "path": str(ds3_out.relative_to(root).as_posix()), "sha256": sha256_file(ds3_out)},
    }


if __name__ == "__main__":
    summary = export_restricted_featrel_manifests()
    for fid, info in summary.items():
        print(f"{fid} ({info['dataset']}, n={info['n']}): {info['path']} SHA256={info['sha256']}")
