# Pipeline Usage & Repository Workflow (`STEP-001`–`STEP-030`)

## Governing Architecture

All scientific policies live in [CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md](../CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md), and sequential tasks (`STEP-001`–`STEP-049`) live in [CANCER_RELAPSE_PROJECT_EXECUTION_BLUEPRINT.md](../CANCER_RELAPSE_PROJECT_EXECUTION_BLUEPRINT.md).

## Phase 1 & Phase 2 Commands

```powershell
# 1. Validate canonical folder contracts, 23 CSV registries, and markdown links (Phase 1 env)
python 13_Automation/validate_registries.py

# 2. Verify isolated Phase-2 modeling environment deterministically (`.venv_model`)
.\.venv_model\Scripts\python.exe environment/model/verify_model_env.py

# 3. Run full modular unit & integrity suite (Phase 2 env runs all data + model + loss + eval + XAI tests)
.\.venv_model\Scripts\python.exe -m unittest discover -s tests -v

# 4. Materialize deterministic REL0001 release from SPLIT0001/train only (`STEP-021`)
python -m src.relapse_net.preprocessing.materialize_release
```

## Implemented `src/relapse_net/` Submodules (`STEP-014`–`STEP-025`)

- `features/`: `leakage_firewall.py`, `feature_harmony.py`, `endpoint_builder.py`, `endpoint_qa.py`, `ontology_builder.py`
- `preprocessing/`: `tabular.py`, `omics.py`, `materialize_release.py`
- `splits/`: `grouped_split.py` (`SPLIT0001`)
- `configs/`: `validate_config.py` (`T14` strict config validator rejecting nulls & Test leakage)
- `data/`: `release_loader.py` (SHA-256 verification, pre-`G11` `test` read blocker, `EventStratifiedBatchSampler`)
- `losses/`: `survival_losses.py` (Cox partial NLL + train Breslow, `LogisticHazard` discrete NLL, `DeepHit` single & $K=2$ competing-risk CIFs)
- `models/`: `encoders.py`, `multimodal_survival.py` (`Tier 3–5` unified backbone), `classical_baselines.py` (`Tier 1–2`)
- `eval/`: `metrics.py`, `calibration.py`, `stats_tests.py` (`Harrell`, `Uno IPCW C`, `C^td`, `IPCW IBS`/`BSS`/`DCA`, `D-cal`, `B=1000` bootstrap, Holm-Bonferroni)
- `xai/`: `shap_faithfulness.py` (`Train`-only SHAP background, gradient attributions, attention entropy, `K=5` rank stability, `Deletion/Insertion` curves)
- `training/`: `smoke_recovery.py`, `tabular_features.py`, `eval_suite.py`, `classical_runner.py`, `neural_runner.py`, `experiment_runner.py`, `audit_g10.py`, `step030_sensitivity.py` (`STEP-026`–`STEP-030` checkpoints, `25`-trial Optuna `Val` tuning, `75/75` reload audit, `EXP0015–0018` missingness/block-dropout/boundary/TxSens suites)
