"""Unit tests verifying STEP-029 G10 fresh checkpoint reload, SHA-256 verification & Model Card generation."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import yaml

_HAS_PHASE2 = all(importlib.util.find_spec(p) is not None for p in ("torch", "sksurv", "xgboost", "lifelines"))
if _HAS_PHASE2:
    import torch
    from src.relapse_net.training.audit_g10 import audit_and_register_s11_models
    from src.relapse_net.training.experiment_runner import run_experiment_bundle


def _write_mini_rel(root: Path) -> tuple[Path, str]:
    root.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(19)
    cat_names = [
        "GRADE", "TUMOR_STAGE", "CELLULARITY", "INFERRED_MENOPAUSAL_STATE",
        "LATERALITY", "HISTOLOGICAL_SUBTYPE", "ONCOTREE_CODE",
        "ER_STATUS", "ER_IHC", "PR_STATUS", "HER2_STATUS", "HER2_SNP6",
        "THREEGENE", "CLAUDIN_SUBTYPE", "INTCLUST",
    ]
    vocabs = [5, 7, 5, 4, 4, 9, 8, 4, 4, 4, 4, 5, 6, 9, 13]
    files_sha: dict[str, str] = {}
    for part, n in (("train", 40), ("val", 20)):
        pids = np.array([f"{part}_{i:03d}" for i in range(n)])
        num = rng.normal(size=(n, 6)).astype(np.float32)
        miss = np.zeros((n, 6), dtype=np.float32)
        cats = np.column_stack([rng.integers(0, v, size=n) for v in vocabs]).astype(np.int64)
        t_rfs = np.clip(60.0 * np.exp(-0.5 * num[:, 0]) + rng.uniform(5.0, 25.0, n), 2.0, 150.0).astype(np.float32)
        e_rfs = np.array(([1, 0] * (n // 2))[:n], dtype=np.int64)
        k_comp = e_rfs.copy()
        mrna = rng.normal(size=(n, 16)).astype(np.float32)
        cna = rng.normal(size=(n, 16)).astype(np.float32)
        mask = np.ones(n, dtype=np.float32)
        c_p = root / f"{part}_clinical.npz"
        o_p = root / f"{part}_omics.npz"
        np.savez_compressed(c_p, patient_ids=pids, numeric_matrix=num, missing_flags=miss, categorical_ids=cats, t_rfs_months=t_rfs, e_rfs=e_rfs, k_competing=k_comp)
        np.savez_compressed(o_p, patient_ids=pids, mrna_matrix=mrna, mrna_block_mask=mask, cna_matrix=cna, cna_block_mask=mask)
        files_sha[c_p.name] = hashlib.sha256(c_p.read_bytes()).hexdigest().upper()
        files_sha[o_p.name] = hashlib.sha256(o_p.read_bytes()).hexdigest().upper()
    manifest = {
        "release_id": "REL0001",
        "schema": {"categorical_feature_names": cat_names, "categorical_vocab_sizes": dict(zip(cat_names, vocabs))},
        "files_sha256": files_sha,
    }
    m_p = root / "manifest.json"
    m_p.write_text(json.dumps(manifest), encoding="utf-8")
    return root, hashlib.sha256(m_p.read_bytes()).hexdigest().upper()


@unittest.skipUnless(_HAS_PHASE2, "Requires Phase-2 environment/model")
class TestStep029AuditG10(unittest.TestCase):
    def test_synthetic_audit_registers_models_and_verifies_reload(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            rel_dir, m_sha = _write_mini_rel(root / "rel")
            runs_dir = root / "runs"

            # Minimal repo skeleton expected by audit_and_register_s11_models
            (root / "06_Models" / "cards").mkdir(parents=True)
            (root / "06_Models" / "model_registry.csv").write_text(
                "ModelID,CandidateID,ExperimentID,RunID,CheckpointID,ReleaseID,FeatureMapHash,PreprocessingID,BreslowOrGridHash,ArtifactLocation,CardPath,EvaluationIDs,IntendedUse,Owner,Version,Status,Created,Updated,EvidencePath\n",
                encoding="utf-8",
            )
            (root / "08_Checkpoints").mkdir(parents=True)
            (root / "08_Checkpoints" / "checkpoint_registry.csv").write_text(
                "CheckpointID,ExperimentID,RunID,EpochStep,Role,StateComponents,ConfigHash,ModelHash,ArtifactPath,SHA256,Bytes,BackupPath,RestoreEvidence,Owner,Version,Status,Created,Updated,EvidencePath\n",
                encoding="utf-8",
            )
            e10_dir = root / "07_Experiments" / "EXP0010"
            e10_dir.mkdir(parents=True)
            cfg10 = {
                "experiment_id": "EXP0010",
                "research_question_id": "RQ1;RQ2",
                "comparison_factor": "Synthetic audit",
                "approval_record": "G09_PASS",
                "source_commit": "2205d5f",
                "release_id": "REL0001",
                "manifest_sha256": m_sha,
                "feature_map_sha256": "3F74BDE28A791BD22892D7348ED75BC1CD73DD4725CEF20062561FE0C849FCAB",
                "model": {
                    "candidate_id": "MC0013", "tier": "T5_Proposed", "fusion_type": "CrossAttn",
                    "loss_family": "cox_ph", "architecture_mode": "cross_attn_gated",
                },
                "training": {"mode": "smoke", "seeds": [42], "early_stopping_partition": "val", "deterministic_mode": True, "n_trials": 0, "patience": 2, "max_epochs": 2},
                "evaluation": {"horizons_months": [20, 40, 80], "bootstrap_resamples": 1000, "zero_test_access": True},
            }
            (e10_dir / "config.yaml").write_text(yaml.safe_dump(cfg10, sort_keys=False), encoding="utf-8")
            (e10_dir / "run_manifest.json").write_text("{}", encoding="utf-8")
            (root / "07_Experiments" / "experiment_registry.csv").write_text(
                "ExperimentID,RQ,ComparisonFactor,ParentComparison,ReleaseID,ModelCandidate,ConfigPath,ConfigHash,SourceCommit,Seed,RunIDs,Start,End,StoppingReason,ValEvaluationIDs,FailureReport,Conclusion,Owner,Version,Status,Created,Updated,EvidencePath\n"
                "EXP0010,RQ1,Synthetic,None,REL0001,MC0013,07_Experiments/EXP0010/config.yaml,abc,2205d5f,42,,,,,,,,Jahidul Islam,v1.0.0,Registered,2026-11-28,2026-11-28,README.md\n",
                encoding="utf-8",
            )

            run_experiment_bundle(e10_dir / "config.yaml", rel_dir, runs_dir, device="cpu")
            res = audit_and_register_s11_models(root=root, artifacts_runs_dir=runs_dir, release_dir=rel_dir, exp_ids=["EXP0010"])
            self.assertEqual(res["n_checkpoints_verified"], 1)
            self.assertEqual(res["n_models_registered"], 1)
            self.assertLessEqual(res["max_reload_diff"], 1e-4)
            self.assertTrue((root / "06_Models" / "cards" / "MODEL0001.md").is_file())


if __name__ == "__main__":
    unittest.main()
