# `STEP-013` Cohort Alignment & Forensic EDA Summary (`DS0001–DS0003`)

- **Date:** `2026-11-28`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Stage / Gate:** `S06 / STEP-013` -> Gate **`G04 PASS`** (`UD02` & `UD03` Approved `2026-11-28`)
- **Evidence Artifacts:** [DS0001_card.md](./DS0001_card.md), [DS0002_card.md](./DS0002_card.md), [DS0003_card.md](./DS0003_card.md), `03_Datasets/reports/step013_eda_metrics.json`, `03_Datasets/manifests/DS000{1,2,3}_files.csv`, restricted `.gitignore`d `DS000{1,2,3}_patients.csv`

---

## 1. Honest Answer: Do All 3 Acquired Datasets Fit Our Thesis Plan?

**Yes — provided each cohort is assigned its true methodological role rather than treating all three as interchangeable `METABRIC` clones.** Keeping all 3 public cohorts strengthens `Option A + Option C` (`RQ1–RQ3`, `O1–O6`, `RF20`), while preventing the false assumption that `TCGA` and `SCAN-B` share identical clinical columns or relapse endpoints:

| Cohort | Role in Thesis (`RQ1–RQ3`, `O1–O6`) | Unique Patients | Complete Analysis N | Primary Endpoint & Median Follow-Up | Molecular Coverage | Exact Fit Caveats Discovered in EDA |
|---|---|---:|---:|---|---|---|
| **`DS0001` (`METABRIC`)** | **Primary Discovery, Fusion, Competing-Risk & XAI Cohort** (`RQ1–RQ3`) | `2,509` | **`1,975`** (`RFS>0∩mRNA∩CNA`); `2,376` clinical `RFS>0` | **`RFS` (`800` events / `1,975`, med `102.07` mo)** + `OS` + `VITAL_STATUS` (`432` competing deaths) | `20,384` mRNA + `22,542` CNA + `IntClust` + `PAM50` | **`100%` Primary Fit.** `529` WES-only patients lack mRNA/IntClust/PR/HER2; `219` dup mRNA gene rows; `"Positve"` typo in `ER_IHC`; `5` sparse non-ID identical clinical rows (`0` in mRNA, `all` missing `RFS`). |
| **`DS0002` (`TCGA-BRCA PanCan 2018`)** | **External Multi-Omics Generalization Pair (`mRNA+CNA`)** (`Option A/C`) | `1,084` | **`1,053`** (`PFS>0∩mRNA∩CNA`); `916` (`DFS>0∩omics`) | **`PFS` (`143` events / `1,053`, med `25.12` mo)**, `DFS` (`84`), `DSS` (`83`), `OS` (`151`) | `20,430` mRNA + `25,087` CNA + `PAM50` | **Fits Multi-Omics Transfer w/ Clinical Harmonization.** `100%` missing `GRADE`, no `NPI`/`size`/`LN count`/`IntClust`/discrete `ER/PR/HER2`; `4x` shorter follow-up (`25.1` mo); `19` Stage IV + `12` Male cases; `mRNA` has `2.23%` NaN & outlier `max=38,010.11`. |
| **`DS0003` (`SCAN-B GSE96058`)** | **Contemporary External `OS` Calibration & RNA-Only Block-Dropout Benchmark (`P0033` + `RG5`)** | **`3,273`** (`+136 *repl` removed) | **`3,273`** (`336` `OS` events, `10.27%`) | **`OS` Only (`336` deaths, med `52.24` mo)** — **ZERO `RFS/DFS/PFS`** | **`30,865` mRNA Only** (`0` NaN, `log2 FPKM+0.1`) — **ZERO `CNA` / `IntClust`** | **Auxiliary `Option C` (`P0033`) Role Only.** Cannot test `RFS` or `CNA` directly; must drop `136` `*repl` replicates (`all 136` share identical `OS`, `36` cross HiSeq/NextSeq); ideal clinical schema parity w/ `METABRIC` (`age, size, nodes, nhg -> NPI, ER/PR/HER2, PAM50`). |

---

## 2. Cross-Cohort Clinical Schema Harmonization Matrix (`For STEP-014 / UD04`)

