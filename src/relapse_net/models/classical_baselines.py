"""Tier 1-2 classical survival and IPCW binary comparator wrappers (STEP-025 / DEC0001)."""

from __future__ import annotations

from typing import Sequence

import lifelines
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sksurv.ensemble import RandomSurvivalForest
from sksurv.linear_model import CoxnetSurvivalAnalysis
from sksurv.util import Surv

from src.relapse_net.losses.survival_losses import fit_breslow_baseline_hazard, predict_survival_from_breslow


def _to_surv_struct(durations: np.ndarray, events: np.ndarray) -> np.ndarray:
    return Surv.from_arrays(event=(np.asarray(events) > 0), time=np.asarray(durations, dtype=np.float64))


class ClassicalSurvivalComparator:
    """Unified interface for Tier 1 CoxPH, Coxnet, RSF, & XGBoost-Cox emitting `(risk_score, surv_probs)`."""

    def __init__(self, family: str, **kwargs) -> None:
        self.family = family
        self.kwargs = kwargs
        self.model = None
        self.breslow_ = None
        self._cols: list[str] = []

    def fit(self, x: np.ndarray, durations: np.ndarray, events: np.ndarray) -> "ClassicalSurvivalComparator":
        y_s = _to_surv_struct(durations, events)
        if self.family == "lifelines_cox":
            self._cols = [f"f_{i}" for i in range(x.shape[1])]
            df = pd.DataFrame(np.asarray(x, dtype=np.float64), columns=self._cols)
            df["T"] = np.asarray(durations, dtype=np.float64)
            df["E"] = (np.asarray(events) > 0).astype(np.int64)
            self.model = lifelines.CoxPHFitter(
                penalizer=float(self.kwargs.get("penalizer", 0.1)),
                l1_ratio=float(self.kwargs.get("l1_ratio", 0.0)),
            ).fit(df, duration_col="T", event_col="E", show_progress=False)
        elif self.family == "coxnet":
            self.model = CoxnetSurvivalAnalysis(
                l1_ratio=float(self.kwargs.get("l1_ratio", 0.5)),
                alphas=self.kwargs.get("alphas", [0.05]),
                max_iter=int(self.kwargs.get("max_iter", 100000)),
                fit_baseline_model=True,
            ).fit(x, y_s)
        elif self.family == "rsf":
            self.model = RandomSurvivalForest(
                n_estimators=int(self.kwargs.get("n_estimators", 200)),
                min_samples_leaf=int(self.kwargs.get("min_samples_leaf", 10)),
                max_depth=self.kwargs.get("max_depth", None),
                max_features=self.kwargs.get("max_features", "sqrt"),
                random_state=int(self.kwargs.get("seed", 42)),
                n_jobs=int(self.kwargs.get("n_jobs", 1)),
            ).fit(x, y_s)
        elif self.family == "xgboost_cox":
            y_xgb = np.where(events > 0, durations, -durations)
            dmat = xgb.DMatrix(x, label=y_xgb)
            params = {
                "objective": "survival:cox",
                "tree_method": self.kwargs.get("tree_method", "hist"),
                "max_depth": int(self.kwargs.get("max_depth", 3)),
                "eta": float(self.kwargs.get("eta", 0.05)),
                "subsample": float(self.kwargs.get("subsample", 0.8)),
                "colsample_bytree": float(self.kwargs.get("colsample_bytree", 0.8)),
                "reg_lambda": float(self.kwargs.get("reg_lambda", 1.0)),
                "min_child_weight": float(self.kwargs.get("min_child_weight", 1.0)),
                "seed": int(self.kwargs.get("seed", 42)),
            }
            if self.kwargs.get("device"):
                params["device"] = self.kwargs["device"]
            self.model = xgb.train(params, dmat, num_boost_round=int(self.kwargs.get("n_estimators", 100)))
            tr_log_haz = np.log(np.clip(self.model.predict(xgb.DMatrix(x)), 1e-8, None))
            self.breslow_ = fit_breslow_baseline_hazard(tr_log_haz, durations, events)
        else:
            raise ValueError(f"Unsupported classical survival family: {self.family}")
        return self

    def predict(self, x: np.ndarray, horizons: Sequence[float]) -> tuple[np.ndarray, np.ndarray]:
        if self.model is None:
            raise RuntimeError("ClassicalSurvivalComparator must be fitted before predict().")
        if self.family == "lifelines_cox":
            df = pd.DataFrame(np.asarray(x, dtype=np.float64), columns=self._cols)
            risk = np.log(np.clip(self.model.predict_partial_hazard(df).to_numpy(dtype=np.float64), 1e-8, None)).astype(np.float32)
            sf = self.model.predict_survival_function(df, times=list(horizons))
            surv = np.clip(sf.to_numpy(dtype=np.float32).T, 1e-6, 1.0)
            return risk, surv
        if self.family == "xgboost_cox":
            log_haz = np.log(np.clip(self.model.predict(xgb.DMatrix(x)), 1e-8, None)).astype(np.float32)
            assert self.breslow_ is not None
            surv = predict_survival_from_breslow(log_haz, self.breslow_, horizons)
            return log_haz, surv

        risk = self.model.predict(x).astype(np.float32)
        surv_fns = self.model.predict_survival_function(x)
        surv = np.empty((len(x), len(horizons)), dtype=np.float32)
        for i, fn in enumerate(surv_fns):
            clipped_t = np.clip(np.asarray(horizons, dtype=np.float64), fn.x.min(), fn.x.max())
            surv[i] = np.clip(fn(clipped_t), 1e-6, 1.0)
        return risk, surv


