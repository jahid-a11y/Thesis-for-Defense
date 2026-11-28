"""Survival calibration, IPCW Brier/IBS, D-calibration, DCA & Train-frozen KM strata (UD14)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import lifelines
import numpy as np
import pandas as pd
from lifelines import KaplanMeierFitter
from lifelines.statistics import logrank_test
from scipy.stats import chi2


@dataclass(frozen=True)
class CensoringKM:
    """Kaplan-Meier censoring survival estimator G(t) = P(C > t) fitted strictly on train."""

    times: np.ndarray
    surv_probs: np.ndarray


def fit_censoring_km(train_durations: np.ndarray, train_events: np.ndarray) -> CensoringKM:
    """Fit Kaplan-Meier censoring distribution strictly on training split."""
    cens_event = 1 - (np.asarray(train_events, dtype=np.int64) > 0).astype(np.int64)
    kmf = KaplanMeierFitter().fit(np.asarray(train_durations, dtype=np.float64), event_observed=cens_event)
    return CensoringKM(
        times=kmf.survival_function_.index.to_numpy(dtype=np.float64),
        surv_probs=kmf.survival_function_["KM_estimate"].to_numpy(dtype=np.float64),
    )


def censoring_survival_at(censoring_km: CensoringKM, query_times: np.ndarray | float) -> np.ndarray:
    """Evaluate step censoring probability G(t) safely bounded away from 0."""
    q = np.atleast_1d(np.asarray(query_times, dtype=np.float64))
    idx = np.searchsorted(censoring_km.times, q, side="right") - 1
    vals = np.where(idx >= 0, censoring_km.surv_probs[np.maximum(idx, 0)], 1.0)
    return np.clip(vals, 0.05, 1.0)


def _km_marginal_survival_at(durations: np.ndarray, events: np.ndarray, query_times: np.ndarray) -> np.ndarray:
    kmf = KaplanMeierFitter().fit(np.asarray(durations, dtype=np.float64), event_observed=(np.asarray(events) > 0))
    idx = np.searchsorted(kmf.survival_function_.index.to_numpy(dtype=np.float64), query_times, side="right") - 1
    vals = kmf.survival_function_["KM_estimate"].to_numpy(dtype=np.float64)
    return np.where(idx >= 0, vals[np.maximum(idx, 0)], 1.0)


def ipcw_brier_and_ibs(
    train_durations: np.ndarray,
    train_events: np.ndarray,
    eval_durations: np.ndarray,
    eval_events: np.ndarray,
    surv_probs: np.ndarray,
    eval_times: Sequence[float],
    *,
    censoring_km: CensoringKM | None = None,
) -> dict[str, object]:
    """Compute IPCW Brier(t), Integrated Brier Score (IBS), KM null Brier & Skill Score BSS."""
    ckm = censoring_km if censoring_km is not None else fit_censoring_km(train_durations, train_events)
    t_ev = np.asarray(eval_durations, dtype=np.float64)
    e_ev = (np.asarray(eval_events) > 0)
    grid = np.asarray(eval_times, dtype=np.float64)
    s_mat = np.asarray(surv_probs, dtype=np.float64)

    g_ti = censoring_survival_at(ckm, t_ev)
    km_null = _km_marginal_survival_at(train_durations, train_events, grid)

    bs_model = np.zeros(len(grid), dtype=np.float64)
    bs_null = np.zeros(len(grid), dtype=np.float64)
    for k, tau in enumerate(grid):
        g_tau = float(censoring_survival_at(ckm, tau)[0])
        case_mask = (t_ev <= tau) & e_ev
        ctrl_mask = t_ev > tau

        w_i = np.where(case_mask, 1.0 / g_ti, np.where(ctrl_mask, 1.0 / g_tau, 0.0))
        y_i = np.where(case_mask, 0.0, 1.0)  # survival indicator S_true(tau)

        bs_model[k] = float(np.mean(w_i * (y_i - s_mat[:, k]) ** 2))
        bs_null[k] = float(np.mean(w_i * (y_i - km_null[k]) ** 2))

    ibs_model = float(np.trapezoid(bs_model, grid) / max(grid[-1] - grid[0], 1e-6)) if len(grid) > 1 else float(bs_model[0])
    ibs_null = float(np.trapezoid(bs_null, grid) / max(grid[-1] - grid[0], 1e-6)) if len(grid) > 1 else float(bs_null[0])
    bss_ibs = 1.0 - (ibs_model / max(ibs_null, 1e-12))
    return {
        "times": grid.tolist(),
        "brier": bs_model.tolist(),
        "brier_km_null": bs_null.tolist(),
        "bss_per_time": [1.0 - m / max(n, 1e-12) for m, n in zip(bs_model, bs_null)],
        "ibs": ibs_model,
        "ibs_km_null": ibs_null,
        "bss_ibs": float(bss_ibs),
    }


def calibration_slope_and_oe(
    eval_durations: np.ndarray,
    eval_events: np.ndarray,
    risk_scores: np.ndarray,
    surv_at_horizon: np.ndarray | None = None,
    horizon: float = 60.0,
) -> dict[str, float]:
    """Compute prognostic Cox calibration slope and Observed/Expected (O:E) event ratio."""
    df = pd.DataFrame({
        "T": np.asarray(eval_durations, dtype=np.float64),
        "E": (np.asarray(eval_events) > 0).astype(np.int64),
        "eta": np.asarray(risk_scores, dtype=np.float64),
    })
    cph = lifelines.CoxPHFitter(penalizer=1e-4).fit(df, duration_col="T", event_col="E")
    slope = float(cph.params_["eta"])

    oe = float("nan")
    if surv_at_horizon is not None:
        kmf = KaplanMeierFitter().fit(df["T"], event_observed=df["E"])
        obs_surv = float(kmf.predict(horizon))
        obs_risk = max(1e-6, 1.0 - obs_surv)
        exp_risk = max(1e-6, float(np.mean(1.0 - np.clip(surv_at_horizon, 0.0, 1.0))))
        oe = obs_risk / exp_risk
    return {"calibration_slope": slope, "oe_ratio": float(oe)}


def d_calibration_chi2(
    eval_durations: np.ndarray,
    eval_events: np.ndarray,
    surv_curves: np.ndarray,
    eval_times: Sequence[float],
    n_bins: int = 10,
) -> dict[str, float]:
    """Haider et al. D-calibration chi-square across deciles accounting cleanly for censored observations."""
    t_ev = np.asarray(eval_durations, dtype=np.float64)
    e_ev = (np.asarray(eval_events) > 0)
    grid = np.asarray(eval_times, dtype=np.float64)
    s_mat = np.asarray(surv_curves, dtype=np.float64)

    x_knots = np.concatenate([[0.0], grid]) if grid[0] > 0.0 else grid
    counts = np.zeros(n_bins, dtype=np.float64)
    edges = np.linspace(0.0, 1.0, n_bins + 1)

    for i in range(len(t_ev)):
        y_knots = np.concatenate([[1.0], s_mat[i]]) if grid[0] > 0.0 else s_mat[i]
        p_i = float(np.clip(np.interp(t_ev[i], x_knots, y_knots), 1e-6, 1.0 - 1e-6))
        if e_ev[i]:
            b = min(n_bins - 1, int(p_i * n_bins))
            counts[b] += 1.0
        else:
            # Censored subject has true survival probability uniformly distributed on [0, p_i]
            for b in range(n_bins):
                lo, hi = edges[b], edges[b + 1]
                overlap = max(0.0, min(p_i, hi) - lo)
                counts[b] += overlap / p_i

    expected = len(t_ev) / float(n_bins)
    stat = float(np.sum(((counts - expected) ** 2) / max(expected, 1e-12)))
    p_val = float(1.0 - chi2.cdf(stat, df=n_bins - 1))
    return {"d_cal_chi2": stat, "d_cal_p_value": p_val}


def censoring_aware_dca(
    eval_durations: np.ndarray,
    eval_events: np.ndarray,
    pred_risk_probs: np.ndarray,
    horizon: float,
    thresholds: Sequence[float] = tuple(np.round(np.linspace(0.05, 0.60, 12), 3)),
) -> dict[str, list[float]]:
    """Vickers censoring-aware Decision Curve Analysis Net Benefit at fixed horizon (P0034)."""
    t = np.asarray(eval_durations, dtype=np.float64)
    e = (np.asarray(eval_events) > 0)
    p = np.clip(np.asarray(pred_risk_probs, dtype=np.float64), 1e-6, 1.0 - 1e-6)
    n = float(len(t))

    km_all = KaplanMeierFitter().fit(t, event_observed=e)
    p_disease_all = 1.0 - float(km_all.predict(horizon))

    nb_model: list[float] = []
    nb_all: list[float] = []
    thr_list: list[float] = []
    for pt in thresholds:
        pt_f = float(pt)
        thr_list.append(pt_f)
        nb_all.append(p_disease_all - (1.0 - p_disease_all) * (pt_f / (1.0 - pt_f)))

        sel = p >= pt_f
        n_sel = float(np.sum(sel))
        if n_sel < 3:
            nb_model.append(0.0)
            continue
        km_sel = KaplanMeierFitter().fit(t[sel], event_observed=e[sel])
        p_dis_given_sel = 1.0 - float(km_sel.predict(horizon))
        tp_rate = p_dis_given_sel * (n_sel / n)
        fp_rate = (1.0 - p_dis_given_sel) * (n_sel / n)
        nb_model.append(tp_rate - fp_rate * (pt_f / (1.0 - pt_f)))

    return {"thresholds": thr_list, "net_benefit_model": nb_model, "net_benefit_treat_all": nb_all}


def km_risk_strata_summary(
    train_risk: np.ndarray,
    eval_risk: np.ndarray,
    eval_durations: np.ndarray,
    eval_events: np.ndarray,
) -> dict[str, float]:
    """Stratify Low/Int/High risk strictly using Train-frozen tertile cutpoints (never Test tertiles)."""
    q33, q67 = np.quantile(np.asarray(train_risk, dtype=np.float64), [1.0 / 3.0, 2.0 / 3.0])
    r = np.asarray(eval_risk, dtype=np.float64)
    t = np.asarray(eval_durations, dtype=np.float64)
    e = (np.asarray(eval_events) > 0).astype(np.int64)
    strata = np.where(r <= q33, 0, np.where(r <= q67, 1, 2))

    lr = logrank_test(t[strata == 0], t[strata == 2], event_observed_A=e[strata == 0], event_observed_B=e[strata == 2])
    df_hr = pd.DataFrame({"T": t, "E": e, "high_vs_low": (strata == 2).astype(float)})
    sub = df_hr[strata != 1]
    cph = lifelines.CoxPHFitter(penalizer=1e-4).fit(sub, duration_col="T", event_col="E")
    return {
        "cut_q33": float(q33),
        "cut_q67": float(q67),
        "logrank_p_high_vs_low": float(lr.p_value),
        "hr_high_vs_low": float(np.exp(cph.params_["high_vs_low"])),
    }
