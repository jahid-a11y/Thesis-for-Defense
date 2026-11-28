"""Tier 1 Classical Survival & Tier 2 IPCW Binary Optuna/multi-seed runners (STEP-028)."""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
import optuna

from src.relapse_net.data.release_loader import PartitionData
from src.relapse_net.eval.calibration import CensoringKM, censoring_survival_at
from src.relapse_net.eval.metrics import build_ipcw_binary_targets, ipcw_binary_metrics
from src.relapse_net.models.classical_baselines import ClassicalSurvivalComparator, IPCWBinaryComparator
from src.relapse_net.training.eval_suite import compute_fast_val_objective, evaluate_survival_predictions
from src.relapse_net.training.tabular_features import fit_tabular_transforms


class _TabularFeatureCache:
    """Lazy Train-only tabular matrix cache keyed by `(feature_mode, svd_k, seed)`."""

    def __init__(self, tr: PartitionData, va: PartitionData, manifest: Mapping[str, Any], seed: int = 42) -> None:
        self.tr = tr
        self.va = va
        self.manifest = manifest
        self.seed = int(seed)
        self._cache: dict[tuple[str, int], tuple[np.ndarray, np.ndarray]] = {}

    def get(self, feature_mode: str, omics_svd_k: int) -> tuple[np.ndarray, np.ndarray]:
        key = (feature_mode, int(omics_svd_k))
        if key not in self._cache:
            state = fit_tabular_transforms(
                self.tr,
                self.manifest,
                omics_svd_k=int(omics_svd_k) if feature_mode != "clinical" else 0,
                scale_multimodal=(feature_mode != "clinical"),
                seed=self.seed,
            )
            if feature_mode == "clinical":
                x_tr = state.transform_clinical(self.tr, self.manifest)
                x_va = state.transform_clinical(self.va, self.manifest)
            else:
                x_tr = state.transform_multimodal(self.tr, self.manifest)
                x_va = state.transform_multimodal(self.va, self.manifest)
            self._cache[key] = (x_tr, x_va)
        return self._cache[key]


def _suggest_classical_params(trial: optuna.Trial, backend: str, svd_choices: Sequence[int]) -> dict[str, Any]:
    if backend == "lifelines_cox":
        return {
            "omics_svd_k": 0,
            "penalizer": trial.suggest_float("penalizer", 1e-3, 10.0, log=True),
            "l1_ratio": trial.suggest_float("l1_ratio", 0.0, 0.5),
        }
    if backend == "coxnet":
        return {
            "omics_svd_k": int(trial.suggest_categorical("omics_svd_k", list(svd_choices))),
            "l1_ratio": trial.suggest_float("l1_ratio", 0.05, 0.95),
            "alpha": trial.suggest_float("alpha", 5e-3, 2e-1, log=True),
        }
    if backend == "rsf":
        return {
            "omics_svd_k": int(trial.suggest_categorical("omics_svd_k", [k for k in svd_choices if k > 0] or [32])),
            "n_estimators": int(trial.suggest_categorical("n_estimators", [200, 400])),
            "min_samples_leaf": int(trial.suggest_int("min_samples_leaf", 5, 30)),
            "max_features": trial.suggest_categorical("max_features", ["sqrt", "log2", 0.2]),
        }
    if backend == "xgboost_cox":
        return {
            "omics_svd_k": int(trial.suggest_categorical("omics_svd_k", list(svd_choices))),
            "max_depth": int(trial.suggest_int("max_depth", 2, 5)),
            "eta": trial.suggest_float("eta", 0.01, 0.15, log=True),
            "subsample": trial.suggest_float("subsample", 0.6, 1.0),
            "colsample_bytree": trial.suggest_float("colsample_bytree", 0.3, 0.9),
            "reg_lambda": trial.suggest_float("reg_lambda", 0.1, 20.0, log=True),
            "n_estimators": int(trial.suggest_categorical("n_estimators", [60, 120, 200, 300])),
        }
    raise ValueError(f"Unsupported classical survival backend: {backend}")


