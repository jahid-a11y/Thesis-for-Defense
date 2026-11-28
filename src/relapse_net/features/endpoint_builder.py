"""Deterministic survival, competing-risk & horizon-binary endpoint builder (STEP-015 / G05).

Guarantees zero silent T<=0 coercion, enforces T_RFS <= T_OS audits, reconciles exact
raw = retained + excluded counts, and prevents naive all-time binary label leakage.
"""

from __future__ import annotations

import csv
import gzip
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

DAYS_PER_MONTH = 30.4375


@dataclass(frozen=True)
class PatientEndpointRecord:
    patient_id: str
    dataset_id: str
    duration_months: float
    event: int  # 1 = primary relapse/progression/OS event, 0 = right-censored (cause-specific)
    competing_event: int  # 0 = censored alive, 1 = primary relapse/prog, 2 = death without relapse/prog
    subtype: str | None = None
    stage: str | None = None


@dataclass(frozen=True)
class EndpointCohortResult:
    dataset_id: str
    endpoint_name: str
    raw_input_count: int
    retained_count: int
    excluded_counts: dict[str, int]
    invariant_t_rel_gt_t_os_count: int
    records: tuple[PatientEndpointRecord, ...]

    def assert_reconciled(self) -> None:
        total_excl = sum(self.excluded_counts.values())
        if self.retained_count + total_excl != self.raw_input_count:
            raise AssertionError(
                f"{self.dataset_id}: raw ({self.raw_input_count}) != retained ({self.retained_count}) + excluded ({total_excl})"
            )


def _is_missing(val: str | None) -> bool:
    return val is None or val.strip() in ("", "NA", "[Not Available]", "na", "null")


def build_metabric_endpoints(
    clinical_patient_path: Path,
    eligible_ids: set[str] | None = None,
    clinical_sample_path: Path | None = None,
    *,
    zero_time_policy: Literal["exclude_primary", "epsilon_sensitivity"] = "exclude_primary",
    epsilon_months: float = 0.01,
    exclude_stage4: bool = False,
) -> EndpointCohortResult:
    """Build primary METABRIC RFS + competing-risk endpoints with full reconciliation."""
    with clinical_patient_path.open("r", encoding="utf-8") as f:
        p_rows = {
            r["PATIENT_ID"].strip(): r
            for r in csv.DictReader((l for l in f if not l.startswith("#")), delimiter="\t")
        }

    s_rows: dict[str, dict[str, str]] = {}
    if clinical_sample_path is not None:
        with clinical_sample_path.open("r", encoding="utf-8") as f:
            s_rows = {
                r["PATIENT_ID"].strip(): r
                for r in csv.DictReader((l for l in f if not l.startswith("#")), delimiter="\t")
            }

    target_ids = sorted(p_rows.keys() & eligible_ids) if eligible_ids is not None else sorted(p_rows.keys())
    excluded: dict[str, int] = {
        "missing_rfs_status": 0,
        "missing_rfs_months": 0,
        "zero_or_neg_rfs_alive": 0,
        "zero_or_neg_rfs_recurred": 0,
        "stage_4_excluded": 0,
    }
    records: list[PatientEndpointRecord] = []
    t_rfs_gt_t_os = 0

    for pid in target_ids:
        row = p_rows[pid]
        stage = s_rows.get(pid, {}).get("TUMOR_STAGE", "").strip()
        rfs_st = row.get("RFS_STATUS", "").strip()
        rfs_mo_raw = row.get("RFS_MONTHS", "").strip()
        os_mo_raw = row.get("OS_MONTHS", "").strip()
        vital = row.get("VITAL_STATUS", "").strip()

        if _is_missing(rfs_st):
            excluded["missing_rfs_status"] += 1
            continue
        if _is_missing(rfs_mo_raw):
            excluded["missing_rfs_months"] += 1
            continue

        rfs_mo = float(rfs_mo_raw)
        is_recurred = rfs_st.startswith("1")

        if not _is_missing(os_mo_raw):
            os_mo = float(os_mo_raw)
            if rfs_mo - os_mo > 1e-6:
                t_rfs_gt_t_os += 1

        if rfs_mo <= 0.0:
            if not is_recurred:
                excluded["zero_or_neg_rfs_alive"] += 1
                continue
            if zero_time_policy == "exclude_primary":
                excluded["zero_or_neg_rfs_recurred"] += 1
                continue
            rfs_mo = epsilon_months

        if exclude_stage4 and stage == "4":
            excluded["stage_4_excluded"] += 1
            continue

        if is_recurred:
            comp_k = 1
        elif vital == "Died of Other Causes":
            comp_k = 2
        else:
            comp_k = 0

        records.append(
            PatientEndpointRecord(
                patient_id=pid,
                dataset_id="DS0001",
                duration_months=rfs_mo,
                event=1 if is_recurred else 0,
                competing_event=comp_k,
                subtype=row.get("CLAUDIN_SUBTYPE", "").strip() or None,
                stage=stage or None,
            )
        )

    res = EndpointCohortResult(
        dataset_id="DS0001",
        endpoint_name="RFS",
        raw_input_count=len(target_ids),
        retained_count=len(records),
        excluded_counts=excluded,
        invariant_t_rel_gt_t_os_count=t_rfs_gt_t_os,
        records=tuple(records),
    )
    res.assert_reconciled()
    return res


