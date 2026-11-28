# G08 Assessment — Train-Fitted Preprocessing `PP0001` & Prepared Release `REL0001` (`STEP-021`)

- **TemplateID:** `T21` (`v1.0.0`)
- **AssessmentID:** `ASSESS0008`
- **GateID:** `G08`
- **Entity Versions Assessed:** `REL0001-v1.0.0`, `PP0001-v1.0.0`, `DEC0006` (`UD06`)
- **Outcome:** **`PASS`**
- **Assessor / Approval Date:** Jahidul Islam (`232-15-258`) / `2026-11-28`
- **Human Approvers:** Jahidul Islam (`232-15-258`); Supervisor (`Dr. Md. Ali Hossain`), Data Lead & Model Lead approval reported (`2026-11-28`)
- **Prerequisite Gates:** `G01`–`G07` (`ALL PASS`)

---

## 1. Authoritative Evidence Paths & Exact SHA-256 Checksums (`2026-11-28`)

| Artifact | Scope / Contents | Exact SHA-256 Checksum |
|---|---|---|
| `05_Preprocessing/reports/PP0001.md` | `T11` validation report (`PP0001` fit stats, schemas, `REL0001` checks; zero `Test` outcome peeking) | `1B620D7113210C37ED4A019F495276D3BD6616A958235E18A8FAA20D9A3397E8` |
| `05_Preprocessing/configs/PP0001.yaml` | Frozen `STEP-019` config (`fit_partition: train_only`, `median/standard`, `MAD top-4096`) | `74C8716CDAD2BDC935C5C50F353C665280C8112154F6D87D88A28C3C2462EE61` |
| `05_Preprocessing/preprocessing_registry.csv` | Registry entry `PP0001` linking `ConfigHash`, `FitStateHash`, & `REL0001` manifest (`Locked_G08_PASS`) | `6DFB58D0F28E1FC5A6B2700D7673DE84FB5764B95AB079318A86DF529BC123F2` |
| `03_Datasets/releases.csv` | Dataset release registry entry `REL0001` (`1,385 / 295 / 295`; `800` relapses; `Frozen_G08_PASS`) | `FC89BDD82FF4EE108E90DB9DF2A2E73DC8216EC2D0626C02D4F1665F09B52253` |
| `src/relapse_net/preprocessing/tabular.py` | Fit-isolated clinical numeric/missing-flag/categorical transformer | `90EF853156801023E39692E27C1469AB2F3F37171D01ABFC62CA561066C5E725` |
| `src/relapse_net/preprocessing/omics.py` | Unsupervised train-only NaN filter, winsorizer, `MAD` top-`k`, & block mask module | `6088856A6F45D0E56D27B85FFAAF4EA112C3A46095BA77B8A722C0F03091B0EB` |
| `src/relapse_net/preprocessing/materialize_release.py` | `PP0001` fit-on-train & deterministic `REL0001` `.npz` materialization pipeline | `DC46E833E7B8F9349122BC3D740937D990C690B17726636816F866328CDAAD82` |
| `tests/test_preprocessing.py` | Synthetic isolation & zero-outcome-peeking AST tests (`STEP-019`) | `7BD37142474A2A412736B1BEE6C7726930E606F665673960D6D5AB31A267E97A` |
| `tests/test_release_integrity.py` | Poisoned-`Test` invariance & real `REL0001` integrity/hash/NaN suite (`STEP-021`) | `6518932DBED2EBE7E50544FFFCC8DC977AB1BB6C733796EB034FF25D283678E1` |
| `01_Project_Management/decision_log/DEC0006.md` | `UD06` policy record (`Approved` & ratified with `G08 PASS`) | `C80AA3172B19743F7EBE81ED8990450A7FBFB5D851F84008D483B71FE5DEFDB0` |

*(Restricted `.gitignore`d artifacts stored locally only — zero sensitive data tracked by Git:
`FitStateHash = 28BB7E60E7E8E482CE345A2B0576B20AFF7E4AE8A0A1E6BA9A1DC7D84A93A6F3`;
`PP0001_fit_state.pkl = 243007BB43FA986481A8A4AFF69C167278CC1C8EBB749B053934D9B87BDE4380`;
`PP0001_fit_metadata.json = DE243A370FBF15F1AF20A8D183E36B897BB3D72FEC03EFF98F8A53DB98255695`;
`REL0001/manifest.json = 69B57A95994EB9BE78DAC3F8032632A83CCAD2BAB0E3BC15167B86219F6D1524`.)*

---

## 2. Mandatory `G08` Criteria Verification Table (`OS §4.4–4.6`, `Blueprint STEP-021`)

| Mandatory Criterion | Evidence & Verification Status | Outcome | Corrective Action |
|---|---|---|---|
| **C1. Strictly Train-Only Fit (`SPLIT0001/train`, `n=1,385`)** | `PP0001` fitted exclusively on `train` (`1,385` rows); `PP0001_fit_state.pkl` & `manifest.json` record `fit_partition == "train"`, `n_fit_rows == 1,385`; `test_test_poisoning_zero_effect_on_fit_state_and_val` passes | **PASS** | None |
| **C2. Unsupervised Omics Filtering & Zero Leakage Firewall** | `mRNA` (`20,384 -> 4,096`) & `CNA` (`22,542 -> 4,096`) selected strictly via unsupervised train `MAD`; AST check confirms `0` target peeking; `assert_valid_predictor_partition` passes on `12` Clinical (`Mod A`) vs `9` Struct Mol (`Mod B`) | **PASS** | None |
| **C3. Zero-NaN Finite Tensors & Exact Split/Event Reconciliation** | `Train=1,385 (563/302)`, `Val=295 (118/64)`, `Test=295 (119/65)` match `SPLIT0001` order & hashes verbatim; `0` NaN/Inf across all arrays; `100%` `mRNA`/`CNA` coverage (`block_present_mask = 1.0`) | **PASS** | None |
| **C4. Zero Sealed-Test Outcome Peeking & Sensitive Exclusion** | `Test` transformed deterministically with schema/NaN/count checks only (`0` Test outcome/distribution analysis); `git ls-files` confirms `0` raw/fit-state/release artifacts tracked | **PASS** | None |
| **C5. Data Lead, Model Lead & Supervisor Sign-Off (`G08` & `UD06`)** | Confirmed by researcher (`Jahidul Islam`) with Supervisor (`Dr. Md. Ali Hossain`), Data Lead & Model Lead approval reported on `2026-11-28` (`DEC0006` ratified) | **PASS** | None |

---

## 3. Overall Outcome

- **Outcome:** **`PASS`** (`2026-11-28` — Supervisor, Data Lead & Model Lead approval reported by researcher `Jahidul Islam`)
- **Invalidated Downstream Work:** None. **`G08 PASS`** freezes `PP0001` & `REL0001` (`Train=1,385 / Val=295 / Sealed Test=295`), closes Stage `S09`, and unblocks [STEP-022](./../../CANCER_RELAPSE_PROJECT_EXECUTION_BLUEPRINT.md#step-022) (`S10` Deep Learning Survival Architecture, Stack & Protocol Selection: `UD08–UD15`).
