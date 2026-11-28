"""Unit tests for SHA-256 checkpoint save/verify/restore & end-to-end synthetic smoke recovery (STEP-026)."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

_HAS_PHASE2 = all(importlib.util.find_spec(p) is not None for p in ("torch", "sksurv", "lifelines", "scipy"))
if _HAS_PHASE2:
    import torch
    from src.relapse_net.losses.survival_losses import fit_breslow_baseline_hazard, predict_survival_from_breslow
    from src.relapse_net.models.multimodal_survival import MultimodalSurvivalNet
    from src.relapse_net.training.smoke_recovery import (
        load_and_verify_checkpoint,
        run_smoke_and_recovery,
        save_checkpoint,
    )


def _write_synthetic_rel_dir(root: Path, n_tr: int = 36, n_va: int = 16, d_omics: int = 16) -> Path:
    rng = np.random.default_rng(101)
    cat_names = [
        "GRADE", "TUMOR_STAGE", "CELLULARITY", "INFERRED_MENOPAUSAL_STATE",
        "LATERALITY", "HISTOLOGICAL_SUBTYPE", "ONCOTREE_CODE",
        "ER_STATUS", "ER_IHC", "PR_STATUS", "HER2_STATUS", "HER2_SNP6",
        "THREEGENE", "CLAUDIN_SUBTYPE", "INTCLUST",
    ]
    vocabs = [5, 7, 5, 4, 4, 9, 8, 4, 4, 4, 4, 5, 6, 9, 13]
    files_sha = {}

    for part, n in (("train", n_tr), ("val", n_va)):
        pids = np.array([f"{part}_{i:03d}" for i in range(n)])
        num = rng.normal(size=(n, 6)).astype(np.float32)
        miss = np.zeros((n, 6), dtype=np.float32)
        cats = np.column_stack([rng.integers(0, v, size=n) for v in vocabs]).astype(np.int64)
        # Inject strong signal in feature 0 so tiny-overfit cleanly drops Cox loss
        t_rfs = np.clip(60.0 * np.exp(-0.8 * num[:, 0]) + rng.uniform(5.0, 20.0, n), 1.0, 200.0).astype(np.float32)
        e_rfs = np.array(([1, 0] * (n // 2))[:n], dtype=np.int64)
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
        "release_id": "REL_SYN_SMOKE",
        "schema": {
            "categorical_feature_names": cat_names,
            "categorical_vocab_sizes": dict(zip(cat_names, vocabs)),
        },
        "files_sha256": files_sha,
    }
    (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    return root


@unittest.skipUnless(_HAS_PHASE2, "Requires Phase-2 environment/model")
class TestSmokeAndCheckpointRecovery(unittest.TestCase):
    def test_checkpoint_tamper_detection_and_breslow_restore(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            p = Path(tmpdir) / "test_ckpt.pt"
            model = MultimodalSurvivalNet(
                clin_cat_vocab_sizes=[5, 7, 5, 4, 4, 9, 8],
                mol_cat_vocab_sizes=[4, 4, 4, 4, 5, 6, 9, 13],
                mrna_dim=16, cna_dim=16, d_model=16, n_heads=4, omics_hidden_dim=16, n_omics_tokens=2,
            )
            opt = torch.optim.AdamW(model.parameters(), lr=1e-3)
            breslow = fit_breslow_baseline_hazard(np.array([-0.5, 0.2, 0.8]), np.array([10., 30., 50.]), np.array([1, 1, 0]))
            sha = save_checkpoint(p, model=model, optimizer=opt, epoch=3, breslow=breslow)

            m2 = MultimodalSurvivalNet(
                clin_cat_vocab_sizes=[5, 7, 5, 4, 4, 9, 8],
                mol_cat_vocab_sizes=[4, 4, 4, 4, 5, 6, 9, 13],
                mrna_dim=16, cna_dim=16, d_model=16, n_heads=4, omics_hidden_dim=16, n_omics_tokens=2,
            )
            opt2 = torch.optim.AdamW(m2.parameters(), lr=1e-3)
            info = load_and_verify_checkpoint(p, expected_sha256=sha, model=m2, optimizer=opt2)
            self.assertEqual(info["epoch"], 3)
            s_orig = predict_survival_from_breslow(np.array([0.0]), breslow, [36.0, 60.0])
            s_rest = predict_survival_from_breslow(np.array([0.0]), info["breslow"], [36.0, 60.0])
            np.testing.assert_allclose(s_orig, s_rest, atol=1e-7)

            # Corrupt 1 byte at EOF -> SHA-256 tamper check must fail loudly
            raw = bytearray(p.read_bytes())
            raw[-1] ^= 0xFF
            p.write_bytes(bytes(raw))
            with self.assertRaises(ValueError):
                load_and_verify_checkpoint(p, expected_sha256=sha, model=m2)

    def test_end_to_end_synthetic_smoke_tiny_overfit_and_resume_parity(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            rel_dir = Path(tmpdir) / "rel"
            work_dir = Path(tmpdir) / "work"
            rel_dir.mkdir(parents=True)
            _write_synthetic_rel_dir(rel_dir, n_tr=48, n_va=20, d_omics=16)

            summary = run_smoke_and_recovery(
                rel_dir, work_dir, seed=42, device="cpu", tiny_n=32, batch_size=16,
            )
            self.assertLess(summary["tiny_overfit"]["loss_step29"], summary["tiny_overfit"]["loss_step0"] * 0.70)
            self.assertGreater(summary["tiny_overfit"]["grad_ratio_clin_vs_mol"], 0.0)
            self.assertLessEqual(summary["checkpoint_recovery"]["reload_pred_max_diff"], 1e-6)
            self.assertLessEqual(summary["checkpoint_recovery"]["reload_surv_max_diff"], 1e-6)
            self.assertLessEqual(summary["checkpoint_recovery"]["max_resume_weight_diff"], 1e-6)
            self.assertTrue(summary["checkpoint_recovery"]["breslow_present"])
            self.assertLess(summary["deepsurv_val_smoke"]["attn_max_row_err"], 1e-5)
            self.assertLessEqual(summary["discrete_heads_smoke"]["deephit_k2_max_total_cif"], 1.0 + 1e-4)
            self.assertTrue((work_dir / "EXP0000_SMOKE_summary.json").is_file())


if __name__ == "__main__":
    unittest.main()
