"""Unit tests enforcing Target, Outcome, Post-Baseline & Modality Leakage Firewall (STEP-014)."""

from __future__ import annotations

import csv
import unittest
from pathlib import Path

from src.relapse_net.features.leakage_firewall import (
    LeakageViolationError,
    ModalityBoundaryError,
    assert_no_leakage,
    assert_valid_predictor_partition,
    load_firewall_rules,
)

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "03_Datasets" / "raw"


class TestLeakageFirewall(unittest.TestCase):
    def test_firewall_registry_nonempty(self) -> None:
        rules = load_firewall_rules()
        self.assertGreaterEqual(len(rules), 60)

    def test_blocks_metabric_outcomes_vital_and_admin(self) -> None:
        leaked_examples = [
            "RFS_MONTHS",
            "RFS_STATUS",
            "OS_MONTHS",
            "OS_STATUS",
            "VITAL_STATUS",
            "COHORT",
            "PATIENT_ID",
            "SAMPLE_ID",
            "Relapse Free Status (Months)",
            "Relapse Free Status",
            "Overall Survival (Months)",
            "Overall Survival Status",
            "Patient's Vital Status",
        ]
        for col in leaked_examples:
            with self.subTest(col=col):
                with self.assertRaises(LeakageViolationError):
                    assert_no_leakage(["AGE_AT_DIAGNOSIS", col, "ER_STATUS"], dataset_id="DS0001")

    def test_blocks_tcga_post_baseline_and_empty_columns(self) -> None:
        tcga_bad = [
            "DAYS_LAST_FOLLOWUP",
            "NEW_TUMOR_EVENT_AFTER_INITIAL_TREATMENT",
            "PERSON_NEOPLASM_CANCER_STATUS",
            "PFS_MONTHS",
            "DFS_STATUS",
            "GRADE",
            "WEIGHT",
            "DAYS_TO_BIRTH",
            "FORM_COMPLETION_DATE",
        ]
        for col in tcga_bad:
            with self.subTest(col=col):
                with self.assertRaises(LeakageViolationError):
                    assert_no_leakage(["AGE", col, "SUBTYPE"], dataset_id="DS0002")

    def test_blocks_scanb_circular_predictions_and_batch(self) -> None:
        scanb_bad = [
            "overall survival days",
            "overall survival event",
            "er prediction mgc",
            "pgr prediction sgc",
            "PLATFORM",
            "instrument model",
            "GEO_GSM",
            "scan-b external id",
        ]
        for col in scanb_bad:
            with self.subTest(col=col):
                with self.assertRaises(LeakageViolationError):
                    assert_no_leakage(["age at diagnosis", col, "pam50 subtype"], dataset_id="DS0003")

    def test_treatment_confounders_blocked_by_default_but_allowed_in_sensitivity(self) -> None:
        for tx_col, ds in [
            ("CHEMOTHERAPY", "DS0001"),
            ("HORMONE_THERAPY", "DS0001"),
            ("RADIO_THERAPY", "DS0001"),
            ("BREAST_SURGERY", "DS0001"),
            ("RADIATION_THERAPY", "DS0002"),
            ("endocrine treated", "DS0003"),
            ("chemo treated", "DS0003"),
        ]:
            with self.subTest(tx_col=tx_col, ds=ds):
                with self.assertRaises(LeakageViolationError):
                    assert_no_leakage(["AGE_AT_DIAGNOSIS", tx_col], dataset_id=ds)
                # Permitted ONLY when opting into sensitivity ablation
                assert_no_leakage(
                    ["AGE_AT_DIAGNOSIS", tx_col],
                    dataset_id=ds,
                    allow_treatment_sensitivity=True,
                )

    def test_valid_clean_partitions_pass_and_overlap_fails(self) -> None:
        ds1_clin = [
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
        ds1_mol = [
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
        assert_valid_predictor_partition(ds1_clin, ds1_mol, dataset_id="DS0001")

        # Overlapping clinical and molecular predictor names must fail fast
        with self.assertRaises(ModalityBoundaryError):
            assert_valid_predictor_partition(ds1_clin + ["ER_STATUS"], ds1_mol, dataset_id="DS0001")

        # Valid GRADE in DS0001 works even when dataset_id=None (no cross-dataset false positive)
        assert_no_leakage(["AGE_AT_DIAGNOSIS", "GRADE"], dataset_id=None)

    def test_features_csv_covers_every_raw_column_when_present(self) -> None:
        if not (RAW_DIR / "DS0001_brca_metabric" / "data_clinical_patient.txt").is_file():
            self.skipTest("Local gitignored raw files unavailable in environment")

        feat_csv = ROOT / "04_Features_Endpoints" / "features.csv"
        classified: dict[str, set[str]] = {"DS0001": set(), "DS0002": set(), "DS0003": set()}
        with feat_csv.open("r", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                ds = row["Status"].split(":", 1)[0].strip()
                if ds in classified:
                    classified[ds].add(row["ColumnName"].strip())

        for dsid, sub in [("DS0001", "DS0001_brca_metabric"), ("DS0002", "DS0002_brca_tcga_pancan_2018")]:
            for fname in ("data_clinical_patient.txt", "data_clinical_sample.txt"):
                with (RAW_DIR / sub / fname).open(encoding="utf-8") as f:
                    header = next(l for l in f if not l.startswith("#")).rstrip("\r\n").split("\t")
                unclassified = set(header) - classified[dsid]
                self.assertEqual(unclassified, set(), f"Unclassified columns in {dsid}/{fname}: {unclassified}")

        # Verify DS0003 metadata schema coverage via step013_eda_metrics.json
        import json

        metrics_path = ROOT / "03_Datasets" / "reports" / "step013_eda_metrics.json"
        if metrics_path.is_file():
            m = json.loads(metrics_path.read_text(encoding="utf-8"))
            ds3_cols = set(m["DS0003"]["clinical_summary"]["cols"])
            self.assertEqual(ds3_cols - classified["DS0003"], set())


if __name__ == "__main__":
    unittest.main()
