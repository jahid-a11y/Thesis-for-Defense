# Clinical-Molecular Feature Ontology & Biological Reference (`STEP-014`, `UD04`)

- **Date:** `2026-11-28`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Stage / Gate:** `S07 / STEP-014` -> Feeds `FEATREL0001` (`STEP-018`, `G06`) and **`UD04` (`DEC0004`)**
- **Governing Sections:** `CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md` §4.2, §6.1; `CANCER_RELAPSE_PROJECT_EXECUTION_BLUEPRINT.md` `STEP-014`
- **Authoritative Registries:** [features.csv](./features.csv) (`125` entries covering 100% of `DS0001–DS0003` columns + 5 omics matrices), [leakage_firewall.csv](./leakage_firewall.csv), [leakage_firewall.py](../src/relapse_net/features/leakage_firewall.py)

---

## 1. Dimensionality Verification (`RQ2` `Regime A` Confirmed; `RISK02` Mitigated)

Following **`G04 PASS` (`UD02`)**, `Regime A` asymmetry (`D_mol >> D_clin`) is established rigorously without outcome-supervised filtering:

| Cohort | Allowed Clinical (`Modality A`) Features | Allowed Structured Molecular Markers (`Modality B`) | High-Dim Omics (`Modality B`) | Ratio `D_mol / D_clin` |
|---|---|---|---|---|
| **`DS0001` (`METABRIC`, Primary)** | **`11`** baseline clinical (`AGE_AT_DIAGNOSIS`, `TUMOR_SIZE`, `LYMPH_NODES_EXAMINED_POSITIVE`, `NPI`, `GRADE`, `TUMOR_STAGE`, `CELLULARITY`, `INFERRED_MENOPAUSAL_STATE`, `LATERALITY`, `HISTOLOGICAL_SUBTYPE`, `ONCOTREE_CODE`) | **`9`** (`ER_STATUS`, `ER_IHC` [typo norm], `PR_STATUS`, `HER2_STATUS`, `HER2_SNP6`, `THREEGENE`, `CLAUDIN_SUBTYPE`, `INTCLUST`, `TMB_NONSYNONYMOUS`) | `20,384` `mRNA` + `22,542` `CNA` (`42,926` raw unique; `18,136` dual-omics overlap) | **`~3,900x`** (`> 1,600x` even on gene intersection) |
| **`DS0002` (`TCGA-BRCA`, External 1)** | **`7`** harmonizable/clinical (`AGE`, `AJCC_PATHOLOGIC_TUMOR_STAGE`, `PATH_T_STAGE`, `PATH_N_STAGE`, `PATH_M_STAGE`, `ONCOTREE_CODE`, `ICD_10`, plus audit flags `PRIOR_DX`, `ICD_O_3_HISTOLOGY`) | **`6`** (`SUBTYPE` [`PAM50`], `TMB_NONSYNONYMOUS`, `ANEUPLOIDY_SCORE`, `TBL_SCORE`, `MSI_SCORE_MANTIS`, `MSI_SENSOR_SCORE`) | `20,430` `mRNA` + `25,087` `CNA` (`18,725` mRNA & `21,996` CNA shared w/ `DS0001`) | **`> 5,000x`** |
| **`DS0003` (`SCAN-B`, External 2)** | **`5`** primary clinical (`age at diagnosis`, `tumor size`, `lymph node group`, `lymph node status` [collinear audit], `nhg` -> `NPI` computable) | **`5`** (`er status`, `pgr status`, `her2 status`, `ki67 status`, `pam50 subtype`) | `30,865` `RNA-seq` only (`18,505` shared mRNA w/ `DS0001`; `17,908` 3-way) | **`> 3,700x`** (zero `CNA` -> `RG5` block dropout) |

**Conclusion:** `RQ2` tests true cross-modal representation balancing against high-dimensional omics dominance (`GAP0001`) while treating `Subtype-only` (`PAM50/IntClust`) as an explicit ablation tier (`O2/O3`).

---

## 2. Target, Outcome & Post-Baseline Leakage Firewall (`RF06`, `GAP0010`)

