# Systematic Literature Search, Screening & Citation-Audit Protocol (`STEP-004`)

- **TemplateID:** `T04` (Protocol Specification `v1.0.0`)
- **Owner:** Jahidul Islam (`232-15-258`)
- **Governing Authority:** [OS §3](../../CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-03)
- **Status:** Active Execution Protocol (`G01–G02 PASS`)
- **Blocking Gate:** Feeds `G03` (`STEP-009`)

---

## 1. Objectives & Falsifiability Mandate

This protocol governs systematic discovery and appraisal of prior work to rigorously test all five Report Gap hypotheses (`RG1–RG5`), Proposal gaps (`PG1–PG5`), and `RQ1–RQ3`. Consistent with `OS §3.3`, searches actively target **both supportive studies and direct competing baselines** (e.g., tabular transformers, gated multimodal networks, `MultiSurv`, `SurvSHAP(t)`, `Cox-PH`, `RSF`, `XGBoost`) capable of narrowing or refuting novelty claims.

---

## 2. Databases & Exact Core Queries

| Database / Index | Access Mode | Role in Systematic Search |
|---|---|---|
| **PubMed / MEDLINE** | Open public API / web | Clinical breast oncology, METABRIC relapse/survival, clinical biomarkers |
| **IEEE Xplore** | Institutional / Metadata + Crossref | Multimodal deep learning, co-attention/gated fusion, `TCBB`/`ICCV` architectures |
| **Scopus / Web of Science** | Institutional (log availability limits if restricted) | Interdisciplinary citation indexing |
| **Google Scholar / Semantic Scholar** | Open web | Forward/backward citation chasing of `METABRIC`, `DeepSurv`, `DeepHit`, `SurvSHAP(t)`, `Kayıkçı 2023` |
| **Crossref REST API** | Open public metadata API | Authoritative DOI, author, journal, volume/page, and year verification (`UD19`) |

### Search Strings (Adaptable per Database Syntax)

- **Query S1 — Direct METABRIC Multimodal Relapse/Survival (Primary Comparators):**
  ```text
  ("METABRIC" OR "breast cancer" OR "breast carcinoma")
  AND ("relapse" OR "recurrence" OR "relapse-free survival" OR "disease-free survival" OR "survival prediction")
  AND ("multimodal" OR "multi-modal" OR "clinical and molecular" OR "clinical and genomic" OR "tabular")
  AND ("deep learning" OR "attention" OR "gated" OR "transformer" OR "DeepSurv" OR "DeepHit")
  ```
- **Query S2 — Modality Imbalance, Missingness & Tabular Fusion:**
  ```text
  ("multimodal" OR "multi-modal") AND ("modality imbalance" OR "modality dominance" OR "gated fusion" OR "cross-attention" OR "co-attention" OR "missing modality") AND ("survival" OR "clinical" OR "genomic" OR "tabular")
  ```
- **Query S3 — Survival Explainability (`XAI`) & Faithfulness:**
  ```text
  ("SurvSHAP" OR "SHAP" OR "attention attribution") AND ("survival analysis" OR "Cox" OR "DeepSurv" OR "DeepHit" OR "METABRIC") AND ("faithfulness" OR "stability" OR "breast cancer")
  ```

### Google Scholar Ready-to-Run Queries (Short Boolean Syntax)

Google Scholar enforces query length limits and handles compact boolean clauses more reliably than deep nested strings. Use these six queries (default `2018–2026`, plus seminal `2012–2016` METABRIC cohort citations):

1. **`GS-Q1` (Core METABRIC Multimodal Relapse & Survival):**
   ```text
   "METABRIC" ("relapse" OR "recurrence" OR "survival") ("multimodal" OR "clinical and molecular" OR "clinical and genomic") "deep learning"
   ```
2. **`GS-Q2` (Cross-Attention, Gated Fusion & Tabular Transformers):**
   ```text
   ("METABRIC" OR "breast cancer") ("cross-attention" OR "co-attention" OR "gated fusion" OR "tabular transformer") ("survival" OR "relapse")
   ```
3. **`GS-Q3` (DeepSurv, DeepHit & Survival Calibration Benchmarks):**
   ```text
   "METABRIC" ("DeepSurv" OR "DeepHit" OR "Random Survival Forest" OR "Cox-PH") ("C-index" OR "Brier score") ("relapse" OR "survival")
   ```
4. **`GS-Q4` (Modality Imbalance / Dominance & Missing Modalities):**
   ```text
   "multimodal" ("modality imbalance" OR "modality dominance" OR "missing modality") ("survival" OR "clinical" OR "genomic") "attention"
   ```