def _fit_eval_classical(
    *,
    backend: str,
    feature_mode: str,
    params: Mapping[str, Any],
    cache: _TabularFeatureCache,
    tr: PartitionData,
    va: PartitionData,
    horizons: Sequence[float],
    seed: int,
    use_cuda: bool,
) -> tuple[ClassicalSurvivalComparator, np.ndarray, np.ndarray, np.ndarray, float]:
    svd_k = int(params.get("omics_svd_k", 0))
    x_tr, x_va = cache.get(feature_mode, svd_k)
    kwargs = dict(params)
    kwargs["seed"] = seed
    if backend == "coxnet":
        kwargs["alphas"] = [float(kwargs.pop("alpha", 0.05))]
    if backend == "xgboost_cox":
        kwargs["device"] = "cuda" if use_cuda else "cpu"
    t0 = time.perf_counter()
    comp = ClassicalSurvivalComparator(backend, **kwargs).fit(x_tr, tr.t_rfs, tr.e_rfs)
    elapsed = time.perf_counter() - t0
    tr_risk, _ = comp.predict(x_tr, horizons)
    va_risk, va_surv = comp.predict(x_va, horizons)
    return comp, tr_risk, va_risk, va_surv, elapsed


def tune_and_run_classical_survival(
    *,
    cfg: Mapping[str, Any],
    tr: PartitionData,
    va: PartitionData,
    manifest: Mapping[str, Any],
    censoring_km: CensoringKM,
    cached_best_params: dict[str, Any] | None,
    use_cuda: bool = False,
) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, np.ndarray]]:
    """Run equal-budget Optuna tuning on Val and evaluate across configured seeds."""
    model_cfg = cfg["model"]
    train_cfg = cfg["training"]
    horizons = [float(h) for h in cfg["evaluation"]["horizons_months"]]
    backend = str(model_cfg["classical_backend"])
    feature_mode = str(model_cfg.get("feature_mode", "multimodal"))
    seeds = [int(s) for s in train_cfg["seeds"]]
    n_trials = int(train_cfg.get("n_trials", 25))
    max_svd = max(8, min(256, tr.mrna.shape[1] - 1, tr.n_samples - 2))
    svd_choices = sorted({k for k in (0, 32, 64, 128, 256) if k == 0 or k <= max_svd})
    if not svd_choices:
        svd_choices = [0]

    cache = _TabularFeatureCache(tr, va, manifest, seed=seeds[0])
    trial_history: list[dict[str, Any]] = []

    if cached_best_params is not None:
        best_params = dict(cached_best_params)
    elif n_trials > 0:
        optuna.logging.set_verbosity(optuna.logging.WARNING)
        study = optuna.create_study(direction="maximize", sampler=optuna.samplers.TPESampler(seed=42))

        def _objective(trial: optuna.Trial) -> float:
            cand_params = _suggest_classical_params(trial, backend, svd_choices)
            try:
                _, _, va_risk, va_surv, _ = _fit_eval_classical(
                    backend=backend,
                    feature_mode=feature_mode,
                    params=cand_params,
                    cache=cache,
                    tr=tr,
                    va=va,
                    horizons=horizons,
                    seed=42,
                    use_cuda=use_cuda,
                )
                c_uno, ibs, comp_score = compute_fast_val_objective(
                    train_durations=tr.t_rfs,
                    train_events=tr.e_rfs,
                    eval_durations=va.t_rfs,
                    eval_events=va.e_rfs,
                    eval_risk=va_risk,
                    eval_surv_horizons=va_surv,
                    horizons=horizons,
                    censoring_km=censoring_km,
                )
            except Exception as exc:
                trial_history.append({"trial": trial.number, "error": str(exc)})
                return -1.0
            trial_history.append({"trial": trial.number, "uno_c": c_uno, "ibs": ibs, "composite": comp_score, "params": cand_params})
            return comp_score

        study.optimize(_objective, n_trials=n_trials)
        best_params = dict(study.best_trial.params)
        if "omics_svd_k" not in best_params and backend == "lifelines_cox":
            best_params["omics_svd_k"] = 0
    else:
        best_params = dict(model_cfg.get("fixed_params", {}))

    seed_results: list[dict[str, Any]] = []
    pred_arrays: dict[str, np.ndarray] = {}
    for s in seeds:
        _, tr_risk, va_risk, va_surv, elapsed = _fit_eval_classical(
            backend=backend,
            feature_mode=feature_mode,
            params=best_params,
            cache=cache,
            tr=tr,
            va=va,
            horizons=horizons,
            seed=s,
            use_cuda=use_cuda,
        )
        ev_res = evaluate_survival_predictions(
            train_durations=tr.t_rfs,
            train_events=tr.e_rfs,
            train_risk=tr_risk,
            eval_durations=va.t_rfs,
            eval_events=va.e_rfs,
            eval_risk=va_risk,
            eval_surv_horizons=va_surv,
            horizons=horizons,
            censoring_km=censoring_km,
        )
        ev_res["seed"] = s
        ev_res["train_seconds"] = float(elapsed)
        ev_res["param_count"] = int(cache.get(feature_mode, int(best_params.get("omics_svd_k", 0)))[0].shape[1])
        seed_results.append(ev_res)
        pred_arrays[f"seed_{s}_tr_risk"] = tr_risk
        pred_arrays[f"seed_{s}_va_risk"] = va_risk
        pred_arrays[f"seed_{s}_va_surv"] = va_surv

    return {"best_params": best_params, "trials": trial_history}, seed_results, pred_arrays


