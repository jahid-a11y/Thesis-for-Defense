# Biological Coherence, Coding Harmony & Modality Dimensionality QA (`STEP-016`)

- **TemplateID:** `T10` (`v1.0.0`)
- **Entity / Stage:** `S08 / STEP-016` -> Feeds `FEATREL0001` (`STEP-018`, `G06`)
- **Date:** `2026-11-28`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Governing Section:** `CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md` §4.4, §6.1 (`zero outcome peeking`)
- **Implementation Module & Tests:** [feature_harmony.py](../../src/relapse_net/features/feature_harmony.py), [test_feature_harmony.py](../../tests/test_feature_harmony.py)

---

## 1. Critical Finding — Mixed Unit Scaling Inside Raw `DS0001` `METABRIC` `NPI`

Auditing **`2,040`** complete METABRIC records (`NPI`, `TUMOR_SIZE`, `LYMPH_NODES_EXAMINED_POSITIVE`, `GRADE`) against textbook Nottingham Prognostic Index ($\text{NPI} = 0.2 \times \text{Size}_{\text{cm}} + \text{LN}_{1..3} + \text{Grade}_{1..3}$) uncovered a genuine **10× internal scaling heterogeneity** inside cBioPortal `brca_metabric`'s raw `NPI` column:

| `NPI` Arithmetic Formula Tested (`n = 2,040`) | Exact Match (`\|diff\| <= 0.011`) | Share | Clinical / Harmonization Impact |
|---|---:|---:|---|
| **`0.002 * Size(mm) + LN_stage + Grade`** (`cBioPortal 0.02 * cm` scaling) | **`1,833`** | **`89.85%`** | e.g., `22 mm, 10 LN, Gr 3 -> 3 + 3 + 0.044 = 6.044` |
| **`0.02 * Size(mm) + LN_stage + Grade`** (`textbook 0.2 * cm` scaling) | **`161`** | **`7.89%`** | Standard textbook cohort subset inside the same `NPI` column |
| **Other `NPI` discrepancy** | `46` | `2.25%` | Differing clinical nodal/grade coding vs raw path nodes |

- **Mandatory Engineering Resolution (`STEP-019` & `STEP-016` Harmony Rule):**
  - Never transfer raw `DS0001 NPI` (`0.02*cm`-dominated) directly onto textbook-computed `DS0003 SCAN-B NPI` (`0.2*cm`)!
  - Define deterministic **`compute_canonical_npi()`** (`0.2 * Size_cm + LN_score + Grade`) identically across **`DS0001` (`METABRIC`)** and **`DS0003` (`SCAN-B`)**, while keeping raw `NPI` flagged explicitly (`Allowed_Predictor_CollinearFlag`) for single-cohort sensitivity & grouped `SHAP` (`RISK05`).

---

## 2. Receptor, Subtype & Pathology Concordance (`Zero Outcome Peeking`)

1. **`DS0001` (`METABRIC`, `2,509` Rows):**
   - **`ER_STATUS` vs `ER_IHC` (after deterministic `"Positve" -> "Positive"` normalization on `1,817` rows):** Out of **`2,426`** mutually non-missing records, **`2,298` (`94.7%`) match cleanly** (`1,744` both `+`, `554` both `-`, `128` assay discordances).
   - **`HER2_STATUS` vs `HER2_SNP6`:** **`244 / 247` (`98.8%`) `HER2+`** show `SNP6 GAIN` (`3` `NEUTRAL`); `1,433` `HER2-` are `NEUTRAL` + `101` `LOSS` + `194` `GAIN`.
   - **`PAM50` (`CLAUDIN_SUBTYPE`) vs `ER_STATUS`:** **`LumA` = `696/700` (`99.4%`) ER+**, **`LumB` = `475/475` (`100.0%`) ER+**, **`Basal` = `180/209` (`86.1%`) ER-**, matching biological hallmarks (`not` synthetic noise).
   - **`INTCLUST` vs `ER_STATUS`:** **`4ER+` = `230/260` (`88.5%`) ER+**, **`4ER-` = `75/83` (`90.4%`) ER-**, **`IntClust 10` = `201/226` (`88.9%`) ER-**.
   - **Range Bounds:** `0` invalid ages (`<18` or `>105`), `0` `TUMOR_SIZE <= 0`, `0` negative node counts.
