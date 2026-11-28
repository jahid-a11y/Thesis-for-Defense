"""Unit tests for REL0001 isolation loader, event-stratified sampler & Tier 1-5 models (STEP-025)."""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

import numpy as np

_HAS_PHASE2 = all(importlib.util.find_spec(p) is not None for p in ("torch", "sksurv", "xgboost", "sklearn"))
if _HAS_PHASE2:
    import torch
    from src.relapse_net.data.release_loader import (
        EventStratifiedBatchSampler,
        PartitionData,
        load_rel0001_partitions,
        make_classical_feature_matrix,
    )
    from src.relapse_net.models.classical_baselines import ClassicalSurvivalComparator, IPCWBinaryComparator
    from src.relapse_net.models.multimodal_survival import MultimodalSurvivalNet, compute_branch_gradient_ratio

ROOT = Path(__file__).resolve().parents[1]
REL0001_DIR = ROOT / "05_Preprocessing" / "processed" / "REL0001"


def _make_synthetic_partition(n: int = 20, mrna_dim: int = 32, cna_dim: int = 32, seed: int = 5) -> "PartitionData":
    rng = np.random.default_rng(seed)
    clin_cats = np.column_stack([rng.integers(0, v, size=n) for v in (5, 7, 5, 4, 4, 9, 8)])
    mol_cats = np.column_stack([rng.integers(0, v, size=n) for v in (4, 4, 4, 4, 5, 6, 9, 13)])
    e = np.array([1 if i % 2 == 0 else 0 for i in range(n)], dtype=np.int64)
    return PartitionData(
        partition="train",
        patient_ids=np.array([f"SYN_{i:03d}" for i in range(n)]),
        numeric=rng.normal(size=(n, 6)).astype(np.float32),
        missing_flags=rng.integers(0, 2, size=(n, 6)).astype(np.float32),
        categorical_ids=np.hstack([clin_cats, mol_cats]).astype(np.int64),
        mrna=rng.normal(size=(n, mrna_dim)).astype(np.float32),
        mrna_mask=np.ones(n, dtype=np.float32),
        cna=rng.normal(size=(n, cna_dim)).astype(np.float32),
        cna_mask=np.ones(n, dtype=np.float32),
        t_rfs=rng.uniform(5.0, 120.0, size=n).astype(np.float32),
        e_rfs=e,
        k_competing=e.copy(),
    )


