"""Fit-isolated high-dimensional omics (mRNA / CNA) preprocessor (STEP-019 / Regime A).

Guarantees strictly unsupervised train-only gene filtering, quantile clipping,
median imputation, z-score scaling, and native missingness block mask preservation.
Zero survival outcome peeking is permitted during fit or gene selection.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Literal, Sequence

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class OmicsFitState:
    selected_genes: tuple[str, ...]
    gene_medians: dict[str, float]
    gene_clip_low: dict[str, float]
    gene_clip_high: dict[str, float]
    gene_mean: dict[str, float]
    gene_std: dict[str, float]
    filter_method: str
    scale_mode: str
    fit_partition: str
    n_fit_samples: int
    n_candidate_genes_before_filter: int

    def fit_state_hash(self) -> str:
        payload = {
            "selected_genes": self.selected_genes,
            "gene_medians": {g: round(v, 8) for g, v in self.gene_medians.items()},
            "gene_clip_low": {g: round(v, 8) for g, v in self.gene_clip_low.items()},
            "gene_clip_high": {g: round(v, 8) for g, v in self.gene_clip_high.items()},
            "gene_mean": {g: round(v, 8) for g, v in self.gene_mean.items()},
            "gene_std": {g: round(v, 8) for g, v in self.gene_std.items()},
            "filter_method": self.filter_method,
            "scale_mode": self.scale_mode,
            "fit_partition": self.fit_partition,
            "n_fit_samples": self.n_fit_samples,
            "n_candidate_genes_before_filter": self.n_candidate_genes_before_filter,
        }
        return hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest().upper()


@dataclass(frozen=True)
class OmicsTransformResult:
    matrix: np.ndarray  # shape (N_samples, K_selected_genes), float32, 0 NaNs
    gene_names: tuple[str, ...]
    block_present_mask: np.ndarray  # shape (N_samples,), float32 {1.0=present, 0.0=missing block}


def deduplicate_gene_columns_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Deterministically resolve duplicate or blank gene columns per sample (zero cross-sample fit)."""
    valid_cols = [c for c in df.columns if str(c).strip() != ""]
    clean = df.loc[:, valid_cols]
    if clean.columns.is_unique:
        return clean
    return clean.T.groupby(level=0, sort=False).median().T


