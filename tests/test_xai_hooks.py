"""Unit tests verifying Train-only SHAP background enforcement & faithfulness QA (STEP-025)."""

from __future__ import annotations

import importlib.util
import unittest

import numpy as np

_HAS_PHASE2 = all(importlib.util.find_spec(p) is not None for p in ("torch", "scipy"))
if _HAS_PHASE2:
    import torch
    from src.relapse_net.data.release_loader import PartitionData
    from src.relapse_net.models.multimodal_survival import MultimodalSurvivalNet
    from src.relapse_net.xai.shap_faithfulness import (
        compute_attention_collapse_metrics,
        compute_branch_attribution_share,
        compute_cross_seed_rank_stability,
        evaluate_perturbation_faithfulness,
        extract_branch_gradient_attributions,
        sample_train_background,
    )


def _syn_part(partition: str, n: int = 24, seed: int = 17) -> "PartitionData":
    rng = np.random.default_rng(seed)
    clin_cats = np.column_stack([rng.integers(0, v, size=n) for v in (5, 7, 5, 4, 4, 9, 8)])
    mol_cats = np.column_stack([rng.integers(0, v, size=n) for v in (4, 4, 4, 4, 5, 6, 9, 13)])
    e = np.array(([1, 0] * (n // 2))[:n], dtype=np.int64)
    return PartitionData(
        partition=partition,
        patient_ids=np.array([f"{partition}_{i}" for i in range(n)]),
        numeric=rng.normal(size=(n, 6)).astype(np.float32),
        missing_flags=np.zeros((n, 6), dtype=np.float32),
        categorical_ids=np.hstack([clin_cats, mol_cats]).astype(np.int64),
        mrna=rng.normal(size=(n, 16)).astype(np.float32),
        mrna_mask=np.ones(n, dtype=np.float32),
        cna=rng.normal(size=(n, 16)).astype(np.float32),
        cna_mask=np.ones(n, dtype=np.float32),
        t_rfs=rng.uniform(10.0, 100.0, size=n).astype(np.float32),
        e_rfs=e,
        k_competing=e.copy(),
    )


@unittest.skipUnless(_HAS_PHASE2, "Requires Phase-2 environment/model")
class TestXAIHooksAndFaithfulness(unittest.TestCase):
    def test_shap_background_strictly_rejects_val_and_test(self) -> None:
        for bad_part in ("val", "test"):
            d = _syn_part(bad_part, n=12)
            with self.assertRaises(PermissionError):
                sample_train_background(d, n_bg=8)

        tr = _syn_part("train", n=30)
        bg_idx = sample_train_background(tr, n_bg=10, seed=42)
        self.assertEqual(len(bg_idx), 10)

    def test_gradient_attributions_attention_entropy_and_rank_stability(self) -> None:
        tr = _syn_part("train", n=20, seed=1)
        va = _syn_part("val", n=8, seed=2)
        bg_idx = sample_train_background(tr, n_bg=10, seed=42)
        bg_tensors = {k: v[bg_idx] for k, v in tr.to_torch_dict("cpu").items()}
        va_tensors = va.to_torch_dict("cpu")

        model = MultimodalSurvivalNet(
            clin_cat_vocab_sizes=[5, 7, 5, 4, 4, 9, 8],
            mol_cat_vocab_sizes=[4, 4, 4, 4, 5, 6, 9, 13],
            mrna_dim=16,
            cna_dim=16,
            d_model=16,
            n_heads=4,
            omics_hidden_dim=16,
            n_omics_tokens=2,
            architecture_mode="cross_attn_gated",
            out_dim=1,
        )
        model.eval()
        with torch.no_grad():
            out = model(
                va_tensors["numeric"],
                va_tensors["missing_flags"],
                va_tensors["categorical_ids"],
                va_tensors["mrna"],
                va_tensors["cna"],
                va_tensors["mrna_mask"],
                va_tensors["cna_mask"],
            )
        assert out.fusion.attn_cm is not None and out.fusion.attn_mc is not None
        coll = compute_attention_collapse_metrics(out.fusion.attn_cm.detach().numpy(), out.fusion.attn_mc.detach().numpy())
        self.assertLess(coll["max_row_stochastic_error"], 1e-5)
        self.assertGreater(coll["norm_entropy_cm"], 0.1)

        attrs = extract_branch_gradient_attributions(
            model, va_tensors, bg_tensors, target_fn=lambda logits: logits.squeeze(-1), n_steps=8
        )
        shares = compute_branch_attribution_share(attrs)
        total_share = sum(shares.values())
        self.assertAlmostEqual(total_share, 1.0, places=5)

        imp = np.array([5.0, 4.0, 3.0, 2.0, 1.0, 0.5])
        stab = compute_cross_seed_rank_stability([imp, imp * 1.1], top_k=3, clusters=[[0, 1], [2, 3], [4, 5]])
        self.assertAlmostEqual(stab["mean_spearman_rho"], 1.0, places=6)
        self.assertAlmostEqual(stab["mean_top3_jaccard"], 1.0, places=6)

    def test_perturbation_faithfulness_beats_random_on_known_signal(self) -> None:
        rng = np.random.default_rng(99)
        x = np.abs(rng.normal(2.0, 0.5, size=(30, 8))).astype(np.float32) + 0.5
        weights = np.array([10.0, 6.0, 0.1, 0.1, 0.0, 0.0, 0.0, 0.0], dtype=np.float32)
        true_attr = np.mean(x, axis=0) * weights
        res = evaluate_perturbation_faithfulness(
            lambda mat: float(np.mean(mat @ weights)),
            x,
            true_attr,
            ks=(1, 2, 4),
            baseline_val=0.0,
            n_random=10,
            seed=42,
        )
        self.assertGreater(res["deletion_drop_shap"][1], res["deletion_drop_random"][1])
        self.assertGreater(res["insertion_score_shap"][1], res["insertion_score_random"][1])


if __name__ == "__main__":
    unittest.main()
