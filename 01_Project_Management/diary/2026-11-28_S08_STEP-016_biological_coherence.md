# Session Diary — `S08 / STEP-016` Biological Coherence, Harmony & NPI Unit Discovery (`2026-11-28`)

- **TemplateID:** `T03` (`v1.0.0`)
- **Date:** `2026-11-28`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Stage / Step:** `S08 / STEP-016` -> Feeds `STEP-017–018` (`FEATREL0001`, `G06`)

## 1. Key Forensic Discoveries (`Zero Outcome Peeking`)
1. **Caught Mixed-Unit Scaling Inside Raw `DS0001` `METABRIC` `NPI` (`n = 2,040`):**
   - `1,833` (`89.85%`) rows use `0.002 * Tumor_Size_mm + LN_stage + Grade` (`0.02 * cm` — off by 10× on size!).
   - `161` (`7.89%`) rows use textbook `0.02 * Tumor_Size_mm + LN_stage + Grade` (`0.2 * cm`).
   - `46` (`2.25%`) have other upstream coding differences.
   - Resolved cleanly by defining deterministic `compute_canonical_npi()` (`0.2 * Size_cm + LN + Grade`) identically across `METABRIC` & `SCAN-B`.
2. **Receptor, `PAM50` & Genomic Concordance Verified:**
   - `DS0001 ER_STATUS x normalized ER_IHC ("Positve"->"Positive")`: `2,298 / 2,426` (`94.7%`); `LumA` `99.4%` ER+, `LumB` `100%` ER+, `Basal` `86.1%` ER-; `HER2+` `98.8%` `SNP6 GAIN`; `0` age/size/LN bound errors.
   - `DS0002 TCGA`: `0` `AGE` vs `DAYS_TO_BIRTH` inconsistencies (`1,069` pairs); `BRCA_Her2/LumB/Basal` median `ANEUPLOIDY_SCORE` (`16.0/16.0/15.0`) strongly exceeds `LumA` (`7.0`) and `Normal` (`4.5`).
   - `DS0003 SCAN-B` (`3,273` deduped): `0` `lymph node status` vs `group` hierarchy conflicts (`71 SubMicroMet` map cleanly to `NodeNegative` / `LN=1`); `LumA` `99.5%` ER+, `LumB` `99.9%` ER+; quarantined **`5` `tumor size == 0.0` mm** outliers.

## 2. Implementation & Tests Created
- [feature_harmony.py](../../src/relapse_net/features/feature_harmony.py), [test_feature_harmony.py](../../tests/test_feature_harmony.py), [biological_coherence_qa.md](../../04_Features_Endpoints/reviews/biological_coherence_qa.md).

## 3. Next Step (`STEP-017`)
- Run **`STEP-017`**: Reverse Kaplan-Meier censoring distribution audit, competing-event rates (`RFS` vs `OS`), & `endpoint_audit.md` -> **`STEP-018` (`FEATREL0001`, `G06`)**.
