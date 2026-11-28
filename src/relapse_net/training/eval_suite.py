"""Unified UD14 survival, calibration, DCA, KM risk stratification & IPCW binary evaluators (STEP-028)."""

from __future__ import annotations

from typing import Any, Sequence

import numpy as np

from src.relapse_net.eval.calibration import (
    CensoringKM,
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
    ipcw_auc_at_horizons,
    ipcw_binary_metrics,
    uno_ipcw_c_index,
)


def evaluate_survival_predictions(
    *,
    train_durations: np.ndarray,
    train_events: np.ndarray,
    train_risk: np.ndarray,
    eval_durations: np.ndarray,
    eval_events: np.ndarray,
    eval_risk: np.ndarray,
    eval_surv_horizons: np.ndarray,
    horizons: Sequence[float] = (36.0, 60.0, 120.0),
    censoring_km: CensoringKM | None = None,
    val_thresholds: dict[float, float] | None = None,
) -> dict[str, Any]:
    """Compute complete UD14 scalar, horizon calibration, binary IPCW, and KM stratification metrics."""
    ckm = censoring_km if censoring_km is not None else fit_censoring_km(train_durations, train_events)
    h_list = [float(h) for h in horizons]
    s_mat = np.clip(np.asarray(eval_surv_horizons, dtype=np.float64), 1e-6, 1.0)

    c_har = harrell_c_index(eval_durations, eval_events, eval_risk)
    c_uno = uno_ipcw_c_index(train_durations, train_events, eval_durations, eval_events, eval_risk, tau=max(h_list))
    c_td = antolini_td_c_index(eval_durations, eval_events, s_mat, h_list)
    aucs = ipcw_auc_at_horizons(train_durations, train_events, eval_durations, eval_events, eval_risk, h_list)
    brier_res = ipcw_brier_and_ibs(train_durations, train_events, eval_durations, eval_events, s_mat, h_list, censoring_km=ckm)

    idx_60 = h_list.index(60.0) if 60.0 in h_list else min(1, len(h_list) - 1)
    if float(np.std(eval_risk)) > 1e-8:
        try:
            cal = calibration_slope_and_oe(
                eval_durations, eval_events, eval_risk, surv_at_horizon=s_mat[:, idx_60], horizon=h_list[idx_60]
            )
        except Exception:
            cal = {"calibration_slope": 0.0, "oe_ratio": float("nan")}
        try:
            km_strata = km_risk_strata_summary(train_risk, eval_risk, eval_durations, eval_events)
        except Exception:
            km_strata = {"cut_q33": 0.0, "cut_q67": 0.0, "logrank_p_high_vs_low": 1.0, "hr_high_vs_low": 1.0}
    else:
        cal = {"calibration_slope": 0.0, "oe_ratio": float("nan")}
        km_strata = {"cut_q33": 0.0, "cut_q67": 0.0, "logrank_p_high_vs_low": 1.0, "hr_high_vs_low": 1.0}
    dcal = d_calibration_chi2(eval_durations, eval_events, s_mat, h_list)
    dca_60 = censoring_aware_dca(eval_durations, eval_events, 1.0 - s_mat[:, idx_60], horizon=h_list[idx_60])

    # IPCW harmonized binary metrics per horizon (DEC0001)
    g_fn = lambda t_q: censoring_survival_at(ckm, t_q)
    ipcw_bin: dict[str, dict[str, Any]] = {}
    learned_thr: dict[float, float] = {}
    for k, h in enumerate(h_list):
        valid, y_bin, w_bin = build_ipcw_binary_targets(eval_durations, eval_events, h, g_fn)
        probs = 1.0 - s_mat[valid, k]
        thr = val_thresholds.get(h) if val_thresholds is not None else None
        if len(np.unique(y_bin)) > 1:
            m = ipcw_binary_metrics(y_bin, probs, sample_weight=w_bin, threshold=thr)
        else:
            m = {"threshold": 0.5, "roc_auc": float("nan"), "pr_auc": float("nan"), "accuracy": float("nan"), "precision": 0.0, "recall": 0.0, "f1": 0.0, "tp": 0, "fp": 0, "fn": 0, "tn": 0}
        m["n_included"] = int(np.sum(valid))
        m["n_censored_excluded"] = int(len(eval_durations) - np.sum(valid))
        ipcw_bin[f"{int(h)}m"] = m
        learned_thr[h] = float(m["threshold"])

    ibs = float(brier_res["ibs"])
    return {
        "harrell_c": float(c_har),
        "uno_ipcw_c": float(c_uno),
        "antolini_td_c": float(c_td),
        "composite_uno_ibs": float(c_uno - 0.5 * ibs),
        "ibs": ibs,
        "bss_ibs": float(brier_res["bss_ibs"]),
        "auc_by_horizon": {f"{int(k)}m": float(v) for k, v in aucs.items()},
        "brier_by_horizon": {f"{int(h)}m": float(b) for h, b in zip(h_list, brier_res["brier"])},
        "calibration_slope": float(cal["calibration_slope"]),
        "oe_ratio_60m": float(cal["oe_ratio"]),
        "d_cal_chi2": float(dcal["d_cal_chi2"]),
        "d_cal_p_value": float(dcal["d_cal_p_value"]),
        "km_strata": km_strata,
        "ipcw_binary": ipcw_bin,
        "thresholds": {str(int(k)): v for k, v in learned_thr.items()},
        "dca_60m": dca_60,
    }


def compute_fast_val_objective(
    *,
    train_durations: np.ndarray,
    train_events: np.ndarray,
    eval_durations: np.ndarray,
    eval_events: np.ndarray,
    eval_risk: np.ndarray,
    eval_surv_horizons: np.ndarray,
    horizons: Sequence[float] = (36.0, 60.0, 120.0),
    censoring_km: CensoringKM | None = None,
) -> tuple[float, float, float]:
    """Fast Optuna / early-stopping check returning `(uno_ipcw_c, ibs, composite = uno_c - 0.5 * ibs)`."""
    h_list = [float(h) for h in horizons]
    c_uno = uno_ipcw_c_index(train_durations, train_events, eval_durations, eval_events, eval_risk, tau=max(h_list))
    brier_res = ipcw_brier_and_ibs(
        train_durations, train_events, eval_durations, eval_events, eval_surv_horizons, h_list, censoring_km=censoring_km
    )
    ibs = float(brier_res["ibs"])
    return float(c_uno), ibs, float(c_uno - 0.5 * ibs)
