# Session Diary — `S06 / STEP-013` Forensic Provenance, Replicate Dedup & Quality EDA (`2026-11-28`)

- **TemplateID:** `T03` (`v1.0.0`)
- **Date:** `2026-11-28`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Stage / Step:** `S06` / `STEP-013` -> **`G04 PASS`** (`ASSESS0004`, `UD02` & `UD03` Approved `2026-11-28`)
- **Inputs Read-Only:** `03_Datasets/raw/DS0001_brca_metabric/`, `DS0002_brca_tcga_pancan_2018/`, `DS0003_scanb_gse96058/` (`1,230,588,089 B` total)

## 1. Actions Executed (Zero Outcome-Driven Feature Selection)
1. **Completed `DS0003` Metadata Parity (`GPL18573`):** Verified prior `2`-file `SCAN-B` manifest (`3,069` `GPL11154` GSMs) was missing the `340`-sample `GPL18573` (`NextSeq 500`) series matrix (`42,307 B`), acquired it via `13_Automation/acquire_datasets.py`, locked it read-only (`0o444`), and updated `DS0003_files.csv` (`3` files, `SHA256: 7EBFF94AD7850BF7AFBF06322A30F9C374273F79D29C0E485B056AA564545C2B`) so `3,069 + 340 = 3,409` matches `GSE96058` expression columns `1:1`.
2. **Ran Unsupervised / Forensic EDA Audit (`src/relapse_net/audit/eda_audit.py`):**
   - Generated gitignored restricted patient-linkage CSVs (`DS0001_patients.csv` [`2,509`], `DS0002_patients.csv` [`1,084`], `DS0003_patients.csv` [`3,409`]) and aggregate `03_Datasets/reports/step013_eda_metrics.json`.
   - Verified `136/136` `*repl` columns in `DS0003` (`100` `HiSeq 2000` + `36` `NextSeq 500`) share identical OS days/events & baseline covariates with their base patient (`3,273` unique patients, `336` OS events; `36` pairs cross platforms!).
   - Discovered `DS0001` complete core = **`1,975`** (`RFS>0∩mRNA∩CNA`, `800` events, med `102.07` mo) out of `2,509` raw clinical (`432` `0:Not Recurred` competing deaths; `529` WES-only non-array cases; `"Positve"` typo in `ER_IHC`; `219` dup mRNA gene rows; `5` sparse non-ID clinical duplicates all missing `RFS` & `mRNA`).
   - Discovered `DS0002` complete `PFS∩omics` = **`1,053`** (`143` progressions, med `25.12` mo; `100%` missing `GRADE`; no `NPI`/`size`/`LN count`/`IntClust`/discrete `ER/PR/HER2`; `12` Male & `19` Stage IV cases; `mRNA` `2.23%` NaN & outlier `max = 38,010.11`).
   - Computed exact cross-cohort overlaps: **`18,725`** (`DS0001∩DS0002`), **`18,505`** (`DS0001∩DS0003`), **`17,908`** (`all 3`) mRNA genes; **`21,996`** shared `CNA` genes (`DS0001∩DS0002`).
3. **Published `T08` Dataset Cards & Closed `G04 PASS`:** Authored `DS0001_card.md`, `DS0002_card.md`, `DS0003_card.md`, `cohort_fit_and_eda_summary.md`, `DEC0003.md`, updated `DEC0002.md`, and ratified **`G04 PASS`** (`ASSESS0004`) after Supervisor (`Dr. Md. Ali Hossain`, `Ms. Nazmun Nessa Moon`) & DIU confirmation reported on **`UD02` & `UD03`**.

## 2. Next Gate (`G05`)
- Begin Stage `S07 / STEP-014` (`04_Features_Endpoints/features.csv`, `leakage_firewall.csv`, `biological_reference.md`, programmatic leakage blacklist unit test `tests/test_leakage_firewall.py`, & `UD04` treatment-confounding decision) -> `STEP-015` (`G05`).
