"""Deterministic patient/duplicate-grouped multi-way stratified splitter (STEP-020 / UD07 / G07).

Satisfies OS §4.5 & §14.3:
- Connected-component grouping across PatientID, SampleID, and identical clinical feature keys.
- Fixed seed (no outcome/score tuning) 70/15/15 joint stratification across
  CompetingEvent/Event x FollowUpQuartile x PAM50 (with rare-stratum coarsening).
- Zero group/patient overlap programmatic assertions + Test lockbox SHA-256 custody hash.
"""

from __future__ import annotations

import csv
import hashlib
import os
import random
import stat
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Mapping, Sequence

import numpy as np

from src.relapse_net.features.endpoint_qa import reverse_km_quantiles, sha256_file
from src.relapse_net.features.feature_harmony import normalize_missing, normalize_pam50

ROOT = Path(__file__).resolve().parents[3]


class UnionFind:
    """Disjoint-set structure for connected-component patient/duplicate grouping."""

    def __init__(self, items: Iterable[str]) -> None:
        self.parent: dict[str, str] = {x: x for x in items}

    def find(self, x: str) -> str:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: str, b: str) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            # Canonical deterministic representative (lexicographically smaller)
            if ra < rb:
                self.parent[rb] = ra
            else:
                self.parent[ra] = rb


@dataclass(frozen=True)
class SplitRecord:
    patient_id: str
    sample_id: str
    clinical_signature: str
    duration_months: float
    event: int
    competing_event: int
    pam50: str
    stage: str
    age: float | None
    npi_canonical: float | None


@dataclass(frozen=True)
class PartitionStats:
    partition: str
    n_patients: int
    n_components: int
    share_pct: float
    relapse_events: int
    relapse_rate_pct: float
    competing_deaths: int
    competing_rate_pct: float
    alive_censored: int
    rev_km_q25: float | None
    rev_km_median: float | None
    rev_km_q75: float | None
    pam50_counts: dict[str, int]
    median_age: float | None
    median_npi_canonical: float | None


@dataclass(frozen=True)
class SplitSummary:
    split_id: str
    seed: int
    ratios: tuple[float, float, float]
    total_patients: int
    total_components: int
    duplicate_multi_member_components: int
    source_hash: str
    manifest_sha256: str
    test_lockbox_sha256: str
    partition_stats: dict[str, PartitionStats]


def build_metabric_split_records(
    featrel_endpoints_csv: Path,
    raw_patient_txt: Path,
    raw_sample_txt: Path,
) -> tuple[list[SplitRecord], str]:
    """Load FEATREL0001 cleaned targets + baseline metadata (zero model scores)."""
    source_hash = sha256_file(featrel_endpoints_csv)
    with raw_patient_txt.open("r", encoding="utf-8") as f:
        p_rows = {r["PATIENT_ID"].strip(): r for r in csv.DictReader((l for l in f if not l.startswith("#")), delimiter="\t")}
    with raw_sample_txt.open("r", encoding="utf-8") as f:
        s_rows = {r["PATIENT_ID"].strip(): r for r in csv.DictReader((l for l in f if not l.startswith("#")), delimiter="\t")}

    records: list[SplitRecord] = []
    with featrel_endpoints_csv.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            pid = row["PATIENT_ID"].strip()
            pr, sr = p_rows[pid], s_rows[pid]
            sig_parts = [
                normalize_missing(pr.get("AGE_AT_DIAGNOSIS")) or "",
                normalize_missing(sr.get("TUMOR_SIZE")) or "",
                normalize_missing(pr.get("LYMPH_NODES_EXAMINED_POSITIVE")) or "",
                normalize_missing(sr.get("GRADE")) or "",
                normalize_missing(pr.get("NPI")) or "",
                normalize_pam50(row.get("PAM50_NORM")) or "",
            ]
            # Signature hashed only to group identical clinical records cleanly
            sig = hashlib.sha256("|".join(sig_parts).encode("utf-8")).hexdigest()[:16]
            age_s = normalize_missing(pr.get("AGE_AT_DIAGNOSIS"))
            npi_s = normalize_missing(row.get("NPI_CANONICAL"))
            records.append(
                SplitRecord(
                    patient_id=pid,
                    sample_id=sr["SAMPLE_ID"].strip(),
                    clinical_signature=sig,
                    duration_months=float(row["T_RFS_MONTHS"]),
                    event=int(row["E_RFS"]),
                    competing_event=int(row["K_COMPETING"]),
                    pam50=row["PAM50_NORM"].strip() or "MISSING",
                    stage=row["STAGE_RAW"].strip() or "MISSING",
                    age=float(age_s) if age_s is not None else None,
                    npi_canonical=float(npi_s) if npi_s is not None else None,
                )
            )
    return records, source_hash


