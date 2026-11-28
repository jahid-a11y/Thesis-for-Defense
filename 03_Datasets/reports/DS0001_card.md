# Dataset Card `DS0001` — METABRIC (`brca_metabric`)

- **TemplateID:** `T08` (`v1.0.0`)
- **DatasetID:** `DS0001` (from `CAND0002`)
- **Owner:** Jahidul Islam (`232-15-258`)
- **Date:** `2026-11-28`
- **Status:** `Approved & Locked (`G04 PASS`, `2026-11-28` via `UD02` & `UD03`)`
- **Source Inputs:** `03_Datasets/manifests/DS0001_files.csv` (`SHA256: C609D17EE8655394765D82F209C090653A988F9ED88D76A9FCC5A137383E1E4C`), `03_Datasets/manifests/DS0001_patients.csv` (`.gitignore`d restricted linkage log, `2,509` rows, `SHA256: 8223145673BBBE8B45A5444FC7D65CB93C509702EB633457B469C24A2F906ED3`), `03_Datasets/reports/step013_eda_metrics.json`
- **Governing Section:** `CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md` §4; `CANCER_RELAPSE_PROJECT_EXECUTION_BLUEPRINT.md` `STEP-013` / `G04`
- **Sensitivity:** Safe aggregate EDA card (`0` patient IDs, `0` individual clinical rows, `0` raw molecular values)
- **Reviewer:** Supervisor & DIU approval reported (`Dr. Md. Ali Hossain`, `Ms. Nazmun Nessa Moon`, `2026-11-28`, `G04 PASS`)

---

## 1. Provenance, Licensing & Checksum Lock

- **Canonical Source:** `cBioPortal Datahub` (`master`, `2026-11-28`) official `brca_metabric` release via Git LFS + raw GitHub ([public_cohort_terms.md](../licenses/public_cohort_terms.md)).
- **License & Governance:** `ODbL v1.0` open research license (`OpenPublic_NoDUARequired`; DIU secondary-analysis exemption approved `2026-11-28` under **`UD03` / `DEC0003`**).
- **Restricted Storage:** `03_Datasets/raw/DS0001_brca_metabric/` (`.gitignore`d, OS read-only `0o444`, zero WSI/FASTQ/BAM per `RF20`).

| File Name | Modality / Role | Exact Bytes | Size (MiB) |
|---|---|---:|---:|
| `data_clinical_patient.txt` | Clinical patient outcomes (`2,509` rows) | `408,387` | `0.39` |
| `data_clinical_sample.txt` | Clinical sample pathology (`2,509` rows) | `299,020` | `0.29` |
| `data_mrna_illumina_microarray_zscores_ref_diploid_samples.txt` | Illumina HT-12 mRNA z-scores (`20,603 x 1,980` samples) | `303,120,338` | `289.08` |
| `data_cna.txt` | Discrete GISTIC CNA (`22,544 x 2,173` samples) | `106,059,806` | `101.15` |
| `LICENSE` | `ODbL v1.0` text | `455` | `0.00` |
| `meta_study.txt` | cBioPortal study descriptor | `372` | `0.00` |
| **Total (`6` files)** | **Primary Cohort Storage** | **`409,888,378`** | **`390.90`** |

---

## 2. Thesis-Plan Alignment (`Option A`, `RQ1–RQ3`, `O1–O6`)

- **Fit Verdict:** **`100%` Primary Discovery & Benchmark Cohort** for `Option A` (`RQ1–RQ3`, `O1–O6`, `DEC0001`).
- **Why It Fits Completely:**
  1. Supplies native right-censored **`RFS` (`RFS_STATUS`, `RFS_MONTHS`)** alongside **`OS` + `VITAL_STATUS`**, directly enabling primary relapse survival (`DeepSurv` / Discrete NLL) plus competing non-relapse mortality sensitivity (`DeepHit` / cause-specific analysis per `O4`).
  2. Delivers true high-dimensional tabular molecular asymmetry (**`D_mol >> D_clin`**: `20,384` unique `mRNA` genes + `22,542` unique `CNA` genes + `IntClust 1–10` + `PAM50/Claudin`), preventing `RISK02` fallback to `Option B` and testing modality collapse (`RQ2`) rigorously.
  3. Provides long median follow-up (`102.07` months in the `1,975` multi-omics cohort; `IQR 42.37–170.00` mo), sustaining `36/60/120`-month relapse horizons (`O4`, `O6`).

