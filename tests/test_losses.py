"""Synthetic known-answer unit tests for Cox+Breslow, LogisticHazard & DeepHit CR losses (STEP-025)."""

from __future__ import annotations

import importlib.util
import math
import unittest

import numpy as np

_HAS_TORCH = importlib.util.find_spec("torch") is not None
if _HAS_TORCH:
    import torch
    from src.relapse_net.losses.survival_losses import (
        cox_partial_log_likelihood,
        deephit_cif,
        deephit_loss,
        discretize_survival_targets,
        fit_breslow_baseline_hazard,
        interpolate_survival_at_horizons,
        logistic_hazard_nll,
        logistic_hazard_survival,
        make_quantile_time_grid,
        predict_survival_from_breslow,
    )


@unittest.skipUnless(_HAS_TORCH, "Requires Phase-2 environment/model (PyTorch)")
class TestSurvivalLosses(unittest.TestCase):
    def test_cox_partial_log_likelihood_matches_analytical_value(self) -> None:
        # 3 ordered patients: T=[30, 20, 10], E=[1, 0, 1], eta=[0.5, -0.2, 0.1]
        eta = torch.tensor([0.5, -0.2, 0.1], dtype=torch.float64, requires_grad=True)
        t = torch.tensor([30.0, 20.0, 10.0], dtype=torch.float64)
        e = torch.tensor([1, 0, 1], dtype=torch.long)

        loss = cox_partial_log_likelihood(eta, t, e, eps=0.0)
        # At T=30 (risk set {30}): 0.5 - log(exp(0.5)) = 0.0
        # At T=10 (risk set {30, 20, 10}): 0.1 - log(exp(0.5) + exp(-0.2) + exp(0.1))
        expected = -(0.0 + (0.1 - math.log(math.exp(0.5) + math.exp(-0.2) + math.exp(0.1)))) / 2.0
        self.assertAlmostEqual(float(loss.item()), expected, places=6)
        loss.backward()
        self.assertTrue(torch.all(torch.isfinite(eta.grad)))

    def test_cox_empty_events_raises(self) -> None:
        eta = torch.zeros(4)
        t = torch.tensor([10.0, 20.0, 30.0, 40.0])
        e = torch.zeros(4, dtype=torch.long)
        with self.assertRaises(ValueError):
            cox_partial_log_likelihood(eta, t, e)

    def test_breslow_monotonic_and_risk_ordered_survival(self) -> None:
        rng = np.random.default_rng(11)
        eta_tr = rng.normal(0.0, 0.5, size=80)
        t_tr = np.linspace(5.0, 120.0, 80)
        e_tr = np.array([1 if i % 2 == 0 else 0 for i in range(80)], dtype=np.int64)
        breslow = fit_breslow_baseline_hazard(eta_tr, t_tr, e_tr)

        horizons = [12.0, 36.0, 60.0, 120.0]
        # Higher log-hazard patient (-1.0 vs +1.5) must strictly yield lower S(t)
        s = predict_survival_from_breslow(np.array([-1.0, 1.5]), breslow, horizons)
        self.assertEqual(s.shape, (2, 4))
        self.assertTrue(np.all((s > 0.0) & (s <= 1.0)))
        self.assertTrue(np.all(s[0] >= s[1]))
        self.assertTrue(np.all(np.diff(s, axis=1) <= 1e-6))

    def test_logistic_hazard_monotonic_survival_and_nll(self) -> None:
        t_tr = np.linspace(2.0, 120.0, 60)
        e_tr = np.array([1 if i % 3 != 0 else 0 for i in range(60)])
        grid = make_quantile_time_grid(t_tr, e_tr, n_bins=10)
        idx, ev = discretize_survival_targets(t_tr, e_tr, grid)

        logits = torch.randn(60, 10, requires_grad=True)
        loss = logistic_hazard_nll(logits, torch.from_numpy(idx), torch.from_numpy(ev))
        self.assertTrue(torch.isfinite(loss))
        loss.backward()
        self.assertTrue(torch.all(torch.isfinite(logits.grad)))

        surv = logistic_hazard_survival(logits)
        self.assertTrue(np.all(np.diff(surv, axis=1) <= 1e-6))
        interp = interpolate_survival_at_horizons(surv, grid, [36.0, 60.0, 120.0])
        self.assertEqual(interp.shape, (60, 3))
        self.assertTrue(np.all((interp > 0.0) & (interp <= 1.0)))

    def test_deephit_competing_risk_cif_and_ranking_loss(self) -> None:
        # K=2 competing risks, M=10 bins -> out_dim = 2*10 + 1 = 21
        bsz, n_bins, n_causes = 24, 10, 2
        logits = torch.randn(bsz, n_causes * n_bins + 1, requires_grad=True)
        idx = torch.randint(0, n_bins, (bsz,))
        comp_ev = torch.tensor([0, 1, 2] * 8, dtype=torch.long)

        loss = deephit_loss(logits, idx, comp_ev, num_causes=2, alpha_rank=0.1, sigma_rank=0.1)
        self.assertTrue(torch.isfinite(loss))
        loss.backward()
        self.assertTrue(torch.all(torch.isfinite(logits.grad)))

        pmf, cif = deephit_cif(logits.detach(), num_bins=n_bins, num_causes=n_causes)
        self.assertEqual(pmf.shape, (bsz, n_causes, n_bins))
        total_final_cif = cif[:, :, -1].sum(dim=-1)
        self.assertTrue(torch.all(total_final_cif <= 1.0 + 1e-5))


if __name__ == "__main__":
    unittest.main()
