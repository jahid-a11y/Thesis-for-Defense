# Installation Guide

## Phase 1 — Minimal Data-Audit Environment (`STEP-002`)

Reproduces the pinned Phase-1 inspection, splitting, and `REL0001` preprocessing validation environment recorded in [environment/data/requirements.txt](../environment/data/requirements.txt):

```powershell
python -m venv .venv_data
.\.venv_data\Scripts\Activate.ps1
pip install -r environment/data/requirements.txt
python 13_Automation/validate_registries.py
python -m unittest discover -s tests -v
```

*(Never overwrite this environment with `pandas<3.0`; Phase-1 validation runs cleanly on `numpy==2.5.3`, `pandas==3.0.6`, `PyYAML==6.0.3`.)*

---

## Phase 2 — Deep Learning, Survival & XAI Environment (`STEP-023`)

Reproduces the isolated Phase-2 modeling stack (`UD10`: `PyTorch + pycox + scikit-survival + lifelines + xgboost + shap + optuna`) pinned in [environment/model/requirements.lock](../environment/model/requirements.lock) without altering `environment/data/`:

### Windows (`Python 3.14`, Without MSVC Build Tools)
```powershell
python -m venv .venv_model
.\.venv_model\Scripts\pip.exe install --upgrade pip
.\.venv_model\Scripts\pip.exe install torch==2.15.0 pycox==0.3.0 torchtuples==0.2.2 lifelines==0.30.3 xgboost==3.4.1 shap==0.54.1 optuna==5.1.0 scikit-learn==1.9.1 scipy==1.18.1 numpy==2.5.5 pandas==2.3.3 pyarrow==26.0.1 osqp==1.1.3 numexpr==2.14.2 PyYAML==6.0.4
.\.venv_model\Scripts\pip.exe install --no-deps scikit-survival==0.28.0
.\.venv_model\Scripts\python.exe environment/model/verify_model_env.py
.\.venv_model\Scripts\python.exe -m unittest discover -s tests -v
```

### Kaggle GPU Runtime (`UD11` Primary Training Destination)
Attach **Private Dataset** `REL0001_kaggle_train_val.zip` (`Train + Val` only) inside a **Private Kaggle Notebook** with `Accelerator: GPU T4 / P100` enabled, install missing survival packages, and set CUDA workspace determinism:
```bash
pip install -q lifelines scikit-survival pycox torchtuples optuna shap
export CUBLAS_WORKSPACE_CONFIG=:4096:8
```
*(Save all outputs/checkpoints strictly to `/kaggle/working/` with SHA-256 verification before downloading/registering in `08_Checkpoints/checkpoint_registry.csv`. Never upload `test_clinical.npz` or `test_omics.npz` to Kaggle prior to `STEP-031` `G11` freeze.)*

### Linux / Google Colab (`CUDA` Alternative)
```bash
pip install -r environment/model/requirements.lock
python environment/model/verify_model_env.py
```

*(Any virtual environments named `.venv/`, `.venv_data/`, or `.venv_model/` are excluded from Git via `.gitignore`.)*
