# G07 Assessment — Leakage-Safe Grouped Stratified Split `SPLIT0001` (`STEP-020`)

- **TemplateID:** `T21` (`v1.0.0`)
- **AssessmentID:** `ASSESS0007`
- **GateID:** `G07`
- **Entity Versions Assessed:** `SPLIT0001-v1.0.0`, `PP0001-design-v1.0.0`, `DEC0006` (`UD06`), `DEC0007` (`UD07`)
- **Outcome:** **`PASS`**
- **Assessor / Approval Date:** Jahidul Islam (`232-15-258`) / `2026-11-28`
- **Human Approvers:** Jahidul Islam (`232-15-258`); Supervisor (`Dr. Md. Ali Hossain`) & Data Lead approval reported (`2026-11-28`)
- **Prerequisite Gates:** `G01`–`G06` (`ALL PASS`)

---

## 1. Authoritative Evidence Paths & Exact SHA-256 Checksums (`2026-11-28`)

| Artifact | Scope / Contents | Exact SHA-256 Checksum |
|---|---|---|
| `03_Datasets/splits/SPLIT0001/report.md` | `T12` balance report (`Train=1,385/Val=295/Test=295`; Rev-KM & `PAM50` symmetry; `TestLockboxSHA256`) | `2A33069FF6BCFFE6AAD11F686BF0E1252E17D810553901DB31D5FC4625D118E8` |
| `src/relapse_net/splits/grouped_split.py` | Union-Find component graph & multi-way stratified splitter (`seed=42`) | `101C67F81287E59FE9AD002434F10CA804DB0435388F4730BE05D29A37D57A4A` |
| `05_Preprocessing/specs/pipeline.md` | `T11` fit-isolated preprocessing spec (`STEP-019`) | `931ACAF39A49736A49AD807C0E87AF11E009B8A9DB6B47CE12287C5398AE0E77` |
| `05_Preprocessing/configs/PP0001.yaml` | Declarative `PP0001` pipeline config (`fit_partition: train_only`) | `74C8716CDAD2BDC935C5C50F353C665280C8112154F6D87D88A28C3C2462EE61` |
| `src/relapse_net/preprocessing/tabular.py` | Train-only clinical missingness flags, imputers, scalers & vocabs | `90EF853156801023E39692E27C1469AB2F3F37171D01ABFC62CA561066C5E725` |
| `src/relapse_net/preprocessing/omics.py` | Unsupervised train-only NaN filter, winsorizer, `MAD` top-`k`, & block masks | `6088856A6F45D0E56D27B85FFAAF4EA112C3A46095BA77B8A722C0F03091B0EB` |
| `01_Project_Management/decision_log/DEC0006.md` | `UD06` confirmed researcher policy (`PP0001`) | `32E1EEAEBFAE49D112E8360B531D204A59FF166A6A3E754D1AD56ECA80C82E85` |
| `01_Project_Management/decision_log/DEC0007.md` | `UD07` approved `70/15/15` grouped stratified split (`SPLIT0001`) | `6BC54D7F4874F43D660617387FD799CE6BD9A1CABD33FB7B7AE6F91D4DAA277F` |
| `01_Project_Management/decisions.csv` | `UD01–UD24` registry (`DEC0007` `Approved` `2026-11-28`) | `2374A478177CAB93788D666E2B8B50D3682202F2BBBFAF59205AF6D4539556C5` |

*(Restricted `.gitignore`d split manifest `03_Datasets/splits/SPLIT0001/manifest.csv` sealed `0o444` locally: `SHA256 = B64193DC2A4B3DBE8A908F3CC78A659FBC278A6D1B9D05718AFB679BECEDD08A`; `TestLockboxSHA256 = 2816E9F26AC73C8B57CEC855DC357DD7822772D2C311D4FE7847FE4DFB8B3691`.)*

---

## 2. Mandatory `G07` Criteria Verification Table (`OS §13.2`, `Blueprint STEP-020`)

| Mandatory Criterion | Evidence & Verification Status | Outcome | Corrective Action |
|---|---|---|---|
| **C1. Connected-Component Grouping Graph (`0` Split Leakage)** | `UnionFind` grouped `1,975` `FEATREL0001` patients into `1,974` components (`1` 2-member identical clinical-signature component kept atomically in one partition); `test_splits.py` asserts `overlap = 0` across all partition & component intersections | **PASS** | None |
| **C2. Multi-Way Stratification Balance & Follow-Up Parity** | `Train=1,385` (`70.13%`, `40.65%` relapse, `21.81%` comp. death, `154.00`m Rev-KM) \| `Val=295` (`14.94%`, `40.00%`, `21.69%`, `160.90`m) \| `Test=295` (`14.94%`, `40.34%`, `22.03%`, `154.70`m); `PAM50`, age (`61.79 / 61.21 / 62.90`), & `NPI_CANONICAL` balanced | **PASS** | None |
| **C3. Cryptographic Test Lockbox Seal & Deterministic Seed** | First-run fixed `seed=42` (`zero` seed tuning on Val/Test scores); `manifest.csv` `.gitignore`d & read-only `0o444`; `TestLockboxSHA256` recorded | **PASS** | None |
| **C4. Split-Before-Fit Chronology Preserved (`STEP-019 -> 020 -> 021`)** | Zero real-data imputer/scaler/omics statistics computed before `SPLIT0001` lock (`test_preprocessing.py` synthetic isolation passes) | **PASS** | None |
| **C5. Supervisor & Data Lead Sign-Off on `G07`** | Confirmed by researcher (`Jahidul Islam`) with Supervisor (`Dr. Md. Ali Hossain`) & Data Lead approval reported on `2026-11-28` | **PASS** | None |

---

## 3. Overall Outcome

- **Outcome:** **`PASS`** (`2026-11-28` — Supervisor & Data Lead approval reported by researcher `Jahidul Islam`)
- **Invalidated Downstream Work:** None. **`G07 PASS`** formally approves `SPLIT0001` (`70/15/15`, `Test` lockbox sealed) and unblocks [STEP-021](./../../CANCER_RELAPSE_PROJECT_EXECUTION_BLUEPRINT.md#step-021) (Fit `PP0001` strictly on `SPLIT0001/train` to materialize `REL0001`, **`G08`**).
