"""Unit tests for STEP-030 missingness corruption, block-dropout, & boundary filters."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import yaml

_HAS_PHASE2 = all(importlib.util.find_spec(p) is not None for p in ("torch", "sklearn", "sksurv", "lifelines"))
if _HAS_PHASE2:
    from src.relapse_net.data.release_loader import PartitionData
    from src.relapse_net.training.step030_sensitivity import (
        apply_clinical_missingness,
        apply_omics_block_dropout,
        audit_step030_kaggle_results,
        run_step030_kaggle_matrix,
    )


def _dummy_val(n: int = 80) -> "PartitionData":
    rng = np.random.default_rng(11)
    return PartitionData(
        partition="val",
        patient_ids=np.array([f"V_{i}" for i in range(n)]),
        numeric=rng.normal(size=(n, 6)).astype(np.float32),
        missing_flags=np.zeros((n, 6), dtype=np.float32),
        categorical_ids=rng.integers(1, 5, size=(n, 15), dtype=np.int64),
        mrna=rng.normal(size=(n, 16)).astype(np.float32),
        mrna_mask=np.ones(n, dtype=np.float32),
        cna=rng.normal(size=(n, 16)).astype(np.float32),
        cna_mask=np.ones(n, dtype=np.float32),
        t_rfs=rng.uniform(5.0, 120.0, size=n).astype(np.float32),
        e_rfs=np.array(([1, 0] * (n // 2))[:n], dtype=np.int64),
        k_competing=np.array(([1, 0] * (n // 2))[:n], dtype=np.int64),
    )


@unittest.skipUnless(_HAS_PHASE2, "Requires Phase-2 environment")
class TestStep030SensitivityHelpers(unittest.TestCase):
    def test_mcar_mar_mnar_missingness_mechanisms_set_flags_and_tail_enrichment(self) -> None:
        va = _dummy_val(n=200)
        for mech in ("mcar", "mar", "mnar"):
            pert, num_mask = apply_clinical_missingness(va, mechanism=mech, rate=0.35, seed=42)
            self.assertTrue(np.all(pert.missing_flags[:, :5][num_mask] == 1.0))
            self.assertTrue(np.all(pert.numeric[:, :5][num_mask] == 0.0))
            self.assertTrue(np.array_equal(pert.numeric[:, 5:], va.numeric[:, 5:]))
            obs_rate = float(np.mean(num_mask))
            self.assertGreater(obs_rate, 0.20)
            self.assertLess(obs_rate, 0.50)

        pert_mnar, m_mnar = apply_clinical_missingness(va, mechanism="mnar", rate=0.35, seed=42)
        hi = (va.numeric[:, 2] > 0.5) | (va.numeric[:, 3] > 0.5)
        self.assertGreater(float(np.mean(m_mnar[hi])), float(np.mean(m_mnar[~hi])))

    def test_omics_block_dropout_zeroes_selected_modality_cleanly(self) -> None:
        va = _dummy_val(n=20)
        m_drop = apply_omics_block_dropout(va, "mrna_drop")
        self.assertTrue(np.all(m_drop.mrna == 0.0) and np.all(m_drop.mrna_mask == 0.0))
        self.assertTrue(np.all(m_drop.cna_mask == 1.0) and np.array_equal(m_drop.cna, va.cna))

        dual = apply_omics_block_dropout(va, "dual_omics_drop")
        self.assertTrue(np.all(dual.mrna_mask == 0.0) and np.all(dual.cna_mask == 0.0))

    def test_run_step030_kaggle_matrix_with_txsens_schema(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            repo_root = root / "repo"
            input_root = root / "kaggle_in"
            out_dir = root / "kaggle_out"
            for eid in ("EXP0010", "EXP0015", "EXP0016"):
                (repo_root / "07_Experiments" / eid).mkdir(parents=True)

            (repo_root / "07_Experiments" / "EXP0010" / "EXP0010_val_summary.json").write_text(
                json.dumps({"arms": {"primary": {"best_params": {"d_model": 16, "omics_hidden_dim": 16, "lr": 1e-3, "weight_decay": 1e-2, "batch_size": 24}}}}),
                encoding="utf-8",
            )
            base_cfg = {
                "experiment_id": "EXP0015", "research_question_id": "RQ1", "comparison_factor": "Syn",
                "approval_record": "G10_PASS", "source_commit": "9589ccc", "release_id": "REL0001",
                "manifest_sha256": "0" * 64, "feature_map_sha256": "1" * 64,
                "model": {"candidate_id": "MC0013", "tier": "T5", "fusion_type": "CrossAttn", "loss_family": "cox_ph", "architecture_mode": "cross_attn_gated"},
                "training": {"mode": "smoke", "seeds": [42], "early_stopping_partition": "val", "deterministic_mode": True, "n_trials": 0, "patience": 2, "max_epochs": 2},
                "evaluation": {"horizons_months": [24, 48, 96], "bootstrap_resamples": 1000, "zero_test_access": True},
            }
            (repo_root / "07_Experiments" / "EXP0015" / "config.yaml").write_text(yaml.safe_dump(base_cfg), encoding="utf-8")
            cfg16 = dict(base_cfg, experiment_id="EXP0016")
            (repo_root / "07_Experiments" / "EXP0016" / "config.yaml").write_text(yaml.safe_dump(cfg16), encoding="utf-8")

            rng = np.random.default_rng(7)
            base_cats = ["GRADE", "TUMOR_STAGE", "CELLULARITY", "INFERRED_MENOPAUSAL_STATE", "LATERALITY", "HISTOLOGICAL_SUBTYPE", "ONCOTREE_CODE", "ER_STATUS", "ER_IHC", "PR_STATUS", "HER2_STATUS", "HER2_SNP6", "THREEGENE", "CLAUDIN_SUBTYPE", "INTCLUST"]
            tx_cats = [*base_cats[:7], "CHEMOTHERAPY", "HORMONE_THERAPY", "RADIO_THERAPY", "BREAST_SURGERY", *base_cats[7:]]
            fixed_splits = {
                part: (
                    rng.uniform(5.0, 120.0, size=n).astype(np.float32),
                    np.array(([1, 0] * (n // 2))[:n], dtype=np.int64),
                )
                for part, n in (("train", 30), ("val", 16))
            }
            for vname, n_cat, d_om in (
                ("PP0002_iter_quantile_4096", 7, 16),
                ("PP0002_knn_std_2048", 7, 12),
                ("PP0002_median_std_1024", 7, 8),
                ("REL0001_TxSens", 11, 16),
            ):
                vdir = input_root / vname
                vdir.mkdir(parents=True)
                cats = tx_cats if n_cat == 11 else base_cats
                files_sha = {}
                for part, n in (("train", 30), ("val", 16)):
                    t_part, e_part = fixed_splits[part]
                    cp = vdir / f"{part}_clinical.npz"
                    op = vdir / f"{part}_omics.npz"
                    np.savez_compressed(
                        cp, patient_ids=np.array([f"{part}_{i}" for i in range(n)]),
                        numeric_matrix=rng.normal(size=(n, 6)).astype(np.float32),
                        missing_flags=np.zeros((n, 6), dtype=np.float32),
                        categorical_ids=rng.integers(0, 3, size=(n, len(cats)), dtype=np.int64),
                        t_rfs_months=t_part,
                        e_rfs=e_part,
                        k_competing=e_part,
                    )
                    np.savez_compressed(
                        op, patient_ids=np.array([f"{part}_{i}" for i in range(n)]),
                        mrna_matrix=rng.normal(size=(n, d_om)).astype(np.float32), mrna_block_mask=np.ones(n, dtype=np.float32),
                        cna_matrix=rng.normal(size=(n, d_om)).astype(np.float32), cna_block_mask=np.ones(n, dtype=np.float32),
                    )
                    files_sha[cp.name] = hashlib.sha256(cp.read_bytes()).hexdigest().upper()
                    files_sha[op.name] = hashlib.sha256(op.read_bytes()).hexdigest().upper()
                manifest = {"release_id": vname, "schema": {"n_clin_num": 5, "n_mol_num": 1, "n_clin_cat": n_cat, "categorical_feature_names": cats, "categorical_vocab_sizes": {c: 4 for c in cats}}, "files_sha256": files_sha}
                (vdir / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

            res = run_step030_kaggle_matrix(repo_root=repo_root, input_root=input_root, out_dir=out_dir, device="cpu")
            self.assertEqual(len(res["leaderboard"]), 4)
            self.assertTrue((out_dir / "step030_kaggle_leaderboard.csv").is_file())

            # Audit synthetic outputs end-to-end against synthetic EXP0010 reference
            exp10_ref = repo_root / "07_Experiments" / "EXP0010"
            ref_payload = {f"seed_{s}_va_risk": np.zeros(16, dtype=np.float32) for s in (42, 101, 202, 303, 404)}
            ref_payload.update({f"seed_{s}_va_surv": np.full((16, 3), 0.7, dtype=np.float32) for s in (42, 101, 202, 303, 404)})
            np.savez_compressed(exp10_ref / "EXP0010_primary_val_preds.npz", **ref_payload)
            audit = audit_step030_kaggle_results(
                root=repo_root,
                kaggle_out_dir=out_dir,
                sensitivity_releases_dir=input_root,
                exp10_ref_dir=exp10_ref,
                exp10_ref_release_dir=input_root / "PP0002_iter_quantile_4096",
                n_bootstrap=20,
            )
            self.assertEqual(audit["n_ckpts_verified"], 4)
            self.assertLessEqual(audit["max_reload_diff"], 1e-4)
            self.assertTrue((repo_root / "07_Experiments" / "EXP0015" / "observations.md").is_file())
            self.assertTrue((repo_root / "07_Experiments" / "EXP0016" / "observations.md").is_file())


if __name__ == "__main__":
    unittest.main()