class IPCWBinaryComparator:
    """Tier 2 Proposal binary classifier reconciled at horizon t* using censoring weights (DEC0001)."""

    def __init__(self, family: str, *, horizon_months: float = 60.0, seed: int = 42, **kwargs) -> None:
        self.family = family
        self.horizon_months = float(horizon_months)
        self.seed = int(seed)
        self.kwargs = kwargs
        self.clf = None

    def fit(self, x: np.ndarray, y_bin: np.ndarray, sample_weight: np.ndarray) -> "IPCWBinaryComparator":
        if self.family == "lr":
            self.clf = LogisticRegression(C=float(self.kwargs.get("C", 1.0)), max_iter=2000, random_state=self.seed)
        elif self.family == "rf":
            self.clf = RandomForestClassifier(
                n_estimators=int(self.kwargs.get("n_estimators", 200)),
                max_depth=self.kwargs.get("max_depth", None),
                min_samples_leaf=int(self.kwargs.get("min_samples_leaf", 5)),
                max_features=self.kwargs.get("max_features", "sqrt"),
                random_state=self.seed,
                n_jobs=int(self.kwargs.get("n_jobs", 1)),
            )
        elif self.family == "svm":
            base_svc = SVC(
                C=float(self.kwargs.get("C", 1.0)),
                gamma=self.kwargs.get("gamma", "scale"),
                kernel="rbf",
                random_state=self.seed,
            )
            self.clf = CalibratedClassifierCV(base_svc, ensemble=False, cv=3)
        elif self.family == "xgb":
            self.clf = xgb.XGBClassifier(
                n_estimators=int(self.kwargs.get("n_estimators", 100)),
                max_depth=int(self.kwargs.get("max_depth", 3)),
                learning_rate=float(self.kwargs.get("lr", 0.05)),
                subsample=float(self.kwargs.get("subsample", 0.8)),
                colsample_bytree=float(self.kwargs.get("colsample_bytree", 0.8)),
                reg_lambda=float(self.kwargs.get("reg_lambda", 1.0)),
                random_state=self.seed,
                eval_metric="logloss",
            )
        else:
            raise ValueError(f"Unsupported binary family: {self.family}")
        self.clf.fit(x, y_bin, sample_weight=sample_weight)
        return self

    def predict_proba(self, x: np.ndarray) -> np.ndarray:
        if self.clf is None:
            raise RuntimeError("IPCWBinaryComparator must be fitted before predict_proba().")
        return self.clf.predict_proba(x)[:, 1].astype(np.float32)