def build_tcga_endpoints(
    clinical_patient_path: Path,
    eligible_ids: set[str] | None = None,
    *,
    endpoint: Literal["PFS", "DFS"] = "PFS",
    cohort_mode: Literal["option_a_clean", "full_sensitivity"] = "option_a_clean",
) -> EndpointCohortResult:
    """Build external TCGA PanCan 2018 PFS/DFS endpoints enforcing UD04 Option A vs sensitivity."""
    with clinical_patient_path.open("r", encoding="utf-8") as f:
        p_rows = {
            r["PATIENT_ID"].strip(): r
            for r in csv.DictReader((l for l in f if not l.startswith("#")), delimiter="\t")
        }

    st_col = f"{endpoint}_STATUS"
    mo_col = f"{endpoint}_MONTHS"
    target_ids = sorted(p_rows.keys() & eligible_ids) if eligible_ids is not None else sorted(p_rows.keys())
    excluded: dict[str, int] = {
        "missing_endpoint_status_or_months": 0,
        "non_positive_duration": 0,
        "ud04_option_a_filtered_m1_male_neoadj": 0,
    }
    records: list[PatientEndpointRecord] = []
    t_rel_gt_t_os = 0

    for pid in target_ids:
        row = p_rows[pid]
        st_raw = row.get(st_col, "").strip()
        mo_raw = row.get(mo_col, "").strip()
        if _is_missing(st_raw) or _is_missing(mo_raw):
            excluded["missing_endpoint_status_or_months"] += 1
            continue

        mo_val = float(mo_raw)
        if mo_val <= 0.0:
            excluded["non_positive_duration"] += 1
            continue

        if cohort_mode == "option_a_clean":
            stage = row.get("AJCC_PATHOLOGIC_TUMOR_STAGE", "").strip()
            m_stage = row.get("PATH_M_STAGE", "").strip()
            sex = row.get("SEX", "").strip()
            neo = row.get("HISTORY_NEOADJUVANT_TRTYN", "").strip()
            if "STAGE IV" in stage or m_stage == "M1" or sex == "Male" or neo == "Yes":
                excluded["ud04_option_a_filtered_m1_male_neoadj"] += 1
                continue

        os_mo_raw = row.get("OS_MONTHS", "").strip()
        os_st_raw = row.get("OS_STATUS", "").strip()
        if not _is_missing(os_mo_raw) and mo_val - float(os_mo_raw) > 1e-6:
            t_rel_gt_t_os += 1

        ev = 1 if st_raw.startswith("1") else 0
        if ev == 1:
            comp_k = 1
        elif os_st_raw.startswith("1"):
            comp_k = 2
        else:
            comp_k = 0

        records.append(
            PatientEndpointRecord(
                patient_id=pid,
                dataset_id="DS0002",
                duration_months=mo_val,
                event=ev,
                competing_event=comp_k,
                subtype=row.get("SUBTYPE", "").strip() or None,
                stage=row.get("AJCC_PATHOLOGIC_TUMOR_STAGE", "").strip() or None,
            )
        )

    res = EndpointCohortResult(
        dataset_id="DS0002",
        endpoint_name=endpoint,
        raw_input_count=len(target_ids),
        retained_count=len(records),
        excluded_counts=excluded,
        invariant_t_rel_gt_t_os_count=t_rel_gt_t_os,
        records=tuple(records),
    )
    res.assert_reconciled()
    return res


