# Installation Guide

## Phase 1 — Minimal Data-Audit Environment (`STEP-002`)

Reproduces the pinned Phase-1 inspection and schema validation environment recorded in `environment/data/requirements.txt`:

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux/macOS:        source .venv/bin/activate
pip install -r environment/data/requirements.txt
python 13_Automation/validate_registries.py
python -m unittest discover -s tests -v
```

## Phase 2 — Deep Learning, Survival & XAI Environment (`STEP-023`)

Deferred until `STEP-022` resolves `UD10` (`TensorFlow/Keras` vs. `PyTorch + pycox + scikit-survival + lifelines + shap`). Phase-2 lockfiles will be stored independently under `environment/model/` without overwriting `environment/data/`.