def _assign_follow_up_quartiles(records: Sequence[SplitRecord]) -> dict[str, str]:
    durations = np.asarray([r.duration_months for r in records], dtype=np.float64)
    q25, q50, q75 = np.percentile(durations, [25.0, 50.0, 75.0])
    out: dict[str, str] = {}
    for r in records:
        if r.duration_months <= q25:
            q = "Q1"
        elif r.duration_months <= q50:
            q = "Q2"
        elif r.duration_months <= q75:
            q = "Q3"
        else:
            q = "Q4"
        out[r.patient_id] = q
    return out


def _group_components(records: Sequence[SplitRecord]) -> tuple[dict[str, str], dict[str, list[SplitRecord]], int]:
    pids = [r.patient_id for r in records]
    uf = UnionFind(pids)

    by_sample: dict[str, str] = {}
    by_sig: dict[str, str] = {}
    for r in records:
        if r.sample_id in by_sample:
            uf.union(r.patient_id, by_sample[r.sample_id])
        else:
            by_sample[r.sample_id] = r.patient_id
        if r.clinical_signature in by_sig:
            uf.union(r.patient_id, by_sig[r.clinical_signature])
        else:
            by_sig[r.clinical_signature] = r.patient_id

    comps: dict[str, list[SplitRecord]] = defaultdict(list)
    pid_to_comp: dict[str, str] = {}
    roots = sorted({uf.find(p) for p in pids})
    root_to_ccid = {root: f"CC{idx + 1:05d}" for idx, root in enumerate(roots)}
    for r in records:
        ccid = root_to_ccid[uf.find(r.patient_id)]
        pid_to_comp[r.patient_id] = ccid
        comps[ccid].append(r)

    multi_cnt = sum(1 for members in comps.values() if len(members) > 1)
    return pid_to_comp, comps, multi_cnt