def _suggest_ipcw_binary_params(trial: optuna.Trial, family: str, svd_choices: Sequence[int]) -> dict[str, Any]:
    if family == "lr":
        return {
            "omics_svd_k": int(trial.suggest_categorical("omics_svd_k", list(svd_choices))),
            "C": trial.suggest_float("C", 1e-3, 10.0, log=True),
        }
    if family == "svm":
        return {
            "omics_svd_k": int(trial.suggest_categorical("omics_svd_k", [k for k in svd_choices if k > 0] or [32])),
            "C": trial.suggest_float("C", 1e-2, 20.0, log=True),
            "gamma": trial.suggest_categorical("gamma", ["scale", "auto"]),
        }
    if family == "rf":
        return {
            "omics_svd_k": int(trial.suggest_categorical("omics_svd_k", [k for k in svd_choices if k > 0] or [32])),
            "n_estimators": int(trial.suggest_categorical("n_estimators", [200, 400])),
            "max_depth": int(trial.suggest_int("max_depth", 3, 10)),
            "min_samples_leaf": int(trial.suggest_int("min_samples_leaf", 4, 25)),
        }
    if family == "xgb":
        return {
            "omics_svd_k": int(trial.suggest_categorical("omics_svd_k", list(svd_choices))),
            "n_estimators": int(trial.suggest_categorical("n_estimators", [60, 120, 200])),
            "max_depth": int(trial.suggest_int("max_depth", 2, 5)),
            "lr": trial.suggest_float("lr", 0.01, 0.15, log=True),
            "reg_lambda": trial.suggest_float("reg_lambda", 0.5, 20.0, log=True),
        }
    raise ValueError(f"Unsupported IPCW binary family: {family}")


