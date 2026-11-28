# Dataset Card `DS0003` — SCAN-B Early Breast Cancer RNA-seq (`GSE96058`)

- **TemplateID:** `T08` (`v1.0.0`)
- **DatasetID:** `DS0003` (from `CAND0004`)
- **Owner:** Jahidul Islam (`232-15-258`)
- **Date:** `2026-11-28`
- **Status:** `Approved & Locked (`G04 PASS`, `2026-11-28` via `UD02` & `UD03`)`
- **Source Inputs:** `03_Datasets/manifests/DS0003_files.csv` (`SHA256: 7EBFF94AD7850BF7AFBF06322A30F9C374273F79D29C0E485B056AA564545C2B`), `03_Datasets/manifests/DS0003_patients.csv` (`.gitignore`d restricted linkage & replicate log, `3,409` rows, `SHA256: 8FF98AD85C23C5F2F51FE0135B73E08BB173FCE3DD5864A366F9592DEACCA263`), `03_Datasets/reports/step013_eda_metrics.json`
- **Governing Section:** `CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md` §4; `CANCER_RELAPSE_PROJECT_EXECUTION_BLUEPRINT.md` `STEP-013` / `G04`
- **Sensitivity:** Safe aggregate EDA card (`0` patient IDs, `0` individual clinical rows, `0` raw molecular values)
- **Reviewer:** Supervisor & DIU approval reported (`Dr. Md. Ali Hossain`, `Ms. Nazmun Nessa Moon`, `2026-11-28`, `G04 PASS`)

---

## 1. Provenance, Licensing & Checksum Lock

- **Canonical Source:** `NCBI GEO` official HTTPS/FTP release of **`GSE96058`** (two series matrices `GPL11154` + `GPL18573` plus supplementary `GSE96058_gene_expression_3273_samples_and_136_replicates_transformed.csv.gz`).
- **License & Governance:** `NCBI GEO` Public Open-Access (`OpenPublic_NoDUARequired`; DIU secondary-analysis exemption approved `2026-11-28` under **`UD03` / `DEC0003`**).
- **Restricted Storage:** `03_Datasets/raw/DS0003_scanb_gse96058/` (`.gitignore`d, OS read-only `0o444`, zero WSI/FASTQ/BAM per `RF20`).

| File Name | Modality / Role | Exact Bytes | Size (MiB) |
|---|---|---:|---:|
| `GSE96058-GPL11154_series_matrix.txt.gz` | Clinical & sample metadata — Illumina HiSeq 2000 (`3,069` GSMs) | `218,719` | `0.21` |
| `GSE96058-GPL18573_series_matrix.txt.gz` | Clinical & sample metadata — Illumina NextSeq 500 (`340` GSMs) | `42,307` | `0.04` |
| `GSE96058_gene_expression_3273_samples_and_136_replicates_transformed.csv.gz` | Normalized RNA-seq `log2(FPKM+0.1)` (`30,865 x 3,409` sample cols) | `591,676,211` | `564.27` |
| **Total (`3` files)** | **External Pair 2 (`OS` + RNA-seq) Storage** | **`591,937,237`** | **`564.52`** |

---

## 2. Thesis-Plan Alignment (`Option C` External `OS` Calibration & RNA-Only Dropout Role)

- **Fit Verdict:** **`Targeted Auxiliary External Validation Cohort (`P0033` + `RG5`), NOT a Primary `RFS` or `CNA` Cohort.`**
- **What Fits Strongly:**
  1. Direct testbed for **`P0033`** (Wickramarachchi et al. finding that `METABRIC`-trained models suffer severe calibration shift / mortality overestimation on contemporary `SCAN-B` due to older treatment eras!) via our `Option C` external validation (`UD16`) and `RQ1`/`O4` calibration audits (`IBS`, slope, `O:E`, `DCA`).
  2. Direct testbed for **`RQ2` / `GAP0005` (`RG5`) Whole-Omics Block Dropout (`Missing CNA + Missing IntClust`)**: evaluates whether cross-modal attention + gating transfers cleanly when `CNA` is unavailable and only clinical + **`18,505` shared `mRNA` genes** exist (`zero` NaN cells).
  3. Exceptional **clinical feature alignment** with `METABRIC` (`age at diagnosis`, `tumor size`, `lymph node group/status`, `nhg` -> **`NPI` directly computable**, `er/pgr/her2`, `pam50 subtype` with `0%` missingness).
- **Exact Scope Limits (Why It Cannot Replace `DS0001`):**
  1. **`0` Relapse Endpoint (`NO RFS / DFS / PFS`):** Contains **`overall survival days`** and **`overall survival event`** only (`336` deaths / `3,273` unique patients [`10.27%` event rate]; median `52.24` months, `max 81.28` months). Use strictly for **`OS` external transfer & calibration benchmarking (`O4/O5/P0033`)**, never claim `RFS` validation on `SCAN-B`.
  2. **`0` Copy Number (`CNA`) & `0` `IntClust`:** Single-omic `RNA-seq` + clinical only.
  3. **Must Quarantine `136` Technical Replicates (`*repl`):** Every `*repl` sample must be excluded prior to splitting/metrics (`3,273` unique patients), and retained strictly for technical sequencing reproducibility (`HiSeq 2000 <-> NextSeq 500`) verification!

