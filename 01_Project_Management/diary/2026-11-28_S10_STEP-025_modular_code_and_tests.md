# Research Diary — S10 / STEP-025: Modular Survival Architecture, Losses, Evaluators & XAI Suite

- **Date:** `2026-11-28`
- **Stage / Step:** `S10` / `STEP-025`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Prerequisite Commit:** `341b30d` (`STEP-024` locked `UD12–UD16`, protocols, & `T14` validator)

## Summary of Implementation & Verification

1. **Implemented Core Submodules (`src/relapse_net/`):**
   - `data/release_loader.py`: `load_rel0001_partitions` (SHA-256 verification & hard block on `test` reads pre-`G11`), `make_classical_feature_matrix`, `EventStratifiedBatchSampler`.
   - `losses/survival_losses.py`: `cox_partial_log_likelihood`, `fit_breslow_baseline_hazard`, `predict_survival_from_breslow`, `make_quantile_time_grid`, `logistic_hazard_nll`/`survival`, `deephit_loss`/`deephit_cif` (`K=1` & `K=2`).
   - `models/encoders.py`, `multimodal_survival.py`, `classical_baselines.py`: shared `PeriodicLinearTokenizer` (`PLR` vs `linear`), `CategoricalEmbeddingBank`, `OmicsBottleneckEncoder` (`mask_key` vs `learnable_token`), `BidirectionalCrossAttentionFusion`, unified `MultimodalSurvivalNet` spanning `Tier 3–5`, `compute_branch_gradient_ratio`, and `ClassicalSurvivalComparator` / `IPCWBinaryComparator` (`Tier 1–2`).
   - `eval/metrics.py`, `calibration.py`, `stats_tests.py`: `Harrell C`, `Uno IPCW C`, `Antolini C^td`, `cumulative_dynamic_auc`, `IPCW Brier/IBS/BSS`, `Calibration Slope/O:E`, `D-calibration`, censoring-aware `DCA`, `Train`-tertile KM strata, `IPCW Binary`, $B=1000$ stratified bootstrap, & Holm-Bonferroni.
   - `xai/shap_faithfulness.py`: `sample_train_background` (`PermissionError` on `val`/`test`), `extract_branch_gradient_attributions`, `compute_attention_collapse_metrics`, `compute_branch_attribution_share`, `compute_cross_seed_rank_stability`, `evaluate_perturbation_faithfulness`.
2. **Verification Results (Post-Edit Run):**
   - Executed full `unittest` suite inside `.venv_model/` (covering ALL synthetic & real-data assertions with `0` skips and `0` failures) + `validate_registries.py` (`23` registries) + Phase-1 compatibility tests, preparing for `STEP-026` (`EXP0000_SMOKE` checkpoint recovery & `G09` review).
