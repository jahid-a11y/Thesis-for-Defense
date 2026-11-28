"""Unit tests for STEP-016 deterministic feature harmony & biological plausibility checks."""

from __future__ import annotations

import inspect
import unittest
from pathlib import Path

from src.relapse_net.features import feature_harmony
from src.relapse_net.features.feature_harmony import (
    audit_metabric_coherence,
    audit_scanb_coherence,
    compute_canonical_npi,
    ln_count_to_npi_stage,
    normalize_er_ihc,
    normalize_missing,
    normalize_nhg_grade,
    normalize_pam50,
    scanb_ln_group_to_npi_stage,
)

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "03_Datasets" / "raw"


class TestFeatureHarmony(unittest.TestCase):
    def test_deterministic_string_and_sentinel_rules(self) -> None:
        self.assertEqual(normalize_er_ihc("Positve"), "Positive")
        self.assertEqual(normalize_er_ihc("Positive"), "Positive")
        self.assertEqual(normalize_er_ihc("Negative"), "Negative")
        self.assertEqual(normalize_er_ihc("1"), "Positive")
        self.assertEqual(normalize_er_ihc("0"), "Negative")
        self.assertIsNone(normalize_er_ihc("NA"))
        self.assertIsNone(normalize_missing("[Not Available]"))

        self.assertEqual(normalize_pam50("BRCA_LumA"), "LumA")
        self.assertEqual(normalize_pam50("BRCA_Basal"), "Basal")
        self.assertEqual(normalize_pam50("claudin-low"), "claudin-low")

        self.assertEqual(normalize_nhg_grade("G2"), 2)
        self.assertEqual(normalize_nhg_grade("3"), 3)
        with self.assertRaises(ValueError):
            normalize_nhg_grade("4")

    def test_canonical_npi_and_outlier_guards(self) -> None:
        # 20 mm (2.0 cm) -> 0.4; 0 LN -> 1; Grade 2 -> 2 => 3.4
        self.assertAlmostEqual(compute_canonical_npi(20.0, ln_count_to_npi_stage(0), 2), 3.4)
        # SCAN-B SubMicroMet maps to LN stage 1
        self.assertEqual(scanb_ln_group_to_npi_stage("SubMicroMet"), 1)
        self.assertEqual(scanb_ln_group_to_npi_stage("4toX"), 3)
        # Zero-mm tumor size quarantined as None rather than invalid NPI
        self.assertIsNone(compute_canonical_npi(0.0, 1, 2))

    def test_zero_survival_outcome_peeking_in_harmony_module(self) -> None:
        import ast

        tree = ast.parse(inspect.getsource(feature_harmony))
        code_strings: list[str] = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.body:
                first = node.body[0]
                if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                    first.value.value = ""
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                code_strings.append(node.value)
        joined = "\n".join(code_strings)
        for forbidden in ("RFS_MONTHS", "RFS_STATUS", "PFS_MONTHS", "DFS_MONTHS", "overall survival", "VITAL_STATUS"):
            self.assertNotIn(forbidden, joined)

    def test_live_ds0001_and_ds0003_coherence_audits(self) -> None:
        ds1 = RAW_DIR / "DS0001_brca_metabric"
        if (ds1 / "data_clinical_patient.txt").is_file():
            rep = audit_metabric_coherence(ds1 / "data_clinical_patient.txt", ds1 / "data_clinical_sample.txt")
            self.assertEqual(rep.npi_tested, 2040)
            self.assertEqual(rep.npi_match_cbio_002_mm, 1833)
            self.assertEqual(rep.npi_match_std_020_mm, 161)
            self.assertEqual(rep.npi_other_discrepancy, 46)
            self.assertEqual((rep.er_both_valid, rep.er_concordant), (2426, 2298))
            self.assertEqual((rep.bounds.age_out_of_range, rep.bounds.tumor_size_nonpositive, rep.bounds.ln_negative), (0, 0, 0))

        ds3 = RAW_DIR / "DS0003_scanb_gse96058"
        g1 = ds3 / "GSE96058-GPL11154_series_matrix.txt.gz"
        g2 = ds3 / "GSE96058-GPL18573_series_matrix.txt.gz"
        if g1.is_file() and g2.is_file():
            n_dedup, ln_discord, b3 = audit_scanb_coherence([g1, g2])
            self.assertEqual(n_dedup, 3273)
            self.assertEqual(ln_discord, 0)
            self.assertEqual(b3.age_out_of_range, 0)
            self.assertEqual(b3.tumor_size_nonpositive, 5)


if __name__ == "__main__":
    unittest.main()