5. **`GS-Q5` (Survival XAI, SurvSHAP & Biomarker Alignment):**
   ```text
   ("SurvSHAP" OR "SHAP") ("survival" OR "relapse") ("METABRIC" OR "breast cancer") ("PAM50" OR "IntClust" OR "faithfulness")
   ```
6. **`GS-Q6` (Classical ML Comparators, Calibration & Leakage Checks):**
   ```text
   "METABRIC" ("XGBoost" OR "Random Forest" OR "Cox") ("relapse" OR "recurrence") ("calibration" OR "leakage" OR "censoring")
   ```

> **Google Scholar Search Tip:** Also click **"Cited by"** on `Katzman 2018 (DeepSurv)`, `Vale-Silva 2021 (MultiSurv)`, `Arya & Saha 2021`, `Kayikci 2023`, and `Krzyzinski 2023 (SurvSHAP(t))` to catch the newest 2024–2026 Q1 papers that use different keyword phrasing.

---

## 3. Eligibility & Relevance Tiering Rules (`STEP-006`)

### Inclusion Criteria
- Peer-reviewed journal articles, major conference proceedings (`ICCV`, `AAAI`, `NeurIPS`, `PSB`), or verified recent preprints (clearly linked to published versions if available) addressing:
  - Breast cancer relapse/recurrence or survival modeling on **METABRIC** or directly comparable clinical-molecular cohorts; **OR**
  - Foundational multimodal attention/gating, right-censored survival loss (`DeepSurv`, `DeepHit`, `MultiSurv`), or survival XAI (`SHAP`/`SurvSHAP(t)`) architectures directly informing `O2–O6`.

### Relevance Tier Classification (Mandatory Separation)
1. **Tier A — Direct Tabular Clinical-Molecular METABRIC Comparators:** Uses tabular clinical + molecular features on METABRIC (strictly matching `RF20`).
2. **Tier B — Methodological Survival / Tabular-Attention / XAI Seeds:** Foundational survival losses (`DeepSurv`, `DeepHit`), tabular tokenizers (`FT-Transformer`), or survival XAI (`SurvSHAP(t)`).
3. **Tier C — Contextual Multi-Omics / WSI / Pan-Cancer Studies:** Integrates WSIs (`MCAT`, `PORPOISE`, `PAGE-Net`, `Wulczyn`) or pan-cancer TCGA omics (`SALMON`, `Cheerla`, `Cox-nnet`, `MultiSurv`). **Never ranked numerically head-to-head against tabular-only METABRIC RFS without explicit modality/endpoint caveats.**

### Standardized Exclusion Codes
- `E1_DuplicateOrSupersededVersion` (preprint linked to journal version)
- `E2_NonCancerOrUnrelatedImagingOnly` (imaging-only / non-oncology with zero tabular/survival method contribution)
- `E3_NoPrognosticOrMethodologicalOutcome`
- `E4_FullTextInaccessible` (logged transparently; never summarized from abstract alone)

---

## 4. Quality Appraisal & Leakage Checklist (`STEP-007`)

For every full-text Tier A/B study extracted under `T05`, record verbatim (or mark `not reported`):
1. Exact Cohort (`METABRIC` / `TCGA-BRCA` / etc.) & Sample Size $N$ (`1,980` vs. `2,509` vs. duplicated `15,054`?).
2. Endpoint (`RFS` vs. `OS` vs. `DSS` vs. binary relapse) & Censoring handling.
3. Predictor Modalities & Leakage Firewall (did the study exclude survival durations and outcome proxies?).
4. Split & Preprocessing Isolation (patient-grouped vs. random split; train-only imputation/SMOTE vs. pre-split leakage!).
5. Metrics Reported (`Harrell's C`, `Uno's C`, `IBS`, `Brier(t)`, `AUC(t)`, `P/R/F1`, Calibration?).
6. XAI Faithfulness / Seed Stability checks & Public Code availability.

---

## 5. Seed Bibliography `[1]–[16]` Forensic Verification Mandate (`UD19`, `STEP-005`)

All 16 references listed in `Title Defense Evaluation Report.pdf` (pp. 8–9) are quarantined in `02_Literature/citation_audit.csv` until verified directly against **Crossref REST API / PubMed / Publisher landing pages** for: exact authors, exact title, exact journal/proceedings, year, volume/issue/article, exact DOI resolution, and exact alignment with in-text claims (pp. 3–5). Any corrupted or mismatched entry (`RF21`) must be split, corrected, or replaced transparently before entering `02_Literature/references.bib`.
