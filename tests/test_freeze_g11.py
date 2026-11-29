"""Unit tests verifying STEP-031 G11 cryptographic freeze & fail-closed Test guard."""

from __future__ import annotations

import csv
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
    from src.relapse_net.eval.freeze_g11 import (
        FROZEN_CORE_MODULES,
        build_step031_g11_freeze,
        verify_g11_freeze_before_test,
    )
    from src.relapse_net.training.audit_g10 import audit_and_register_s11_models
    from src.relapse_net.training.experiment_runner import run_experiment_bundle


def _write_mini_rel_with_sealed_test(rel_dir: Path) -> None:
    rel_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(29)
    cat_names = [
        "GRADE", "TUMOR_STAGE", "CELLULARITY", "INFERRED_MENOPAUSAL_STATE",
        "LATERALITY", "HISTOLOGICAL_SUBTYPE", "ONCOTREE_CODE",
        "ER_STATUS", "ER_IHC", "PR_STATUS", "HER2_STATUS", "HER2_SNP6",
        "THREEGENE", "CLAUDIN_SUBTYPE", "INTCLUST",
    ]
    vocabs = [5, 7, 5, 4, 4, 9, 8, 4, 4, 4, 4, 5, 6, 9, 13]
    files_sha: dict[str, str] = {}
    for part, n in (("train", 45), ("val", 25)):
        num = rng.normal(size=(n, 6)).astype(np.float32)
        cats = np.column_stack([rng.integers(0, v, size=n) for v in vocabs]).astype(np.int64)
        t_rfs = np.linspace(6.0, 125.0, n, dtype=np.float32)
        rng.shuffle(t_rfs)
        e_rfs = np.array(([1, 0] * (n // 2 + 1))[:n], dtype=np.int64)
        c_p = rel_dir / f"{part}_clinical.npz"
        o_p = rel_dir / f"{part}_omics.npz"
        np.savez_compressed(
            c_p,
            patient_ids=np.array([f"{part}_{i:03d}" for i in range(n)]),
            numeric_matrix=num,
            missing_flags=np.zeros((n, 6), dtype=np.float32),
            categorical_ids=cats,
            t_rfs_months=t_rfs,
            e_rfs=e_rfs,
            k_competing=e_rfs.copy(),
        )
        np.savez_compressed(
            o_p,
            patient_ids=np.array([f"{part}_{i:03d}" for i in range(n)]),
            mrna_matrix=rng.normal(size=(n, 16)).astype(np.float32),
            mrna_block_mask=np.ones(n, dtype=np.float32),
            cna_matrix=rng.normal(size=(n, 16)).astype(np.float32),
            cna_block_mask=np.ones(n, dtype=np.float32),
        )
        files_sha[c_p.name] = hashlib.sha256(c_p.read_bytes()).hexdigest().upper()
        files_sha[o_p.name] = hashlib.sha256(o_p.read_bytes()).hexdigest().upper()

    # Deliberately create non-NPZ opaque bytes in test_*.npz to prove STEP-031 never np.loads Sealed Test
    for fname in ("test_clinical.npz", "test_omics.npz"):
        tp = rel_dir / fname
        tp.write_bytes(f"SEALED_CUSTODY_ONLY_{fname}".encode("utf-8"))
        files_sha[fname] = hashlib.sha256(tp.read_bytes()).hexdigest().upper()

    manifest = {
        "release_id": "REL0001",
        "fit_state_hash": "AB" * 32,
        "schema": {
            "n_clin_num": 5, "n_mol_num": 1, "n_clin_cat": 7,
            "categorical_feature_names": cat_names,
            "categorical_vocab_sizes": dict(zip(cat_names, vocabs)),
        },
        "files_sha256": files_sha,
    }
    (rel_dir / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")


@unittest.skipUnless(_HAS_PHASE2, "Requires Phase-2 environment/model")
class TestStep031FreezeG11(unittest.TestCase):
    def test_freeze_fails_closed_without_g11_pass_and_aborts_on_tamper(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            rel_dir = root / "05_Preprocessing" / "processed" / "REL0001"
            _write_mini_rel_with_sealed_test(rel_dir)
            m_sha = hashlib.sha256((rel_dir / "manifest.json").read_bytes()).hexdigest().upper()

            for rel_mod in FROZEN_CORE_MODULES:
                fp = root / rel_mod
                fp.parent.mkdir(parents=True, exist_ok=True)
                fp.write_text(f"# frozen stub {rel_mod}\n", encoding="utf-8")

            (root / "01_Project_Management").mkdir(parents=True, exist_ok=True)
            gates_p = root / "01_Project_Management" / "gates.csv"
            gates_cols = ["AssessmentID", "GateID", "EntityVersions", "Outcome", "CriteriaReport", "Assessor", "Approval", "AssessmentDate", "Supersedes", "Invalidates", "Owner", "Version", "Status", "Created", "Updated", "EvidencePath"]
            with gates_p.open("w", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=gates_cols)
                w.writeheader()
                w.writerow({c: ("ASSESS0011" if c == "AssessmentID" else ("G11" if c == "GateID" else ("NOT ASSESSED" if c in {"Outcome", "Status"} else ""))) for c in gates_cols})

            (root / "06_Models" / "cards").mkdir(parents=True, exist_ok=True)
            m_cols = ["ModelID", "CandidateID", "ExperimentID", "RunID", "CheckpointID", "ReleaseID", "FeatureMapHash", "PreprocessingID", "BreslowOrGridHash", "ArtifactLocation", "CardPath", "EvaluationIDs", "IntendedUse", "Owner", "Version", "Status", "Created", "Updated", "EvidencePath"]
            with (root / "06_Models" / "model_registry.csv").open("w", encoding="utf-8", newline="") as f:
                csv.DictWriter(f, fieldnames=m_cols).writeheader()
            (root / "08_Checkpoints").mkdir(parents=True, exist_ok=True)
            c_cols = ["CheckpointID", "ExperimentID", "RunID", "EpochStep", "Role", "StateComponents", "ConfigHash", "ModelHash", "ArtifactPath", "SHA256", "Bytes", "BackupPath", "RestoreEvidence", "Owner", "Version", "Status", "Created", "Updated", "EvidencePath"]
            with (root / "08_Checkpoints" / "checkpoint_registry.csv").open("w", encoding="utf-8", newline="") as f:
                csv.DictWriter(f, fieldnames=c_cols).writeheader()
            (root / "07_Experiments").mkdir(parents=True, exist_ok=True)
            e_cols = ["ExperimentID", "RQ", "ComparisonFactor", "ParentComparison", "ReleaseID", "ModelCandidate", "ConfigPath", "ConfigHash", "SourceCommit", "Seed", "RunIDs", "Start", "End", "StoppingReason", "ValEvaluationIDs", "FailureReport", "Conclusion", "Owner", "Version", "Status", "Created", "Updated", "EvidencePath"]
            with (root / "07_Experiments" / "experiment_registry.csv").open("w", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=e_cols)
                w.writeheader()
                for eid in ("EXP0001", "EXP0005", "EXP0010"):
                    w.writerow({c: (eid if c == "ExperimentID" else "") for c in e_cols})

            art_runs = root / "artifacts" / "runs"
            specs = [
                ("EXP0001", "MC0001", "T1_Classical", "cox_ph", "clinical", "lifelines_cox", "clinical"),
                ("EXP0005", "MC0005", "T2_ProposalBinary", "ipcw_binary", "early_concat", None, "multimodal"),
                ("EXP0010", "MC0013", "T5_Proposed", "cox_ph", "cross_attn_gated", None, "multimodal"),
            ]
            for eid, mcid, tier, loss, arch, cbk, fmode in specs:
                edir = root / "07_Experiments" / eid
                edir.mkdir(parents=True, exist_ok=True)
                cfg = {
                    "experiment_id": eid, "research_question_id": "RQ1", "comparison_factor": "Syn",
                    "approval_record": "G09_PASS", "source_commit": "2205d5f", "release_id": "REL0001",
                    "manifest_sha256": m_sha, "feature_map_sha256": "1" * 64,
                    "model": {"candidate_id": mcid, "tier": tier, "fusion_type": "Test", "loss_family": loss, "architecture_mode": arch, "tokenizer_mode": "plr", "missing_policy": "mask_key", "feature_mode": fmode, **({"classical_backend": cbk} if cbk else {}), **({"binary_families": ["lr", "rf"]} if eid == "EXP0005" else {})},
                    "training": {"mode": "smoke", "seeds": [42, 101], "early_stopping_partition": "val", "deterministic_mode": True, "n_trials": 0, "patience": 2, "max_epochs": 2},
                    "evaluation": {"horizons_months": [45, 75, 105], "bootstrap_resamples": 1000, "zero_test_access": True},
                }
                (edir / "config.yaml").write_text(yaml.safe_dump(cfg), encoding="utf-8")
                (edir / "run_manifest.json").write_text(json.dumps({"experiment_id": eid}), encoding="utf-8")
                run_experiment_bundle(config_path=edir / "config.yaml", release_dir=rel_dir, work_dir=art_runs, device="cpu")

            audit_and_register_s11_models(root=root, artifacts_runs_dir=art_runs, release_dir=rel_dir, exp_ids=("EXP0001", "EXP0005", "EXP0010"))

            freeze_out = build_step031_g11_freeze(
                root=root,
                release_dir=rel_dir,
                artifacts_runs_dir=art_runs,
                classical_freeze_dir=root / "artifacts" / "classical_frozen",
                primary_model_id="MODEL0002",
            )
            self.assertTrue(freeze_out["zero_test_access_verified"])
            self.assertEqual(set(freeze_out["frozen_models"].keys()), {"MODEL0001", "MODEL0002"})
            q33, q67 = freeze_out["frozen_models"]["MODEL0002"]["train_risk_tertiles"]
            self.assertLessEqual(q33, q67)
            freeze_json_p = root / "09_Evaluation" / "freeze.json"
            self.assertTrue((root / "09_Evaluation" / "freeze.md").is_file())

            # Fail closed while G11 is NOT ASSESSED
            with self.assertRaises(PermissionError):
                verify_g11_freeze_before_test(root=root, freeze_json_path=freeze_json_p, require_g11_pass=True)

            # Sign G11 == PASS -> verification succeeds cleanly
            with gates_p.open("w", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=gates_cols)
                w.writeheader()
                w.writerow({c: ("ASSESS0011" if c == "AssessmentID" else ("G11" if c == "GateID" else ("PASS" if c in {"Outcome", "Status"} else ("Approved" if c == "Approval" else "")))) for c in gates_cols})
            verified = verify_g11_freeze_before_test(root=root, freeze_json_path=freeze_json_p, require_g11_pass=True)
            self.assertEqual(verified["primary_proposed_model_id"], "MODEL0002")

            # Tampering a frozen protocol or Sealed Test file triggers immediate abort
            (root / "09_Evaluation" / "protocol.md").write_text("# tampered\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                verify_g11_freeze_before_test(root=root, freeze_json_path=freeze_json_p, require_g11_pass=True)


if __name__ == "__main__":
    unittest.main()
