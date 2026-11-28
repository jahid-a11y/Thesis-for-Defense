# Phase-2 Deep Learning, Survival & XAI Environment Inventory (`STEP-023`)

- **Verified At:** `2026-11-28`
- **Governing Authority:** `OS §5.3`, `OS §10.2–10.3`, `Blueprint STEP-023`, `DEC0010` (`UD10`), `DEC0011` (`UD11` — Kaggle GPU Primary Confirmed `2026-11-28`)
- **Execution Topology (`UD11`):**
  - **Primary Training / Tuning / XAI Compute:** **Kaggle Cloud GPU (`nvidiaTeslaT4` / `P100`, Private Notebook)** attached strictly to `jahid155/rel0001-kaggle-train-val` (`Train=1,385 / Val=295`; zero `Sealed Test` uploaded prior to `G11`).
  - **Local Code & CI Verification Env:** Isolated `.venv_model/` (`.gitignore`d via `.venv_*/`, completely separate from Phase-1 base `environment/data/` holding `pandas 3.0.6`, `numpy 2.5.3`, `PyYAML 6.0.3`), used purely for unit/integrity tests and hash verification (**no local training runs**).

---

## 1. Observed Hardware & Runtime Context (`2026-11-28`)

| Property | Observed Value | Notes / Caveats |
|---|---|---|
| **Operating System** | `Windows-11-10.0.26300-SP0` | Local execution workstation |
| **Python Interpreter** | `3.14.8` | Phase-2 isolated `.venv_model` |
| **CPU Inventory** | `12` logical cores (`torch` threads `10`) | Local deterministic CPU runs verified |
| **GPU / CUDA** | `None` local (`nvidia-smi` not present); **Kaggle Cloud Verified: `2x Tesla T4 15360 MiB`, Driver `580.178.04`, `CUDA 13.0`** | Verified in `EXP0000_SMOKE` at commit `b5f1b9d` (`Python 3.13.16`, `PyTorch 2.11.0+cu130`, `sksurv 0.28.0`, `lifelines 0.30.3`, `scipy 1.16.3`, `sklearn 1.9.1`, `CUBLAS_WORKSPACE_CONFIG=:4096:8`, `max_resume_weight_diff=0.0`) |

---

## 2. Locked Phase-2 Core Package Versions (`requirements.lock`)

Exact lockfile: [requirements.lock](./requirements.lock) (`70` packages) & top-level pins: [requirements.txt](./requirements.txt).

| Domain | Package | Pinned Version | Verification Status (`verify_model_env.py`) |
|---|---|---|---|
| **Deep Learning** | `torch` | `2.15.0+cpu` | Deterministic cross-attention forward/backward parity `max_diff=0.0` (`seed=42`) |
| **Survival DL (`UD10`)** | `pycox` / `torchtuples` | `0.3.0` / `0.2.2` | Clean import & `CoxPH` / `LogisticHazard` / `DeepHitSingle` compatibility |
| **Classical Survival** | `scikit-survival` | `0.28.0` | `CoxnetSurvivalAnalysis`, `RandomSurvivalForest`, `concordance_index_censored/ipcw`, `IBS`, `AUC(t)` verified (`C=0.7000` synthetic) |
| **Classical Survival** | `lifelines` | `0.30.3` | `CoxPHFitter` verified (`C=0.6133` synthetic) |
| **Gradient Boosting** | `xgboost` | `3.4.1` | `survival:cox` training verified |
| **Explainability (`RQ3`)** | `shap` | `0.54.1` | `TreeExplainer` `(5, 6)` + `GradientExplainer` `(len=5)` verified |
| **Hyperparameter Search** | `optuna` | `5.1.0` | Deterministic `TPESampler(seed=42)` verified |
| **Numerical Core** | `scipy` / `scikit-learn` / `numpy` / `pandas` | `1.18.1` / `1.9.1` / `2.5.5` / `2.3.3` | Isolated in `.venv_model/` without breaking Phase-1 `pandas 3.0.6` |

---

## 3. Honest Compatibility & Determinism Limitations (`STEP-023` Requirement)

1. **`ecos` / `FastSurvivalSVM` on Windows Without MSVC:** PyPI does not ship a `cp314-win_amd64` binary wheel for `ecos==2.0.14` and compiling its C extension fails without Microsoft Visual C++ 14.0 (`cl.exe`). Installing `osqp==1.1.3 numexpr==2.14.2` followed by `pip install --no-deps scikit-survival==0.28.0` enables **100%** of `MC0001–MC0015` (`Coxnet`, `RSF`, `IPCW C`, `IBS`, `AUC(t)`); only unused `FastSurvivalSVM` is unavailable locally (`available on Colab Linux`).
2. **CPU vs Kaggle CUDA GPU Determinism (`UD11`):** Bitwise reproducibility (`max_weight_diff == 0.0`, `loss=0.02013067`, identical attention weights & `verify_model_env.py` checkpoint SHA-256 `8309A9675B68B6409415BFB4C2205613422C3AD87E638B8CC78AA743F247A1F2`) is verified on `torch==2.15.0+cpu`, AND cross-platform Kaggle smoke verification on `jahid155/rel0001-kaggle-train-val` matched locally within `1e-4` (`XGBoost-Cox Val C=0.6228`, `CrossAttn Epoch 05 Val C=0.6713`). Because all training will run on **Kaggle GPU (`T4`/`P100`)**, Kaggle runs must set `CUBLAS_WORKSPACE_CONFIG=:4096:8`, `torch.use_deterministic_algorithms(True, warn_only=True)`, save exact Kaggle `pip freeze` + `nvidia-smi` specs at `STEP-026` start, and allow documented CUDA atomic non-associativity tolerance (`<= 1e-4` vs CPU).
3. **Preserved Phase-1 Lineage:** Running `validate_registries.py` (`23` registries) and `unittest` (`30` tests) passed cleanly inside both Phase-1 and `.venv_model/`, and `REL0001/manifest.json` (`69B57A95994EB9BE78DAC3F8032632A83CCAD2BAB0E3BC15167B86219F6D1524`) remained byte-identical.
