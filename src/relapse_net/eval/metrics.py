"""Right-censored discrimination metrics & censoring-honest IPCW binary reconciliation (UD14)."""

from __future__ import annotations

from typing import Sequence

import numpy as np
from sklearn.metrics import (
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sksurv.metrics import concordance_index_censored, concordance_index_ipcw, cumulative_dynamic_auc
from sksurv.nonparametric import CensoringDistributionEstimator
from sksurv.util import Surv


def _cap_eval_to_censoring_support(
    y_tr: np.ndarray,
    eval_durations: np.ndarray,
    eval_events: np.ndarray,
) -> tuple[np.ndarray, float]:
    """Administratively cap eval follow-up strictly inside train G(t) > 0 support per Uno/IPCW math."""
    cens = CensoringDistributionEstimator().fit(y_tr)
    pos = cens.prob_ > 1e-8
    if np.any(pos):
        last_pos = int(np.where(pos)[0][-1])
        if last_pos + 1 < len(cens.unique_time_):
            cutoff = float(cens.unique_time_[last_pos + 1]) - 1e-5
        else:
            cutoff = float(cens.unique_time_[last_pos]) - 1e-5
    else:
        cutoff = float(np.max(y_tr["time"])) * 0.99
    cutoff = max(cutoff, float(np.min(eval_durations)) + 1e-4)

    t_ev = np.asarray(eval_durations, dtype=np.float64)
    e_ev = np.asarray(eval_events) > 0
    over = t_ev > cutoff
    t_cap = np.where(over, cutoff, t_ev)
    e_cap = np.where(over, False, e_ev)
    return Surv.from_arrays(event=e_cap, time=t_cap), cutoff


def harrell_c_index(durations: np.ndarray, events: np.ndarray, risk_scores: np.ndarray) -> float:
    """Harrell's C-index strictly enforcing higher risk_score = earlier event."""
    e_bool = np.asarray(events, dtype=np.int64) > 0
    t = np.asarray(durations, dtype=np.float64)
    r = np.asarray(risk_scores, dtype=np.float64)
    return float(concordance_index_censored(e_bool, t, r)[0])


def uno_ipcw_c_index(
    train_durations: np.ndarray,
    train_events: np.ndarray,
    eval_durations: np.ndarray,
    eval_events: np.ndarray,
    risk_scores: np.ndarray,
    *,
    tau: float | None = 120.0,
) -> float:
    """Uno's IPCW C-index fitting censoring distribution strictly on training split."""
    y_tr = Surv.from_arrays(event=(np.asarray(train_events) > 0), time=np.asarray(train_durations, dtype=np.float64))
    y_ev, cutoff = _cap_eval_to_censoring_support(y_tr, eval_durations, eval_events)
    max_ev = float(np.max(y_ev["time"])) * 0.999
    tau_eff = min(float(tau), max_ev, cutoff) if tau is not None else min(max_ev, cutoff)
    return float(concordance_index_ipcw(y_tr, y_ev, np.asarray(risk_scores, dtype=np.float64), tau=tau_eff)[0])


def antolini_td_c_index(
    durations: np.ndarray,
    events: np.ndarray,
    surv_probs: np.ndarray,
    eval_times: Sequence[float],
) -> float:
    """Antolini time-dependent C^td evaluated directly on predicted survival trajectories S(t | x)."""
    t = np.asarray(durations, dtype=np.float64)
    e = (np.asarray(events) > 0)
    grid = np.asarray(eval_times, dtype=np.float64)
    s_mat = np.asarray(surv_probs, dtype=np.float64)

    # Interpolate S(T_i | x_s) for all subjects s at every failure time T_i
    n = len(t)
    concordant = 0.0
    comparable = 0.0
    x_knots = np.concatenate([[0.0], grid]) if grid[0] > 0.0 else grid

    def _eval_at_time(t_val: float) -> np.ndarray:
        vals = np.empty(n, dtype=np.float64)
        for j in range(n):
            y_knots = np.concatenate([[1.0], s_mat[j]]) if grid[0] > 0.0 else s_mat[j]
            vals[j] = np.interp(t_val, x_knots, y_knots)
        return vals

    ev_indices = np.where(e)[0]
    for i in ev_indices:
        t_i = t[i]
        later = t > t_i
        if not np.any(later):
            continue
        s_at_ti = _eval_at_time(t_i)
        s_i = s_at_ti[i]
        s_later = s_at_ti[later]
        comparable += float(len(s_later))
        # Lower survival probability at T_i indicates higher predicted risk (disjoint ties)
        tied = np.isclose(s_i, s_later, rtol=1e-12, atol=1e-15)
        strict_conc = (~tied) & (s_i < s_later)
        concordant += float(np.sum(strict_conc) + 0.5 * np.sum(tied))

    return float(concordant / comparable) if comparable > 0.0 else 0.5


def ipcw_auc_at_horizons(
    train_durations: np.ndarray,
    train_events: np.ndarray,
    eval_durations: np.ndarray,
    eval_events: np.ndarray,
    risk_scores: np.ndarray,
    horizons: Sequence[float] = (36.0, 60.0, 120.0),
) -> dict[float, float]:
    """Time-dependent IPCW cumulative dynamic AUC(t) across horizons."""
    y_tr = Surv.from_arrays(event=(np.asarray(train_events) > 0), time=np.asarray(train_durations, dtype=np.float64))
    y_ev, cutoff = _cap_eval_to_censoring_support(y_tr, eval_durations, eval_events)
    ev_mask = y_ev["event"]
    if not np.any(ev_mask):
        return {}
    max_t = min(float(np.max(y_ev["time"][ev_mask])), cutoff)
    min_t = float(np.min(y_ev["time"]))
    valid_h = [float(h) for h in horizons if float(h) < max_t and float(h) > min_t]
    if not valid_h:
        return {}
    aucs, _ = cumulative_dynamic_auc(y_tr, y_ev, np.asarray(risk_scores, dtype=np.float64), np.asarray(valid_h))
    return {float(h): float(a) for h, a in zip(valid_h, aucs)}


def build_ipcw_binary_targets(
    durations: np.ndarray,
    events: np.ndarray,
    horizon_months: float,
    g_at_fn,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return `(valid_mask, y_binary, ipcw_weights)` excluding subjects censored < horizon (DEC0001)."""
    t = np.asarray(durations, dtype=np.float64)
    e = np.asarray(events, dtype=np.int64) > 0
    is_event_by_h = e & (t <= horizon_months)
    is_surv_past_h = t > horizon_months
    valid = is_event_by_h | is_surv_past_h

    y_bin = is_event_by_h[valid].astype(np.int64)
    t_eval = np.where(is_event_by_h[valid], t[valid], float(horizon_months))
    g_vals = np.clip(g_at_fn(t_eval), 0.05, 1.0)
    weights = (1.0 / g_vals).astype(np.float64)
    return valid, y_bin, weights


def ipcw_binary_metrics(
    y_bin: np.ndarray,
    pred_probs: np.ndarray,
    sample_weight: np.ndarray | None = None,
    *,
    threshold: float | None = None,
) -> dict[str, float | int]:
    """Compute harmonized Accuracy, Precision, Recall, F1, ROC-AUC, PR-AUC & TP/FP/FN/TN (DEC0001)."""
    y = np.asarray(y_bin, dtype=np.int64)
    p = np.clip(np.asarray(pred_probs, dtype=np.float64), 1e-6, 1.0 - 1e-6)
    if threshold is None:
        fpr, tpr, thr = roc_curve(y, p, sample_weight=sample_weight)
        j_idx = int(np.argmax(tpr - fpr))
        threshold = float(thr[j_idx])

    y_hat = (p >= threshold).astype(np.int64)
    tn, fp, fn, tp = confusion_matrix(y, y_hat, labels=[0, 1]).ravel()
    w = sample_weight
    acc = float(np.average((y == y_hat).astype(np.float64), weights=w))
    return {
        "threshold": float(threshold),
        "roc_auc": float(roc_auc_score(y, p, sample_weight=w)) if len(np.unique(y)) > 1 else float("nan"),
        "pr_auc": float(average_precision_score(y, p, sample_weight=w)) if len(np.unique(y)) > 1 else float("nan"),
        "accuracy": acc,
        "precision": float(precision_score(y, y_hat, sample_weight=w, zero_division=0)),
        "recall": float(recall_score(y, y_hat, sample_weight=w, zero_division=0)),
        "f1": float(f1_score(y, y_hat, sample_weight=w, zero_division=0)),
        "tp": int(tp),
        "fp": int(fp),
        "fn": int(fn),
        "tn": int(tn),
    }