def build_and_verify_split(
    records: Sequence[SplitRecord],
    *,
    split_id: str = "SPLIT0001",
    source_hash: str = "SYNTHETIC",
    ratios: tuple[float, float, float] = (0.70, 0.15, 0.15),
    seed: int = 42,
) -> tuple[list[dict[str, str]], SplitSummary]:
    """Deterministically assign connected components to train/val/test preserving joint balance."""
    if abs(sum(ratios) - 1.0) > 1e-9:
        raise ValueError(f"Split ratios must sum to 1.0, got {ratios}")

    rng = random.Random(seed)
    pid_to_comp, comps, multi_cnt = _group_components(records)
    fup_q = _assign_follow_up_quartiles(records)

    # Compute fine stratification bin per component (deterministic modal/first member)
    comp_ids = sorted(comps.keys())
    raw_bins: dict[str, str] = {}
    bin_counts: Counter[str] = Counter()
    for ccid in comp_ids:
        rep = sorted(comps[ccid], key=lambda x: x.patient_id)[0]
        b = f"K{rep.competing_event}_{fup_q[rep.patient_id]}_{rep.pam50}"
        raw_bins[ccid] = b
        bin_counts[b] += 1

    # Merge sparse fine bins (< 3 components) into K_Quartile level so val & test get proportional representation
    final_bins: dict[str, str] = {}
    for ccid in comp_ids:
        rep = sorted(comps[ccid], key=lambda x: x.patient_id)[0]
        b = raw_bins[ccid]
        if bin_counts[b] < 3:
            b = f"K{rep.competing_event}_{fup_q[rep.patient_id]}"
        final_bins[ccid] = b

    strata_groups: dict[str, list[str]] = defaultdict(list)
    for ccid in comp_ids:
        strata_groups[final_bins[ccid]].append(ccid)

    part_order = ("train", "val", "test")
    target_n = {p: len(records) * r for p, r in zip(part_order, ratios)}
    curr_n: dict[str, int] = {"train": 0, "val": 0, "test": 0}
    comp_to_part: dict[str, str] = {}

    # Largest strata first with stochastic round-robin & deficit-aware tie-breaking
    for bin_key in sorted(strata_groups.keys()):
        members = list(strata_groups[bin_key])
        rng.shuffle(members)
        # Allocate within stratum proportionally by largest remainder / current global deficit
        n_m = len(members)
        for idx, ccid in enumerate(members):
            # Target within-stratum counts up to this step vs global deficit score
            def score(p_idx: int) -> tuple[float, float, int]:
                p = part_order[p_idx]
                stratum_target = (idx + 1) * ratios[p_idx]
                stratum_curr = sum(1 for prev in members[:idx] if comp_to_part[prev] == p)
                stratum_need = stratum_target - stratum_curr
                global_need = (target_n[p] - curr_n[p]) / max(target_n[p], 1.0)
                return (stratum_need, global_need, -curr_n[p])

            best_p_idx = max(range(3), key=score)
            chosen = part_order[best_p_idx]
            comp_to_part[ccid] = chosen
            curr_n[chosen] += len(comps[ccid])

    # Hard zero-overlap assertions
    by_part_pids: dict[str, set[str]] = {p: set() for p in part_order}
    by_part_groups: dict[str, set[str]] = {p: set() for p in part_order}
    by_part_records: dict[str, list[SplitRecord]] = {p: [] for p in part_order}
    manifest_rows: list[dict[str, str]] = []

    for r in sorted(records, key=lambda x: x.patient_id):
        ccid = pid_to_comp[r.patient_id]
        part = comp_to_part[ccid]
        by_part_pids[part].add(r.patient_id)
        by_part_groups[part].add(ccid)
        by_part_records[part].append(r)
        is_multi = len(comps[ccid]) > 1
        manifest_rows.append({
            "PatientID": r.patient_id,
            "GroupID": ccid,
            "ConnectedComponentID": ccid,
            "Partition": part,
            "SourceHash": source_hash,
            "DuplicateGroup": f"dup_{r.clinical_signature}" if is_multi else "singleton",
            "StratificationBin": final_bins[ccid],
            "AssignmentReason": f"UD07_GroupedStratified_70_15_15_seed{seed}",
        })

    for a, b in (("train", "val"), ("train", "test"), ("val", "test")):
        assert len(by_part_pids[a] & by_part_pids[b]) == 0, f"Patient overlap between {a} and {b}!"
        assert len(by_part_groups[a] & by_part_groups[b]) == 0, f"Component overlap between {a} and {b}!"
    total_assigned = sum(len(by_part_pids[p]) for p in part_order)
    assert total_assigned == len(records), f"Assigned {total_assigned} != input {len(records)}"

    # Compute exact partition balance diagnostics
    pstats: dict[str, PartitionStats] = {}
    for p in part_order:
        recs = by_part_records[p]
        d = [x.duration_months for x in recs]
        e = [x.event for x in recs]
        q25, med, q75 = reverse_km_quantiles(d, e) if recs else (None, None, None)
        ages = [x.age for x in recs if x.age is not None]
        npis = [x.npi_canonical for x in recs if x.npi_canonical is not None]
        ev_cnt = sum(e)
        comp_cnt = sum(1 for x in recs if x.competing_event == 2)
        pstats[p] = PartitionStats(
            partition=p,
            n_patients=len(recs),
            n_components=len(by_part_groups[p]),
            share_pct=round(100.0 * len(recs) / len(records), 2),
            relapse_events=ev_cnt,
            relapse_rate_pct=round(100.0 * ev_cnt / len(recs), 2),
            competing_deaths=comp_cnt,
            competing_rate_pct=round(100.0 * comp_cnt / len(recs), 2),
            alive_censored=len(recs) - ev_cnt - comp_cnt,
            rev_km_q25=round(q25, 2) if q25 is not None else None,
            rev_km_median=round(med, 2) if med is not None else None,
            rev_km_q75=round(q75, 2) if q75 is not None else None,
            pam50_counts=dict(sorted(Counter(x.pam50 for x in recs).items())),
            median_age=round(float(np.median(ages)), 2) if ages else None,
            median_npi_canonical=round(float(np.median(npis)), 3) if npis else None,
        )

    manifest_bytes = "\n".join(",".join(row.values()) for row in manifest_rows).encode("utf-8")
    manifest_hash = hashlib.sha256(manifest_bytes).hexdigest().upper()
    test_lock_payload = "\n".join(sorted(by_part_pids["test"])).encode("utf-8")
    test_lock_hash = hashlib.sha256(test_lock_payload).hexdigest().upper()

    summary = SplitSummary(
        split_id=split_id,
        seed=seed,
        ratios=ratios,
        total_patients=len(records),
        total_components=len(comp_ids),
        duplicate_multi_member_components=multi_cnt,
        source_hash=source_hash,
        manifest_sha256=manifest_hash,
        test_lockbox_sha256=test_lock_hash,
        partition_stats=pstats,
    )
    return manifest_rows, summary


