"""Quantitative XAI extraction, stability, & perturbation faithfulness suite (STEP-025 / UD15)."""

from __future__ import annotations

from typing import Callable, Mapping, Sequence

import numpy as np
import torch
from scipy.stats import kendalltau, spearmanr

from src.relapse_net.data.release_loader import PartitionData

DEFAULT_CLINICAL_CLUSTERS: dict[str, tuple[str, ...]] = {
    "Tumor_Burden_NPI": ("AGE_AT_DIAGNOSIS", "TUMOR_SIZE", "LYMPH_NODES_EXAMINED_POSITIVE", "NPI", "NPI_CANONICAL", "GRADE", "TUMOR_STAGE"),
    "Hormone_Subtype": ("TMB_NONSYNONYMOUS", "ER_STATUS", "ER_IHC", "PR_STATUS", "HER2_STATUS", "HER2_SNP6", "THREEGENE", "CLAUDIN_SUBTYPE", "INTCLUST"),
}


def sample_train_background(data: PartitionData, *, n_bg: int = 256, seed: int = 42) -> np.ndarray:
    """Stratified subsample indices strictly from 'train' partition (hard-blocks val/test SHAP leakage)."""
    if data.partition.strip().lower() != "train":
        raise PermissionError(
            f"SHAP background must come exclusively from 'train' partition (got {data.partition!r})."
        )
    rng = np.random.default_rng(seed)
    n_eff = min(n_bg, data.n_samples)
    ev = np.where(data.e_rfs > 0)[0]
    ce = np.where(data.e_rfs == 0)[0]
    n_ev = min(len(ev), max(1, int(round(n_eff * (len(ev) / max(1, data.n_samples))))))
    n_ce = min(len(ce), n_eff - n_ev)
    idx_ev = rng.choice(ev, size=n_ev, replace=False)
    idx_ce = rng.choice(ce, size=n_ce, replace=False)
    return np.sort(np.concatenate([idx_ev, idx_ce]))


def compute_attention_collapse_metrics(attn_cm: np.ndarray, attn_mc: np.ndarray) -> dict[str, float]:
    """Verify row-stochasticity (sum_j A_ij == 1) and normalized Shannon entropy against uniform log(N)."""
    cm = np.asarray(attn_cm, dtype=np.float64)
    mc = np.asarray(attn_mc, dtype=np.float64)
    max_row_err = float(max(np.max(np.abs(cm.sum(axis=-1) - 1.0)), np.max(np.abs(mc.sum(axis=-1) - 1.0))))

    def _norm_entropy(mat: np.ndarray) -> float:
        p = np.clip(mat, 1e-12, 1.0)
        h = -np.sum(p * np.log(p), axis=-1)
        return float(np.mean(h / max(np.log(p.shape[-1]), 1e-12)))

    return {
        "max_row_stochastic_error": max_row_err,
        "norm_entropy_cm": _norm_entropy(cm),
        "norm_entropy_mc": _norm_entropy(mc),
    }


def extract_branch_gradient_attributions(
    model,
    eval_tensors: dict[str, torch.Tensor],
    background_tensors: dict[str, torch.Tensor],
    *,
    target_fn: Callable[[torch.Tensor], torch.Tensor],
    n_steps: int = 16,
) -> dict[str, np.ndarray]:
    """Expected/Integrated-Gradients attribution wrt continuous modalities using Train background."""
    model.eval()
    bg_num = background_tensors["numeric"].mean(dim=0, keepdim=True)
    bg_rna = background_tensors["mrna"].mean(dim=0, keepdim=True)
    bg_cna = background_tensors["cna"].mean(dim=0, keepdim=True)

    num_x = eval_tensors["numeric"].detach()
    rna_x = eval_tensors["mrna"].detach()
    cna_x = eval_tensors["cna"].detach()

    acc_num = torch.zeros_like(num_x)
    acc_rna = torch.zeros_like(rna_x)
    acc_cna = torch.zeros_like(cna_x)

    alphas = torch.linspace(0.0, 1.0, n_steps, device=num_x.device)[1:]
    for alpha in alphas:
        n_in = (bg_num + alpha * (num_x - bg_num)).requires_grad_(True)
        r_in = (bg_rna + alpha * (rna_x - bg_rna)).requires_grad_(True)
        c_in = (bg_cna + alpha * (cna_x - bg_cna)).requires_grad_(True)
        out = model(
            n_in,
            eval_tensors["missing_flags"],
            eval_tensors["categorical_ids"],
            r_in,
            c_in,
            eval_tensors["mrna_mask"],
            eval_tensors["cna_mask"],
        )
        score = target_fn(out.logits).sum()
        g_num, g_rna, g_cna = torch.autograd.grad(score, (n_in, r_in, c_in), allow_unused=True)
        if g_num is not None:
            acc_num += g_num.detach()
        if g_rna is not None:
            acc_rna += g_rna.detach()
        if g_cna is not None:
            acc_cna += g_cna.detach()

    scale = 1.0 / max(1, len(alphas))
    return {
        "numeric_attr": ((num_x - bg_num) * acc_num * scale).cpu().numpy(),
        "mrna_attr": ((rna_x - bg_rna) * acc_rna * scale).cpu().numpy(),
        "cna_attr": ((cna_x - bg_cna) * acc_cna * scale).cpu().numpy(),
    }


