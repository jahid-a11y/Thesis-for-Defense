# Session Diary — `S07 / STEP-015` Survival Endpoint, Competing Risks & `G05` Prep (`2026-11-28`)

- **TemplateID:** `T03` (`v1.0.0`)
- **Date:** `2026-11-28`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Stage / Step:** `S07 / STEP-015` -> **`G05 PASS`** (`ASSESS0005`, `UD04` & `UD05` Approved `2026-11-28`)

## 1. Decisions & Actions Completed
1. **Locked User Policy Choices on `UD04` ([DEC0004.md](../decision_log/DEC0004.md)):**
   - **Treatment Confounders:** Excluded all adjuvant/surgical/neoadjuvant treatment variables from primary predictors `X_primary`, with separate pre-registered **`Sensitivity_With_Baseline_Treatment`** ablation.
   - **`DS0002` `TCGA` Eligibility (`Option A`):** Clean non-metastatic female primary (`n = 1,016`, `126` `PFS` events / `898` `DFS`, `81` events; removing `37`: `21` `STAGE IV/M1` [`17` events], `12` `Male`, `6` `Neoadjuvant=Yes`) primary external eval + Full `1,053` (`143` `PFS` events) sensitivity table. Re-generated [features.csv](../../04_Features_Endpoints/features.csv) (`125` entries) and [leakage_firewall.csv](../../04_Features_Endpoints/leakage_firewall.csv) (`100` rules).
2. **Authored Endpoint Specification & Executable Builder (`STEP-015`):**
   - Created [endpoint_spec.md](../../04_Features_Endpoints/endpoint_spec.md) (`T09`, `v1.0.0`):
     - Reconciled `DS0001` `1,980 -> 1,975` (`1` `RFS_STATUS=NA`, `1` `T=0, E=0` alive, `3` `T=0, E=1:Recurred` logged for `epsilon=0.01` sensitivity); verified **`0` `T_RFS > T_OS` violations** across all `2,509` METABRIC patients.
     - Quantified exact competing-risk partition inside `1,975`: **`800` Relapse (`K=1`) + `431` Non-Relapse Other-Cause Deaths (`K=2`, `21.82%`) + `744` Alive Censored (`K=0`)**, feeding both cause-specific `DeepSurv` & competing-risk `DeepHit`.
     - Quantified fixed horizons $t^* \in \{36, 60, 120\}$ months across `DS0001` (`356 / 492 / 673` relapses vs `39 / 63 / 260` alive-censored), `DS0002` (`Option A 1,016` exploratory past `60`m since only `33` reach `120`m; flagged `1` `4`-day `PFS>OS` discrepancy), and `DS0003` (`3,273` deduped `OS` at `36/60`m only).
   - Built [endpoint_builder.py](../../src/relapse_net/features/endpoint_builder.py) + [test_endpoint_builder.py](../../tests/test_endpoint_builder.py) (`build_metabric_endpoints`, `build_tcga_endpoints`, `build_scanb_os_endpoints`, `horizon_binary_status`).
3. **Closed `G05 PASS` (`ASSESS0005`):** Ratified **`UD04`** ([DEC0004.md](../decision_log/DEC0004.md)) & **`UD05`** ([DEC0005.md](../decision_log/DEC0005.md)) with Supervisor (`Dr. Md. Ali Hossain`) approval reported on `2026-11-28`, promoting **`G05` -> `PASS`** in [G05_assessment_2026-11-28.md](../reviews/G05_assessment_2026-11-28.md).

## 2. Next Stage (`S08 / STEP-016`)
- Execute `STEP-016` (Cross-variable biological coherence `NPI`, `ER/IHC/PAM50` concordance, unit bounds, & deterministic coding harmony).