2. **`DS0002` (`TCGA-BRCA`, `1,084` Rows):**
   - **`AGE` vs `DAYS_TO_BIRTH` Coherence:** **`0`** discrepancies across `1,069` non-missing pairs (`abs(AGE + DAYS_TO_BIRTH/365.25) <= 1.1` yr).
   - **`PAM50` vs `ANEUPLOIDY_SCORE` (Median Chromosomal Instability):** `BRCA_Her2 = 16.0` (`n=77`), `BRCA_LumB = 16.0` (`n=195`), `BRCA_Basal = 15.0` (`n=163`), vs. `BRCA_LumA = 7.0` (`n=492`), `BRCA_Normal = 4.5` (`n=30`) — clean canonical biology.
   - **Range Bounds:** `0` invalid ages (`<18` or `>105`).
3. **`DS0003` (`SCAN-B`, `3,273` Deduplicated Unique Patients):**
   - **`lymph node status` vs `lymph node group` Hierarchy:** **`0` discordances** (`1,942 NodeNegative + 71 SubMicroMet -> NodeNegative`; `869 1to3 + 298 4toX -> NodePositive`; `93 NA`). Confirms `SubMicroMet` maps to **`LN Stage Score = 1`** in `scanb_ln_group_to_npi_stage()`.
   - **`er status` vs `pam50 subtype`:** `LumA` **`1,633 / 1,642` (`99.5%`)** `ER+`, `LumB` **`727 / 728` (`99.9%`)** `ER+`, `Basal` `148 / 228` (`64.9%`) `ER-`.
   - **Quarantined Outlier Ledger (`BoundsFlags`):** **`5` patients** in `DS0003` carry **`tumor size == 0.0` mm** (`compute_canonical_npi()` & `STEP-019` quarantine `size <= 0 -> NaN + is_missing_tumor_size` flag rather than computing invalid zero-size `NPI`). `0` out-of-range ages.

---

## 3. Reversible Deterministic String & Unit Harmonization Rules

| Domain | Cohort Source Values | Canonical Output (`feature_harmony.py`) | Fit-Isolated? |
|---|---|---|---|
| **Missing Sentinels** | `""`, `"NA"`, `"?"`, `"null"`, `"[Not Available]"` | `None` / `NaN` (preserved as `<MISSING>` token in `STEP-019`) | Yes (per-cell) |
| **`ER_IHC` / Biomarkers** | `"Positve"` (`1,817`), `"Positive"`, `"1"`, `"Negative"`, `"0"` | `"Positive"` / `"Negative"` | Yes (per-cell) |
| **`PAM50` Intrinsic Subtype** | `"BRCA_LumA"`, `"LumA"`, ..., `"claudin-low"`, `"NC"` | `"LumA"`, `"LumB"`, `"Her2"`, `"Basal"`, `"Normal"`, `"claudin-low"`, `"NC"` | Yes (per-cell) |
| **Histologic Grade** | `METABRIC` `"1"/"2"/"3"`, `SCAN-B` `"G1"/"G2"/"G3"` | Integer `{1, 2, 3}` | Yes (per-cell) |
| **LN Burden (`NPI` Score)** | `METABRIC` count `{0, 1..3, >=4}`, `SCAN-B` `NodeNegative/SubMicroMet`, `1to3`, `4toX` | Integer `{1, 2, 3}` | Yes (per-cell) |

---

## 4. Verified Cross-Cohort Modality Dimensionality Summary (`RQ2`)

- **`DS0001` (`METABRIC`):** **`11` Clinical** (`Modality A`, excluding `4` treatments + constant `SEX`/`CANCER_TYPE`/`SAMPLE_TYPE` + collinear `CANCER_TYPE_DETAILED`) vs **`9` Structured Molecular + `20,384` mRNA + `22,542` CNA** (`Modality B`: `42,926` raw unique omics, `18,136` dual overlap) -> **`D_mol >> D_clin` (`>1,600x`)** confirmed.
- **`DS0002` (`TCGA`):** **`7` Clinical** (+ `2` audit flags) vs **`6` Structured Molecular + `20,430` mRNA (`18,725` shared w/ `DS0001`) + `25,087` CNA (`21,996` shared w/ `DS0001`)**.
- **`DS0003` (`SCAN-B`):** **`5` Clinical** (`age`, `size`, `ln_group`, `ln_status` audit, `nhg` -> `canonical NPI`) vs **`5` Structured Molecular + `30,865` RNA-seq (`18,505` shared w/ `DS0001`, `17,908` 3-cohort shared; zero `CNA`)**.
