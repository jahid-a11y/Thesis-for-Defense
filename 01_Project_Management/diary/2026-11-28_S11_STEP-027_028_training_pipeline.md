# Research Diary — S11 / STEP-027 & STEP-028: Immutable Matrix `EXP0001–EXP0014` & Training Engine

- **Date:** `2026-11-28`
- **Stage / Steps:** `S11` / `STEP-027` & `STEP-028` (`G09 PASS` unlocked at commit `b352d99`)
- **Owner:** Jahidul Islam (`232-15-258`)
- **Runner Commit:** `2205d5f`

## Key Engineering Actions Completed

1. **Modular `STEP-028` Training, Tuning & Evaluation Suite (`src/relapse_net/training/`):**
   - [tabular_features.py](../../src/relapse_net/training/tabular_features.py): Zero-leakage one-hot categorical encoder + `Train`-only `VarianceThreshold`, `StandardScaler`, and `TruncatedSVD`.
   - [eval_suite.py](../../src/relapse_net/training/eval_suite.py): Full `UD14` evaluator (`Harrell C`, `Uno IPCW C`, `Antolini C^td`, `AUC(t)`, `IPCW Brier/IBS/BSS`, `Calibration Slope`, `O:E`, `D-calibration`, `DCA`, `Train`-frozen KM strata, and censored-honest `IPCW binary 36/60/120m`), backed by administrative censoring support guard in [metrics.py](../../src/relapse_net/eval/metrics.py).
   - [classical_runner.py](../../src/relapse_net/training/classical_runner.py) & [neural_runner.py](../../src/relapse_net/training/neural_runner.py): Identical `25`-trial Optuna `TPESampler(seed=42)` `Val`-only budgets (`UD13`), `K=5` seeds `[42, 101, 202, 303, 404]` (`UD12`), `Train` Breslow baseline fitting in `eval()` mode, `DeepHit CR K=2` vs `K=1`, modality gradient ratio, and `Train`-only gradient attribution share.
   - [experiment_runner.py](../../src/relapse_net/training/experiment_runner.py): Resumable orchestrator (`run_experiment_bundle`, `run_experiment_matrix`) enforcing `zero_test_access: true`, saving SHA-256 `weights_only=True` checkpoints & `s11_val_leaderboard.csv`.
2. **Immutable `STEP-027` Matrix Registered (`EXP0001–EXP0014`):**
   - Generated & validated all `14` T14 YAML bundles (`Tier 1–5 + RQ2 tokenizer/gate/missing-token ablations`) in [experiment_registry.csv](../../07_Experiments/experiment_registry.csv) tied to `REL0001` & commit `2205d5f`, ready for Kaggle `Tesla T4` GPU execution.