| Clinical / Molecular Domain | `DS0001` (`METABRIC`, `n=2,509`) | `DS0002` (`TCGA-BRCA`, `n=1,084`) | `DS0003` (`SCAN-B`, `n=3,273` unique) | Cross-Cohort Transfer Rule (`STEP-014`) |
|---|---|---|---|---|
| **Age at Diagnosis** | Present (`0.44%` miss, med `61.11`) | Present (`0%` miss, med `58.0`) | Present (`0%` miss, med `64.0`) | **Harmonizable across all 3 (`DS0001/02/03`)** |
| **Tumor Size (mm)** | Present (`5.94%` miss, med `22.41`) | **Absent** (`PATH_T_STAGE` only, `0%` miss) | Present (`1.03%` miss, med `17.0`; `5` zeros) | Continuous across `DS0001 ↔ DS0003`; T-stage bucket if pooling w/ `DS0002` |
| **Lymph Node Burden** | Numeric count (`10.60%` miss, med `0`) | **Absent numeric** (`PATH_N_STAGE` only, `0%` miss) | Group + Binary (`2.96%` miss) | Derive discrete nodal class across all 3 (`0` / `1-3` / `>=4`) |
| **Histologic Grade** | `GRADE` `1/2/3` (`4.82%` miss) | **`100%` MISSING** (`1,084`) | `nhg` `G1/G2/G3` (`1.91%` miss) | Direct `DS0001 ↔ DS0003`; exclude or model-absent in `DS0002` |
| **Nottingham Prognostic Index (`NPI`)** | Present (`8.85%` miss, med `4.044`) | **Absent** (`size` & `grade` absent) | **Computable** (`0.2*cm + LN_score + NHG`) | Direct `DS0001 ↔ DS0003` benchmark (`P0033`) |
| **ER / PR / HER2 Status** | `ER` `1.6%` (`ER_IHC` `"Positve"` typo), `PR/HER2` `21.08%` | **Absent clinical columns** (`PAM50` available) | `ER` `6.5%`, `PR` `10.5%`, `HER2` `3.8%` | Harmonizable `DS0001 ↔ DS0003` (`PAM50` spans all 3) |
| **`PAM50` Subtype** | `CLAUDIN_SUBTYPE` (`21.08%` miss, `1,980` valid) | `SUBTYPE` (`9.50%` miss, `981` valid) | `pam50 subtype` (`0%` miss, `3,273` valid) | **Harmonizable across all 3** (map `Basal/Her2/LumA/LumB/Normal`) |
| **`IntClust 1–10`** | Present (`21.08%` miss) | **Absent** | **Absent** | Primary `DS0001`-specific molecular covariate (`RQ1/RQ3`) |
| **Primary Time-to-Event Outcome** | **`RFS` (primary)** + `OS` + `VITAL_STATUS` (`432` competing deaths) | `PFS` (`1,069`), `DFS` (`930`), `DSS` (`1,064`), `OS` (`1,084`) | **`OS` ONLY** (`3,273`, `336` events) | Primary `RFS` on `DS0001`; external `PFS/DFS` on `DS0002`; `OS` calibration on `DS0001 -> DS0002 & DS0003` (`P0033`) |

---

## 3. Cross-Cohort Omics Intersection (`mRNA` & `CNA` Common Gene Space)

From automated hash/gene-symbol verification in [step013_eda_metrics.json](./step013_eda_metrics.json):
- **`mRNA` Unique Non-Empty Symbols:** `DS0001 = 20,384` (after resolving `219` dup/blank rows), `DS0002 = 20,430` (after `41` dup/blank rows), `DS0003 = 30,865` (`0` dup/blank).
  - **`DS0001 ∩ DS0002`:** **`18,725` shared `mRNA` genes** (`91.9%` of METABRIC mRNA).
  - **`DS0001 ∩ DS0003`:** **`18,505` shared `mRNA` genes** (`90.8%` of METABRIC mRNA).
  - **`DS0001 ∩ DS0002 ∩ DS0003`:** **`17,908` 3-cohort shared `mRNA` genes** (`87.9%` of METABRIC mRNA).
- **`CNA` Unique Non-Empty Symbols:** `DS0001 = 22,542` (`2` dup/blank), `DS0002 = 25,087` (`41` dup/blank), `DS0003 = 0`.
  - **`DS0001 ∩ DS0002`:** **`21,996` shared GISTIC discrete `CNA` genes** (`97.6%` of METABRIC CNA).
- **Intra-Cohort `mRNA ∩ CNA`:** **`18,136`** genes in `DS0001`; **`19,413`** genes in `DS0002`.

---

## 4. Critical Forensic Preprocessing & Splitting Mandates Handed Off to `STEP-014–020`

1. **Deduplicate `DS0003` Before Any Split or Metric (`STEP-015 / STEP-020`):** Drop all `136` `*repl` technical replicates (`100` `GPL11154` + `36` `GPL18573`), freezing `n = 3,273` unique biological patients (`0` ID dupes, `336` OS events) while retaining the `36` cross-platform pairs solely for sequencing-reproducibility tests.
2. **Quarantine `DS0002` Extreme `mRNA` Outliers & High-NaN Genes (`STEP-019`):** Filter/impute the `457` genes with `>50%` NaN (`494,474` total NaNs, `2.23%`) and clip/winsorize heavy-tailed diploid-reference z-scores (`max = 38,010.11`) strictly using training-fold parameters.
3. **Standardize `DS0001` Typo & Resolve `mRNA` Duplicate Gene Symbols (`STEP-019`):** Normalize `"Positve"` -> `"Positive"` in `ER_IHC` (`1,817` rows), deterministically collapse/deduplicate the `219` `METABRIC` mRNA + `2` CNA + `41` `TCGA` duplicate/blank gene rows before freezing `FEATREL####`.
4. **Apply `UD04` Clinical Cohort Hygiene Rules (`STEP-014`):** Decide inclusion/exclusion handling for `DS0002` `12` `Male` cases, `19` `STAGE IV` metastatic baseline cases, and `6` neoadjuvant-treated patients, alongside strict post-baseline treatment confounding protocols across `DS0001–DS0003`.
5. **Confirm Competing-Risk Handling (`UD05`, `STEP-015`):** `DS0001` contains **`432`** `0:Not Recurred` deaths from other causes (`29.1%` of non-recurred cases), making competing-risk sensitivity (`DeepHit` / cumulative incidence) scientifically indispensable alongside cause-specific `RFS`.
6. **`UD02` & `UD03` Ratified (`G04 PASS`, `2026-11-28`):** Supervisor & DIU confirmations recorded replacing Proposal `15,054/34` with `DS0001–DS0003` (`DEC0002`) and confirming public secondary-analysis ethics exemption (`DEC0003`), unblocking Stage `S07 / STEP-014`.
