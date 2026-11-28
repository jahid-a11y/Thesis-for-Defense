"""Stratified test bootstrap CIs, paired comparison permutation/bootstrap tests, & Holm-Bonferroni (UD14)."""

from __future__ import annotations

from typing import Callable, Sequence

import numpy as np


def stratified_bootstrap_ci(
    events: np.ndarray,
    metric_fn: Callable[[np.ndarray], float],
    *,
    n_boot: int = 1000,
    seed: int = 42,
    alpha: float = 0.05,
) -> dict[str, float]:
    """Event-stratified non-parametric bootstrap preserving exact E=1 count per resample."""
    e = (np.asarray(events, dtype=np.int64) > 0)
    ev_idx = np.where(e)[0]
    ce_idx = np.where(~e)[0]
    rng = np.random.default_rng(seed)

    point = float(metric_fn(np.arange(len(e))))
    vals = np.empty(n_boot, dtype=np.float64)
    for b in range(n_boot):
        samp_ev = rng.choice(ev_idx, size=len(ev_idx), replace=True)
        samp_ce = rng.choice(ce_idx, size=len(ce_idx), replace=True)
        idx = np.concatenate([samp_ev, samp_ce])
        vals[b] = float(metric_fn(idx))

    lo = float(np.quantile(vals, alpha / 2.0))
    hi = float(np.quantile(vals, 1.0 - alpha / 2.0))
    return {"point": point, "ci_low": lo, "ci_high": hi, "boot_std": float(np.std(vals))}


def paired_bootstrap_delta_p(
    events: np.ndarray,
    metric_a_fn: Callable[[np.ndarray], float],
    metric_b_fn: Callable[[np.ndarray], float],
    *,
    n_boot: int = 1000,
    seed: int = 42,
) -> dict[str, float]:
    """Two-sided paired stratified bootstrap confidence interval & p-value for delta = metric_a - metric_b."""
    e = (np.asarray(events, dtype=np.int64) > 0)
    ev_idx = np.where(e)[0]
    ce_idx = np.where(~e)[0]
    rng = np.random.default_rng(seed)

    full = np.arange(len(e))
    point_delta = float(metric_a_fn(full) - metric_b_fn(full))
    deltas = np.empty(n_boot, dtype=np.float64)
    for b in range(n_boot):
        samp_ev = rng.choice(ev_idx, size=len(ev_idx), replace=True)
        samp_ce = rng.choice(ce_idx, size=len(ce_idx), replace=True)
        idx = np.concatenate([samp_ev, samp_ce])
        deltas[b] = float(metric_a_fn(idx) - metric_b_fn(idx))

    centered = deltas - np.mean(deltas)
    p_two_sided = float(np.mean(np.abs(centered) >= abs(point_delta)))
    p_two_sided = max(p_two_sided, 1.0 / (n_boot + 1.0))
    return {
        "delta_point": point_delta,
        "ci_low": float(np.quantile(deltas, 0.025)),
        "ci_high": float(np.quantile(deltas, 0.975)),
        "p_value": p_two_sided,
    }


def holm_bonferroni_adjust(p_values: Sequence[float]) -> list[float]:
    """Step-down Holm-Bonferroni FWER adjusted p-values preserving original order."""
    p = np.asarray(p_values, dtype=np.float64)
    m = len(p)
    order = np.argsort(p)
    adj_sorted = np.empty(m, dtype=np.float64)
    running_max = 0.0
    for rank, idx in enumerate(order):
        scaled = (m - rank) * p[idx]
        running_max = max(running_max, float(scaled))
        adj_sorted[rank] = min(1.0, running_max)
    out = np.empty(m, dtype=np.float64)
    for rank, idx in enumerate(order):
        out[idx] = adj_sorted[rank]
    return out.tolist()