def verify_and_write_split0001(root: Path = ROOT, *, seed: int = 42) -> SplitSummary:
    """Materialize SPLIT0001/manifest.csv (.gitignore'd, read-only) & sealed test lockbox."""
    featrel_csv = root / "04_Features_Endpoints/restricted/FEATREL0001_DS0001_endpoints_cleaned.csv"
    raw_pat = root / "03_Datasets/raw/DS0001_brca_metabric/data_clinical_patient.txt"
    raw_sam = root / "03_Datasets/raw/DS0001_brca_metabric/data_clinical_sample.txt"

    records, src_hash = build_metabric_split_records(featrel_csv, raw_pat, raw_sam)
    manifest_rows, summary = build_and_verify_split(
        records,
        split_id="SPLIT0001",
        source_hash=src_hash,
        ratios=(0.70, 0.15, 0.15),
        seed=seed,
    )

    split_dir = root / "03_Datasets/splits/SPLIT0001"
    split_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = split_dir / "manifest.csv"
    if manifest_path.exists():
        os.chmod(manifest_path, stat.S_IWRITE | stat.S_IREAD)

    cols = [
        "PatientID",
        "GroupID",
        "ConnectedComponentID",
        "Partition",
        "SourceHash",
        "DuplicateGroup",
        "StratificationBin",
        "AssignmentReason",
    ]
    with manifest_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(manifest_rows)
    os.chmod(manifest_path, stat.S_IREAD)

    exact_file_sha = sha256_file(manifest_path)
    return SplitSummary(
        split_id=summary.split_id,
        seed=summary.seed,
        ratios=summary.ratios,
        total_patients=summary.total_patients,
        total_components=summary.total_components,
        duplicate_multi_member_components=summary.duplicate_multi_member_components,
        source_hash=summary.source_hash,
        manifest_sha256=exact_file_sha,
        test_lockbox_sha256=summary.test_lockbox_sha256,
        partition_stats=summary.partition_stats,
    )


if __name__ == "__main__":
    sm = verify_and_write_split0001()
    print(f"SPLIT0001 created: total={sm.total_patients}, comps={sm.total_components}, multi_comp={sm.duplicate_multi_member_components}")
    print(f"SourceHash={sm.source_hash}")
    print(f"ManifestSHA256={sm.manifest_sha256}")
    print(f"TestLockboxSHA256={sm.test_lockbox_sha256}")
    for p, st in sm.partition_stats.items():
        print(
            f"  {p}: n={st.n_patients} ({st.share_pct}%), relapse={st.relapse_events} ({st.relapse_rate_pct}%), "
            f"comp_death={st.competing_deaths} ({st.competing_rate_pct}%), alive={st.alive_censored}, "
            f"revKM={st.rev_km_median} [{st.rev_km_q25}..{st.rev_km_q75}], med_age={st.median_age}, "
            f"med_npi={st.median_npi_canonical}, pam50={st.pam50_counts}"
        )
