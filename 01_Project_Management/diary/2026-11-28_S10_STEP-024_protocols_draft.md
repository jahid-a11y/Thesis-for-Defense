# Research Diary — S10 / STEP-024: Pre-Registered Experiment, Evaluation & XAI Protocols (`UD12–UD16` Draft)

- **Date:** `2026-11-28`
- **Stage / Step:** `S10` / `STEP-024`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Prerequisite Commit:** `e2183de` (`STEP-023` locked `UD11` Kaggle GPU primary + Phase-2 env verified)

## Summary of Work Drafted

1. **Controlled Experiment Matrix & `T14` Config Validator (`UD12`, `UD13`):**
   - Authored [experiment_plan.md](../../07_Experiments/experiment_plan.md) locking `EXP0001–EXP0020` across all `Tier 1–5` comparators (`MC0001–MC0015`), equal `25`-trial `Val`-only Optuna budgets, `K = 5` fixed seeds (`[42, 101, 202, 303, 404]`), preprocessing ablations (`PP0002`), treatment/boundary sensitivity runs, missingness stress tests, and external transfer (`Option C`).
   - Built [validate_config.py](../../src/relapse_net/configs/validate_config.py) & [test_config_schema.py](../../tests/test_config_schema.py) rejecting `T14_config.yaml` `null` fields, dirty commits, `< 5` multiseeds, and `early_stopping_partition == "test"`.
2. **Evaluation, Uncertainty & Quantitative XAI Protocols (`UD14–UD16`):**
   - Authored [protocol.md](../../09_Evaluation/protocol.md) covering `Harrell C`, `Uno IPCW C`, `C^td`, `AUC(t)`, `IPCW IBS`/`Brier(t)`/`BSS`, calibration slope/`O:E`/`D-cal`/`DCA`, `Train`-tertile KM cuts, `IPCW Binary`, $B = 1,000$ stratified Test bootstrap CIs, paired Holm-Bonferroni tests, subgroups, & external `TCGA/SCAN-B` bounds.
   - Authored [xai_protocol.md](../../09_Evaluation/xai_protocol.md) locking `n = 256` `Train`-only SHAP background, horizon-resolved `GradientSHAP/SurvSHAP(t)`, attention collapse & gradient-dominance metrics, `K=5` rank stability (`grouped + ungrouped`, `RISK05`), `Deletion/Insertion` perturbation faithfulness vs random baseline, and strictly non-causal oncology driver checks.
3. **Confirmed Protocols (`UD12–UD16`):**
   - Locked [DEC0012.md](../decision_log/DEC0012.md) through [DEC0016.md](../decision_log/DEC0016.md) (`Status: Approved` operational confirmation `2026-11-28` by Jahidul Islam; formal Supervisor & Reviewer ratification scheduled at `G09`/`G11`), unblocking `STEP-025` implementation.
