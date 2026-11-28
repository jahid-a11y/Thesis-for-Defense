"""Survival-aware objectives: DeepSurv Cox+Breslow, LogisticHazard discrete NLL, and DeepHit CR (UD09)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np
import torch
import torch.nn.functional as F


@dataclass(frozen=True)
class BreslowBaselineHazard:
    """Training-fitted step cumulative baseline hazard H0(t) for Cox survival curves."""

    unique_times: np.ndarray
    cum_hazard: np.ndarray


def cox_partial_log_likelihood(
    log_hazard: torch.Tensor,
    durations: torch.Tensor,
    events: torch.Tensor,
    *,
    eps: float = 1e-8,
) -> torch.Tensor:
    """Negative Breslow Cox partial log-likelihood sorted stably without empty-event collapse."""
    if log_hazard.ndim != 1:
        log_hazard = log_hazard.view(-1)
    events_bin = (events > 0).float()
    n_events = events_bin.sum()
    if float(n_events.item()) < 1.0:
        raise ValueError("Cox partial log-likelihood batch contains zero events; use EventStratifiedBatchSampler.")

    order = torch.argsort(durations.view(-1), descending=True, stable=True)
    eta = torch.clamp(log_hazard[order], min=-30.0, max=30.0)
    e_sorted = events_bin[order]

    # Log-sum-exp cumulative sum over risk set {j : T_j >= T_i}
    log_risk_set = torch.logcumsumexp(eta, dim=0)
    ll = (eta - log_risk_set) * e_sorted
    return -torch.sum(ll) / (n_events + eps)


def fit_breslow_baseline_hazard(
    train_log_hazard: np.ndarray,
    train_durations: np.ndarray,
    train_events: np.ndarray,
) -> BreslowBaselineHazard:
    """Fit exact step Breslow cumulative baseline hazard H0(t) strictly on training data."""
    eta = np.clip(np.asarray(train_log_hazard, dtype=np.float64).reshape(-1), -30.0, 30.0)
    t = np.asarray(train_durations, dtype=np.float64).reshape(-1)
    e = (np.asarray(train_events, dtype=np.int64).reshape(-1) > 0).astype(np.float64)

    exp_eta = np.exp(eta)
    event_times = np.unique(t[e == 1.0])
    if len(event_times) == 0:
        raise ValueError("Cannot fit Breslow baseline hazard with zero training events.")

    h0_steps = np.zeros(len(event_times), dtype=np.float64)
    for idx, t_u in enumerate(event_times):
        d_u = float(np.sum((t == t_u) & (e == 1.0)))
        risk_sum = float(np.sum(exp_eta[t >= t_u]))
        h0_steps[idx] = d_u / max(risk_sum, 1e-12)

    return BreslowBaselineHazard(unique_times=event_times, cum_hazard=np.cumsum(h0_steps))


def predict_survival_from_breslow(
    eval_log_hazard: np.ndarray,
    breslow: BreslowBaselineHazard,
    horizons: Sequence[float],
) -> np.ndarray:
    """Compute S(t | x) = exp(-H0(t) * exp(eta(x))) matching shape (N, len(horizons))."""
    eta = np.clip(np.asarray(eval_log_hazard, dtype=np.float64).reshape(-1), -30.0, 30.0)
    rel_risk = np.exp(eta)[:, None]
    eval_t = np.asarray(horizons, dtype=np.float64)
    # Right-continuous step lookup H0(t)
    idx = np.searchsorted(breslow.unique_times, eval_t, side="right") - 1
    h0_vals = np.where(idx >= 0, breslow.cum_hazard[np.maximum(idx, 0)], 0.0)[None, :]
    surv = np.exp(-h0_vals * rel_risk)
    return np.clip(surv, 1e-6, 1.0).astype(np.float32)


def make_quantile_time_grid(
    train_durations: np.ndarray,
    train_events: np.ndarray,
    n_bins: int = 20,
) -> np.ndarray:
    """Construct monotonic train-only quantile cutpoints tau_0=0 < ... < tau_M."""
    t_ev = np.asarray(train_durations, dtype=np.float64)[np.asarray(train_events) > 0]
    if len(t_ev) < 2:
        t_ev = np.asarray(train_durations, dtype=np.float64)
    qs = np.linspace(0.0, 1.0, n_bins + 1)
    cuts = np.quantile(t_ev, qs)
    cuts[0] = 0.0
    # Strictly enforce positive strictly increasing grid width
    for i in range(1, len(cuts)):
        if cuts[i] <= cuts[i - 1]:
            cuts[i] = cuts[i - 1] + 1e-3
    return cuts.astype(np.float64)


def discretize_survival_targets(
    durations: np.ndarray,
    events: np.ndarray,
    time_grid: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Map continuous (T, E) -> discrete bin index in [0, M-1] and event label."""
    m_bins = len(time_grid) - 1
    # searchsorted on interior boundaries time_grid[1:-1] maps time into [0, m_bins - 1]
    idx = np.searchsorted(time_grid[1:-1], np.asarray(durations, dtype=np.float64), side="right")
    idx = np.clip(idx, 0, m_bins - 1).astype(np.int64)
    return idx, np.asarray(events, dtype=np.int64)