---

## 3. Forensic Reconciliation (`Raw = Retained + Excluded`) & Linkage Graph

| Cohort Filtering Tier | Patient Count | Sample Count | Exact Difference & Cause |
|---|---:|---:|---|
| **1. Raw Clinical Table (`patient ∩ sample`)** | **`2,509`** | **`2,509`** | `1:1` ID match (`0` patient-only, `0` sample-only, `0` multi-sample IDs) |
| **2. Valid Clinical `RFS (T > 0)`** | **`2,376`** | **`2,376`** | Excluded `133`: `21` missing `RFS_STATUS` + `108` missing `RFS_MONTHS` + `4` with `RFS_MONTHS <= 0` |
| **3. Clinical ∩ `mRNA` ∩ `CNA`** | **`1,980`** | **`1,980`** | Excluded `529` clinical/WES-only samples lacking array `mRNA` (`193` have `CNA` only; `336` have clinical only; all `1,980` `mRNA` samples are inside `2,173` `CNA`) |
| **4. Complete `Option A` Core (`RFS > 0 ∩ mRNA ∩ CNA`)** | **`1,975`** | **`1,975`** | Excluded `5` from `1,980` lacking valid `RFS (T > 0)`. Event split: **`800` `1:Recurred` (`40.5%`)**, **`1,175` `0:Not Recurred` (`59.5%`)**; **`1,975/1,975`** also have `OS > 0`. |

### Forensic Duplicate & Block-Missingness Audit
- **Patient/Sample ID Duplicates:** `0` across all tables (`2,509/2,509` unique in clinical; `1,980/1,980` in `mRNA`; `2,173/2,173` in `CNA`).
- **Non-ID Identical Clinical Signatures (`5` extra rows across `2` sparse clusters):** One cluster of `2` rows (`COHORT=7`, `AGE=43`, `GRADE=2`, `RFS_MONTHS=NA`) and one cluster of `5` sparse rows (`Stage=0`, `RFS_MONTHS=NA`, `RFS_STATUS=NA`). **Neither cluster enters `mRNA` (`0/7`), and all `7` are naturally excluded by `RFS (T > 0)` filtering (`STEP-015`).** Still, any clinical-only (`2,376`) vs multi-omics (`1,975`) sub-study must retain explicit non-ID signature checks in `SPLIT####` (`STEP-020`).
- **Structured `529`-Patient Missingness Block (`21.08%`):** Exactly `529` non-microarray patients lack `INTCLUST`, `CLAUDIN_SUBTYPE`, `PR_STATUS`, `HER2_STATUS`, `HER2_SNP6`, `CHEMOTHERAPY`, `HORMONE_THERAPY`, `RADIO_THERAPY`, `INFERRED_MENOPAUSAL_STATE`, `VITAL_STATUS`, and `mRNA` (`528` lack `OS_MONTHS/OS_STATUS`). This reflects the Pereira WES-only clinical extension rather than random missingness (`MNAR`/block-dropout behavior relevant to `RQ2`).

---

## 4. Clinical Quality, Competing Risks & Molecular Matrix Hygiene

### 4.1 Competing Non-Relapse Mortality (`2,509` Clinical Cross-Tab)
| `VITAL_STATUS` | `0:Not Recurred` | `1:Recurred` | `<MISSING>` | Total |
|---|---:|---:|---:|---:|
| `Living` | `745` | `92` | `0` | `837` |
| `Died of Disease` | `0` | `646` | `0` | `646` |
| **`Died of Other Causes`** | **`432`** | **`65`** | `0` | **`497`** |
| `<MISSING>` | `309` | `199` | `21` | `529` |
| **Total** | **`1,486`** | **`1,002`** | **`21`** | **`2,509`** |

