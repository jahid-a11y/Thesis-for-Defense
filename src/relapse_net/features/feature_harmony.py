"""Deterministic biological coherence, string/unit harmonization & plausibility checks (STEP-016).

Strictly per-record and zero-outcome-peeking: never touches RFS, OS, PFS, DFS, DSS, or VITAL_STATUS.
"""

from __future__ import annotations

import csv
import gzip
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

MISSING_SENTINELS = frozenset({"", "NA", "na", "N/A", "?", "null", "NULL", "[Not Available]", "[Unknown]"})

CANONICAL_PAM50_MAP = {
    "luma": "LumA",
    "brca_luma": "LumA",
    "lumb": "LumB",
    "brca_lumb": "LumB",
    "her2": "Her2",
    "brca_her2": "Her2",
    "basal": "Basal",
    "brca_basal": "Basal",
    "normal": "Normal",
    "brca_normal": "Normal",
    "claudin-low": "claudin-low",
    "nc": "NC",
}


def normalize_missing(value: str | None) -> str | None:
    """Convert missing sentinels cleanly to None without cross-patient statistics."""
    if value is None:
        return None
    cleaned = value.strip()
    return None if cleaned in MISSING_SENTINELS else cleaned


def normalize_er_ihc(value: str | None) -> str | None:
    """Fix METABRIC literal typo 'Positve' -> 'Positive' deterministically."""
    val = normalize_missing(value)
    if val is None:
        return None
    low = val.lower()
    if low in ("positve", "positive", "1", "pos"):
        return "Positive"
    if low in ("negative", "0", "neg"):
        return "Negative"
    return val


def normalize_binary_receptor(value: str | None) -> str | None:
    """Harmonize ER/PR/HER2 calls ('1'/'Positive', '0'/'Negative')."""
    return normalize_er_ihc(value)


def normalize_pam50(value: str | None) -> str | None:
    """Strip TCGA 'BRCA_' prefix and normalize PAM50/Claudin labels."""
    val = normalize_missing(value)
    if val is None:
        return None
    return CANONICAL_PAM50_MAP.get(val.lower(), val)


def normalize_nhg_grade(value: str | None) -> int | None:
    """Map METABRIC GRADE ('1'|'2'|'3') or SCAN-B nhg ('G1'|'G2'|'G3') -> int in {1, 2, 3}."""
    val = normalize_missing(value)
    if val is None:
        return None
    cleaned = val.upper().lstrip("G")
    grade = int(float(cleaned))
    if grade not in (1, 2, 3):
        raise ValueError(f"Invalid histologic grade outside {{1,2,3}}: {value!r}")
    return grade


def ln_count_to_npi_stage(pos_nodes: float) -> int:
    """Map examined positive lymph nodes count to NPI nodal stage score in {1, 2, 3}."""
    if pos_nodes < 0:
        raise ValueError(f"Positive lymph node count cannot be negative: {pos_nodes}")
    if pos_nodes == 0:
        return 1
    if pos_nodes <= 3:
        return 2
    return 3


def scanb_ln_group_to_npi_stage(ln_group: str | None) -> int | None:
    """Map SCAN-B lymph node group (grouping SubMicroMet w/ NodeNegative) to NPI score {1, 2, 3}."""
    val = normalize_missing(ln_group)
    if val is None:
        return None
    mapping = {
        "NodeNegative": 1,
        "SubMicroMet": 1,
        "1to3": 2,
        "4toX": 3,
    }
    if val not in mapping:
        raise ValueError(f"Unexpected SCAN-B lymph node group: {ln_group!r}")
    return mapping[val]


def compute_canonical_npi(tumor_size_mm: float | None, ln_stage_score: int | None, grade: int | None) -> float | None:
    """Compute textbook Nottingham Prognostic Index: 0.2 * size(cm) + ln_stage(1..3) + grade(1..3)."""
    if tumor_size_mm is None or ln_stage_score is None or grade is None:
        return None
    if tumor_size_mm <= 0:
        return None
    return 0.2 * (tumor_size_mm / 10.0) + float(ln_stage_score) + float(grade)


@dataclass(frozen=True)
class BoundsFlags:
    age_out_of_range: int
    tumor_size_nonpositive: int
    ln_negative: int


def audit_clinical_bounds(rows: list[Mapping[str, str | None]], age_col: str, size_col: str, ln_col: str | None = None) -> BoundsFlags:
    """Audit biological plausibility bounds without altering raw rows."""
    age_bad = 0
    size_bad = 0
    ln_bad = 0
    for row in rows:
        age_s = normalize_missing(row.get(age_col))
        if age_s is not None and not (18.0 <= float(age_s) <= 105.0):
            age_bad += 1
        sz_s = normalize_missing(row.get(size_col))
        if sz_s is not None and float(sz_s) <= 0.0:
            size_bad += 1
        if ln_col is not None:
            ln_s = normalize_missing(row.get(ln_col))
            if ln_s is not None and float(ln_s) < 0.0:
                ln_bad += 1
    return BoundsFlags(age_out_of_range=age_bad, tumor_size_nonpositive=size_bad, ln_negative=ln_bad)