def _parse_geo_series_matrix(gz_path: Path) -> list[dict[str, str]]:
    titles: list[str] = []
    gsms: list[str] = []
    chars: dict[str, list[str]] = {}
    with gzip.open(gz_path, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("!Sample_geo_accession"):
                gsms = [x.strip('"') for x in line.rstrip("\r\n").split("\t")[1:]]
            elif line.startswith("!Sample_title"):
                titles = [x.strip('"') for x in line.rstrip("\r\n").split("\t")[1:]]
            elif line.startswith("!Sample_characteristics_ch1"):
                parts = [x.strip('"') for x in line.rstrip("\r\n").split("\t")[1:]]
                key = parts[0].split(":", 1)[0].strip() if parts else ""
                chars[key] = [p.split(":", 1)[1].strip() if ":" in p else p for p in parts]
    rows: list[dict[str, str]] = []
    for idx, title in enumerate(titles):
        rec = {"SAMPLE_TITLE": title, "GEO_GSM": gsms[idx]}
        for k, vals in chars.items():
            rec[k] = vals[idx]
        rows.append(rec)
    return rows


def build_scanb_os_endpoints(series_matrix_paths: list[Path]) -> EndpointCohortResult:
    """Build deduplicated SCAN-B OS external validation endpoints removing all *repl technical replicates."""
    all_rows: list[dict[str, str]] = []
    for p in series_matrix_paths:
        all_rows.extend(_parse_geo_series_matrix(p))

    excluded: dict[str, int] = {
        "technical_replicate_repl_suffix": 0,
        "missing_or_nonpositive_os_days": 0,
    }
    records: list[PatientEndpointRecord] = []
    for r in all_rows:
        title = r["SAMPLE_TITLE"].strip()
        if title.endswith("repl"):
            excluded["technical_replicate_repl_suffix"] += 1
            continue
        days_raw = r.get("overall survival days", "").strip()
        ev_raw = r.get("overall survival event", "").strip()
        if _is_missing(days_raw) or _is_missing(ev_raw) or float(days_raw) <= 0.0:
            excluded["missing_or_nonpositive_os_days"] += 1
            continue
        ev = int(ev_raw)
        records.append(
            PatientEndpointRecord(
                patient_id=title,
                dataset_id="DS0003",
                duration_months=float(days_raw) / DAYS_PER_MONTH,
                event=ev,
                competing_event=ev,
                subtype=r.get("pam50 subtype", "").strip() or None,
            )
        )

    res = EndpointCohortResult(
        dataset_id="DS0003",
        endpoint_name="OS_EXTERNAL_ONLY",
        raw_input_count=len(all_rows),
        retained_count=len(records),
        excluded_counts=excluded,
        invariant_t_rel_gt_t_os_count=0,
        records=tuple(records),
    )
    res.assert_reconciled()
    return res


def horizon_binary_status(
    duration_months: float,
    event: int,
    horizon_months: float,
    competing_event: int = 0,
    *,
    competing_policy: Literal["censor", "exclude", "zero"] = "censor",
) -> Literal[0, 1] | None:
    """Map (T, E) at fixed horizon t* without silent censored-before-t* negative mislabeling.

    Returns:
        1 if relapse occurred by horizon t* (T <= t* and E == 1).
        0 if patient is known event-free past horizon t* (or competing_policy == 'zero').
        None if censored alive (or excluded competing death) prior to t* — MUST be masked or
        weighted via IPCW rather than treated as outcome 0.
    """
    if duration_months <= 0.0:
        raise ValueError(f"Survival duration must be strictly > 0, got {duration_months}")
    if event == 1 and duration_months <= horizon_months:
        return 1
    if duration_months >= horizon_months:
        return 0
    # Exited relapse-free strictly before horizon_months
    if competing_event == 2:
        if competing_policy == "zero":
            return 0
        return None
    return None
