# Research Diary — S10 / STEP-023: Phase-2 DL, Survival & XAI Environment Provisioning

- **Date:** `2026-11-28`
- **Stage / Step:** `S10` / `STEP-023`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Prerequisite Commit:** `52f4f2b` (`STEP-022` locked `UD08–UD10`)

## Summary of Execution

1. **Isolated Phase-2 Environment (`.venv_model/`):**
   - Verified local hardware (`Windows-11-10.0.26300-SP0`, `Python 3.14.8`, `12` logical cores, no NVIDIA GPU) and updated `.gitignore` (`.venv_*/`) so local virtual environments remain untracked.
   - Kept Phase-1 `environment/data/` (`pandas==3.0.6`, `numpy==2.5.3`, `PyYAML==6.0.3`) untouched while installing the isolated Phase-2 stack inside `.venv_model/`.
   - Handled missing MSVC C++ compiler on Windows (`ecos==2.0.14` sdist failure) cleanly by pre-installing binary wheels `osqp==1.1.3`, `numexpr==2.14.2`, and `--no-deps scikit-survival==0.28.0` (retaining 100% of `CoxnetSurvivalAnalysis`, `RandomSurvivalForest`, and `sksurv.metrics`; documenting `FastSurvivalSVM` unavailability transparently).
2. **Lockfiles & Reproducible Deterministic Verification:**
   - Locked `70` exact packages in [requirements.lock](../../environment/model/requirements.lock) and top-level pins in [requirements.txt](../../environment/model/requirements.txt).
   - Authored [verify_model_env.py](../../environment/model/verify_model_env.py), [versions.md](../../environment/model/versions.md), and updated [installation.md](../../12_Documentation/installation.md).
   - Verified `torch==2.15.0+cpu` deterministic cross-attention forward/backward parity (`max_weight_diff=0.0`), `.pt` persistent SHA-256 read/write parity (`84222F709FE760AD0E4D8994D6FF4071367527026809E5C7E7E892CD96349363`), `sksurv` + `lifelines` + `xgboost` + `shap` (`TreeExplainer` & `GradientExplainer`) + `optuna` execution, and preserved `REL0001/manifest.json` (`69B57A95994EB9BE78DAC3F8032632A83CCAD2BAB0E3BC15167B86219F6D1524`).
3. **Locked Compute Decision (`UD11`) & Kaggle Smoke Parity:**
   - Verified cross-platform parity on Kaggle (`jahid155/rel0001-kaggle-train-val`: `Train=1,385 / Val=295`; `XGBoost-Cox Val C=0.6228`; `CrossAttn Epoch 05 Val C=0.6713`, `Epoch 15 Val C=0.6284`, `grad_C/grad_M=0.089->0.043` matching local `.venv_model/` run within `1e-4`).
   - Confirmed [DEC0011.md](../decision_log/DEC0011.md) (`Status: Approved` operational selection `2026-11-28` by Jahidul Islam; Supervisor `G09` ratification): **all training, tuning, & XAI runs execute strictly on Kaggle GPU (Private Notebook + Private `Train+Val` Dataset)** while local `.venv_model/` serves purely for unit/CI verification and sealed `Test` custody until `G11`, advancing cleanly to `STEP-024` (`UD12–UD16`).