def compute_branch_attribution_share(attrs: Mapping[str, np.ndarray], *, n_clin_num: int = 5) -> dict[str, float]:
    """Share of total absolute attributions across Clinical Num, TMB, mRNA, & CNA branches (RQ2)."""
    num_abs = np.abs(attrs["numeric_attr"])
    c_num = float(np.sum(num_abs[:, :n_clin_num]))
    m_num = float(np.sum(num_abs[:, n_clin_num:]))
    rna = float(np.sum(np.abs(attrs["mrna_attr"])))
    cna = float(np.sum(np.abs(attrs["cna_attr"])))
    total = max(c_num + m_num + rna + cna, 1e-12)
    return {
        "share_clin_num": c_num / total,
        "share_mol_struct_num": m_num / total,
        "share_mrna": rna / total,
        "share_cna": cna / total,
    }


def compute_cross_seed_rank_stability(
    seed_importances: Sequence[np.ndarray],
    *,
    top_k: int = 5,
    clusters: Sequence[Sequence[int]] | None = None,
) -> dict[str, float]:
    """Compute pairwise Spearman rho, Kendall tau, and Top-k Jaccard across K>=2 seed runs (UD15)."""
    vecs = [np.asarray(v, dtype=np.float64).reshape(-1) for v in seed_importances]
    if clusters is not None:
        vecs = [np.array([np.sum(np.abs(v[list(c)])) for c in clusters], dtype=np.float64) for v in vecs]

    rhos: list[float] = []
    taus: list[float] = []
    jaccards: list[float] = []
    k_eff = min(top_k, len(vecs[0]))

    for i in range(len(vecs)):
        for j in range(i + 1, len(vecs)):
            r, _ = spearmanr(vecs[i], vecs[j])
            t, _ = kendalltau(vecs[i], vecs[j])
            top_i = set(np.argsort(-np.abs(vecs[i]))[:k_eff])
            top_j = set(np.argsort(-np.abs(vecs[j]))[:k_eff])
            jac = len(top_i & top_j) / max(1, len(top_i | top_j))
            rhos.append(float(r))
            taus.append(float(t))
            jaccards.append(float(jac))

    return {
        "mean_spearman_rho": float(np.mean(rhos)),
        "mean_kendall_tau": float(np.mean(taus)),
        f"mean_top{k_eff}_jaccard": float(np.mean(jaccards)),
    }


def evaluate_perturbation_faithfulness(
    predict_score_fn: Callable[[np.ndarray], float],
    x_eval: np.ndarray,
    mean_abs_attr: np.ndarray,
    *,
    ks: Sequence[int] = (1, 3, 5),
    baseline_val: float = 0.0,
    n_random: int = 10,
    seed: int = 42,
) -> dict[str, list[float]]:
    """Compute Deletion (Comprehensiveness) & Insertion (Sufficiency) curves vs Random baseline (UD15)."""
    x = np.asarray(x_eval, dtype=np.float32)
    base_score = float(predict_score_fn(x))
    order = np.argsort(-np.abs(mean_abs_attr))
    rng = np.random.default_rng(seed)

    del_drops: list[float] = []
    rand_del_drops: list[float] = []
    ins_scores: list[float] = []
    rand_ins_scores: list[float] = []

    for k in ks:
        k_eff = min(int(k), x.shape[1])
        top_idx = order[:k_eff]

        x_del = x.copy()
        x_del[:, top_idx] = baseline_val
        del_drops.append(base_score - float(predict_score_fn(x_del)))

        x_ins = np.full_like(x, baseline_val)
        x_ins[:, top_idx] = x[:, top_idx]
        ins_scores.append(float(predict_score_fn(x_ins)))

        r_del, r_ins = [], []
        for _ in range(n_random):
            r_idx = rng.choice(x.shape[1], size=k_eff, replace=False)
            xd = x.copy()
            xd[:, r_idx] = baseline_val
            r_del.append(base_score - float(predict_score_fn(xd)))

            xi = np.full_like(x, baseline_val)
            xi[:, r_idx] = x[:, r_idx]
            r_ins.append(float(predict_score_fn(xi)))

        rand_del_drops.append(float(np.mean(r_del)))
        rand_ins_scores.append(float(np.mean(r_ins)))

    return {
        "ks": [int(k) for k in ks],
        "base_score": [base_score],
        "deletion_drop_shap": del_drops,
        "deletion_drop_random": rand_del_drops,
        "insertion_score_shap": ins_scores,
        "insertion_score_random": rand_ins_scores,
    }
