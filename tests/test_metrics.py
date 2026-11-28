"""Synthetic known-answer metric, exponential calibration, DCA & bootstrap unit tests (STEP-025)."""

from __future__ import annotations

import importlib.util
import unittest

import numpy as np

_HAS_PHASE2 = all(importlib.util.find_spec(p) is not None for p in ("sksurv", "lifelines", "scipy", "sklearn"))
if _HAS_PHASE2:
    from src.relapse_net.eval.calibration import (
        calibration_slope_and_oe,
        censoring_aware_dca,
        censoring_survival_at,
        d_calibration_chi2,
        fit_censoring_km,
        ipcw_brier_and_ibs,
        km_risk_strata_summary,
    )
    from src.relapse_net.eval.metrics import (
        antolini_td_c_index,
        build_ipcw_binary_targets,
        harrell_c_index,
        ipcw_binary_metrics,
        uno_ipcw_c_index,
    )
    from src.relapse_net.eval.stats_tests import (
        holm_bonferroni_adjust,
        paired_bootstrap_delta_p,
        stratified_bootstrap_ci,
    )


@unittest.skipUnless(_HAS_PHASE2, "Requires Phase-2 environment/model")
class TestSurvivalMetricsAndCalibration(unittest.TestCase):
    def test_concordance_signs_perfect_inverted_and_tied(self) -> None:
        t = np.array([10.0, 20.0, 30.0, 40.0, 50.0, 60.0])
        e = np.array([1, 1, 0, 1, 0, 1])
        r_perf = np.array([6.0, 5.0, 4.0, 3.0, 2.0, 1.0])
        r_inv = -r_perf
        r_tie = np.zeros_like(r_perf)

        self.assertAlmostEqual(harrell_c_index(t, e, r_perf), 1.0, places=6)
        self.assertAlmostEqual(harrell_c_index(t, e, r_inv), 0.0, places=6)
        self.assertAlmostEqual(harrell_c_index(t, e, r_tie), 0.5, places=6)

        self.assertAlmostEqual(uno_ipcw_c_index(t, e, t, e, r_perf, tau=55.0), 1.0, places=6)
        self.assertAlmostEqual(uno_ipcw_c_index(t, e, t, e, r_inv, tau=55.0), 0.0, places=6)

        # Antolini C^td on realistic Cox survival curves exp(-t * 0.002 * exp(0.3 * eta))
        eval_t = np.array([15.0, 35.0, 55.0])
        s_perf = np.exp(-eval_t[None, :] * (0.002 * np.exp(0.3 * r_perf)[:, None]))
        s_inv = np.exp(-eval_t[None, :] * (0.002 * np.exp(0.3 * r_inv)[:, None]))
        self.assertAlmostEqual(antolini_td_c_index(t, e, s_perf, eval_t), 1.0, places=6)
        self.assertAlmostEqual(antolini_td_c_index(t, e, s_inv, eval_t), 0.0, places=6)
        s_tie = np.full_like(s_perf, 0.5)
        self.assertAlmostEqual(antolini_td_c_index(t, e, s_tie, eval_t), 0.5, places=6)

    def test_analytical_exponential_survival_calibration_slope_brier_and_dcal(self) -> None:
        rng = np.random.default_rng(77)
        n = 600
        x = rng.normal(0.0, 0.8, size=n)
        log_lam = -3.6 + 1.0 * x
        lam = np.exp(log_lam)
        t_event = rng.exponential(scale=1.0 / lam)
        t_cens = rng.exponential(scale=1.0 / np.exp(-4.5), size=n)
        t_obs = np.clip(np.minimum(t_event, t_cens), 0.5, 160.0)
        e_obs = (t_event <= t_cens).astype(np.int64)

        eval_t = np.array([24.0, 48.0, 72.0, 96.0, 120.0])
        true_surv = np.exp(-lam[:, None] * eval_t[None, :])

        slope_oe = calibration_slope_and_oe(t_obs, e_obs, log_lam, surv_at_horizon=true_surv[:, 2], horizon=72.0)
        self.assertGreater(slope_oe["calibration_slope"], 0.80)
        self.assertLess(slope_oe["calibration_slope"], 1.25)
        self.assertGreater(slope_oe["oe_ratio"], 0.80)
        self.assertLess(slope_oe["oe_ratio"], 1.25)

        brier = ipcw_brier_and_ibs(t_obs, e_obs, t_obs, e_obs, true_surv, eval_t)
        self.assertGreater(brier["bss_ibs"], 0.02)

        dcal = d_calibration_chi2(t_obs, e_obs, true_surv, eval_t)
        self.assertGreater(dcal["d_cal_p_value"], 0.05)

        dca = censoring_aware_dca(t_obs, e_obs, 1.0 - true_surv[:, 2], horizon=72.0, thresholds=[0.2, 0.4, 0.6])
        self.assertGreater(dca["net_benefit_model"][2], dca["net_benefit_treat_all"][2])

        strata = km_risk_strata_summary(log_lam, log_lam, t_obs, e_obs)
        self.assertGreater(strata["hr_high_vs_low"], 1.5)
        self.assertLess(strata["logrank_p_high_vs_low"], 0.01)

    def test_ipcw_binary_and_holm_bootstrap(self) -> None:
        t = np.array([10., 25., 45., 70., 90., 12., 50., 80., 30., 100.])
        e = np.array([1, 0, 1, 0, 1, 1, 0, 1, 0, 0])
        ckm = fit_censoring_km(t, e)
        valid, yb, w = build_ipcw_binary_targets(t, e, 60.0, lambda qt: censoring_survival_at(ckm, qt))
        self.assertTrue(len(yb) <= len(t))
        m = ipcw_binary_metrics(yb, np.linspace(0.9, 0.1, len(yb)), w)
        self.assertIn("f1", m)
        self.assertIn("tp", m)

        # Holm-Bonferroni step-down check
        adj = holm_bonferroni_adjust([0.01, 0.04, 0.03])
        np.testing.assert_allclose(adj, [0.03, 0.06, 0.06], atol=1e-10)

        rng = np.random.default_rng(12)
        ev_arr = np.array([1] * 25 + [0] * 25)
        scores_a = rng.normal(0.0, 1.0, size=50)
        scores_b = scores_a - 0.5
        ci = stratified_bootstrap_ci(ev_arr, lambda idx: float(np.mean(scores_a[idx])), n_boot=200, seed=42)
        self.assertLess(ci["ci_low"], ci["point"])
        self.assertGreater(ci["ci_high"], ci["point"])
        p_res = paired_bootstrap_delta_p(ev_arr, lambda idx: float(np.mean(scores_a[idx])), lambda idx: float(np.mean(scores_b[idx])), n_boot=200, seed=42)
        self.assertAlmostEqual(p_res["delta_point"], 0.5, places=6)


if __name__ == "__main__":
    unittest.main()
