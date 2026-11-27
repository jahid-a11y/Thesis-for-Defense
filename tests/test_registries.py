"""Unit tests for canonical repository schemas, gate governance, and decision integrity."""

import csv
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR_PATH = ROOT / "13_Automation" / "validate_registries.py"

spec = importlib.util.spec_from_file_location("validate_registries", VALIDATOR_PATH)
validator = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(validator)


class TestRepositoryIntegrity(unittest.TestCase):
    def test_all_registries_and_folders_valid(self) -> None:
        errors = validator.validate_all(ROOT)
        self.assertEqual(errors, [], f"Registry validation failed: {errors}")

    def test_gate_governance_invariants(self) -> None:
        gates_csv = ROOT / "01_Project_Management" / "gates.csv"
        with gates_csv.open("r", encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 17, "Expected records for G01-G17.")
        for row in rows:
            outcome = row["Outcome"].strip()
            self.assertIn(outcome, {"NOT ASSESSED", "PASS", "FAIL", "STALE"})
            if outcome == "PASS":
                self.assertTrue(row["Approval"].strip(), f"{row['GateID']} PASS lacks Approval")
                self.assertTrue(row["AssessmentDate"].strip(), f"{row['GateID']} PASS lacks AssessmentDate")
                self.assertTrue(row["CriteriaReport"].strip(), f"{row['GateID']} PASS lacks CriteriaReport")

    def test_decision_governance_invariants(self) -> None:
        dec_csv = ROOT / "01_Project_Management" / "decisions.csv"
        with dec_csv.open("r", encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 24, "Expected records for UD01-UD24.")
        for row in rows:
            status = row["Status"].strip()
            self.assertIn(status, {"Unresolved / Human Decision Required", "Approved", "Superseded"})
            if status == "Approved":
                self.assertNotEqual(row["Decision"].strip(), "Unresolved / Human Decision Required")
                self.assertTrue(row["Approver"].strip(), f"{row['UD']} Approved lacks Approver")
                self.assertTrue(row["ApprovalDate"].strip(), f"{row['UD']} Approved lacks ApprovalDate")


if __name__ == "__main__":
    unittest.main()
