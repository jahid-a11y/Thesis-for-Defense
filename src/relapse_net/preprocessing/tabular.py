"""Fit-isolated clinical tabular preprocessor enforcing strict train-only fit (STEP-019 / UD06).

Guarantees:
1. Enforces leakage firewall via assert_valid_predictor_partition() before any transform.
2. Emits explicit binary missingness indicators (is_missing_<col>) preserving informative MNAR signals.
3. Supports train-only median, KNN, and iterative ridge imputers + standard/robust/quantile scalers.
4. Freezes categorical embedding vocabularies strictly from training rows with <MISSING>=0, <UNK>=1.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Literal, Sequence

import numpy as np
import pandas as pd

from src.relapse_net.features.leakage_firewall import assert_valid_predictor_partition

MISSING_TOKEN_ID = 0
UNK_TOKEN_ID = 1


@dataclass(frozen=True)
class ClinicalFitState:
    numeric_cols: tuple[str, ...]
    categorical_cols: tuple[str, ...]
    log1p_cols: tuple[str, ...]
    missing_flag_cols: tuple[str, ...]
    imputer_strategy: str
    scaler_strategy: str
    numeric_medians: dict[str, float]
    scaler_center: dict[str, float]
    scaler_scale: dict[str, float]
    quantile_grid: dict[str, list[float]]
    ridge_weights: dict[str, list[float]]
    ridge_bias: dict[str, float]
    knn_reference_matrix: list[list[float]]
    cat_vocabs: dict[str, dict[str, int]]
    fit_partition: str
    n_fit_rows: int

    def fit_state_hash(self) -> str:
        payload = {
            "numeric_cols": self.numeric_cols,
            "categorical_cols": self.categorical_cols,
            "log1p_cols": self.log1p_cols,
            "missing_flag_cols": self.missing_flag_cols,
            "imputer_strategy": self.imputer_strategy,
            "scaler_strategy": self.scaler_strategy,
            "numeric_medians": {k: round(v, 10) for k, v in self.numeric_medians.items()},
            "scaler_center": {k: round(v, 10) for k, v in self.scaler_center.items()},
            "scaler_scale": {k: round(v, 10) for k, v in self.scaler_scale.items()},
            "quantile_grid": {k: [round(x, 10) for x in v] for k, v in self.quantile_grid.items()},
            "cat_vocabs": self.cat_vocabs,
            "fit_partition": self.fit_partition,
            "n_fit_rows": self.n_fit_rows,
        }
        raw = json.dumps(payload, sort_keys=True).encode("utf-8")
        return hashlib.sha256(raw).hexdigest().upper()


@dataclass(frozen=True)
class ClinicalTransformResult:
    numeric_matrix: np.ndarray
    numeric_feature_names: tuple[str, ...]
    missing_flags: np.ndarray
    missing_flag_names: tuple[str, ...]
    categorical_ids: np.ndarray
    categorical_feature_names: tuple[str, ...]


class FitIsolatedClinicalPreprocessor:
    """Train-only fit -> deterministic transform clinical tabular encoder."""

    def __init__(
        self,
        numeric_cols: Sequence[str],
        categorical_cols: Sequence[str],
        *,
        dataset_id: str | None = None,
        clinical_branch_cols: Sequence[str] | None = None,
        molecular_struct_cols: Sequence[str] | None = None,
        log1p_cols: Sequence[str] = (),
        missing_flag_cols: Sequence[str] | None = None,
        imputer_strategy: Literal["median", "knn", "iterative_ridge"] = "median",
        scaler_strategy: Literal["standard", "robust", "quantile"] = "standard",
        min_cat_freq: int = 5,
        n_knn_neighbors: int = 5,
        n_quantile_bins: int = 101,
        ridge_alpha: float = 1.0,
        allow_treatment_sensitivity: bool = False,
    ) -> None:
        self.numeric_cols = tuple(numeric_cols)
        self.categorical_cols = tuple(categorical_cols)
        self.dataset_id = dataset_id
        self.clinical_branch_cols = tuple(clinical_branch_cols) if clinical_branch_cols is not None else self.numeric_cols
        self.molecular_struct_cols = tuple(molecular_struct_cols) if molecular_struct_cols is not None else self.categorical_cols
        self.log1p_cols = tuple(log1p_cols)
        self.missing_flag_cols = tuple(missing_flag_cols) if missing_flag_cols is not None else self.numeric_cols
        self.imputer_strategy = imputer_strategy
        self.scaler_strategy = scaler_strategy
        self.min_cat_freq = min_cat_freq
        self.n_knn_neighbors = n_knn_neighbors
        self.n_quantile_bins = n_quantile_bins
        self.ridge_alpha = ridge_alpha
        self.allow_treatment_sensitivity = allow_treatment_sensitivity
        self.state_: ClinicalFitState | None = None

    def _validate_schema_firewall(self, df: pd.DataFrame) -> None:
        all_cols = list(dict.fromkeys([*self.numeric_cols, *self.categorical_cols]))
        missing_in_df = [c for c in all_cols if c not in df.columns]
        if missing_in_df:
            raise KeyError(f"Expected predictor columns missing from DataFrame: {missing_in_df}")
        assert_valid_predictor_partition(
            self.clinical_branch_cols,
            self.molecular_struct_cols,
            dataset_id=self.dataset_id,
            allow_treatment_sensitivity=self.allow_treatment_sensitivity,
        )

    def _extract_numeric_with_log1p(self, df: pd.DataFrame) -> np.ndarray:
        if not self.numeric_cols:
            return np.empty((len(df), 0), dtype=np.float64)
        arr = df.loc[:, list(self.numeric_cols)].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=np.float64, copy=True)
        log_set = set(self.log1p_cols)
        for j, col in enumerate(self.numeric_cols):
            if col in log_set:
                valid = ~np.isnan(arr[:, j])
                if np.any(arr[valid, j] < -1.0 + 1e-12):
                    raise ValueError(f"Column {col} contains negative values < -1 invalid for log1p.")
                arr[valid, j] = np.log1p(arr[valid, j])
        return arr

    def fit(self, train_df: pd.DataFrame, *, fit_partition: str = "train") -> "FitIsolatedClinicalPreprocessor":
        self._validate_schema_firewall(train_df)
        raw_num = self._extract_numeric_with_log1p(train_df)

        medians: dict[str, float] = {}
        imputed = raw_num.copy()
        for j, col in enumerate(self.numeric_cols):
            col_vals = raw_num[:, j]
            med = float(np.nanmedian(col_vals)) if np.any(~np.isnan(col_vals)) else 0.0
            medians[col] = med
            imputed[np.isnan(imputed[:, j]), j] = med

        ridge_weights: dict[str, list[float]] = {}
        ridge_bias: dict[str, float] = {}
        knn_ref: list[list[float]] = []

        if self.imputer_strategy == "iterative_ridge" and len(self.numeric_cols) > 1:
            # Two full sweeps fitting ridge regression strictly on train observed rows
            for _ in range(2):
                for j, col in enumerate(self.numeric_cols):
                    obs_mask = ~np.isnan(raw_num[:, j])
                    other_idx = [k for k in range(len(self.numeric_cols)) if k != j]
                    if np.sum(obs_mask) >= 3:
                        X_other = imputed[obs_mask][:, other_idx]
                        y = raw_num[obs_mask, j]
                        X_aug = np.column_stack([X_other, np.ones(len(y), dtype=np.float64)])
                        reg = np.diag([self.ridge_alpha] * len(other_idx) + [0.0])
                        w_aug = np.linalg.pinv(X_aug.T @ X_aug + reg) @ (X_aug.T @ y)
                        ridge_weights[col] = [float(x) for x in w_aug[:-1]]
                        ridge_bias[col] = float(w_aug[-1])
                        miss_mask = np.isnan(raw_num[:, j])
                        if np.any(miss_mask):
                            imputed[miss_mask, j] = imputed[miss_mask][:, other_idx] @ w_aug[:-1] + w_aug[-1]
                    else:
                        ridge_weights[col] = [0.0] * len(other_idx)
                        ridge_bias[col] = medians[col]
        elif self.imputer_strategy == "knn" and len(self.numeric_cols) > 0:
            # Standardized distance reference stored strictly from train median-initialized matrix
            knn_ref = [[float(v) for v in row] for row in imputed]

        center: dict[str, float] = {}
        scale: dict[str, float] = {}
        qgrid: dict[str, list[float]] = {}
        for j, col in enumerate(self.numeric_cols):
            vals = imputed[:, j]
            if self.scaler_strategy == "standard":
                mu = float(np.mean(vals))
                sd = float(np.std(vals))
                center[col] = mu
                scale[col] = sd if sd > 1e-8 else 1.0
            elif self.scaler_strategy == "robust":
                med = float(np.median(vals))
                iqr = float(np.percentile(vals, 75) - np.percentile(vals, 25))
                center[col] = med
                scale[col] = iqr if iqr > 1e-8 else 1.0
            elif self.scaler_strategy == "quantile":
                qs = np.linspace(0.0, 100.0, self.n_quantile_bins)
                qvals = np.percentile(vals, qs)
                qgrid[col] = [float(x) for x in qvals]
                center[col] = 0.0
                scale[col] = 1.0
            else:
                raise ValueError(f"Unsupported scaler_strategy: {self.scaler_strategy}")

        cat_vocabs: dict[str, dict[str, int]] = {}
        for col in self.categorical_cols:
            series = train_df[col]
            counts: dict[str, int] = {}
            for raw_val in series:
                if pd.isna(raw_val):
                    continue
                token = str(raw_val).strip()
                if not token or token in ("NA", "?", "null", "[Not Available]"):
                    continue
                counts[token] = counts.get(token, 0) + 1
            vocab = {"<MISSING>": MISSING_TOKEN_ID, "<UNK>": UNK_TOKEN_ID}
            idx = 2
            for token in sorted(counts):
                if counts[token] >= self.min_cat_freq:
                    vocab[token] = idx
                    idx += 1
            cat_vocabs[col] = vocab

        self.state_ = ClinicalFitState(
            numeric_cols=self.numeric_cols,
            categorical_cols=self.categorical_cols,
            log1p_cols=self.log1p_cols,
            missing_flag_cols=self.missing_flag_cols,
            imputer_strategy=self.imputer_strategy,
            scaler_strategy=self.scaler_strategy,
            numeric_medians=medians,
            scaler_center=center,
            scaler_scale=scale,
            quantile_grid=qgrid,
            ridge_weights=ridge_weights,
            ridge_bias=ridge_bias,
            knn_reference_matrix=knn_ref,
            cat_vocabs=cat_vocabs,
            fit_partition=fit_partition,
            n_fit_rows=len(train_df),
        )
        return self

    def transform(self, df: pd.DataFrame) -> ClinicalTransformResult:
        if self.state_ is None:
            raise RuntimeError("Preprocessor must be fitted on training partition before calling transform().")
        self._validate_schema_firewall(df)
        st = self.state_
        raw_num = self._extract_numeric_with_log1p(df)

        # Build explicit missingness flags prior to imputation
        flag_arrays = []
        flag_names: list[str] = []
        col_to_idx = {c: j for j, c in enumerate(st.numeric_cols)}
        for col in st.missing_flag_cols:
            flag_names.append(f"is_missing_{col}")
            if col in col_to_idx:
                j = col_to_idx[col]
                flag_arrays.append(np.isnan(raw_num[:, j]).astype(np.float32))
            else:
                # Categorical column missingness
                s = df[col]
                is_m = np.array(
                    [1.0 if (pd.isna(v) or str(v).strip() in ("", "NA", "?", "null", "[Not Available]")) else 0.0 for v in s],
                    dtype=np.float32,
                )
                flag_arrays.append(is_m)
        missing_flags = np.column_stack(flag_arrays) if flag_arrays else np.empty((len(df), 0), dtype=np.float32)

        # Apply strictly train-fitted imputation
        imputed = raw_num.copy()
        for j, col in enumerate(st.numeric_cols):
            imputed[np.isnan(imputed[:, j]), j] = st.numeric_medians[col]

        if st.imputer_strategy == "iterative_ridge" and len(st.numeric_cols) > 1:
            for j, col in enumerate(st.numeric_cols):
                miss = np.isnan(raw_num[:, j])
                if np.any(miss):
                    other_idx = [k for k in range(len(st.numeric_cols)) if k != j]
                    w = np.asarray(st.ridge_weights[col], dtype=np.float64)
                    b = st.ridge_bias[col]
                    imputed[miss, j] = imputed[miss][:, other_idx] @ w + b
        elif st.imputer_strategy == "knn" and st.knn_reference_matrix:
            ref = np.asarray(st.knn_reference_matrix, dtype=np.float64)
            k_eff = min(self.n_knn_neighbors, len(ref))
            for i in range(len(df)):
                miss_cols = np.where(np.isnan(raw_num[i]))[0]
                if len(miss_cols) == 0:
                    continue
                obs_cols = np.where(~np.isnan(raw_num[i]))[0]
                if len(obs_cols) == 0:
                    continue
                diffs = ref[:, obs_cols] - raw_num[i, obs_cols]
                dists = np.sqrt(np.sum(diffs * diffs, axis=1))
                nn_idx = np.argsort(dists)[:k_eff]
                for j in miss_cols:
                    imputed[i, j] = float(np.mean(ref[nn_idx, j]))

        # Apply train-fitted scaling
        scaled = np.zeros_like(imputed, dtype=np.float32)
        for j, col in enumerate(st.numeric_cols):
            if st.scaler_strategy in ("standard", "robust"):
                scaled[:, j] = ((imputed[:, j] - st.scaler_center[col]) / st.scaler_scale[col]).astype(np.float32)
            elif st.scaler_strategy == "quantile":
                grid = np.asarray(st.quantile_grid[col], dtype=np.float64)
                targets = np.linspace(0.0, 1.0, len(grid))
                scaled[:, j] = np.interp(imputed[:, j], grid, targets).astype(np.float32)

        # Apply frozen categorical vocabularies
        cat_cols_arr = []
        for col in st.categorical_cols:
            vocab = st.cat_vocabs[col]
            col_ids = np.empty(len(df), dtype=np.int64)
            for i, raw_val in enumerate(df[col]):
                if pd.isna(raw_val):
                    col_ids[i] = MISSING_TOKEN_ID
                else:
                    tok = str(raw_val).strip()
                    if not tok or tok in ("NA", "?", "null", "[Not Available]"):
                        col_ids[i] = MISSING_TOKEN_ID
                    else:
                        col_ids[i] = vocab.get(tok, UNK_TOKEN_ID)
            cat_cols_arr.append(col_ids)
        cat_matrix = np.column_stack(cat_cols_arr) if cat_cols_arr else np.empty((len(df), 0), dtype=np.int64)

        if np.any(~np.isfinite(scaled)):
            raise AssertionError("Non-finite values encountered after clinical preprocessing transform.")

        return ClinicalTransformResult(
            numeric_matrix=scaled,
            numeric_feature_names=st.numeric_cols,
            missing_flags=missing_flags,
            missing_flag_names=tuple(flag_names),
            categorical_ids=cat_matrix,
            categorical_feature_names=st.categorical_cols,
        )