def logistic_hazard_nll(
    logits: torch.Tensor,
    idx_duration: torch.Tensor,
    events: torch.Tensor,
    *,
    eps: float = 1e-7,
) -> torch.Tensor:
    """Proper discrete-time logistic hazard negative log-likelihood (alpha_rank = 0)."""
    hazards = torch.clamp(torch.sigmoid(logits), min=eps, max=1.0 - eps)
    bsz, n_bins = hazards.shape
    bin_range = torch.arange(n_bins, device=logits.device).unsqueeze(0).expand(bsz, -1)
    idx_col = idx_duration.view(-1, 1)
    ev_col = (events > 0).float().view(-1, 1)

    survived_before = (bin_range < idx_col).float()
    at_bin = (bin_range == idx_col).float()

    loss_before = -survived_before * torch.log(1.0 - hazards)
    loss_at = -at_bin * (ev_col * torch.log(hazards) + (1.0 - ev_col) * torch.log(1.0 - hazards))
    return torch.mean(torch.sum(loss_before + loss_at, dim=1))


def logistic_hazard_survival(logits: torch.Tensor | np.ndarray) -> np.ndarray:
    """Convert discrete hazard logits (N, M) -> survival probability S(tau_m | x) = prod_{s<=m}(1 - h_s)."""
    arr = logits.detach().cpu().numpy() if isinstance(logits, torch.Tensor) else np.asarray(logits)
    h = 1.0 / (1.0 + np.exp(-np.clip(arr, -30.0, 30.0)))
    surv = np.cumprod(1.0 - h, axis=1)
    return np.clip(surv, 1e-6, 1.0).astype(np.float32)


def interpolate_survival_at_horizons(
    discrete_surv: np.ndarray,
    time_grid: np.ndarray,
    horizons: Sequence[float],
) -> np.ndarray:
    """Constant-density piecewise-linear interpolation of discrete survival curves to target horizons."""
    n = discrete_surv.shape[0]
    knots = time_grid[1:]  # right edges tau_1..tau_M matching discrete_surv cols
    t_eval = np.asarray(horizons, dtype=np.float64)
    out = np.empty((n, len(t_eval)), dtype=np.float32)
    x_full = np.concatenate([[0.0], knots])
    for i in range(n):
        y_full = np.concatenate([[1.0], discrete_surv[i].astype(np.float64)])
        out[i] = np.clip(np.interp(t_eval, x_full, y_full), 1e-6, 1.0)
    return out


def deephit_cif(
    logits: torch.Tensor,
    *,
    num_bins: int,
    num_causes: int = 1,
) -> tuple[torch.Tensor, torch.Tensor]:
    """Compute joint PMF p(m, k | x) of shape (B, num_causes, num_bins) & cause CIFs F_k."""
    probs = F.softmax(logits, dim=-1)
    pmf = probs[:, : num_causes * num_bins].view(-1, num_causes, num_bins)
    cif = torch.cumsum(pmf, dim=-1)
    return pmf, cif


def deephit_loss(
    logits: torch.Tensor,
    idx_duration: torch.Tensor,
    competing_events: torch.Tensor,
    *,
    num_causes: int = 1,
    alpha_rank: float = 0.1,
    sigma_rank: float = 0.1,
    eps: float = 1e-7,
) -> torch.Tensor:
    """DeepHit censored NLL + pairwise cause-specific ranking loss (K=1 or K=2 competing risks)."""
    bsz, total_cells = logits.shape
    num_bins = (total_cells - 1) // num_causes
    pmf, cif = deephit_cif(logits, num_bins=num_bins, num_causes=num_causes)

    # 1. Censored Negative Log-Likelihood
    idx_col = idx_duration.view(-1)
    ev = competing_events.view(-1).long()
    uncens = ev > 0

    nll_terms = torch.zeros(bsz, device=logits.device, dtype=logits.dtype)
    if torch.any(uncens):
        u_idx = torch.where(uncens)[0]
        k_idx = ev[u_idx] - 1
        t_idx = idx_col[u_idx]
        nll_terms[u_idx] = -torch.log(torch.clamp(pmf[u_idx, k_idx, t_idx], min=eps))

    cens = ~uncens
    if torch.any(cens):
        c_idx = torch.where(cens)[0]
        t_c = idx_col[c_idx]
        total_cif_at_t = torch.sum(cif[c_idx, :, t_c], dim=-1)
        surv_prob = torch.clamp(1.0 - total_cif_at_t, min=eps)
        nll_terms[c_idx] = -torch.log(surv_prob)

    nll = torch.mean(nll_terms)
    if alpha_rank <= 0.0:
        return nll

    # 2. Pairwise concordance ranking term per cause k
    rank_sum = torch.tensor(0.0, device=logits.device, dtype=logits.dtype)
    rank_count = 0
    for k in range(num_causes):
        cif_sample_time = cif[:, k, :][:, idx_col]  # (s, i): F_k(T_i | x_s)
        f_i = torch.diagonal(cif_sample_time, 0).unsqueeze(0)  # (1, B): F_k(T_i | x_i)
        diff = f_i.t() - cif_sample_time.t()  # (i, j): F_k(T_i | x_i) - F_k(T_i | x_j)
        is_k = (ev == (k + 1)).unsqueeze(1)
        comparable = is_k & (idx_col.unsqueeze(1) < idx_col.unsqueeze(0))
        if torch.any(comparable):
            rank_sum = rank_sum + torch.sum(torch.exp(-diff[comparable] / sigma_rank))
            rank_count += int(comparable.sum().item())

    rank_loss = rank_sum / max(1, rank_count)
    return (1.0 - alpha_rank) * nll + alpha_rank * rank_loss
