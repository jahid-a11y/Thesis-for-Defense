# Session Diary — `S07 / STEP-014` Clinical-Molecular Ontology & Leakage Firewall (`2026-11-28`)

- **TemplateID:** `T03` (`v1.0.0`)
- **Date:** `2026-11-28`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Stage / Step:** `S07 / STEP-014` -> Blocking Decision **`UD04`** (`DEC0004`) toward Gate `G05`

## 1. Actions Executed
1. **Classified `100%` of Raw Schema Across `DS0001–DS0003` ([ontology_builder.py](../../src/relapse_net/features/ontology_builder.py)):**
   - Generated [features.csv](../../04_Features_Endpoints/features.csv) (`125` entries `FEAT0001–FEAT0125` spanning `36` METABRIC + `56` TCGA-BRCA + `28` SCAN-B clinical/metadata cols + `5` omics matrices) and [leakage_firewall.csv](../../04_Features_Endpoints/leakage_firewall.csv).
   - Verified **`Regime A` asymmetry (`D_mol >> D_clin`)**: `11` baseline clinical (`DS0001`) vs `42,926` raw unique / `18,136` overlapping `mRNA+CNA` genes (`>1,600x`), formally mitigating `RISK02`.
2. **Implemented Programmatic Leakage Guard & Modality Isolation ([leakage_firewall.py](../../src/relapse_net/features/leakage_firewall.py)):**
   - Hard-blocks outcomes (`RFS_*`, `OS_*`, `VITAL_STATUS`, `PFS_*`, `DFS_*`, `DSS_*`, `overall survival *`), post-baseline leaks (`DAYS_LAST_FOLLOWUP`, `NEW_TUMOR_EVENT_AFTER_INITIAL_TREATMENT`, `PERSON_NEOPLASM_CANCER_STATUS`), identifiers/sites (`COHORT`, `PATIENT_ID`, `FORM_COMPLETION_DATE`, `TISSUE_SOURCE_SITE*`, `PLATFORM`, `instrument model`), circular RNA-seq derived classifiers (`SCAN-B *_prediction_mgc/*_sgc`), constants/empty columns (`TCGA GRADE` `100%` missing), and exact redundant aliases (`DAYS_TO_BIRTH`, `CANCER_TYPE_DETAILED`).
   - Enforces treatment-confounding quarantine (`CHEMOTHERAPY`, `HORMONE_THERAPY`, `RADIO_THERAPY`, `BREAST_SURGERY`, `RADIATION_THERAPY`, `HISTORY_NEOADJUVANT_TRTYN`, `endocrine treated`, `chemo treated` blocked in primary `X`, opt-in flag for sensitivity).
   - Enforces disjointness between `Modality A` (Clinical) and `Modality B` (Molecular).
3. **Authored Reference & `UD04` Decision Memo:** Created [biological_reference.md](../../04_Features_Endpoints/biological_reference.md), [DEC0004.md](../decision_log/DEC0004.md), and unit tests ([test_leakage_firewall.py](../../tests/test_leakage_firewall.py)).

## 2. Human Sign-Off Required & Next Step (`STEP-015 / G05`)
- Ratify **`UD04`** (`DEC0004`: baseline exclusion + sensitivity arm for adjuvant/neoadjuvant treatment covariates; `DS0002` `Male`/`Stage IV` eligibility rules) alongside **`STEP-015` (`UD05`: `endpoint_spec.md` & `G05`)**.
