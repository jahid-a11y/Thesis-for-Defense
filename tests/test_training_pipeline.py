"""End-to-end synthetic verification for STEP-027/028 tuning, training, checkpointing & eval (UD12-14)."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import yaml

_HAS_PHASE2 = all(importlib.util.find_spec(p) is not None for p in ("torch", "sksurv", "xgboost", "lifelines", "optuna"))
if _HAS_PHASE2:
    import torch
    from src.relapse_net.configs.build_s11_configs import _s11_specs, materialize_s11_bundles
    from src.relapse_net.configs.validate_config import validate_experiment_config_file
    from src.relapse_net.data.release_loader import PartitionData
    from src.relapse_net.models.multimodal_survival import MultimodalSurvivalNet
    from src.relapse_net.training.experiment_runner import run_experiment_bundle, run_experiment_matrix
    from src.relapse_net.training.smoke_recovery import load_and_verify_checkpoint
    from src.relapse_net.training.tabular_features import fit_tabular_transforms


def _write_synthetic_rel0001(root: Path, n_tr: int = 48, n_va: int = 24, d_omics: int = 24) -> tuple[Path, str]:
    root.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(77)
    cat_names = [
        "GRADE", "TUMOR_STAGE", "CELLULARITY", "INFERRED_MENOPAUSAL_STATE",
        "LATERALITY", "HISTOLOGICAL_SUBTYPE", "ONCOTREE_CODE",
        "ER_STATUS", "ER_IHC", "PR_STATUS", "HER2_STATUS", "HER2_SNP6",
        "THREEGENE", "CLAUDIN_SUBTYPE", "INTCLUST",
    ]
    vocabs = [5, 7, 5, 4, 4, 9, 8, 4, 4, 4, 4, 5, 6, 9, 13]
    files_sha: dict[str, str] = {}

    for part, n in (("train", n_tr), ("val", n_va)):
        pids = np.array([f"{part}_{i:03d}" for i in range(n)])
        num = rng.normal(size=(n, 6)).astype(np.float32)
        miss = np.zeros((n, 6), dtype=np.float32)
        cats = np.column_stack([rng.integers(0, v, size=n) for v in vocabs]).astype(np.int64)
        t_rfs = np.clip(65.0 * np.exp(-0.7 * num[:, 0]) + rng.uniform(6.0, 30.0, n), 2.0, 180.0).astype(np.float32)
        e_rfs = np.array(([1, 0] * (n // 2 + 1))[:n], dtype=np.int64)
        k_comp = np.array(([1, 2, 0] * (n // 3 + 1))[:n], dtype=np.int64)
        mrna = rng.normal(size=(n, d_omics)).astype(np.float32)
        cna = rng.normal(size=(n, d_omics)).astype(np.float32)
        mask = np.ones(n, dtype=np.float32)

        c_path = root / f"{part}_clinical.npz"
        o_path = root / f"{part}_omics.npz"
        np.savez_compressed(
            c_path, patient_ids=pids, numeric_matrix=num, missing_flags=miss,
            categorical_ids=cats, t_rfs_months=t_rfs, e_rfs=e_rfs, k_competing=k_comp,
        )
        np.savez_compressed(
            o_path, patient_ids=pids, mrna_matrix=mrna, mrna_block_mask=mask,
            cna_matrix=cna, cna_block_mask=mask,
        )
        files_sha[c_path.name] = hashlib.sha256(c_path.read_bytes()).hexdigest().upper()
        files_sha[o_path.name] = hashlib.sha256(o_path.read_bytes()).hexdigest().upper()

    manifest = {
        "release_id": "REL0001",
        "schema": {
            "categorical_feature_names": cat_names,
            "categorical_vocab_sizes": dict(zip(cat_names, vocabs)),
        },
        "files_sha256": files_sha,
    }
    m_path = root / "manifest.json"
    m_path.write_text(json.dumps(manifest), encoding="utf-8")
    m_sha = hashlib.sha256(m_path.read_bytes()).hexdigest().upper()
    return root, m_sha


def _write_cfg(path: Path, exp_id: str, cand: str, m_sha: str, model_cfg: dict, *, mode: str = "multiseed", seeds=None, n_trials: int = 2) -> Path:
    cfg = {
        "experiment_id": exp_id,
        "research_question_id": "RQ1;RQ2",
        "comparison_factor": "Synthetic S11 runner pipeline verification",
        "approval_record": "G09_PASS",
        "source_commit": "b352d99",
        "release_id": "REL0001",
        "manifest_sha256": m_sha,
        "feature_map_sha256": "3F74BDE28A791BD22892D7348ED75BC1CD73DD4725CEF20062561FE0C849FCAB",
        "model": {"candidate_id": cand, "tier": "TestTier", "fusion_type": "TestFusion", **model_cfg},
        "training": {
            "mode": mode,
            "seeds": seeds if seeds is not None else [42, 101],
            "early_stopping_partition": "val",
            "deterministic_mode": True,
            "n_trials": n_trials,
            "patience": 2,
            "max_epochs": 4,
        },
        "evaluation": {"horizons_months": [24, 48, 96], "bootstrap_resamples": 1000, "zero_test_access": True},
    }
    path.write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")
    return path


@unittest.skipUnless(_HAS_PHASE2, "Requires Phase-2 environment/model")
class TestStep028TrainingPipeline(unittest.TestCase):
    def test_tabular_transforms_block_val_fit_and_ignore_val_poisoning(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            rel_dir, _ = _write_synthetic_rel0001(Path(tmpdir))
            manifest = json.loads((rel_dir / "manifest.json").read_text(encoding="utf-8"))
            with np.load(rel_dir / "train_clinical.npz") as tr_c, np.load(rel_dir / "train_omics.npz") as tr_o:
                tr_part = PartitionData(
                    "train", tr_c["patient_ids"].copy(), tr_c["numeric_matrix"].copy(), tr_c["missing_flags"].copy(),
                    tr_c["categorical_ids"].copy(), tr_o["mrna_matrix"].copy(), tr_o["mrna_block_mask"].copy(),
                    tr_o["cna_matrix"].copy(), tr_o["cna_block_mask"].copy(), tr_c["t_rfs_months"].copy(), tr_c["e_rfs"].copy(), tr_c["k_competing"].copy(),
                )
                va_part = PartitionData(
                    "val", tr_c["patient_ids"].copy(), tr_c["numeric_matrix"].copy(), tr_c["missing_flags"].copy(),
                    tr_c["categorical_ids"].copy(), tr_o["mrna_matrix"].copy(), tr_o["mrna_block_mask"].copy(),
                    tr_o["cna_matrix"].copy(), tr_o["cna_block_mask"].copy(), tr_c["t_rfs_months"].copy(), tr_c["e_rfs"].copy(), tr_c["k_competing"].copy(),
                )
            with self.assertRaises(PermissionError):
                fit_tabular_transforms(va_part, manifest, omics_svd_k=8)

            st = fit_tabular_transforms(tr_part, manifest, omics_svd_k=8, seed=42)
            va_poison = PartitionData(
                "val", va_part.patient_ids, va_part.numeric * 99.0 + 500.0, va_part.missing_flags,
                va_part.categorical_ids, va_part.mrna * 50.0, va_part.mrna_mask,
                va_part.cna * 50.0, va_part.cna_mask, va_part.t_rfs, va_part.e_rfs, va_part.k_competing,
            )
            x_tr_clean = st.transform_multimodal(tr_part, manifest)
            st2 = fit_tabular_transforms(tr_part, manifest, omics_svd_k=8, seed=42)
            _ = st2.transform_multimodal(va_poison, manifest)
            np.testing.assert_allclose(x_tr_clean, st2.transform_multimodal(tr_part, manifest), atol=1e-6)

    def test_classical_and_ipcw_binary_matrix_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            rel_dir, m_sha = _write_synthetic_rel0001(root / "rel")
            work_dir = root / "work"
            c1 = _write_cfg(
                root / "c1.yaml", "EXP9001", "MC0001", m_sha,
                {"loss_family": "classical_cox", "classical_backend": "lifelines_cox", "feature_mode": "clinical"},
                mode="deterministic", seeds=[42], n_trials=2,
            )
            c4 = _write_cfg(
                root / "c4.yaml", "EXP9004", "MC0004", m_sha,
                {"loss_family": "xgboost_cox", "classical_backend": "xgboost_cox", "feature_mode": "multimodal"},
                mode="smoke", seeds=[42, 101], n_trials=2,
            )
            c5 = _write_cfg(
                root / "c5.yaml", "EXP9005", "MC0005", m_sha,
                {"loss_family": "ipcw_binary", "binary_families": ["lr", "xgb"]},
                mode="smoke", seeds=[42, 101], n_trials=2,
            )
            bundle = run_experiment_matrix([c1, c4, c5], rel_dir, work_dir, device="cpu")
            self.assertEqual(len(bundle["experiments"]), 3)
            self.assertTrue((work_dir / "s11_val_leaderboard.csv").is_file())
            self.assertIn("lr", bundle["experiments"][2]["arms"]["primary"]["families"])

    def test_neural_multiseed_optuna_checkpoint_and_deephit_competing_risk(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            rel_dir, m_sha = _write_synthetic_rel0001(root / "rel")
            work_dir = root / "work"
            c_cox = _write_cfg(
                root / "c10.yaml", "EXP9010", "MC0013", m_sha,
                {"loss_family": "cox_ph", "architecture_mode": "cross_attn_gated", "tokenizer_mode": "plr", "missing_policy": "mask_key"},
                mode="smoke", seeds=[42, 101], n_trials=2,
            )
            c_dh = _write_cfg(
                root / "c12.yaml", "EXP9012", "MC0015", m_sha,
                {"loss_family": "deephit_competing", "architecture_mode": "cross_attn_gated", "n_bins": 6, "num_causes": 2},
                mode="smoke", seeds=[42, 101], n_trials=2,
            )
            res_cox = run_experiment_bundle(c_cox, rel_dir, work_dir, device="cpu")
            res_dh = run_experiment_bundle(c_dh, rel_dir, work_dir, device="cpu")
            agg = res_cox["arms"]["primary"]["aggregate"]
            self.assertEqual(agg["n_seeds"], 2)
            self.assertIn("uno_ipcw_c_mean", agg)
            self.assertIn("gate_mean_mean", agg)

            # Verify saved checkpoint reloads deterministically via SHA-256
            s0 = res_cox["arms"]["primary"]["seed_runs"][0]
            ckpt = work_dir / "EXP9010" / "checkpoints" / "CKPT_EXP9010_primary_seed42_best.pt"
            bp = res_cox["arms"]["primary"]["best_params"]
            dummy = MultimodalSurvivalNet(
                clin_cat_vocab_sizes=[5, 7, 5, 4, 4, 9, 8],
                mol_cat_vocab_sizes=[4, 4, 4, 4, 5, 6, 9, 13],
                mrna_dim=24, cna_dim=24, d_model=bp["d_model"], n_heads=4,
                omics_hidden_dim=bp["omics_hidden_dim"], n_omics_tokens=4, out_dim=1,
            )
            info = load_and_verify_checkpoint(ckpt, expected_sha256=s0["ckpt_sha256"], model=dummy)
            self.assertIsNotNone(info["breslow"])

            # Verify competing-risk CIF bound <= 1.0
            dh_s0 = res_dh["arms"]["primary"]["seed_runs"][0]
            self.assertLessEqual(dh_s0["competing_risk"]["max_total_cif"], 1.0 + 1e-4)

    def test_s11_specs_generate_and_validate_cleanly_in_temp(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            troot = Path(tmpdir)
            (troot / "07_Experiments").mkdir(parents=True)
            (troot / "07_Experiments" / "experiment_registry.csv").write_text(
                "ExperimentID,RQ,ComparisonFactor,ParentComparison,ReleaseID,ModelCandidate,ConfigPath,ConfigHash,SourceCommit,Seed,RunIDs,Start,End,StoppingReason,ValEvaluationIDs,FailureReport,Conclusion,Owner,Version,Status,Created,Updated,EvidencePath\n",
                encoding="utf-8",
            )
            rows = materialize_s11_bundles(troot, source_commit="b352d99")
            self.assertEqual(len(rows), len(_s11_specs()))
            for r in rows:
                loaded = validate_experiment_config_file(troot / r["ConfigPath"], strict_official=True)
                self.assertTrue(loaded["evaluation"]["zero_test_access"])


if __name__ == "__main__":
    unittest.main()
