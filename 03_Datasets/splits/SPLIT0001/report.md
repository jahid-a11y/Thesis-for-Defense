# Split Approval & Balance Report — `SPLIT0001` (`FEATREL0001`, `UD07`, `G07 PASS`)

- **TemplateID:** `T12` (`v1.0.0`)
- **SplitID:** `SPLIT0001` (`Seed = 42`, First-Run Deterministic Allocation — zero score-based seed search)
- **Date:** `2026-11-28`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Stage / Gate:** `S09 / STEP-020` -> Blocks **`UD07`** (`DEC0007`) & **`G07`** (`ASSESS0007`)
- **Source Inputs:** `FEATREL0001` (`DS0001` `n = 1,975`, `SourceHash: 53694EBBCD78E23B500200A9975CA22AF0F15EFE539531090B0E7622E7EFA9A9`)
- **Governing Section:** `CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md` §4.5, §14.3
- **Sensitivity:** Safe aggregate verification report (`0` PatientIDs exposed; patient-level `manifest.csv` `.gitignore`d and OS read-only `0o444` locally)

---

## 1. Connected-Component Grouping & Lockbox Custody Checksums

- **Input Cohort Reconciled:** **`1,975`** eligible multi-omics patients (`mRNA ∩ CNA`, `RFS_MONTHS > 0`, `FEATREL0001`).
- **Connected-Component Grouping Graph (`UnionFind` over `PatientID`, `SampleID`, & clinical signature hash):** Produced **`1,974` atomic connected components**, catching **`1` two-patient identical clinical-signature component (`multi_comp = 1`)** and locking both members into the same partition automatically.
- **Zero-Overlap Verification (`test_splits.py`):**
  - `len(train_ids ∩ val_ids) = 0`, `len(train_ids ∩ test_ids) = 0`, `len(val_ids ∩ test_ids) = 0`
  - `len(train_components ∩ val_components) = 0`, `len(train_components ∩ test_components) = 0`, `len(val_components ∩ test_components) = 0`
  - `1,385 + 295 + 295 = 1,975` (`100%` reconciled).
- **Restricted Manifest & Sealed Lockbox Hashes (`OS §4.5`):**
  - **`.gitignore`d Split Manifest (`03_Datasets/splits/SPLIT0001/manifest.csv`, `0o444` read-only):** `B64193DC2A4B3DBE8A908F3CC78A659FBC278A6D1B9D05718AFB679BECEDD08A`
  - **Sealed `Test` Lockbox ID Hash (`SHA-256` of sorted `n = 295` test IDs, untouched until `G11`):** `2816E9F26AC73C8B57CEC855DC357DD7822772D2C311D4FE7847FE4DFB8B3691`

---

## 2. Joint Multi-Way Stratification Balance Table (`70% / 15% / 15%`)

| Metric / Stratum | `Train` (`70%`) | `Validation` (`15%`) | `Sealed Test` (`15%`, Lockbox) | Full `FEATREL0001` |
|---|---:|---:|---:|---:|
| **Patients (`N`) & Actual Share** | **`1,385` (`70.13%`)** | **`295` (`14.94%`)** | **`295` (`14.94%`)** | **`1,975` (`100.00%`)** |
| **Relapse Events (`E=1`, Rate %)** | `563` (**`40.65%`**) | `118` (**`40.00%`**) | `119` (**`40.34%`**) | `800` (`40.51%`) |
| **Competing Deaths (`K=2`, Rate %)** | `302` (**`21.81%`**) | `64` (**`21.69%`**) | `65` (**`22.03%`**) | `431` (`21.82%`) |
| **Alive Censored (`K=0`)** | `520` | `113` | `111` | `744` |
| **Reverse-KM Follow-Up Median (`IQR`, mo)** | **`154.00`** (`103.80–211.53`) | **`160.90`** (`103.77–211.73`) | **`154.70`** (`104.67–211.97`) | `155.40` (`103.80–211.93`) |
| **Median `AGE_AT_DIAGNOSIS` (yr)** | `61.79` | `61.21` | `62.90` | `61.11` (cohort-wide `2,509`) |
| **Median `NPI_CANONICAL`** | `4.480` | `4.455` | `4.420` | — |
| **`PAM50`: `LumA` / `LumB`** | `487` / `331` | `105` / `72` | `106` / `72` | `698` / `475` |
| **`PAM50`: `Her2` / `Basal`** | `159` / `145` | `32` / `31` | `33` / `32` | `224` / `208` |
| **`PAM50`: `claudin-low` / `Normal` / `NC`** | `154` / `104` / `5` | `32` / `23` / `0` | `31` / `20` / `1` | `217` / `147` / `6` |

---

## 3. Lockbox Custody Governance Rules (`OS §4.5`)
- **Zero `Test` Partition Fitting or EDA Until `G11`:** `Test` (`n = 295`, `2816E9F2...3691`) is cryptographically sealed read-only. In **`STEP-021` (`REL0001`)**, `PP0001` computes all imputers, scalers, quantile grids, vocabularies, and unsupervised `MAD` top-`4,096` gene lists **exclusively from `Train` (`n = 1,385`)**. Model selection, threshold freezing, calibration tuning, and ablations use **`Train` + `Val` (`n = 295`) only**.