@unittest.skipUnless(_HAS_PHASE2, "Requires Phase-2 environment/model")
class TestModelsAndLoader(unittest.TestCase):
    def test_loader_blocks_test_partition_without_g11_freeze(self) -> None:
        with self.assertRaises(PermissionError):
            load_rel0001_partitions(REL0001_DIR, partitions=("train", "test"))

    def test_event_stratified_sampler_guarantees_events_per_batch(self) -> None:
        events = np.array(([1] * 20) + ([0] * 30), dtype=np.int64)
        sampler = EventStratifiedBatchSampler(events, batch_size=12, seed=42, min_events_per_batch=2)
        seen: list[int] = []
        for batch in sampler:
            self.assertGreaterEqual(int(events[batch].sum()), 2)
            seen.extend(batch)
        self.assertEqual(sorted(seen), list(range(50)))

    def test_all_tier3_to_tier5_architectures_and_stochastic_attention(self) -> None:
        data = _make_synthetic_partition(n=16, mrna_dim=32, cna_dim=32)
        t_dict = data.to_torch_dict("cpu")
        for mode in ("clinical_only", "molecular_only", "early_concat", "late_fusion", "cross_attn_gated", "cross_attn_nogate"):
            model = MultimodalSurvivalNet(
                clin_cat_vocab_sizes=[5, 7, 5, 4, 4, 9, 8],
                mol_cat_vocab_sizes=[4, 4, 4, 4, 5, 6, 9, 13],
                mrna_dim=32,
                cna_dim=32,
                d_model=16,
                n_heads=4,
                omics_hidden_dim=16,
                n_omics_tokens=2,
                architecture_mode=mode,
                out_dim=1,
            )
            model.train()
            out = model(
                t_dict["numeric"],
                t_dict["missing_flags"],
                t_dict["categorical_ids"],
                t_dict["mrna"],
                t_dict["cna"],
                t_dict["mrna_mask"],
                t_dict["cna_mask"],
            )
            self.assertEqual(out.logits.shape, (16, 1))
            loss = (out.logits**2).mean()
            model.zero_grad()
            loss.backward()
            for p in model.parameters():
                if p.grad is not None:
                    self.assertTrue(torch.all(torch.isfinite(p.grad)), f"Non-finite grad in {mode}")

            if mode in ("cross_attn_gated", "cross_attn_nogate"):
                model.eval()
                with torch.no_grad():
                    eval_out = model(
                        t_dict["numeric"],
                        t_dict["missing_flags"],
                        t_dict["categorical_ids"],
                        t_dict["mrna"],
                        t_dict["cna"],
                        t_dict["mrna_mask"],
                        t_dict["cna_mask"],
                    )
                assert eval_out.fusion.attn_cm is not None and eval_out.fusion.attn_mc is not None
                row_err_cm = float(torch.max(torch.abs(eval_out.fusion.attn_cm.sum(dim=-1) - 1.0)).item())
                row_err_mc = float(torch.max(torch.abs(eval_out.fusion.attn_mc.sum(dim=-1) - 1.0)).item())
                self.assertLess(row_err_cm, 1e-5)
                self.assertLess(row_err_mc, 1e-5)
                ratio = compute_branch_gradient_ratio(model)
                self.assertGreater(ratio, 0.0)

    def test_missing_omics_block_mask_produces_finite_outputs(self) -> None:
        data = _make_synthetic_partition(n=8, mrna_dim=32, cna_dim=32)
        t_dict = data.to_torch_dict("cpu")
        t_dict["mrna_mask"][:3] = 0.0
        t_dict["cna_mask"][4:] = 0.0
        for policy in ("mask_key", "learnable_token"):
            model = MultimodalSurvivalNet(
                clin_cat_vocab_sizes=[5, 7, 5, 4, 4, 9, 8],
                mol_cat_vocab_sizes=[4, 4, 4, 4, 5, 6, 9, 13],
                mrna_dim=32,
                cna_dim=32,
                d_model=16,
                n_heads=4,
                omics_hidden_dim=16,
                n_omics_tokens=2,
                missing_policy=policy,
                architecture_mode="cross_attn_gated",
                out_dim=5,
            )
            model.eval()
            out = model(
                t_dict["numeric"],
                t_dict["missing_flags"],
                t_dict["categorical_ids"],
                t_dict["mrna"],
                t_dict["cna"],
                t_dict["mrna_mask"],
                t_dict["cna_mask"],
            )
            self.assertTrue(torch.all(torch.isfinite(out.logits)))

    def test_classical_tier1_and_tier2_wrappers(self) -> None:
        data = _make_synthetic_partition(n=30, mrna_dim=16, cna_dim=16)
        x_clin = make_classical_feature_matrix(data, mode="clinical")
        for fam in ("coxnet", "rsf", "xgboost_cox"):
            comp = ClassicalSurvivalComparator(fam, n_estimators=10, alphas=[0.1]).fit(x_clin, data.t_rfs, data.e_rfs)
            risk, surv = comp.predict(x_clin, horizons=[36.0, 60.0])
            self.assertEqual(risk.shape, (30,))
            self.assertEqual(surv.shape, (30, 2))
            self.assertTrue(np.all((surv > 0.0) & (surv <= 1.0)))

        y_bin = (data.e_rfs > 0).astype(np.int64)
        w = np.ones(30, dtype=np.float32)
        for bf in ("lr", "rf", "svm", "xgb"):
            clf = IPCWBinaryComparator(bf, n_estimators=10).fit(x_clin, y_bin, w)
            probs = clf.predict_proba(x_clin)
            self.assertEqual(probs.shape, (30,))


if __name__ == "__main__":
    unittest.main()