---

## 3. Forensic Deduplication (`3,409 -> 3,273` Patients + `136` Replicates)

| Partition Tier | Sample / Col Count | `GPL11154` (`HiSeq 2000`) | `GPL18573` (`NextSeq 500`) | Verification Result |
|---|---:|---:|---:|---|
| **1. Raw Combined Series Matrix (`1:1` w/ Expression Cols)** | **`3,409`** | `3,069` | `340` | `0` platform ID overlap; `3,409/3,409` unique `SAMPLE_TITLE` & `scan-b external id`; exact `1:1` match to `3,409` expression matrix columns |
| **2. Unique Biological Patients (`base`, non-`*repl`)** | **`3,273`** | **`2,969`** | **`304`** | `3,273/3,273` unique `scan-b external id`; **`336` `OS` events (`10.27%`)**, **`2,937` censored**; all `3,273` have `overall survival days > 0` (`min 56 d / 1.84 mo`, med `52.24 mo`, `IQR 39.82–65.84`, `max 81.28 mo`) |
| **3. Technical Replicates (`*repl` suffix)** | **`136`** | **`100`** | **`36`** | **`136/136` match a base patient in `3,273`**, share **`136/136` identical `OS` days/event** & **`136/136` identical baseline age/size**; **`36` pairs span cross-platform `HiSeq 2000 <-> NextSeq 500`**! (`100` same-instrument) |

- **Leakage Prevention Rule (`G05 / G07`):** Because all `136` `*repl` columns duplicate exact `OS` survival days/events (`353` apparent vs `336` true deaths if un-deduped), failing to drop `*repl` before patient-level modeling or evaluation causes severe train-test patient leakage and artificially narrows bootstrap CIs. Drop all `136` `*repl` rows cleanly during `STEP-015/020` cohort construction; optionally evaluate prediction concordance across the `36` cross-platform technical replicate pairs as a secondary stability check.

---

## 4. Clinical Quality, Platform Mix & Expression Matrix Hygiene

### 4.1 Clinical Missingness & Distributions (`3,409` Raw / `3,273` Deduped, `0` Non-Numeric Artifacts)
- **`0%` Missing (`0`):** `GEO_GSM`, `SAMPLE_TITLE`, `PLATFORM`, `scan-b external id`, `instrument model`, `age at diagnosis` (`24.0–96.0` yr, med `64.0`, IQR `53.0–71.0`), `pam50 subtype` (`LumA: 1709, LumB: 767, Basal: 360, Her2: 348, Normal: 225` across `3,409`), `overall survival days` (`56–2,474` days, `0` values `<= 0`), `overall survival event`, and `10` gene-expression classifier prediction columns (`*_prediction_mgc` / `*_prediction_sgc` — **leakage/collinear derived genomic classifier scores!**).
- **Low-to-Moderate Clinical Missingness (`3,409` raw):** `tumor size` (`1.03%` / `35`, `0.0–126.0` mm, med `17.0` — note `5` values `= 0.0` require handling when computing log-size/`NPI`), `nhg` (`1.91%` / `65`: `G1: 505, G2: 1593, G3: 1246`), `lymph node group`/`status` (`2.96%` / `101`: `NodeNegative 2099, NodePositive 1209`, groups `NodeNegative 2027, SubMicroMet 72, 1to3 897, 4toX 312`), `her2 status` (`3.75%` / `128`), `er status` (`6.45%` / `220`), `pgr status` (`10.50%` / `358`), `endocrine treated` (`0.65%` / `22`), `chemo treated` (`0.62%` / `21`).
- **High Missingness (`>50%`):** `ki67 status` (`53.33%` / `1,818` missing).

### 4.2 Expression Matrix Hygiene & Harmonization Needs (`STEP-019`)
- **RNA-seq Transformed CSV (`30,865 x 3,409`):** **`30,865` unique gene symbols (`0` duplicate/blank rows!)**, **`0` NaN cells (`0.0%`)**, range `[-3.3219, 25.0001]` (`log2(FPKM + 0.1)`).
- **Scale & Platform Differences vs `METABRIC` / `TCGA`:** Unlike `METABRIC` (microarray diploid z-scores) and `TCGA` (RSEM diploid z-scores), `SCAN-B` values are shifted `log2(FPKM + 0.1)` across two sequencing instruments (`2,969 HiSeq 2000` + `304 NextSeq 500` unique patients). Cross-cohort transfer `METABRIC -> SCAN-B` must standardize using **train-cohort gene-wise z-scores or cohort-agnostic rank/ComBat-free test scaling (fitting scaler on `METABRIC` train only or per-patient/reference transformation verified leakage-free under `UD06`/`UD16`)**, across the **`18,505` `DS0001 ∩ DS0003` shared genes** (`17,908` across all 3 cohorts).
- **Mandatory Leakage & Confounder Blacklist (`G05`):** Exclude `GEO_GSM`, `SAMPLE_TITLE`, `scan-b external id`, `overall survival days`, `overall survival event`, pre-derived single/multigene genomic classifier calls (`*_prediction_mgc`, `*_prediction_sgc`) when testing raw clinical vs raw mRNA representations, and adjuvant treatment columns (`endocrine treated`, `chemo treated`) per `UD04`.
