"""Unit tests verifying T14 config schema validator rejects null/test-leaking specs (STEP-024)."""

from __future__ import annotations

import copy
import csv
import hashlib
import unittest
from pathlib import Path

from src.relapse_net.configs.validate_config import (
    ConfigValidationError,
    assert_valid_experiment_config,
    validate_experiment_config_file,
)

ROOT = Path(__file__).resolve().parents[1]
T14_TEMPLATE = ROOT / "14_Templates_Prompts" / "T14_config.yaml"


def _valid_sample_config() -> dict:
    return {
        "experiment_id": "EXP0010",
        "research_question_id": "RQ1;RQ2;RQ3",
        "comparison_factor": "Cross-attention + sigmoid modality gate vs early concat & late fusion",
        "approval_record": "DEC0008;DEC0009;DEC0010;DEC0011",
        "source_commit": "e2183de",
        "release_id": "REL0001",
        "manifest_sha256": "69B57A95994EB9BE78DAC3F8032632A83CCAD2BAB0E3BC15167B86219F6D1524",
        "feature_map_sha256": "3F74BDE28A791BD22892D7348ED75BC1CD73DD4725CEF20062561FE0C849FCAB",
        "model": {
            "candidate_id": "MC0013",
            "tier": "T5_Proposed",
            "fusion_type": "Bidirectional_CrossAttn_Plus_SigmoidGate",
            "loss_family": "cox_ph",
        },
        "training": {
            "mode": "multiseed",
            "seeds": [42, 101, 202, 303, 404],
            "early_stopping_partition": "val",
            "deterministic_mode": True,
            "n_trials": 25,
            "max_epochs": 120,
        },
        "evaluation": {
            "horizons_months": [36, 60, 120],
            "bootstrap_resamples": 1000,
        },
    }


class TestT14ConfigValidator(unittest.TestCase):
    def test_t14_blank_template_is_rejected(self) -> None:
        with self.assertRaises(ConfigValidationError):
            validate_experiment_config_file(T14_TEMPLATE)

    def test_valid_config_passes(self) -> None:
        cfg = _valid_sample_config()
        assert_valid_experiment_config(cfg)

    def test_rejects_early_stopping_on_test(self) -> None:
        bad = copy.deepcopy(_valid_sample_config())
        bad["training"]["early_stopping_partition"] = "test"
        with self.assertRaises(ConfigValidationError):
            assert_valid_experiment_config(bad)

    def test_rejects_insufficient_seeds_and_dirty_commit(self) -> None:
        bad = copy.deepcopy(_valid_sample_config())
        bad["training"]["seeds"] = [42, 101]
        bad["source_commit"] = "e2183de-dirty"
        with self.assertRaises(ConfigValidationError):
            assert_valid_experiment_config(bad)

    def test_exp0000_smoke_config_validates(self) -> None:
        smoke_cfg = ROOT / "07_Experiments" / "EXP0000_SMOKE" / "config.yaml"
        loaded = validate_experiment_config_file(smoke_cfg, strict_official=True)
        self.assertEqual(loaded["experiment_id"], "EXP0000")
        self.assertTrue(loaded["evaluation"]["zero_test_access"])

    def test_live_exp0001_to_exp0014_configs_validate(self) -> None:
        reg_path = ROOT / "07_Experiments" / "experiment_registry.csv"
        with reg_path.open("r", encoding="utf-8", newline="") as f:
            rows = {r["ExperimentID"]: r for r in csv.DictReader(f)}
        for i in range(1, 15):
            exp_id = f"EXP{i:04d}"
            self.assertIn(exp_id, rows)
            cfg_path = ROOT / rows[exp_id]["ConfigPath"]
            loaded = validate_experiment_config_file(cfg_path, strict_official=True)
            self.assertEqual(loaded["experiment_id"], exp_id)
            self.assertTrue(loaded["evaluation"]["zero_test_access"])
            actual_sha = hashlib.sha256(cfg_path.read_bytes()).hexdigest().upper()
            self.assertEqual(rows[exp_id]["ConfigHash"], actual_sha)


if __name__ == "__main__":
    unittest.main()
