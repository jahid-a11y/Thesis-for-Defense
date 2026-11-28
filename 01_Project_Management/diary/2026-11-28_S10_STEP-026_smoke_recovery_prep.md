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
