# G06 Assessment — Biological Coherence, Endpoint QA & `FEATREL0001–0003` Freeze (`STEP-018`)

- **TemplateID:** `T21` (`v1.0.0`)
- **AssessmentID:** `ASSESS0006`
- **GateID:** `G06`
- **Entity Versions Assessed:** `FEATREL0001-v1.0.0`, `FEATREL0002-v1.0.0`, `FEATREL0003-v1.0.0`, `biological_coherence_qa-v1.0.0`, `endpoint_audit-v1.0.0`
- **Outcome:** **`PASS`**
- **Assessor / Approval Date:** Jahidul Islam (`232-15-258`) / `2026-11-28`
- **Human Approvers:** Jahidul Islam (`232-15-258`); Supervisor (`Dr. Md. Ali Hossain`) approval reported (`2026-11-28`)
- **Prerequisite Gates:** `G01` (`PASS`), `G02` (`PASS`), `G03` (`PASS`), `G04` (`PASS`), `G05` (`PASS`)

---

## 1. Authoritative Evidence Paths & Exact SHA-256 Checksums (`2026-11-28`)

| Artifact | Scope / Contents | Exact SHA-256 Checksum |
|---|---|---|
| `04_Features_Endpoints/features.csv` | `FEAT0001–FEAT0125` (`100%` column classification + `5` omics tensors) | `3F74BDE28A791BD22892D7348ED75BC1CD73DD4725CEF20062561FE0C849FCAB` |
| `04_Features_Endpoints/leakage_firewall.csv` | `FW0001–FW0100` (`LeakageBlacklistHash`) | `D8D4291BE579A4FAA2BCEF62454C4A66CCEB047A7C1AD688A0D8BE5B276948A7` |
| `04_Features_Endpoints/feature_releases.csv` | Immutable `FEATREL0001–0003` hashes (`Frozen_G06_PASS`) | `E34364DD57A6E8A5A579843FC7AE7C5EAF6B9427C583AF703A60FB7AAD538658` |
| `04_Features_Endpoints/biological_reference.md` | Clinical vs. Molecular taxonomy (`Regime A`) & collinearity notes | `66048B49390AE16B8EE7CC1B6652CE4B710E359543AB427B512EAA92F2059945` |
| `04_Features_Endpoints/endpoint_spec.md` | Frozen `(T, E)`, `DeepHit` `K∈{0,1,2}` & IPCW horizon spec | `29F4AFB90E2E89C60589B5D1C77666D0661E936548273D783092689BE829E647` |
| `04_Features_Endpoints/reviews/biological_coherence_qa.md` | `STEP-016` QA (mixed `0.002*mm` vs `0.02*mm` `NPI`, `94.7%` `ER`, `5` `0`mm `SCAN-B`) | `D9994E22DB37717925D96F25E363C64341D0E6CBBF7792C864CB42DE8DD4430B` |
| `04_Features_Endpoints/reviews/endpoint_audit.md` | `STEP-017` QA (Reverse-KM `155.40`m, `120`m CIF `35.54%` vs `11.63%` comp. death) | `F9FBA9E9318B0CE3C019F6093E161D295C3DF1CF30478BB1C82EDF6DE2139199` |
| `04_Features_Endpoints/reviews/feature_release_audit.md` | `STEP-018` release audit + restricted SHA-256 checksums (`n=1,975/1,016/3,273`) | `BCE1DC3219E9B78B7692DEEBDE7D72354F7D96AB0400AD314D2894B5F0253C66` |
| `src/relapse_net/features/leakage_firewall.py` | Fail-fast leakage & modality isolation guard | `4D6909BF7F4D9DCF8449C00C852A751F058EA6402478974AA0D13F12AC90FB0B` |
| `src/relapse_net/features/endpoint_builder.py` | Reproducible `DS0001–DS0003` endpoint & horizon mask builder | `FCB06B8D51EB289744C97884B09682B3D4D46DCFDA9561EEBDE9B0F39665BDCB` |
| `src/relapse_net/features/feature_harmony.py` | Zero-peeking deterministic normalizer & canonical `NPI` calculator | `8099E5AD77DA5A1532F94465ED156542D770EB7BE007018C122BE3FA8CF6FBEE` |
| `src/relapse_net/features/endpoint_qa.py` | Reverse-KM, Aalen-Johansen CIF & `.gitignore`d manifest exporter | `588B53D7A0DDF089B0FA6C445C012E9FF7A1397F77D7C433F2C8A70466CCB16C` |

---

## 2. Mandatory `G06` Criteria Verification Table (`OS §13.2`, `Blueprint STEP-018`)

| Mandatory Criterion | Evidence & Verification Status | Outcome | Corrective Action |
|---|---|---|---|
| **C1. Biological Coherence & Mixed-Unit Quarantine (`STEP-016`)** | Verified `ER_STATUS x ER_IHC` (`2,298/2,426` [`94.7%`]), `LumA/B` ER+ (`99.4%/100%`), `TCGA` aneuploidy biology, `SCAN-B` LN hierarchy (`0` errors, `5` `0`mm size flagged), & METABRIC `NPI` mixed scale (`1,833` at `0.002*mm` vs `161` at `0.02*mm`) fixed via `compute_canonical_npi()` | **PASS** | None |
| **C2. Endpoint Completeness & Competing-Risk QA (`STEP-017`)** | Reconciled `DS0001` `1,980 -> 1,975` (`800` relapse + `431` competing death + `744` alive; `0` `T_RFS>T_OS`), `DS0002 Option A` (`1,016` / `1,053`), `DS0003` (`3,273`); Reverse-KM follow-up `155.40` mo symmetric (`148.6–174.8` mo across `PAM50`); `120`m CIF (`35.54%` vs `11.63%` death) verified | **PASS** | None |
| **C3. Cryptographic Release Bind (`FEATREL0001–0003`, `STEP-018`)** | `LeakageBlacklistHash` & `FeatureMapHash` verified cleanly in `test_endpoint_qa.py`; restricted manifests `.gitignore`d inside `04_Features_Endpoints/restricted/` (`0` patient IDs tracked by Git) | **PASS** | None |
| **C4. Zero Pre-Split Fitting / Zero Outcome Screening** | Zero train/val/test parameters computed; AST check asserts `feature_harmony.py` never references target outcomes | **PASS** | None |
| **C5. Supervisor Sign-Off on `G06`** | Confirmed by researcher (`Jahidul Islam`) with Supervisor (`Dr. Md. Ali Hossain`) approval reported on `2026-11-28` (`FEATREL0001–0003` frozen) | **PASS** | None |

---

## 3. Overall Outcome

- **Outcome:** **`PASS`** (`2026-11-28` — Supervisor approval reported by researcher `Jahidul Islam`)
- **Invalidated Downstream Work:** None. **`G06 PASS`** formally closes Stage `S08` (`STEP-016–018`) and unblocks Stage `S09` ([STEP-019](./../../CANCER_RELAPSE_PROJECT_EXECUTION_BLUEPRINT.md#step-019): Design fit-isolated preprocessing pipeline `UD06`, followed by `STEP-020` `SPLIT0001` & `STEP-021` `REL0001`).
