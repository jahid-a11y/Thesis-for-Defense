# Dataset Card `DS0002` — TCGA-BRCA PanCancer Atlas 2018 (`brca_tcga_pan_can_atlas_2018`)

- **TemplateID:** `T08` (`v1.0.0`)
- **DatasetID:** `DS0002` (from `CAND0003`)
- **Owner:** Jahidul Islam (`232-15-258`)
- **Date:** `2026-11-28`
- **Status:** `Approved & Locked (`G04 PASS`, `2026-11-28` via `UD02` & `UD03`)`
- **Source Inputs:** `03_Datasets/manifests/DS0002_files.csv` (`SHA256: AF70F95FF0A3E1FC6A2E11B7E51EBF6F5CCE72326E1BB215DCC90A5C91C78272`), `03_Datasets/manifests/DS0002_patients.csv` (`.gitignore`d restricted linkage log, `1,084` rows, `SHA256: 4D1DDEE52DA887BDF1781FABCE7743AB668F3F0CD3AAD4943F33C2A3AF95484E`), `03_Datasets/reports/step013_eda_metrics.json`
- **Governing Section:** `CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md` §4; `CANCER_RELAPSE_PROJECT_EXECUTION_BLUEPRINT.md` `STEP-013` / `G04`
- **Sensitivity:** Safe aggregate EDA card (`0` patient IDs, `0` individual clinical rows, `0` raw molecular values)
- **Reviewer:** Supervisor & DIU approval reported (`Dr. Md. Ali Hossain`, `Ms. Nazmun Nessa Moon`, `2026-11-28`, `G04 PASS`)

---

## 1. Provenance, Licensing & Checksum Lock

- **Canonical Source:** `cBioPortal Datahub` (`master`, `2026-11-28`) official `brca_tcga_pan_can_atlas_2018` release via Git LFS + raw GitHub ([public_cohort_terms.md](../licenses/public_cohort_terms.md)).
- **License & Governance:** `Broad GDAC TCGA` Open-Access (`OpenPublic_NoDUARequired`; DIU secondary-analysis exemption approved `2026-11-28` under **`UD03` / `DEC0003`**).
- **Restricted Storage:** `03_Datasets/raw/DS0002_brca_tcga_pancan_2018/` (`.gitignore`d, OS read-only `0o444`, zero WSI/FASTQ/BAM per `RF20`).

| File Name | Modality / Role | Exact Bytes | Size (MiB) |
|---|---|---:|---:|
| `data_clinical_patient.txt` | Clinical outcomes & staging (`1,084` rows) | `341,851` | `0.33` |
| `data_clinical_sample.txt` | Sample pathology & genomic instability scores (`1,084` rows) | `204,137` | `0.19` |
| `data_mrna_seq_v2_rsem_zscores_ref_diploid_samples.txt` | RSEM RNA-seq v2 diploid z-scores (`20,471 x 1,082` samples) | `167,911,461` | `160.13` |
| `data_cna.txt` | Discrete GISTIC CNA (`25,128 x 1,070` samples) | `60,303,945` | `57.51` |
| `LICENSE` | Broad GDAC TCGA open terms | `446` | `0.00` |
| `meta_study.txt` | cBioPortal study descriptor | `634` | `0.00` |
| **Total (`6` files)** | **External Multi-Omics Pair 1 Storage** | **`228,762,474`** | **`218.16`** |

---

## 2. Thesis-Plan Alignment (`Option A` / `Option C` External Multi-Omics Validation)

- **Fit Verdict:** **`Strong External Multi-Omics Transfer Pair — Requires Clinical Schema Harmonization & Shorter-Horizon Framing`** (`Option A` + `Option C`, `RQ1`, `RQ2`, `O4`, `O5`).
- **What Fits Directly:**
  1. Supplies the exact **same dual molecular modalities (`mRNA z-scores` + discrete GISTIC `CNA`)** as `DS0001` (`METABRIC`), sharing **`18,725` `mRNA` genes** and **`21,996` `CNA` genes** (`19,413` intra-cohort `mRNA ∩ CNA`).
  2. Includes **`PAM50 SUBTYPE`** (`981/1,084`, `9.50%` missing) and curated PanCancer survival endpoints **`PFS`**, **`DFS`**, **`DSS`**, and **`OS`**.