class FitIsolatedOmicsPreprocessor:
    """Unsupervised train-fitted mRNA/CNA encoder supporting missing modality blocks (RG5)."""

    def __init__(
        self,
        *,
        allowed_genes: Sequence[str] | None = None,
        max_nan_rate_train: float = 0.20,
        winsor_quantiles: tuple[float, float] = (0.001, 0.999),
        filter_method: Literal["mad", "variance", "all"] = "mad",
        top_k_genes: int | None = 4096,
        scale_mode: Literal["zscore", "none"] = "zscore",
    ) -> None:
        self.allowed_genes = tuple(allowed_genes) if allowed_genes is not None else None
        self.max_nan_rate_train = max_nan_rate_train
        self.winsor_quantiles = winsor_quantiles
        self.filter_method = filter_method
        self.top_k_genes = top_k_genes
        self.scale_mode = scale_mode
        self.state_: OmicsFitState | None = None

    def fit(self, train_omics_df: pd.DataFrame, *, fit_partition: str = "train") -> "FitIsolatedOmicsPreprocessor":
        """Fit strictly on train rows present for this omics block (excludes 100%-NaN missing block samples)."""
        clean = deduplicate_gene_columns_frame(train_omics_df).apply(pd.to_numeric, errors="coerce")
        if self.allowed_genes is not None:
            present_allowed = [g for g in self.allowed_genes if g in clean.columns]
            clean = clean.loc[:, present_allowed]

        # Exclude whole-block-missing training samples so missing block doesn't bias gene NaN rates
        block_present = ~clean.isna().all(axis=1)
        clean_present = clean.loc[block_present]
        if len(clean_present) == 0:
            raise ValueError("Cannot fit omics preprocessor: zero non-missing training samples.")

        nan_rates = clean_present.isna().mean(axis=0)
        keep_genes = [g for g in clean_present.columns if float(nan_rates[g]) <= self.max_nan_rate_train]
        if not keep_genes:
            raise ValueError("All candidate genes exceeded max_nan_rate_train threshold.")
        sub = clean_present.loc[:, keep_genes]

        arr = sub.to_numpy(dtype=np.float64, copy=True)
        n_candidates = len(keep_genes)

        medians: dict[str, float] = {}
        lows: dict[str, float] = {}
        highs: dict[str, float] = {}
        scores: list[tuple[float, str]] = []

        q_lo, q_hi = self.winsor_quantiles[0] * 100.0, self.winsor_quantiles[1] * 100.0
        for j, g in enumerate(keep_genes):
            col = arr[:, j]
            obs = col[~np.isnan(col)]
            med = float(np.median(obs)) if len(obs) else 0.0
            lo = float(np.percentile(obs, q_lo)) if len(obs) else 0.0
            hi = float(np.percentile(obs, q_hi)) if len(obs) else 0.0
            medians[g] = med
            lows[g] = lo
            highs[g] = hi

            filled = np.where(np.isnan(col), med, col)
            clipped = np.clip(filled, lo, hi)
            arr[:, j] = clipped

            if self.filter_method == "mad":
                c_med = float(np.median(clipped))
                score = float(np.median(np.abs(clipped - c_med)))
            elif self.filter_method == "variance":
                score = float(np.var(clipped))
            else:
                score = 1.0
            scores.append((score, g))

        if self.top_k_genes is not None and self.filter_method != "all" and len(scores) > self.top_k_genes:
            # Stable sort descending by unsupervised spread, tie-breaking alphabetically
            scores.sort(key=lambda item: (-item[0], item[1]))
            selected_set = {g for _, g in scores[: self.top_k_genes]}
            selected = tuple(g for g in keep_genes if g in selected_set)
        else:
            selected = tuple(keep_genes)

        sel_idx = {g: j for j, g in enumerate(keep_genes)}
        means: dict[str, float] = {}
        stds: dict[str, float] = {}
        for g in selected:
            col = arr[:, sel_idx[g]]
            if self.scale_mode == "zscore":
                mu = float(np.mean(col))
                sd = float(np.std(col))
                means[g] = mu
                stds[g] = sd if sd > 1e-8 else 1.0
            else:
                means[g] = 0.0
                stds[g] = 1.0

        self.state_ = OmicsFitState(
            selected_genes=selected,
            gene_medians={g: medians[g] for g in selected},
            gene_clip_low={g: lows[g] for g in selected},
            gene_clip_high={g: highs[g] for g in selected},
            gene_mean=means,
            gene_std=stds,
            filter_method=self.filter_method,
            scale_mode=self.scale_mode,
            fit_partition=fit_partition,
            n_fit_samples=int(len(clean_present)),
            n_candidate_genes_before_filter=n_candidates,
        )
        return self

    def transform(self, omics_df: pd.DataFrame) -> OmicsTransformResult:
        if self.state_ is None:
            raise RuntimeError("Omics preprocessor must be fitted on train partition before calling transform().")
        st = self.state_
        clean = deduplicate_gene_columns_frame(omics_df).apply(pd.to_numeric, errors="coerce")

        # Reindex columns cleanly to exact train-selected gene order (unknown/missing genes -> NaN -> train median/0)
        aligned = clean.reindex(columns=list(st.selected_genes))
        block_present = (~aligned.isna().all(axis=1)).to_numpy(dtype=np.float32)

        mat = aligned.to_numpy(dtype=np.float64, copy=True)
        for j, g in enumerate(st.selected_genes):
            col = mat[:, j]
            col = np.where(np.isnan(col), st.gene_medians[g], col)
            col = np.clip(col, st.gene_clip_low[g], st.gene_clip_high[g])
            if st.scale_mode == "zscore":
                col = (col - st.gene_mean[g]) / st.gene_std[g]
            mat[:, j] = col

        # Missing whole omics blocks zero-masked after z-scoring so gated attention sees clean zero + mask=0
        zero_block = block_present == 0.0
        if np.any(zero_block):
            mat[zero_block, :] = 0.0

        out = mat.astype(np.float32)
        if np.any(~np.isfinite(out)):
            raise AssertionError("Non-finite values encountered after omics preprocessing transform.")

        return OmicsTransformResult(
            matrix=out,
            gene_names=st.selected_genes,
            block_present_mask=block_present,
        )
