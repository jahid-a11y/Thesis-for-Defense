"""Unit tests for STEP-030 missingness corruption, block-dropout, & boundary filters."""

from __future__ import annotations

import importlib.util
import unittest

import numpy as np

_HAS_PHASE2 = all(importlib.util.find_spec(p) is not None for p in ("torch", "sklearn"))
if _HAS_PHASE2:
    from src.relapse_net.data.release_loader import PartitionData
    from src.relapse_net.training.step030_sensitivity import apply_clinical_missingness, apply_omics_block_dropout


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


if __name__ == "__main__":
    unittest.main()