- **Honest Deviations / Harmonization Gaps vs `DS0001` (`METABRIC`):**
  1. **`100%` Missing Clinical `GRADE` (`1,084/1,084`)** and **absent `NPI`, continuous `TUMOR_SIZE` (mm), continuous positive lymph-node count, `IntClust 1–10`, and standalone clinical `ER/PR/HER2` IHC columns.** Cross-cohort clinical transfer (`METABRIC -> TCGA`) must therefore harmonize shared clinical abstractions (`Age + Stage/T/N + PAM50`) or run molecular-heavy / imputed-clinical ablation regimes cleanly separated in `UD04` / `UD16`.
  2. **`4x` Shorter Median Follow-Up:** Median **`PFS_MONTHS = 25.12`** mo (`IQR 14.09–51.37` mo) and **`DFS_MONTHS = 24.99`** mo vs `METABRIC` `RFS` median **`100.42` mo** (`102.07` mo in complete `1,975`), restricting external `TCGA` calibration horizon checks primarily to `24–36` / `60` months (rather than `120`-month late relapse!).
  3. **Cohort Heterogeneity Additions (`STEP-014` Exclusion Decision Required):** Contains **`12` `Male`** cases (`SEX = Male: 12`), **`19` `STAGE IV`** metastatic baseline cases (`100%` present inside `1,053` complete `PFS∩omics`), and **`6` neoadjuvant-treated** (`HISTORY_NEOADJUVANT_TRTYN = Yes`) cases.

---

## 3. Forensic Reconciliation (`Raw = Retained + Excluded`) & Linkage Graph

| Cohort Filtering Tier | Patient Count | Sample Count | Exact Difference & Cause |
|---|---:|---:|---|
| **1. Raw Clinical Table (`patient ∩ sample`)** | **`1,084`** | **`1,084`** | `1:1` ID match (`0` ID duplicates, `0` multi-sample IDs, `0` identical non-ID feature rows) |
| **2. Clinical ∩ `mRNA` (`1,082`) ∩ `CNA` (`1,070`)** | **`1,068`** | **`1,068`** | Excluded `16`: `2` lack both `mRNA` & `CNA` (`or 2 lack mRNA, 14 lack CNA`; `0` omics-only outside clinical) |
| **3. Valid Clinical `PFS (T > 0)`** | **`1,069`** | **`1,069`** | Excluded `15`: `2` missing `PFS_STATUS`/`PFS_MONTHS` + `13` with `PFS_MONTHS <= 0` |
| **4. Complete `PFS (T > 0) ∩ mRNA ∩ CNA`** | **`1,053`** | **`1,053`** | **`143` `1:PROGRESSION` (`13.58%`)** vs `910` censored (`incl. 19 Stage IV & 12 Male` requiring `STEP-014/UD04` policy) |
| **5. Strict `DFS (T > 0) ∩ mRNA ∩ CNA`** | **`916`** | **`916`** | **`930` valid clinical `DFS(T>0)`** (`142` missing `DFS_STATUS`, `1` extra missing `DFS_MONTHS`, `11` `<= 0`); **`84` `1:Recurred/Progressed`** across `941` non-missing |

---

## 4. Clinical Endpoints, Competing Mortality & Omics Matrix Hygiene

