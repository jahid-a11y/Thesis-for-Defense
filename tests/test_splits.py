"""Unit tests enforcing connected-component grouping, zero overlap, determinism & balance (STEP-020)."""

from __future__ import annotations

import csv
import unittest
from collections import defaultdict
from pathlib import Path

from src.relapse_net.splits.grouped_split import (
    SplitRecord,
    build_and_verify_split,
)

ROOT = Path(__file__).resolve().parents[1]


def _make_synthetic_records() -> list[SplitRecord]:
    recs: list[SplitRecord] = []
    # 60 synthetic records including 3 forced multi-member duplicate groups sharing sample_id or clinical signature
    for i in range(60):
        sig = "dup_cluster_A" if i in (0, 1, 2) else ("dup_cluster_B" if i in (10, 11) else f"sig_{i}")
        sid = "SAM_SHARED" if i in (20, 21) else f"SAM_{i:03d}"
        comp_k = 1 if i % 3 == 0 else (2 if i % 5 == 0 else 0)
        ev = 1 if comp_k == 1 else 0
        pam = ("LumA", "LumB", "Basal", "Her2")[i % 4]
        recs.append(
            SplitRecord(
                patient_id=f"PAT_{i:03d}",
                sample_id=sid,
                clinical_signature=sig,
                duration_months=12.0 + float((i * 7) % 150),
                event=ev,
                competing_event=comp_k,
                pam50=pam,
                stage="2",
                age=50.0 + float(i % 25),
                npi_canonical=3.5 + 0.1 * (i % 10),
            )
        )
    return recs


class TestGroupedSplit(unittest.TestCase):
    def test_connected_components_never_split_and_zero_overlap(self) -> None:
        recs = _make_synthetic_records()
        rows_a, sum_a = build_and_verify_split(recs, seed=42)
        rows_b, sum_b = build_and_verify_split(recs, seed=42)

        # Deterministic reproducibility
        self.assertEqual(sum_a.manifest_sha256, sum_b.manifest_sha256)
        self.assertEqual(sum_a.test_lockbox_sha256, sum_b.test_lockbox_sha256)
        self.assertEqual(sum_a.total_patients, 60)
        self.assertEqual(sum_a.duplicate_multi_member_components, 3)

        by_pid = {r["PatientID"]: r for r in rows_a}
        # Forced duplicate clusters stay atomically in same partition & ConnectedComponentID
        for cluster in (("PAT_000", "PAT_001", "PAT_002"), ("PAT_010", "PAT_011"), ("PAT_020", "PAT_021")):
            parts = {by_pid[p]["Partition"] for p in cluster}
            ccids = {by_pid[p]["ConnectedComponentID"] for p in cluster}
            self.assertEqual(len(parts), 1)
            self.assertEqual(len(ccids), 1)

        by_part: dict[str, set[str]] = defaultdict(set)
        for r in rows_a:
            by_part[r["Partition"]].add(r["PatientID"])
        self.assertEqual(len(by_part["train"] & by_part["val"]), 0)
        self.assertEqual(len(by_part["train"] & by_part["test"]), 0)
        self.assertEqual(len(by_part["val"] & by_part["test"]), 0)

    def test_live_split0001_manifest_invariants_when_present(self) -> None:
        manifest_path = ROOT / "03_Datasets" / "splits" / "SPLIT0001" / "manifest.csv"
        if not manifest_path.is_file():
            self.skipTest("Local gitignored SPLIT0001/manifest.csv unavailable")

        by_part_pids: dict[str, set[str]] = defaultdict(set)
        by_part_cc: dict[str, set[str]] = defaultdict(set)
        rows: list[dict[str, str]] = []
        with manifest_path.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            expected_cols = [
                "PatientID", "GroupID", "ConnectedComponentID", "Partition",
                "SourceHash", "DuplicateGroup", "StratificationBin", "AssignmentReason",
            ]
            self.assertEqual(reader.fieldnames, expected_cols)
            for row in reader:
                rows.append(row)
                by_part_pids[row["Partition"]].add(row["PatientID"])
                by_part_cc[row["Partition"]].add(row["ConnectedComponentID"])

        self.assertEqual(len(rows), 1975)
        self.assertEqual(sum(len(v) for v in by_part_pids.values()), 1975)
        for a, b in (("train", "val"), ("train", "test"), ("val", "test")):
            self.assertEqual(len(by_part_pids[a] & by_part_pids[b]), 0)
            self.assertEqual(len(by_part_cc[a] & by_part_cc[b]), 0)


if __name__ == "__main__":
    unittest.main()