Every predictor tensor passes programmatic verification via [leakage_firewall.py](../src/relapse_net/features/leakage_firewall.py):
1. **Targets & Durations (`HARD_BLOCKED_TARGET`):** `RFS_MONTHS`, `RFS_STATUS`, `OS_MONTHS`, `OS_STATUS`, `VITAL_STATUS`, `PFS_*`, `DFS_*`, `DSS_*`, `overall survival days`, `overall survival event`, and Proposal verbatim aliases (`Relapse Free Status (Months)`, `Patient's Vital Status`).
2. **Post-Baseline Follow-Up Proxies (`HARD_BLOCKED_POST_BASELINE_PROXY`):** TCGA `DAYS_LAST_FOLLOWUP`, `NEW_TUMOR_EVENT_AFTER_INITIAL_TREATMENT`, `PERSON_NEOPLASM_CANCER_STATUS`.
3. **Identifiers, Batch Sites & Sequencing Platforms (`HARD_BLOCKED_IDENTIFIER_OR_ADMIN`):** `PATIENT_ID`, `SAMPLE_ID`, `OTHER_PATIENT_ID`, `COHORT` (METABRIC collection wave / Pereira `529`-block correlate), `FORM_COMPLETION_DATE`, `TISSUE_SOURCE_SITE*`, `GEO_GSM`, `SAMPLE_TITLE` (`*repl`), `scan-b external id`, `PLATFORM`, `instrument model`, `IN_PANCANPATHWAYS_FREEZE`.
4. **Circular RNA-Seq Derived Classifiers (`HARD_BLOCKED_DERIVED_CIRCULAR`):** All `9` `SCAN-B` `*_prediction_mgc` and `*_prediction_sgc` columns (`derived from RNA-seq counts`).
5. **Constant / 100%-Missing / Exact Redundants (`HARD_BLOCKED_CONSTANT_OR_EMPTY` / `REDUNDANT_ALIAS`):** `DS0001` `SEX`/`CANCER_TYPE`/`SAMPLE_TYPE`; `DS0002` `GRADE`/`WEIGHT` (`100%` missing), `DAYS_TO_BIRTH` (`exact negative of AGE`), `CANCER_TYPE_DETAILED` / `TUMOR_TYPE` (redundant w/ `ONCOTREE_CODE`), `ICD_O_3_SITE` (duplicates `ICD_10`).

---

## 3. Treatment-Confounding & Clinical Biological Reference (`UD04`)

1. **Adjuvant / Surgical / Neoadjuvant Policy (`CONDITIONAL_TREATMENT_CONFOUNDER`):**
   - `DS0001`: `CHEMOTHERAPY`, `HORMONE_THERAPY`, `RADIO_THERAPY`, `BREAST_SURGERY` (**note:** the 3 systemic/RT columns are simultaneously missing in all `529` Pereira WES-only rows, acting as a hidden cohort-missingness proxy alongside confounding-by-indication!).
   - `DS0002`: `RADIATION_THERAPY`, `HISTORY_NEOADJUVANT_TRTYN` (`6 Yes` cases where preoperative therapy alters baseline tumor transcriptome!).
   - `DS0003`: `endocrine treated`, `chemo treated`.
   - **Recommended Policy (`DEC0004`):** **`Primary_Exclude_Treatment`** (`baseline diagnostic & surgical pathology/omics only`), paired with an explicit **`Sensitivity_With_Baseline_Treatment`** ablation arm and neoadjuvant exclusion sensitivity (`DS0002` `n=6`).
2. **Known Composite & Collinearity Structures (`STEP-016` & `RISK05`):**
   - **`NPI` Deterministic Equation:** $\text{NPI} = 0.2 \times \text{Tumor\_Size(cm)} + \text{LN\_Stage}\,(1/2/3) + \text{Grade}\,(1/2/3)$. Retaining `NPI` alongside its 3 components creates exact collinearity requiring grouped/interventional `SHAP` caveats (`RQ3`, `RISK05`).
   - **Pathology & ER Concordance:** `ER_IHC` (`contains "Positve": 1,817` typo) must normalize cleanly and cross-check against `ER_STATUS`, `THREEGENE`, `CLAUDIN_SUBTYPE` (`Basal` vs `LumA/B`), and `INTCLUST` (`4ER+` vs `4ER-`) in `STEP-016`.
3. **Biological Drivers Expected in Honest `RQ3` Explanations (Predictive Association Only — Zero Causality):**
   - High-risk nodal burden (`LYMPH_NODES_EXAMINED_POSITIVE`), tumor diameter, `NPI`, `GRADE` `3`, hormone-receptor negativity (`ER-/PR-`), `HER2+`, and aggressive molecular groups (`Basal`/`HER2`/`IntClust 5` [`ERBB2`], `IntClust 10` [`TP53/Basal`], `IntClust 2` [`11q13/14` amp]) over `<=60` vs `>60` month horizons (`ER+ Luminal` late recurrence dynamics).