def run_ipcw_binary_suite(
    *,
    cfg: Mapping[str, Any],
    tr: PartitionData,
    va: PartitionData,
    manifest: Mapping[str, Any],
    censoring_km: CensoringKM,
) -> dict[str, Any]:
    """Run Tier 2 Proposal IPCW binary comparators (`LR, RF, SVM, XGB`) at horizons `{36, 60, 120}m`."""
    model_cfg = cfg["model"]
    train_cfg = cfg["training"]
    horizons = [float(h) for h in cfg["evaluation"]["horizons_months"]]
    families = list(model_cfg.get("binary_families", ["lr", "rf", "svm", "xgb"]))
    n_trials = int(train_cfg.get("n_trials", 25))
    seeds_multi = [int(s) for s in train_cfg.get("seeds", [42])]

    max_svd = max(8, min(128, tr.mrna.shape[1] - 1, tr.n_samples - 2))
    svd_choices = sorted({k for k in (0, 16, 32, 64, 128) if k == 0 or k <= max_svd})
    cache = _TabularFeatureCache(tr, va, manifest, seed=42)
    g_fn = lambda t_q: censoring_survival_at(censoring_km, t_q)

    results_by_family: dict[str, Any] = {}
    optuna.logging.set_verbosity(optuna.logging.WARNING)

    for fam in families:
        fam_res: dict[str, Any] = {}
        fam_seeds = [42] if fam in ("lr", "svm") else seeds_multi
        for h in horizons:
            tr_valid, y_tr_bin, w_tr = build_ipcw_binary_targets(tr.t_rfs, tr.e_rfs, h, g_fn)
            va_valid, y_va_bin, w_va = build_ipcw_binary_targets(va.t_rfs, va.e_rfs, h, g_fn)
            if len(np.unique(y_tr_bin)) < 2 or len(np.unique(y_va_bin)) < 2:
                fam_res[f"{int(h)}m"] = {"status": "skipped_single_class"}
                continue

            if n_trials > 0:
                study = optuna.create_study(direction="maximize", sampler=optuna.samplers.TPESampler(seed=42))

                def _obj(trial: optuna.Trial) -> float:
                    p = _suggest_ipcw_binary_params(trial, fam, svd_choices)
                    x_tr_all, x_va_all = cache.get("multimodal", int(p.get("omics_svd_k", 0)))
                    kw = {k: v for k, v in p.items() if k != "omics_svd_k"}
                    try:
                        clf = IPCWBinaryComparator(fam, horizon_months=h, seed=42, **kw).fit(
                            x_tr_all[tr_valid], y_tr_bin, w_tr
                        )
                        probs = clf.predict_proba(x_va_all[va_valid])
                        m = ipcw_binary_metrics(y_va_bin, probs, sample_weight=w_va)
                        val_auc = float(m["roc_auc"])
                        return val_auc if np.isfinite(val_auc) else 0.5
                    except Exception:
                        return 0.5

                study.optimize(_obj, n_trials=n_trials)
                best_p = dict(study.best_trial.params)
            else:
                best_p = {"omics_svd_k": 32 if 32 in svd_choices else svd_choices[-1]}

            x_tr_all, x_va_all = cache.get("multimodal", int(best_p.get("omics_svd_k", 0)))
            kw = {k: v for k, v in best_p.items() if k != "omics_svd_k"}
            seed_metrics: list[dict[str, Any]] = []
            for s in fam_seeds:
                t0 = time.perf_counter()
                clf = IPCWBinaryComparator(fam, horizon_months=h, seed=s, **kw).fit(x_tr_all[tr_valid], y_tr_bin, w_tr)
                elapsed = time.perf_counter() - t0
                probs = clf.predict_proba(x_va_all[va_valid])
                m = ipcw_binary_metrics(y_va_bin, probs, sample_weight=w_va)
                m["seed"] = s
                m["train_seconds"] = float(elapsed)
                m["n_train_included"] = int(np.sum(tr_valid))
                m["n_val_included"] = int(np.sum(va_valid))
                m["n_val_censored_excluded"] = int(len(va.t_rfs) - np.sum(va_valid))
                seed_metrics.append(m)

            fam_res[f"{int(h)}m"] = {
                "best_params": best_p,
                "mean_roc_auc": float(np.mean([r["roc_auc"] for r in seed_metrics])),
                "std_roc_auc": float(np.std([r["roc_auc"] for r in seed_metrics])),
                "mean_pr_auc": float(np.mean([r["pr_auc"] for r in seed_metrics])),
                "mean_f1": float(np.mean([r["f1"] for r in seed_metrics])),
                "mean_accuracy": float(np.mean([r["accuracy"] for r in seed_metrics])),
                "seed_runs": seed_metrics,
            }
        results_by_family[fam] = fam_res

    return {"families": results_by_family}