### 4.1 Multi-Endpoint Cross-Tab (`1,084` Patients)
- **`PFS` × `DSS`:** `83` `1:PROGRESSION` died with tumor (`1:DEAD WITH TUMOR`); `58` progressed while `0:ALIVE OR DEAD TUMOR FREE`; `4` progressed with missing `DSS`; `923` `0:CENSORED PFS` & `0:DSS`; `15` `0:CENSORED PFS` & missing `DSS`; `1` missing both.
- **`PFS` × `OS`:** **`59` `0:CENSORED PFS` patients died (`1:DECEASED OS`) without recorded progression** — parallel competing-mortality structure alongside `DS0001`, though `9` `0:DiseaseFree DFS` cases still logged `1:PROGRESSION` (`distant/other progression`).
- **`OS` & `DSS` Totals:** `OS` `100%` complete (`933` `0:LIVING`, `151` `1:DECEASED`; `13` `OS_MONTHS <= 0`; med `27.01` mo, `max 282.90`); `DSS` (`1,064` valid: `83` `1:DEAD WITH TUMOR`, `981` `0`, `20` missing).

### 4.2 Clinical Missingness & Staging Profile (`1,084` Rows, `56` Merged Columns, `0` Non-Numeric Artifacts)
- **`0%` Missing (`0`):** `AGE` (`26.0–90.0` yr, med `58.0`, IQR `49.0–67.0`), `SEX` (`Female: 1072, Male: 12`), `PATH_T_STAGE`, `PATH_N_STAGE`, `PATH_M_STAGE` (`M0: 895, MX: 162, M1: 21, CM0 (I+): 6`), `ONCOTREE_CODE` (`IDC: 780, ILC: 201, BRCNOS: 77, IMMC: 17, MBC: 8, BRCA: 1`), `SAMPLE_TYPE` (`Primary: 1084`), `OS_STATUS/OS_MONTHS`.
- **Moderate Missingness:** `AJCC_PATHOLOGIC_TUMOR_STAGE` (`0.46%` / `5`; plus `14` `STAGE X` & `19` `STAGE IV`), `PFS_STATUS/MONTHS` (`0.09%`/`0.18%`), `TMB_NONSYNONYMOUS` (`1.66%` / `18`, med `1.3`, `max 180.8333`), `ANEUPLOIDY_SCORE` (`3.97%` / `43`, med `11.0`), `MSI_SENSOR_SCORE` (`0.83%`), `MSI_SCORE_MANTIS` (`4.61%`), `RADIATION_THERAPY` (`9.32%` / `101`), `SUBTYPE` (`PAM50`, `9.50%` / `103`), `DFS_STATUS` (`13.10%` / `142`), `NEW_TUMOR_EVENT_AFTER_INITIAL_TREATMENT` (`18.36%` / `199` — **SEVERE LEAKAGE FIELD: never use as predictor!**).
- **`100%` Missing (`1,084`):** `GRADE`, `WEIGHT`.

### 4.3 Molecular Matrix Hygiene (`STEP-019` Preprocessing Alerts!)
- **`mRNA` (`20,471 x 1,082`):** **`20,430` unique genes**, **`41` duplicate/blank gene rows**; **`494,474` NaN cells (`2.2324%`)**; **`457` gene rows have `>50%` NaN**; **extreme z-score outliers up to `max = 38,010.1147` (`min = -5.208`)** due to near-zero diploid reference SDs! `STEP-019` MUST apply gene filtering / winsorization / cross-cohort gene normalization rather than feeding unclipped `38,010` z-scores directly into neural encoders!
- **`CNA` (`25,128 x 1,070`):** **`25,087` unique genes**, **`41` duplicate/blank rows**; **`0` NaN cells (`0.0%`)**; clean discrete levels `{-2: 81,714; -1: 6,088,065; 0: 14,773,669; 1: 5,531,103; 2: 412,409}`.
- **Mandatory Leakage Blacklist (`G05`):** Exclude `PATIENT_ID`, `SAMPLE_ID`, `OTHER_PATIENT_ID`, `DAYS_LAST_FOLLOWUP`, `NEW_TUMOR_EVENT_AFTER_INITIAL_TREATMENT`, `PERSON_NEOPLASM_CANCER_STATUS`, `PFS_*`, `DFS_*`, `DSS_*`, `OS_*`, `FORM_COMPLETION_DATE`, `IN_PANCANPATHWAYS_FREEZE`, and `RADIATION_THERAPY` (post-baseline per `UD04`).
