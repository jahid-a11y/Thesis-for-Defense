"""Unit tests for canonical repository schemas, registries, and anti-leakage state."""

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

    def test_initial_gates_not_prepassed(self) -> None:
        gates_csv = ROOT / "01_Project_Management" / "gates.csv"
        with gates_csv.open("r", encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 17, "Expected initial records for G01-G17.")
        for row in rows:
            self.assertEqual(row["Outcome"], "NOT ASSESSED")

    def test_initial_decisions_unresolved(self) -> None:
        dec_csv = ROOT / "01_Project_Management" / "decisions.csv"
        with dec_csv.open("r", encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 24, "Expected initial records for UD01-UD24.")
        for row in rows:
            self.assertEqual(row["Status"], "Unresolved / Human Decision Required")


if __name__ == "__main__":
    unittest.main()