@dataclass(frozen=True)
class MetabricCoherenceReport:
    npi_tested: int
    npi_match_cbio_002_mm: int
    npi_match_std_020_mm: int
    npi_other_discrepancy: int
    er_both_valid: int
    er_concordant: int
    bounds: BoundsFlags


def audit_metabric_coherence(patient_path: Path, sample_path: Path) -> MetabricCoherenceReport:
    """Run deterministic biological coherence checks on METABRIC clinical covariates (zero outcomes read)."""
    with patient_path.open("r", encoding="utf-8") as f:
        p_rows = {r["PATIENT_ID"]: r for r in csv.DictReader((l for l in f if not l.startswith("#")), delimiter="\t")}
    with sample_path.open("r", encoding="utf-8") as f:
        s_rows = {r["PATIENT_ID"]: r for r in csv.DictReader((l for l in f if not l.startswith("#")), delimiter="\t")}

    merged: list[dict[str, str]] = []
    npi_tested = 0
    match_002 = 0
    match_020 = 0
    other_bad = 0
    er_valid = 0
    er_conc = 0

    for pid, pr in p_rows.items():
        row = dict(pr)
        row.update(s_rows[pid])
        merged.append(row)

        npi_s = normalize_missing(row.get("NPI"))
        sz_s = normalize_missing(row.get("TUMOR_SIZE"))
        ln_s = normalize_missing(row.get("LYMPH_NODES_EXAMINED_POSITIVE"))
        gr_s = normalize_missing(row.get("GRADE"))
        if all(x is not None for x in (npi_s, sz_s, ln_s, gr_s)):
            npi = float(npi_s)  # type: ignore[arg-type]
            sz_mm = float(sz_s)  # type: ignore[arg-type]
            ln = float(ln_s)  # type: ignore[arg-type]
            gr = normalize_nhg_grade(gr_s)
            assert gr is not None
            ln_score = ln_count_to_npi_stage(ln)
            calc_002 = 0.002 * sz_mm + ln_score + gr
            calc_020 = 0.02 * sz_mm + ln_score + gr
            npi_tested += 1
            if abs(npi - calc_002) <= 0.011:
                match_002 += 1
            elif abs(npi - calc_020) <= 0.011:
                match_020 += 1
            else:
                other_bad += 1

        er_st = normalize_binary_receptor(row.get("ER_STATUS"))
        er_ihc = normalize_er_ihc(row.get("ER_IHC"))
        if er_st is not None and er_ihc is not None:
            er_valid += 1
            if er_st == er_ihc:
                er_conc += 1

    bounds = audit_clinical_bounds(
        merged,
        age_col="AGE_AT_DIAGNOSIS",
        size_col="TUMOR_SIZE",
        ln_col="LYMPH_NODES_EXAMINED_POSITIVE",
    )
    return MetabricCoherenceReport(
        npi_tested=npi_tested,
        npi_match_cbio_002_mm=match_002,
        npi_match_std_020_mm=match_020,
        npi_other_discrepancy=other_bad,
        er_both_valid=er_valid,
        er_concordant=er_conc,
        bounds=bounds,
    )


def audit_scanb_coherence(series_paths: list[Path]) -> tuple[int, int, BoundsFlags]:
    """Audit deduplicated SCAN-B LN-hierarchy concordance & physical bounds (zero OS read)."""
    rows: list[dict[str, str]] = []
    for p in series_paths:
        with gzip.open(p, "rt", encoding="utf-8", errors="replace") as f:
            titles: list[str] = []
            chars: dict[str, list[str]] = {}
            for line in f:
                if line.startswith("!Sample_title"):
                    titles = [x.strip('"') for x in line.rstrip("\r\n").split("\t")[1:]]
                elif line.startswith("!Sample_characteristics_ch1"):
                    parts = [x.strip('"') for x in line.rstrip("\r\n").split("\t")[1:]]
                    k = parts[0].split(":", 1)[0].strip() if parts else ""
                    chars[k] = [x.split(":", 1)[1].strip() if ":" in x else x for x in parts]
        for idx, t in enumerate(titles):
            if not t.endswith("repl"):
                rows.append({k: v[idx] for k, v in chars.items()})

    ln_discord = 0
    for r in rows:
        st = normalize_missing(r.get("lymph node status"))
        grp = normalize_missing(r.get("lymph node group"))
        if st is None and grp is None:
            continue
        expected_st = "NodeNegative" if grp in ("NodeNegative", "SubMicroMet") else "NodePositive"
        if st != expected_st:
            ln_discord += 1

    bounds = audit_clinical_bounds(rows, age_col="age at diagnosis", size_col="tumor size", ln_col=None)
    return len(rows), ln_discord, bounds
