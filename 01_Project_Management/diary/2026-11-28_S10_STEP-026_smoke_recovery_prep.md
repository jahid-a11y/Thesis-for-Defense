# Research Diary — S10 / STEP-026: Checkpoint Persistence Policy, `EXP0000_SMOKE` Bundle & `G09` Prep

- **Date:** `2026-11-28`
- **Stage / Step:** `S10` / `STEP-026`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Prerequisite Commit:** `e4df437` (`STEP-025` modular `src/relapse_net/` & 50/50 tests)

## Summary of Preparation

1. **Checkpoint & Recovery Contract ([checkpoint_policy.md](../../08_Checkpoints/checkpoint_policy.md)):**
   - Standardized `CKPT####` serialization (`weights_only=True` safe) bundling `model_state_dict`, `optimizer_state_dict`, `scheduler_state_dict`, `breslow_baseline` (`unique_times`, `cum_hazard`), `discrete_time_grid`, RNG states, and `EXP####`/`REL0001` SHA-256 lineage.
   - Built [smoke_recovery.py](../../src/relapse_net/training/smoke_recovery.py) + [test_smoke_recovery.py](../../tests/test_smoke_recovery.py) verifying tamper detection and bit-exact mid-run resume parity on synthetic fixtures (`<= 1e-6` CPU).
2. **`EXP0000_SMOKE` & `G09` Review Readiness:**
   - Created `07_Experiments/EXP0000_SMOKE/` (`config.yaml` validated via `validate_config.py`, `README.md`, `run_manifest.json`), registered `EXP0000` in [experiment_registry.csv](../../07_Experiments/experiment_registry.csv), and prepared [G09_assessment_2026-11-28.md](../reviews/G09_assessment_2026-11-28.md) (`Outcome: NOT ASSESSED`) awaiting live Kaggle GPU `EXP0000_SMOKE` output and reviewer confirmation.
3. **Live Kaggle GPU `EXP0000_SMOKE` Execution Verified (`b5f1b9d`, `2026-11-28`):**
   - Executed on Kaggle `Tesla T4` (`PyTorch 2.11.0+cu130`, `CUDA 13.0`, `zero_test_access: true`): `64`-patient tiny overfit `3.7346 -> 0.7539`, `CKPT0000` (`SHA-256: 2FF4BE602906C1FBCF2DA15EB3FC075C02116E93150367CBC6BA65427B4B60C7`, `14,772,937` bytes) restored with `0.0` prediction/survival/weight drift, Val `C_Har = 0.6670` / `C_Uno = 0.6709` / `IBS = 0.1839`, and finite `LogisticHazard` & `DeepHit K=2` (`max_total_cif = 0.9552`). Evidence logged in [EXP0000_SMOKE_summary.json](../../07_Experiments/EXP0000_SMOKE/EXP0000_SMOKE_summary.json) pending human `G09 PASS` confirmation.
