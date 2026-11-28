# G05 Assessment — Feature Ontology, Leakage Firewall & Survival Endpoint Freeze (`STEP-015`)

- **TemplateID:** `T21` (`v1.0.0`)
- **AssessmentID:** `ASSESS0005`
- **GateID:** `G05`
- **Entity Versions Assessed:** `features-v1.0.0`, `endpoint_spec-v1.0.0`, `DEC0004` (`UD04`), `DEC0005` (`UD05`)
- **Outcome:** **`PASS`**
- **Assessor / Approval Date:** Jahidul Islam (`232-15-258`) / `2026-11-28`
- **Human Approvers:** Jahidul Islam (`232-15-258`); Supervisor (`Dr. Md. Ali Hossain`) approval reported (`2026-11-28`)
- **Prerequisite Gates:** `G01` (`PASS`, `ASSESS0001`), `G02` (`PASS`, `ASSESS0002`), `G03` (`PASS`, `ASSESS0003`), `G04` (`PASS`, `ASSESS0004`)

---

## 1. Authoritative Evidence Paths & Exact SHA-256 Checksums (`2026-11-28`)

| Artifact | Scope / Contents | Exact SHA-256 Checksum |
|---|---|---|
| `04_Features_Endpoints/features.csv` | `FEAT0001–FEAT0125` classifying `100%` of `DS0001–DS0003` cols + `5` omics tensors | `3F74BDE28A791BD22892D7348ED75BC1CD73DD4725CEF20062561FE0C849FCAB` |
| `04_Features_Endpoints/leakage_firewall.csv` | `FW0001–FW0100` hard-blocked targets, post-baseline proxies, IDs, & treatment policy | `D8D4291BE579A4FAA2BCEF62454C4A66CCEB047A7C1AD688A0D8BE5B276948A7` |
| `04_Features_Endpoints/biological_reference.md` | Clinical vs. Molecular taxonomy (`Regime A >1,600x`), collinearity (`NPI`), & `RQ3` biology | `66048B49390AE16B8EE7CC1B6652CE4B710E359543AB427B512EAA92F2059945` |
| `04_Features_Endpoints/endpoint_spec.md` | `T09` formal `(T, E)`, `DeepHit` `K in {0,1,2}`, `36/60/120`m IPCW binary & external rules | `29F4AFB90E2E89C60589B5D1C77666D0661E936548273D783092689BE829E647` |
| `src/relapse_net/features/leakage_firewall.py` | Fail-fast programmatic leakage & modality isolation guard (`assert_valid_predictor_partition`) | `4D6909BF7F4D9DCF8449C00C852A751F058EA6402478974AA0D13F12AC90FB0B` |
| `src/relapse_net/features/endpoint_builder.py` | Deterministic `DS0001–DS0003` endpoint, competing-risk, & horizon-binary mask builder | `FCB06B8D51EB289744C97884B09682B3D4D46DCFDA9561EEBDE9B0F39665BDCB` |
| `src/relapse_net/features/ontology_builder.py` | Reproducible `features.csv` / `leakage_firewall.csv` generator synced with `UD04` | `C7095B8CD192B8C23592CA78127DF43E548DC50BD3A54CC45EA52748FAA8BA8E` |
| `01_Project_Management/decision_log/DEC0004.md` | `UD04` approved (exclude tx primary + sensitivity arm; `DS0002 Option A 1,016/1,053`) | `FD1430D22A7E020521CD289D5DD1E53BB8EC10C5E3AF1356CC79B0ACD1420E45` |
| `01_Project_Management/decision_log/DEC0005.md` | `UD05` approved (`RFS` `1,975`, `431` competing deaths, `IPCW` horizons) | `CCB4271A373CB81814E779D383A2D201887A81284B22A03FDA7CCF65C6954BF5` |
| `01_Project_Management/decisions.csv` | `UD01–UD24` decision registry (`DEC0004` & `DEC0005` `Approved` `2026-11-28`) | `732D0564AF67011440C0239C01E17FE969E7AC7DD147A55065CB60D12D959813` |

---

## 2. Mandatory `G05` Criteria Verification Table (`OS §13.2`, `Blueprint STEP-015`)

| Mandatory Criterion | Evidence & Verification Status | Outcome | Corrective Action |
|---|---|---|---|
| **C1. 100% Schema Coverage & Fail-Fast Leakage Firewall (`UD04`)** | `features.csv` classifies `125` items (`100%` raw columns across `DS0001–03`); `test_leakage_firewall.py` asserts every outcome, post-baseline leak (`DAYS_LAST_FOLLOWUP`, `NEW_TUMOR_EVENT_AFTER_INITIAL_TREATMENT`, `PERSON_NEOPLASM_CANCER_STATUS`), circular `SCAN-B` predictor, and empty `TCGA GRADE` fails fast; treatment covariates excluded in `X_primary` (`Sensitivity_With_Baseline_Treatment` opt-in) | **PASS** | None |
| **C2. Rigorous Primary `(T, E)` & $T \le 0$ Reconciliation (`STEP-015`)** | `endpoint_spec.md` & `endpoint_builder.py` reconcile `1,980 -> 1,975` (`800` `1:Recurred` + `1,175` `0:Not Recurred`; excludes `1` `RFS=NA`, `1` `T=0, E=0`, and `3` `T=0, E=1` logged for `epsilon=0.01` sensitivity); `T_RFS > T_OS` violations = `0` in `DS0001` | **PASS** | None |
| **C3. Competing-Risk Dual Formulation (`RISK03`, `DeepHit`)** | Inside `1,975`, **`431` (`21.82%`) died of other causes without relapse** (`744` Alive Censored, `800` Relapse, `431` Competing Death); mapped cleanly to `competing_event in {0, 1, 2}` alongside single-event cause-specific `DeepSurv` | **PASS** | None |
| **C4. Early/Late Horizons (`36/60/120`m), IPCW Binary Rules & External Bounds** | Fixed horizons `36/60/120` mo verified (`356/492/673` cumulative relapses vs `39/63/260` alive-censored); `horizon_binary_status()` refuses naive all-time binary labels; `DS0002 Option A` (`1,016` primary / `1,053` full at `36/60`m; `1` `4`-day `PFS>OS` discrepancy noted) & `DS0003` (`3,273` deduped `OS` at `36/60`m) frozen upfront | **PASS** | None |
| **C5. Supervisor Sign-Off on `UD04` & `UD05`** | Confirmed by researcher (`Jahidul Islam`) with Supervisor (`Dr. Md. Ali Hossain`) approval reported on `2026-11-28` (`DEC0004` & `DEC0005` closed) | **PASS** | None |

---

## 3. Overall Outcome

- **Outcome:** **`PASS`** (`2026-11-28` — Supervisor `UD04`/`UD05` approval reported by researcher `Jahidul Islam`)
- **Invalidated Downstream Work:** None. **`G05 PASS`** formally closes Stage `S07` (`STEP-014–015`) and unblocks Stage `S08` ([STEP-016](./../../CANCER_RELAPSE_PROJECT_EXECUTION_BLUEPRINT.md#step-016): Audit cross-variable biological coherence, coding harmony, and modality dimensionality).