- **Scientific Consequence:** **`432` of `1,486` (`29.1%`) `0:Not Recurred` patients died of other causes** without recorded breast cancer relapse, directly validating our `O4`/`DEC0001` plan to treat non-relapse mortality as a competing risk in `DeepHit`/sensitivity analyses rather than conflating death with censoring blindly.

### 4.2 Clinical Feature Missingness & Anomalies (`2,509` Rows, `0` Non-Numeric Artifacts)
- **Zero Missing (`0%`):** `PATIENT_ID`, `SAMPLE_ID`, `SEX` (`2,509 Female`), `ONCOTREE_CODE`, `CANCER_TYPE`, `SAMPLE_TYPE`, `TMB_NONSYNONYMOUS` (`0–104.6014`, med `6.5376`).
- **Low-to-Moderate Missingness:** `AGE_AT_DIAGNOSIS` (`0.44%` / `11`, `21.93–96.29` yr, med `61.11`), `RFS_STATUS` (`0.84%` / `21`), `ER_STATUS` (`1.59%` / `40`), `ER_IHC` (`3.31%` / `83` — **contains literal typo `"Positve": 1,817`, must normalize to `"Positive"` in `STEP-019`**), `GRADE` (`4.82%` / `121`), `RFS_MONTHS` (`4.82%` / `121`; `4` values `<= 0` across full `2,388`), `HISTOLOGICAL_SUBTYPE` (`5.38%` / `135`), `TUMOR_SIZE` (`5.94%` / `149`, `1–182 mm`, med `22.41`), `NPI` (`8.85%` / `222`, `1.0–7.2`, med `4.044`), `LYMPH_NODES_EXAMINED_POSITIVE` (`10.60%` / `266`, `0–45`, med `0`).
- **Structural Missingness (`>20%`):** `OS_MONTHS/OS_STATUS` (`21.04%` / `528`), `INTCLUST` / `CLAUDIN_SUBTYPE` / therapies / `PR` / `HER2` / `VITAL_STATUS` (`21.08%` / `529`), `BREAST_SURGERY` (`22.08%` / `554`), `CELLULARITY` (`23.60%` / `592`), `LATERALITY` (`25.47%` / `639`), `TUMOR_STAGE` (`28.74%` / `721`), `THREEGENE` (`29.69%` / `745`).
- **`CLAUDIN_SUBTYPE` (`PAM50`, `n=1,980` non-missing):** `LumA: 700, LumB: 475, Her2: 224, claudin-low: 218, Basal: 209, Normal: 148, NC: 6`.

### 4.3 High-Dimensional Omics & Leakage Blacklist Hand-Off (`STEP-014/019`)
- **`mRNA` (`20,603 x 1,980`):** **`20,384` unique genes**, **`219` duplicate/blank gene-symbol rows** (must aggregate/deduplicate canonically without leakage in `STEP-019`); only **`16` NaN cells** (`0.0%` of `40,793,940` cells), range `[-10.23, 34.7515]`.
- **`CNA` (`22,544 x 2,173`):** **`22,542` unique genes**, **`2` duplicate/blank rows**; **`2,356` NaN cells** (`0.0048%` of `48,988,112` cells); clean discrete integer levels `{-2: 45,674; -1: 7,746,526; 0: 35,554,031; 1: 4,264,438; 2: 1,375,087}`.
- **Intra-cohort `mRNA ∩ CNA`:** `18,136` overlapping genes (`cross-cohort`: `18,725` mRNA shared with `DS0002`, `18,505` with `DS0003`, `21,996` CNA shared with `DS0002`).
- **Mandatory Leakage Blacklist (`G05`):** Exclude `PATIENT_ID`, `SAMPLE_ID`, `RFS_MONTHS`, `RFS_STATUS`, `OS_MONTHS`, `OS_STATUS`, `VITAL_STATUS`, `COHORT` (`admin wave correlate`), and post-baseline follow-up/treatment indicators (`CHEMOTHERAPY`, `HORMONE_THERAPY`, `RADIO_THERAPY`, `BREAST_SURGERY`) under primary treatment-naïve vs sensitivity rules (`UD04`).
