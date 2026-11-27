# CANCER RELAPSE RESEARCH OPERATING SYSTEM

## Cover page

**Approved research title (Proposal Approval Form, p. 1):** A Multi Modal Deep Learning Approach for Predicting Cancer Relapse: Integrating Heterogenous clinical and Molecular features.

**Approved research title (Title Defense Evaluation Report, p. 1):** A Multi Modal Deep Learning Approach for Predicting Cancer Relapse: Integrating Heterogenous Clinical and Molecular features.

**Orthographic variant in Evaluation Report (p. 2, CO2):** A Multimodal Deep Learning Approach for Predicting Cancer Relapse: Integrating Heterogeneous Clinical and Molecular Features.

| Field | Value |
|---|---|
| Document | `CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md` |
| Type | Project-specific Q1-grade research governance and operational handbook |
| Version / date | v1.0.0 / 2026-11-27 |
| Status | Complete planning document; proposed operating policies awaiting human ratification; research execution NOT VERIFIED; all gates G01–G17 NOT ASSESSED |
| Institution | Daffodil International University, Department of Computer Science and Engineering |
| Course / phase | CSE499 — FYDP (Title Defense / Title Phase Evaluation); Reporting period: Summer-2026 |
| Source dates | Proposal Approval Form: `16.08.2026` (signed `16.08.26`); Title Defense Evaluation Report: `16.08.2026` (signed `16.08.26`) |
| Researcher | Jahidul Islam, ID `232-15-258` |
| Supervisor | Dr. Md. Ali Hossain, Associate Professor |
| Co-supervisor | Ms. Nazmun Nessa Moon, Professor (listed on Title Defense Evaluation Report, p. 1) |
| Operational owner | Jahidul Islam (lead researcher); clinical/oncology advisor, method reviewer, and task-specific reviewers remain to be assigned at STEP-001 |
| Primary scientific authorities | [Proposal approval Form.pdf](./00_Source_Documents/Proposal%20approval%20Form.pdf) (6 pages) and [Title Defense Evaluation Report.pdf](./00_Source_Documents/Title%20Defense%20Evaluation%20Report.pdf) (10 pages); see [Appendix F](#source-status) for SHA-256 hashes and inter-document reconciliation |
| Execution companion | [CANCER_RELAPSE_PROJECT_EXECUTION_BLUEPRINT.md](./CANCER_RELAPSE_PROJECT_EXECUTION_BLUEPRINT.md) |
| Intended output | Reproducible multimodal deep survival/relapse prediction framework integrating tabular clinical covariates and molecular biomarkers from METABRIC via dual-branch embeddings, cross-modal attention + gated fusion, survival-aware loss (DeepSurv/DeepHit), SHAP/attention XAI, and a research prognostic prototype; secondary research decision-support prototype only, NOT validated clinical diagnosis or treatment recommendation |

The signed certificates on the Proposal Approval Form (p. 1) and Title Defense Evaluation Report (p. 1) establish institutional approval of the CSE499 Title Phase topic. They do **not** constitute verification of the `15,054`-record dataset provenance claim, verification of the seed bibliography `[1]–[16]`, approval of an ethics/data-use waiver, validation of clinical utility, or adoption of the operational policies proposed below.

## Version history

| Version | Date | Change | Approval state |
|---|---|---|---|
| v1.0.0 | 2026-11-27 | Initial source-grounded Q1 research operating system reconciled across both supplied Title Defense PDFs (`Proposal approval Form.pdf` and `Title Defense Evaluation Report.pdf`), aligned to a 16-stage, 49-step execution blueprint | Proposed; human ratification pending; all gates G01–G17 NOT ASSESSED |

Record subsequent changes with author, reason, affected decisions (`UD`/`DEC`), affected steps, and approval evidence. A title, cohort, endpoint, or scope change requires formal supervisor review; a typographical correction must never silently alter scientific commitments or reconcile incompatible metrics retroactively.

## Table of contents

1. [Executive summary](#executive-summary)
2. [1. Project constitution and source authority](#os-01)
3. [2. Repository architecture and folder contracts](#os-02)
4. [3. Literature, citation forensics, and research-question workflow](#os-03)
5. [4. Dataset provenance, anti-leakage, preprocessing, and split operating system](#os-04)
6. [5. Multimodal survival modeling and experiment operating system](#os-05)
7. [6. Feature-modality governance, survival endpoint integrity, and XAI quality assurance](#os-06)
8. [7. Survival, classification, calibration, and statistical evaluation protocol](#os-07)
9. [8. Research prognostic prototype, TRIPOD+AI alignment, and reproducibility](#os-08)
10. [9. Writing, Q1 manuscript preparation, and submission operating system](#os-09)
11. [10. Version control, two-phase environment, and artifact storage](#os-10)
12. [11. Roles, clinical boundaries, and human decisions](#os-11)
13. [12. Daily research operations and risk governance](#os-12)
14. [13. Quality gates and completion criteria](#os-13)
15. [14. Template library](#os-14)
16. [Appendix A. Canonical definitions](#appendix-a)
17. [Appendix B. Registry catalog and schemas](#appendix-b)
18. [Appendix C. Stage map and dependency chain](#appendix-c)
19. [Appendix D. Glossary](#appendix-d)
20. [Appendix E. Acronyms](#appendix-e)
21. [Appendix F. Source coverage, inter-document audit, and self-review](#appendix-f)

<a id="executive-summary"></a>
## Executive summary

This handbook governs the complete scientific lifecycle of the breast cancer relapse prediction study: source provenance reconciliation, systematic literature verification, anti-leakage variable auditing, censoring- and competing-risk-aware endpoint formulation, leakage-safe preprocessing and patient/duplicate-grouped splitting, fair baseline benchmarking, dual-branch cross-attention multimodal deep survival modeling, calibrated survival and horizon-classification evaluation, quantitative XAI faithfulness/stability validation, clean-environment reproducibility, thesis/Q1-journal manuscript writing, and research prototype packaging.

**Critical synthesis of the two source documents.** The project rests on two approved Title Phase documents that share one overarching topic yet diverge on crucial methodological details that must be formally reconciled at `STEP-001` and subsequent blocking gates:

1. **Task formulation evolution:** The Proposal Approval Form frames relapse prediction as binary classification (`Relapse Free Status`: `Recurred` vs. `Not Recurred`) using Accuracy, Precision, Recall, F1-Score, ROC-AUC, and Confusion Matrix against Logistic Regression, Random Forest, SVM, and XGBoost. The Title Defense Evaluation Report upgrades the scientific formulation to **time-to-event survival modeling with right-censoring** using DeepSurv (Cox partial likelihood) and/or DeepHit, evaluated via Concordance Index (`C-index`), `Brier Score`, `Precision`, `Recall`, and `ROC-AUC`, benchmarked against Cox-PH, Random Survival Forests (`RSF`), XGBoost, and unimodal MLPs. A Q1-grade execution must honor the survival formulation as primary while offering **censoring-unbiased** horizon classification (`IPCW` / valid fixed-horizon cohorts) to reconcile the Proposal Form baselines honestly.
2. **Dataset provenance anomaly (`15,054` vs. canonical METABRIC `~1,980–2,509`):** The Proposal Approval Form states that the provided METABRIC dataset contains `15,054 patient records and 34 variables`. Canonical METABRIC publications (Curtis et al., 2012; Pereira et al., 2016) and authoritative cBioPortal distributions contain approximately `1,980–2,509` primary breast tumor patients. A `15,054`-row file likely reflects duplicated records, multi-sample/longitudinal expansions, synthetic oversampling, or multi-cohort aggregation. Splitting `15,054` rows randomly without patient/duplicate deduplication would cause catastrophic data leakage and invalidate any Q1 submission. Forensic provenance auditing (`STEP-010`–`STEP-013`, `UD02`) is therefore a hard prerequisite before any model training.
3. **Modality dimensionality vs. RQ2:** The Evaluation Report restricts scope to tabular clinical and molecular biomarker features (explicitly excluding WSIs and raw sequencing files), yet RQ2 tests whether cross-modal attention prevents *"high-dimensional genomic features [from overpowering] sparse clinical records."* Whether the study uses solely the 34-column clinical+biomarker table or integrates canonical cBioPortal tabular gene-expression/CNA/mutation matrices (`UD02`/`UD04`) must be explicitly settled so RQ2 is tested on genuinely asymmetric feature dimensionalities rather than claimed rhetorically.
4. **Seed bibliography forensic errors:** The Evaluation Report's 16 references (`[1]–[16]`) contain concrete citation-index shifts and hybrid DOI/journal entries (detailed in [Section 3.2](#os-03-2)). They are preserved strictly as unverified seed leads under `UD19` and must be corrected against primary publisher records before appearing in any synthesis, thesis, or paper.

This handbook is a **planning and governance constitution**, not a report of completed science. All 17 gates (`G01–G17`) initialize as **NOT ASSESSED**, all 49 execution steps start **NOT STARTED**, and all unresolved scientific choices remain explicitly flagged as **Unresolved / Human Decision Required** (`UD01–UD24`).

<a id="os-01"></a>
# 1. Project constitution and source authority

## 1.1 Authority and evidence labels

Every claim, registry entry, decision log, and manuscript draft must label factual status unambiguously:

- **PROPOSAL FACT:** content explicitly present in [Proposal approval Form.pdf](./00_Source_Documents/Proposal%20approval%20Form.pdf), cited with physical PDF page and section/diagram locator.
- **REPORT FACT:** content explicitly present in [Title Defense Evaluation Report.pdf](./00_Source_Documents/Title%20Defense%20Evaluation%20Report.pdf), cited with physical PDF page and section/table locator. A report statement summarizing another paper is a fact about what the report states, **not** independent verification of that cited study.
- **PLANNING RECOMMENDATION:** a Q1-grade scientific method, anti-leakage control, statistical check, or operational rule proposed by this handbook. It becomes binding project policy only upon human approval recorded in `01_Project_Management/decisions.csv` and `decision_log/DEC####.md`. It is never retrofitted as a quotation from the PDFs.
- **Unresolved / Human Decision Required (`UD##`):** missing, conflicting, unverified, or domain-judgment-dependent parameter requiring a named owner, evidence basis, and milestone sign-off.

**Authority hierarchy:** (1) Supervisor-ratified scope reconciliations within the approved CSE499 title; (2) [Title Defense Evaluation Report.pdf](./00_Source_Documents/Title%20Defense%20Evaluation%20Report.pdf) and [Proposal approval Form.pdf](./00_Source_Documents/Proposal%20approval%20Form.pdf) (where the two conflict, supervisor reconciliation via `DEC####` governs); (3) this handbook (`CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md`); (4) the companion blueprint (`CANCER_RELAPSE_PROJECT_EXECUTION_BLUEPRINT.md`); (5) immutable experiment configs (`EXP####/config.yaml`). If an implementation script or library default conflicts with a ratified policy, **halt execution**, log the conflict, and either fix the code or execute a formal versioned policy amendment—never reinterpret completed test results to fit a post-hoc rule.

## 1.2 Source-grounded facts ledger (`RF01`–`RF22`)

Physical page numbers start at page 1 (cover/first scanned page of each PDF).

| ID | Source & locator | Grounded source fact (`PROPOSAL FACT` / `REPORT FACT`) | Operational & Q1 scientific implication |
|---|---|---|---|
| `RF01` | Proposal p. 1; Report p. 1 | Approved title covers multimodal deep learning for predicting cancer relapse integrating heterogeneous clinical and molecular features; researcher `Jahidul Islam` (`232-15-258`), DIU CSE, `Summer-2026`, dated `16.08.2026`. | Preserve approved title verbatim in institutional metadata; standardize minor capitalization/spelling differences under `UD01`. |
| `RF02` | Proposal p. 1; Report p. 1 | Supervisor is `Dr. Md. Ali Hossain` (Associate Professor); Co-supervisor on Evaluation Report is `Ms. Nazmun Nessa Moon` (Professor); both certificates signed `16.08.26`. | Route scientific approvals, scope reconciliations, and submission sign-offs to named supervisors. |
| `RF03` | Report p. 2 (CO/PO) | Course outcomes `CO1→PO1`, `CO2→PO2`, `CO3→PO4` specify problem identification, engineering design analysis, and literature-grounded goal setting. | Maintain clear CO/PO alignment in thesis front matter without fabricating outcome scores. |
| `RF04` | Proposal pp. 2–3, 5; Report pp. 2–3, 7 | Disease focus is **breast cancer relapse** using the **METABRIC** cohort (`Relapse Free Status`: `Recurred` / `Not Recurred` in Proposal). | Anchor domain scope specifically to breast cancer relapse/recurrence on METABRIC; do not generalize to untested tumor sites without external evidence. |
| `RF05` | Proposal pp. 3, 5 (§5, Diagram 1) | Proposal specifies a provided METABRIC dataset of **15,054 patient records and 34 variables**. | **Critical anomaly:** canonical METABRIC contains ~1,980–2,509 patients. Must audit raw file provenance, duplicate rows, or synthetic augmentation under `UD02` before any split or modeling. |
| `RF06` | Proposal p. 3 (§5) | Variables causing information leakage (specifically citing `relapse-duration` and other outcome-related variables) must be excluded from predictors. | Enforce a formal **Target & Outcome Leakage Firewall** (`UD04`) audited prior to preprocessing and splitting. |
| `RF07` | Proposal pp. 2, 4–5 | Proposal specifies binary classification metrics (`Accuracy`, `Precision`, `Recall`, `F1-Score`, `ROC-AUC`, `Confusion Matrix`) and baselines (`Logistic Regression`, `Random Forest`, `SVM`, `XGBoost`). | Retain harmonized binary horizon comparators using censoring-safe cohorts or IPCW weighting so binary comparisons are statistically valid. |
| `RF08` | Proposal p. 4 | Proposal lists tools: `Python`, `Pandas`, `NumPy`, `Scikit-learn`, `TensorFlow / Keras`, `Matplotlib / Seaborn`, `Google Colab / Jupyter Notebook`, `Deep Neural Network (DNN)`. | Reconcile `TensorFlow / Keras` vs. PyTorch survival tooling (`pycox`, `scikit-survival`, `lifelines`, `SHAP`) under `UD10` without assuming defaults silently. |
| `RF09` | Proposal p. 5 (Diagram) | Proposal workflow sequences: 1. Dataset Collection → 2. Preprocessing → 3. EDA → 4. Train/Val/Test Split → 5. Multimodal DL Training → 6. Relapse Prediction → 7. Performance Evaluation. | Notice EDA (`3`) precedes Split (`4`): enforce **split isolation rule** so EDA in step 3 is schema/missingness/distribution only—zero feature selection or hyperparameter tuning on test labels! |
| `RF10` | Report p. 2 (§1 Abstract) | Proposes end-to-end multimodal DL with dedicated embedding pathways for **continuous metrics, categorical attributes, and multi-class molecular subtypes**. | Requires explicit per-variable modality/type assignment and architectural tokenizer design (`UD04`, `UD08`). |
| `RF11` | Report pp. 2–3, 5–6 | Proposes **cross-attention and gated fusion** to dynamically weight cross-modal dependencies and prevent **modality dominance** (`RQ2`). | Requires architectural isolation against early concatenation and late fusion, plus quantitative modality-dominance diagnostics (`STEP-030`, `STEP-036`). |
| `RF12` | Report pp. 2–3, 5–6 | Incorporates a **survival-aware loss function (`DeepSurv` / `DeepHit`)** to model **right-censoring** and **time-to-relapse trajectories**. | Requires choosing and validating primary survival loss, time discretization / Breslow hazard estimator, and competing-risks vs. single-risk policy (`UD05`, `UD09`). |
| `RF13` | Report pp. 2, 6–7 | Evaluation requires **`C-index`**, **`Brier Score`**, **`Precision`**, **`Recall`**, and **`ROC-AUC`** against **`Cox-PH`**, **`Random Survival Forests`**, **`XGBoost`**, and **`unimodal MLPs`**. | Include both survival-adjusted (`Uno's C-index`, `IBS`, time-dependent `AUC(t)`) and operating-point P/R metrics; prohibit cherry-picking metrics. |
| `RF14` | Report pp. 2–3, 5–7 | Explainable AI via **`SHAP` and attention attribution / weight visualization** to rank patient-specific clinical-molecular risk factors and align with oncological pathways (`RQ3`). | Mandate quantitative XAI faithfulness, cross-seed stability, and biological concordance audits (`§6.3`), not mere decorative plots. |
| `RF15` | Report pp. 3–4, 6–7 | Named clinical features include age, histologic grade, tumor stage, hormone receptor status (ER/PR/HER2), `NPI`, `Cellularity`, `Lymph nodes`; named molecular features include `PAM50` subtypes, `IntClust 1–10`, `Mutation Count`, somatic driver mutations. | Map exact dataset columns to these concepts in `04_Features/features.csv`; verify whether high-dimensional omics matrices are also integrated (`UD02`, `UD04`). |
| `RF16` | Report pp. 4–5 (§4) | Five gap themes (`RG1–RG5`): modality imbalance/suboptimal fusion; neglect of right-censoring; lack of XAI; underutilization of IntClust/PAM50; fragility under missingness/heterogeneity. | Treat `RG1–RG5` (plus Proposal gaps `PG1–PG5`) as **hypotheses to test** empirically against systematic literature in `STEP-004`–`STEP-008`. |
| `RF17` | Report p. 6 (§6) | Three formal Research Questions: `RQ1` (Multi-Modal Performance Gains), `RQ2` (Cross-Modal Attention Dynamics), `RQ3` (Clinical Interpretability & Biological Alignment). | Bind every experiment (`EXP####`) and analysis (`EVAL####`) directly to `RQ1–RQ3`. |
| `RF18` | Report p. 6 (§7) | Six formal Objectives (`O1–O6`) spanning curation/encoding, dual-branch embeddings, attention fusion, survival loss, competitive benchmarking, and XAI. | Map each objective to concrete deliverables and acceptance criteria (`§1.4`). |
| `RF19` | Report p. 7 (§8) | Expected outcomes include a dynamic risk stratification tool distinguishing **early-stage vs. late-stage relapse hazard profiles**. | Test both early (e.g., $\le 36$–$60$ months) and late ($> 60$–$120$ months) time-dependent hazard trajectories and Kaplan-Meier risk strata (`UD05`, `UD14`). |
| `RF20` | Report p. 7 (§9) | **Explicit scope exclusion:** focuses **exclusively on tabular clinical and molecular biomarker features** within METABRIC; excludes **WSIs** and **raw multi-gigabyte sequencing files**. | Hard scope guardrail (`§1.3`); any imaging or FASTQ modeling is strictly out of scope unless ratified by a formal scope amendment. |
| `RF21` | Report pp. 3, 8–9 | Bibliography `[1]–[16]` contains observable text/citation mismatches (e.g., `[1]` combines DeepSurv title with Curtis 2012 *Nature* DOI and *BMC* 2018; `[3]` cited for DeepSurv in text; `[6]` titled *LongSurv*; `[16]` Wulczyn histopathology cited as EHR system). | Quarantine `[1]–[16]` as unverified seeds; mandate primary publisher verification under `UD19` before citing in thesis or Q1 paper. |
| `RF22` | Report p. 10 | Supervisor's Feedback section has 3 blank numbered lines (`1.`, `2.`, `3.`), examiner signature, date `16.08.26`, and zero written comments. | Ask supervisor whether separate verbal/written feedback exists (`UD01`); **never** fabricate feedback items. |

## 1.3 Binding scope and exclusions

**In scope:**
- Forensic provenance, deduplication, and quality auditing of the provided METABRIC dataset (`15,054` / 34-variable file) and/or authoritative cBioPortal/EGA METABRIC tabular cohorts (`UD02`).
- Tabular clinical covariates and tabular molecular/genomic biomarker profiles (e.g., `PAM50`, `IntClust 1–10`, hormone receptors, mutation count, and—if adopted under `UD02`/`UD04`—tabular mRNA expression, CNA, or somatic mutation matrices).
- Leakage-free missingness handling, training-only preprocessing, and patient/duplicate-grouped stratified splitting.
- Survival-aware modeling (`DeepSurv` Cox partial likelihood, `DeepHit` discrete-time survival / competing risks) plus harmonized censoring-safe binary horizon comparison.
- Dual-branch continuous/categorical/molecular embedding architectures with cross-modal attention and gated fusion, rigorously ablated against classical survival/ML baselines (`Cox-PH`, `RSF`, `XGBoost`, `LR`, `RF`, `SVM`), unimodal DL baselines, early concatenation, and late fusion.
- Calibrated survival & classification evaluation (`Harrell's C-index`, `Uno's IPCW C-index`, `IBS`, `Brier Score(t)`, `AUC(t)`, `Precision`, `Recall`, `F1`, `ROC-AUC`, calibration curves, log-rank HR, bootstrap CIs).
- Quantitative XAI (`SHAP` / `SurvSHAP`, cross-modal attention attribution, faithfulness perturbation tests, seed stability, biological concordance).
- Reproducible research prototype (CLI/API/report generator) and optional defense demonstration showcase if approved under `UD21`.

**Explicitly outside approved scope (hard boundaries):**
- Whole-slide histopathology images (`WSIs`), CT/MRI/mammography images, or computer-vision CNN/ViT pathology encoders (`RF20`).
- Raw sequencing bioinformatics pipelines (`FASTQ`, `BAM`, raw `VCF` variant calling) (`RF20`).
- Claims of causal biomarker discovery (SHAP and attention quantify predictive association within the model, **never** biological causality without experimental validation).
- Autonomous clinical diagnosis, treatment-effect causal inference / individualized therapy recommendation (even though Katzman et al. 2018 discussed treatment recommendations for DeepSurv, observational METABRIC treatment indicators are confounded by indication!), or deployment for real patient care.
- Post-hoc test-set tuning, reporting uncalibrated hazard scores as calibrated probabilities without verification, or dropping failed/negative baselines to inflate apparent gains.

## 1.4 Objectives, CO/PO alignment, and research questions

The Evaluation Report establishes six objectives (`O1–O6`, p. 6) linked to `CO1–CO3` (`PO1, PO2, PO4`, p. 2) and three formal research questions (`RQ1–RQ3`, p. 6):

| ID | Statement (Report §6–§7) | Operational Q1 interpretation (`PLANNING RECOMMENDATION`) | Verifiable completion evidence |
|---|---|---|---|
| `O1` | Preprocess, curate, and encode heterogeneous clinical variables and molecular biomarker profiles from METABRIC | Verify dataset provenance (`15,054` vs. `~2k`), enforce anti-leakage firewall, apply train-fitted imputation/scaling/embeddings under grouped split | `DS####` card, `FEAT####` leakage audit, `SPLIT####` overlap=0 proof, `PP####` fit-state hash |
| `O2` | Design and implement a dual-branch DNN with specialized feature embedding layers for continuous & categorical attributes | Separate numerical tokenizers/projections and categorical entity embeddings across clinical and molecular branches | Versioned `src/relapse_net/` architecture module, unit tests, parameter & gradient audit |
| `O3` | Develop an attention-driven multimodal fusion module capturing non-linear cross-modal interactions | Implement cross-modal attention + gated fusion preventing modality dominance, tested against early concat & late fusion | Ablation configs (`EXP####`), modality-weight/gradient-norm diagnostics (`RQ2`) |
| `O4` | Formulate a survival-aware objective function (`DeepSurv`/`DeepHit`) handling right-censoring and time-to-relapse | Train and calibrate right-censored survival loss with explicit event/censoring rules and horizon estimators | Loss convergence logs, Breslow/PMF calibration checks, competing-risk sensitivity audit |
| `O5` | Comprehensively evaluate against competitive baselines (`C-index`, `Brier Score`, `Precision`, `Recall`, `ROC-AUC`) | Benchmark on identical locked test split across `Cox-PH`, `RSF`, `XGBoost`, `LR/RF/SVM`, unimodal MLPs, early/late fusion with CIs & paired tests | `EVAL####` frozen metrics, `STAT####` paired tests, negative/null outcomes preserved |
| `O6` | Incorporate XAI (`SHAP`, Attention Weight Visualization) to interpret patient-specific risk drivers | Generate global & local SHAP/attention explanations validated by faithfulness ablation, multi-seed stability, and oncology alignment | `XAIQA####` stability/fidelity scores, biological alignment table, patient case vignettes |

**Research Questions & Null/Alternative Framing (`RQ1–RQ3`):**
- **`RQ1` (Multi-Modal Performance Gains):** Does dual-branch integration of heterogeneous clinical covariates and molecular profiles achieve statistically significant improvement in right-censored discrimination (`Uno's C-index`, `Harrell's C-index`, `AUC(t)`) and probabilistic accuracy (`IBS`, `Brier Score(t)`) over unimodal clinical, unimodal molecular, and classical survival/ML baselines? *(Null outcome allowed: if unimodal clinical + basic biomarkers match deep fusion within CI, report honestly as a parsimony finding.)*
- **`RQ2` (Cross-Modal Attention Dynamics):** Under controlled feature representations and hyperparameter budgets, to what extent does intermediate cross-modal attention + gated fusion reduce modality dominance (quantified via branch gradient norms, Shapley modality attribution share, and CKA/representation variance) and improve generalization compared to naive early concatenation or isolated late fusion? *(Requires verified dimensionality imbalance in `UD02`/`UD04`!)*
- **`RQ3` (Clinical Interpretability & Biological Alignment):** Do SHAP and cross-modal attention attributions exhibit high cross-seed rank stability and perturbation faithfulness while identifying patient-specific drivers (`NPI`, lymph nodes, ER/PR/HER2, `PAM50`, `IntClust`, key driver mutations) concordant with established breast oncology evidence and early- vs. late-relapse biology?

## 1.5 Research principles, ethics, and anti-leakage constitution

1. **Zero Outcome Leakage:** Never feed relapse duration, overall survival duration, vital status, follow-up date, or post-relapse therapy into predictors (`RF06`). Enforce automated leakage-column blacklists in code.
2. **Zero Patient or Duplicate Leakage:** Never split rows randomly before resolving patient IDs, sample IDs, and near-duplicate clinical-molecular signatures (`RF05`).
3. **Zero Preprocessing Leakage:** Missing-value imputation, scaling, quantile bins, rare-category thresholds, variance filters, and risk-cutpoints are fitted on **training data only** (`UD06`, `UD07`).
4. **Censoring Respect:** Never treat early right-censored patients (`E=0, T < t^*`) as relapse-free negatives (`Not Recurred`) in binary horizon metrics without IPCW weighting or explicit horizon-eligibility rules.
5. **Dual-Metric Integrity:** Never report discrimination (`C-index`, `AUC`) without calibration (`Brier Score`, `IBS`, calibration slope/curve). A high C-index with terrible calibration fails clinical risk stratification.
6. **Fair Comparison Parity:** Every baseline (`Cox-PH`, `RSF`, `XGBoost`, `LR`, `RF`, `SVM`, unimodal MLPs, early/late fusion) must receive identical split membership, identical anti-leakage rules, and comparable hyperparameter tuning budgets on validation—never compare a heavily tuned proposed network against untuned library defaults.
7. **Multi-Seed Honesty:** Never cherry-pick a lucky random split or lucky weight initialization seed. Report aggregate mean/median and dispersion across pre-registered seeds (`UD12`) plus bootstrap 95% CIs on the locked test set (`UD14`).
8. **XAI Skepticism:** Never equate a visually neat SHAP or attention plot with scientific truth. Validate explanations with quantitative faithfulness perturbation tests and cross-seed rank stability (`§6.3`).
9. **Observational Confounding Discipline:** METABRIC treatment columns (hormone therapy, chemotherapy, radiotherapy) reflect historical clinical assignment, not randomized counterfactuals. Never make causal treatment efficacy claims from observational relapse predictors.
10. **Provenance & Citation Rigor:** Never assume a Kaggle/local CSV matches published METABRIC counts without checksum and sample audit; never cite any of `[1]–[16]` without reading and verifying primary metadata (`UD19`).
11. **Preservation of Negative & Failed Results:** Preserve diverged runs, failed ablations, and unfavorable comparisons in immutable registries.
12. **Human Clinical & Ethics Authority:** Seek DIU institutional ethics/exemption confirmation for secondary de-identified genomic-clinical analysis (`UD03`), and maintain clinical-interpretation oversight with qualified reviewers (`UD04`, `UD15`).

## 1.6 Unresolved decision register at initialization (`UD01`–`UD24`)

Every item below starts **Unresolved / Human Decision Required**. Canonical tracking lives in `01_Project_Management/decisions.csv` and `decision_log/DEC####.md`. Do **not** silently adopt library defaults for any blocking item.

| ID | Decision / missing evidence | Owner role | Resolve before | Required resolution evidence |
|---|---|---|---|---|
| `UD01` | Reconcile Proposal Form vs. Evaluation Report deltas (binary vs. survival priority; title orthography; co-supervisor role) and confirm whether unwritten defense feedback exists (`RF22`) | Researcher + Supervisors | `G01` / `STEP-001` | Signed scope memo + confirmed feedback status |
| `UD02` | **Dataset provenance & 15,054-row reconciliation:** locate exact `15,054 / 34` file, compare against canonical cBioPortal/EGA METABRIC (`~1,980–2,509` patients), diagnose duplicates/synthetics, decide whether full mRNA/CNA/mutation matrices will be integrated | Researcher + Data Steward + Supervisors | `G04` / `STEP-013` | Raw file hashes, provenance report, row-uniqueness & duplicate audit |
| `UD03` | Data license, cBioPortal / EGA / Kaggle DUA terms, institutional IRB/ethics waiver for secondary analysis of de-identified cohort data, retention & code/data sharing rights | Researcher + Institution + Custodian | Before acquisition; `G04` | Written license record + ethics waiver/exemption determination |
| `UD04` | Exact feature inventory, Clinical vs. Molecular modality assignment, `Target & Outcome Leakage Firewall` blacklist, treatment-variable confounding policy, and high-dim omics inclusion | Researcher + Clinical Advisor | `G05` / `STEP-014` | Audited `features.csv`, modality contract, zero-leakage test |
| `UD05` | Primary endpoint (`Relapse-Free Survival (T, E)` vs. Competing Risks `[Relapse, Death w/o Relapse]`), time horizons (`36/60/120` months), handling of zero/negative/missing follow-up, binary comparator censoring rule | Researcher + Method Reviewer + Supervisors | `G05` / `STEP-015` | Formal endpoint spec + competing-risk sensitivity plan |
| `UD06` | Missingness audit (`MAR/MNAR`), missing-indicator policy, training-only imputation algorithm (`MICE/Iterative/KNN/Median-Mode`), numeric scaling/log transforms, categorical entity-embedding vs. encoding, high-dim omics reduction | Researcher + Implementer | `G08` / `STEP-019` | `PP####` spec + sensitivity comparison on validation |
| `UD07` | Patient/sample ID linkage, near-duplicate grouping graph, split design (`70/15/15` grouped stratified holdout vs. nested CV + locked holdout test), stratification strata (`E`, subtype, follow-up quartile) | Researcher + Supervisors | `G07` / `STEP-020` | Reproducible `SPLIT####` manifest + zero-overlap assertion log |
| `UD08` | Exact dual-branch architecture (continuous numerical tokenizer, categorical embeddings, molecular encoder), cross-attention formulation (multi-head cross-attention + residual gating), regularization | Researcher + Supervisors | `G09` / `STEP-024` | Architecture spec + controlled ablation matrix (`MC####`) |
| `UD09` | Survival loss parameterization (`DeepSurv` Cox partial likelihood + Breslow hazard vs. `DeepHit` discrete PMF + ranking loss $\alpha, \sigma$, discrete bin count/quantiles, multi-task auxiliary head if used) | Researcher + Method Reviewer | `G09` / `STEP-024` | Mathematical loss specification + numerical stability tests |
| `UD10` | Deep learning & survival library stack (reconcile Proposal's `TensorFlow/Keras` vs. `PyTorch + pycox/torchtuples + scikit-survival + lifelines + shap`), exact version pins, determinism settings | Researcher + Implementer | `G02` (data tools) & `G09` (model stack) | Environment lock files + unit test verification |
| `UD11` | Compute hardware (`Google Colab` GPU tier vs. institutional/local GPU), CPU/RAM limits, storage tiers (sensitive data off public Git), backup frequency | Researcher + Institution | `G02` & `G09` | Hardware inventory + storage/backup policy |
| `UD12` | Training protocol: fixed multi-seed count (e.g. 5 or 10 seeds), hyperparameter tuning strategy (validation-only Optuna/random budget), early stopping metric, gradient clipping, LR scheduler | Researcher + Supervisors | `G09` & `STEP-027` | Frozen experiment plan (`experiment_plan.md`) |
| `UD13` | Baseline parity rules: exact configurations & equivalent tuning budgets for `Cox-PH`, `RSF`, `XGBoost` (Cox/AFT + binary), `LR`, `RF`, `SVM`, unimodal MLPs, early concat, late fusion | Researcher + Method Reviewer | `G09` / `STEP-024` | Baseline specification + parity audit |
| `UD14` | Complete evaluation protocol: `Harrell's C`, `Uno's IPCW C`, `IBS`, `BS(t)`, `AUC(t)` horizons, calibration metrics, frozen validation risk-strata cutpoints, operating-point rules for P/R/F1, bootstrap count ($B \ge 1000$), paired tests | Evaluation Lead + Supervisors | `G09`; freeze at `G11` | `09_Evaluation/protocol.md` + synthetic metric unit tests |
| `UD15` | XAI validation protocol: SHAP variant (`GradientSHAP`/`DeepSHAP`/`SurvSHAP`), attention-weight extraction, perturbation faithfulness metric, cross-seed rank stability threshold, clinical pathway alignment criteria | Researcher + Clinical Advisor | `G09`; freeze at `G11` | `XAIQA` protocol + biological reference table |
| `UD16` | Robustness & subgroup evaluation scope: PAM50/IntClust/Stage/ER/Age subgroups, modality-dropout & missingness stress tests, proportional hazards diagnostics, external validation availability (e.g., TCGA-BRCA / SCAN-B if compatible features exist) | Researcher + Supervisors | `G09`; freeze at `G11` | Subgroup/robustness spec or explicit exclusion rationale |
| `UD17` | DIU FYDP thesis format/deadlines, target Q1 journal venue (`Briefings in Bioinformatics`, `IEEE JBHI`, `CIBM`, `AIM`, `npj Precision Oncology`), authorship order, publication obligation | Researcher + Supervisors | `STEP-039` / `G15` | Institutional guidelines + target journal author instructions |
| `UD18` | Research prognostic & XAI prototype interface (`CLI` / notebook / local report exporter), required output fields, missingness warnings, research-only non-clinical disclaimer | Researcher + Clinical Advisor | `STEP-037` | Prototype contract + error/disclaimer verification |
| `UD19` | Forensic verification of seed references `[1]–[16]` (`RF21`) and expansion via systematic multi-database literature search | Literature Lead (Jahidul) | `G03` / `STEP-009` | Verified `papers.csv`, `references.bib`, correction log |
| `UD20` | Open-science artifact release, code license (`MIT`/`Apache-2.0`), weight checksum hosting (`Zenodo`/`OSF`/`GitHub`), `TRIPOD+AI` / `PROBAST+AI` disclosure, post-project retention | Researcher + Custodian + Supervisors | `STEP-045` | `archive_manifest.csv` + restore proof + `TRIPOD+AI` table |
| `UD21` | Optional defense interactive web/dashboard demo decision: whether supervisor/defense panel expects a live web showcase (`STEP-047–049`) vs. local prototype execution (`STEP-037`) | Researcher + Supervisors | `STEP-047` (or record non-adoption) | Written decision (`DEC####`) + defense date if adopted |
| `UD22` | (If `UD21` adopted) Web framework (`Gradio`/`Streamlit`/`FastAPI`), hosting platform, resource/memory budget, offline local container fallback | Researcher + Implementer | `STEP-047`; `G17` | Platform comparison + spike check |
| `UD23` | (If `UD21` adopted) Web demo privacy/input policy: synthetic/curated de-identified sample cases only vs. non-persisted CSV input, disclaimer, scrubbed logs | Researcher + Custodian | `STEP-048` | `web_policy.md` + sample disclosure review |
| `UD24` | (If `UD21` adopted) Post-defense demo lifetime, account ownership, model-weight redistribution rights, archival of deployment record | Researcher + Supervisors | `STEP-049`; `STEP-045` | Recorded lifetime disposition + weight license check |

<a id="os-02"></a>
# 2. Repository architecture and folder contracts

## 2.1 Proposed repository layout

Only the two planning documents are authored at this planning stage. All paths below are **future execution contracts** to be instantiated in `STEP-002` and `STEP-003`. Existing reference files (`Proposal approval Form.pdf`, `Title Defense Evaluation Report.pdf`, and any historical templates) must remain untouched or cleanly documented in `Appendix F`.

```text
workspace/
  CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md
  CANCER_RELAPSE_PROJECT_EXECUTION_BLUEPRINT.md
  README.md
  CHANGELOG.md
  CONTRIBUTING.md
  LICENSE                                    # only after UD20 approval
  .gitignore
  .gitattributes
  environment/
    data/                                    # minimal data/audit environment lock (STEP-002)
    model/                                   # DL, survival & XAI environment lock (STEP-023)
  src/relapse_net/                           # modular package: data, splits, models, losses, xai, eval
  tests/                                     # unit/integration tests using synthetic survival fixtures
  01_Project_Management/
  02_Literature/
  03_Datasets/
  04_Features_Endpoints/                     # clinical-molecular ontology, anti-leakage, survival endpoint QA
  05_Preprocessing/
  06_Models/
  07_Experiments/
  08_Checkpoints/
  09_Evaluation/                             # survival, classification, calibration, stats, XAI, error analysis
  10_Figures_Tables/
  11_Writing/
  12_Documentation/
  13_Automation/
  14_Templates_Prompts/
  15_Archive/
  web/                                       # optional thin defense showcase (S16 if UD21 confirms)
  16_Web_Demo/                               # optional deployment registry, policy & parity (S16)
```

## 2.2 Folder contracts

Every materialized folder contains a `README.md` (`T01`) defining purpose, owner, inputs, outputs, storage sensitivity, commands, and governing OS section. Do not create empty boilerplate stubs merely to inflate the tree.

| Home | Writes / reads | Allowed contents and contract | Forbidden / validation |
|---|---|---|---|
| `environment/` | Implementer / all executors | `data/` lock + `verification.md` (STEP-002); `model/` lock + hardware/CUDA inventory (STEP-023) | No unverified speculative pins; no credentials or tokens |
| `src/relapse_net/` | Implementer / pipeline users | Data loaders, leakage guards, deduplicator, grouped splitter, preprocessors, tokenizers, cross-attention fusion, survival losses, evaluators, XAI, prototype CLI | No raw patient tables, trained binary weights, hardcoded local paths, or hidden default hyperparameters |
| `tests/` | Implementer / reviewer | Leakage-firewall tests, synthetic concordance/Brier/IPCW tests, split-overlap tests, preprocessing fit-isolation tests, model parity tests | No restricted patient data in test fixtures |
| `01_Project_Management/` | Researcher / all roles | `decisions.csv`, `decision_log/`, `risk_register.csv`, `gates.csv`, `reviews/`, `diary/`, `meetings/`, `scope.md`, `dashboard.md`, `timeline.md` | No fabricated approvals, invented feedback, or identifiable records |
| `02_Literature/` | Literature lead / writing | `searches/`, `papers.csv`, `screening.csv`, `citation_audit.csv`, `summaries/`, `gaps.csv`, `claims.csv`, `references.bib`, `synthesis.md`, `research_questions.md` | No redistributing paywalled PDFs; no unverified `[1]–[16]` claims |
| `03_Datasets/` | Data steward / modeling | `candidates.csv`, `datasets.csv`, `releases.csv`, `licenses/`, restricted `raw/`, `manifests/`, `reports/`, `splits/` | Raw bytes immutable and excluded from public Git; no re-identification keys in shared files |
| `04_Features_Endpoints/` | Feature & Clinical leads | `features.csv`, `leakage_firewall.csv`, `endpoint_spec.md`, `feature_releases.csv`, `reviews/`, `biological_reference.md` | No outcome/duration variables in predictor list; no silent label recoding |
| `05_Preprocessing/` | Implementer / modeling | `preprocessing_registry.csv`, `specs/`, `configs/`, `reports/`; restricted `processed/` & serialized fit states | No test-fitted imputers/scalers; no raw overwrites |
| `06_Models/` | Model lead / evaluation | `candidates.csv`, `model_registry.csv`, `baseline_plan.md`, `cards/`, architecture diagrams | No anonymous weights or unverified model architectures |
| `07_Experiments/` | Experiment lead / evaluation | `experiment_registry.csv`, `experiment_plan.md`, `EXP####/config.yaml`, `run_manifest.json`, logs, failures, observations | Never edit a launched config in place; never delete failed/OOM runs |
| `08_Checkpoints/` | Experiment lead / recovery | `checkpoint_registry.csv`, `checkpoint_policy.md`, SHA-256 manifests, restricted binary artifact pointers | Large/sensitive binaries live in approved artifact storage, not Git |
| `09_Evaluation/` | Evaluation & XAI leads | `evaluation_registry.csv`, `protocol.md`, `freeze.md`, `EVAL####/` predictions, survival/classification metrics, calibration, `STAT####/`, `XAI####/`, `error_review.md` | No post-test threshold/cutpoint tuning; no cherry-picked XAI plots |
| `10_Figures_Tables/` | Analysts / writing | `assets.csv`, `specs/`, aggregate `data/`, `rendered/`, captions, generating script commands | No hand-edited plot numbers; no unapproved identifiable patient examples |
| `11_Writing/` | Authors / supervisors | `writing_registry.csv`, `thesis/`, `paper/`, `tripod_ai_checklist.md`, `probast_audit.md`, `reviews/`, submission receipts | No placeholder numbers presented as realized results; single canonical `.bib` |
| `12_Documentation/` | Implementer / auditors | `installation.md`, `pipeline.md`, `prototype_guide.md`, `reproduce.md`, `reproducibility_audit.md` | No undocumented hidden manual steps |
| `13_Automation/` | Implementer / all roles | Thin CLI scripts for registry validation, leakage checks, checksums, reproduction, figure rendering | No hidden scientific logic bypassing `src/relapse_net/` |
| `14_Templates_Prompts/` | Researcher / all roles | Blank templates (`T01–T30`), versioned LLM prompts with strict anti-hallucination guardrails | No real patient records or secrets inside templates/prompts |
| `15_Archive/` | Release owner / auditors | Immutable release snapshots, `archive_manifest.csv`, receipts, restore verification reports | Never overwrite published release tags; keep restricted data tiered |
| `web/` & `16_Web_Demo/` | Deployment owner (if `UD21` confirms) | Thin web showcase wrapping `STEP-037` entry point, `deployment_registry.csv`, `web_policy.md`, parity/smoke checks | No duplicated preprocessing/model logic; no stored uploads without `UD23` |

## 2.3 Data lineage and schema enforcement

Maintain strict cryptographic lineage across every entity:

```text
raw_source ──> DS#### (provenance/dedup) ──> FEATREL#### (leakage firewall & endpoint)
──> SPLIT#### (patient/group-safe) ──> PP#### (train-fitted) ──> REL####
──> EXP#### / RUN#### ──> CKPT#### / MODEL#### ──> EVAL#### (Freeze G11)
──> STAT#### / XAI#### ──> FIG#### / TAB#### ──> CLAIM#### ──> WR#### ──> ARCH####
```

Every transition consumes explicit upstream SHA-256 manifest hashes and writes downstream provenance manifests. Any consumer script must **fail hard** on mismatched `REL####` hash, `FEATREL####` schema hash, `SPLIT####` manifest hash, or unratified `UD` placeholders.

<a id="os-03"></a>
# 3. Literature, citation forensics, and research-question workflow

## 3.1 Systematic search design

To test whether `RG1–RG5` survive scrutiny at Q1 peer-review level, execute reproducible searches across **both clinical oncology/biomedical and computer-science/AI databases**:
- **Primary databases:** PubMed/MEDLINE, IEEE Xplore, Scopus or Web of Science (if accessible), ACM Digital Library, and Google Scholar / Semantic Scholar (for backward/forward citation chasing of METABRIC, DeepSurv, DeepHit, MCAT, PORPOISE, MultiSurv, SurvSHAP). Document inaccessible databases explicitly rather than claiming exhaustive coverage.
- **Core multi-concept search string** (adapt syntax per database):

```text
("breast cancer" OR "breast carcinoma" OR METABRIC)
AND (relapse OR recurrence OR "relapse-free survival" OR "disease-free survival" OR prognosis OR survival)
AND (multimodal OR "multi-modal" OR "clinical and molecular" OR "clinical and genomic" OR "tabular")
AND ("deep learning" OR "cross-attention" OR "attention" OR "gated fusion" OR DeepSurv OR DeepHit OR Cox)
```

- **Complementary targeted queries:**
  1. Direct competitors on **tabular METABRIC relapse/survival** (especially recent 2021–2026 transformer/attention/survival tabular models such as FT-Transformer, TabNet, GANDALF, DeepSurv/DeepHit/Cox-Time/MultiSurv adaptations on METABRIC clinical+omics).
  2. **Modality imbalance & fusion collapse** in biomedical multimodal learning (gradient dominance, modality gating, bottleneck attention).
  3. **Survival XAI & biological faithfulness** (`SurvSHAP(t)`, `SHAP` for Cox/DeepSurv/DeepHit, faithfulness metrics, `PAM50` & `IntClust 1–10` prognostic drivers).

Log exact search strings, database filters, date ranges, retrieval timestamps, total hits, deduplication counts, and full-text exclusion reasons following PRISMA-2020 flow discipline (`T04`).

## 3.2 Seed bibliography forensic audit (`UD19`)

<a id="os-03-2"></a>
**MANDATORY AUDIT:** Before citing any of `[1]–[16]` from [Title Defense Evaluation Report.pdf](./00_Source_Documents/Title%20Defense%20Evaluation%20Report.pdf) (pp. 3, 8–9), the Literature Lead must execute a primary-source forensic check (`02_Literature/citation_audit.csv`). Inspection during planning already surfaced critical irregularities (`RF21`):

| Seed Ref | Observed issue in Evaluation Report (pp. 3, 8–9) | Mandatory forensic verification action |
|---|---|---|
| `[1]` | Title/authors are Katzman et al. *DeepSurv* (`BMC Med. Res. Methodol.`, 2018), **hybridized** with Curtis et al. 2012 *Nature* vol. 486, pp. 346–352, DOI `10.1038/nature10983`, AND p. 3 cites `[1], [2]` for METABRIC! | Split and verify separately: **Curtis et al. (2012)** (*Nature*, `10.1038/nature10983`) vs. **Katzman et al. (2018)** (*BMC Med. Res. Methodol.*, `10.1186/s12874-018-0482-1`). |
| `[2]`, `[3]` | `[2]` is Curtis et al. (2012) and `[3]` is Pereira et al. (2016, *Nat. Commun.*), yet p. 3 prose cites `[3]` for *"DeepSurv modeled non-linear survival hazards"*. | Correct in-text citation mapping against verified primary bibliography; never rely on PDF reference numbers verbatim. |
| `[4]` | Kourou et al., *Comput. Struct. Biotechnol. J.*, vol. 13, 2015 vs. *"Nov. 2014"* print date. | Verify exact publication/online year, volume, pages, and scope (review vs. original experiment). |
| `[6]` | Listed as Vale-Silva & Rohr, *"LongSurv: Long-term characteristics..."* (`npj Precision Oncology`, vol. 5, p. 89, Oct. 2021), yet p. 3 cites `[6]` for **MultiSurv** (Vale-Silva & Rohr 2021 *Scientific Reports*!). | Verify DOI `10.1038/s41698-021-00224-w` vs. MultiSurv (*Sci. Rep.*, 2021) — confirm exact authors, title, and journal! |
| `[16]` | Listed as Wulczyn et al. (2020, *PLOS ONE*, histopathology images), yet p. 3 prose cites `[16]` for **"EHR-based systems"**. | Replace or separate histopathology citation (`[16]`) from genuine structured EHR survival literature after systematic search. |
| `[5], [7]–[15]` | Mixed modalities (WSI+omics `[5], [13], [15]`, multi-omics pan-cancer `[7], [8], [9], [10], [11]`, clinical+molecular ML `[12]`, competing risks `[14]`). | Retrieve full texts/supplements; extract exact cohort, modality, sample size, split policy, metric, and limitations into `T05` (`P####.md`). |

## 3.3 Gap verification & Q1 novelty calibration

Every Report Gap (`RG1–RG5`) and Proposal Gap (`PG1–PG5`) receives a structured test record (`GAP####.md`, `T06`) evaluated against retrieved literature—including **strongest competing methods** that challenge our novelty claims:

| Report Gap | What the systematic review must test | Possible Q1-defensible outcomes |
|---|---|---|
| `RG1` Modality imbalance & suboptimal fusion | How existing clinical+molecular tabular/survival models fuse modalities (concatenation vs. late fusion vs. gating/cross-attention) and whether imbalance occurs at METABRIC feature scales | Narrowed/supported **if** empirical/literature evidence shows dominance when high-dim omics or dense embeddings meet sparse clinical covariates; **refuted** if simple concatenation already equals attention on the final feature set—pivot to parsimony + calibration findings |
| `RG2` Neglect of right-censoring | Prevalence of static binary relapse classifiers (`Recurred`/`Not Recurred`) discarding censored METABRIC patients vs. existing DeepSurv/DeepHit/RSF survival benchmarks | Clearly distinguish binary classifiers (which suffer censoring bias) from survival models (which already handle censoring), framing contribution around *unified multimodal attention + calibrated survival + competing risks* |
| `RG3` Lack of XAI & interpretability | Existing SHAP/attention/SurvSHAP/pathway-aware models (`PAGE-Net`, `SALMON`, `DeepSurv`+SHAP) | Acknowledge existing survival XAI work; position contribution on *cross-modal attention + time-aware SHAP + quantitative faithfulness/stability verification* |
| `RG4` Underutilization of IntClust & PAM50 | Studies already embedding PAM50 / IntClust 1–10 alongside NPI/Stage vs. transcriptomic-only pipelines | Verify whether IntClust/PAM50 are missing from DL fusion benchmarks or already widely used; adjust novelty language strictly to verified gaps |
| `RG5` Fragility under clinical missingness & heterogeneity | Models requiring WSI/complete multi-omics panels vs. robustness under realistic clinical missingness | Test missingness sensitivity explicitly (`UD16`); prove robustness empirically rather than asserting it |

**Ironclad rule:** Failure to find a paper during a shallow search is **not** proof of novelty. If a recent 2023–2026 study already uses cross-attention on METABRIC clinical+molecular survival, cite it prominently, benchmark against its architecture/protocol where reproducible, and refine our Q1 contribution (e.g., competing-risks calibration, XAI faithfulness/stability, or leakage-corrected provenance audit) with supervisor ratification at `G03`.

## 3.4 Question approval, living review, and failure recovery

At `STEP-009`, bind each `RQ1–RQ3` explicitly to `O1–O6`, `GAP####` records, dataset modality requirements (`UD02`/`UD04`), experimental ablation factors (`EXP####`), evaluation metrics (`C-index`, `Uno's C`, `IBS`, `AUC(t)`, `Precision`, `Recall`, `ROC-AUC`), and bounded claim limits. `G03` requires transparent gap testing and reproducible search coverage—not proof that every proposed gap holds unconditionally. Update searches prior to model selection (`STEP-022`) and immediately before final Q1 manuscript submission (`STEP-041`), recording exact search cutoff dates.

**Literature failure handling:** Quarantine unsupported claims, re-verify primary PDFs/DOIs for any mismatched reference in `[1]–[16]`, preserve refuted gap records in `02_Literature/gaps.csv` with full history, and reassess `G03` before advancing.

<a id="os-04"></a>
# 4. Dataset provenance, anti-leakage, preprocessing, and split operating system

## 4.1 Provenance reconciliation: the `15,054` vs. METABRIC audit (`UD02`)

**Why this is the single highest-risk Q1 gate in the project:**
`Proposal approval Form.pdf` (pp. 3, 5) specifies *"METABRIC breast cancer dataset containing 15,054 patient records and 34 variables"*, whereas landmark METABRIC studies report `~2,000` (Curtis et al. 2012, `[2]`) and `2,433`/`2,509` breast tumors (Pereira et al. 2016, `[3]`), and canonical cBioPortal `brca_metabric` exports `1,980`–`2,509` patients.

In `STEP-010` through `STEP-013`, the Data Steward must audit the user-provided `15,054`-row file against authoritative METABRIC (`cBioPortal` / `EGA` / published supplement) and produce a signed `DS####_provenance_report.md`:
1. **Exact row vs. unique-patient count:** Check `Patient ID` / `Sample ID` cardinality and exact-row + clinical-signature duplicates (ignoring IDs). If `15,054` rows represent `~1,980–2,509` unique patients repeated ~6–8 times (e.g., mutation-level rows, synthetic SMOTE/bootstrapped rows, or duplicated Kaggle entries), **training/splitting on raw rows creates severe leakage**!
2. **Distribution & integrity comparison against canonical METABRIC:** Compare age, NPI, tumor size, positive lymph nodes, ER/PR/HER2, PAM50, IntClust, relapse event rate, and follow-up duration distributions against canonical cBioPortal `brca_metabric`.
3. **Disposition options (`UD02`):**
   - *Case A (Duplicates/longitudinal expansion of canonical METABRIC):* Deduplicate/aggregate strictly to unique patient level (`N ≈ 1,980–2,509`), retain provenance log explaining `15,054 → N_unique`, and align with literature!
   - *Case B (Synthetically augmented dataset):* **Quarantine synthetic rows from validation and final test completely!** At most, test whether synthetic training augmentation helps vs. canonical real patients (if permitted), while **final test and Q1 benchmarks MUST be evaluated exclusively on verified unique real patients**!
   - *Case C (Multi-cohort / genuine non-METABRIC records):* Document exact cohort composition, permissions, and site identifiers; evaluate cross-cohort generalization cleanly rather than mislabeling non-METABRIC patients as METABRIC.
4. **Molecular dimensionality resolution (`UD02`/`UD04`):** Determine whether the canonical analysis uses (i) the 34-column clinical+biomarker features alone, **or** (ii) integrates canonical cBioPortal METABRIC tabular gene-expression z-scores / CNA / somatic mutation panels (`N_genes` features) alongside clinical covariates. Note that `RQ2` (preventing high-dimensional genomic features from overpowering sparse clinical records) is **far stronger scientifically** if genuine multi-gene tabular expression/mutation features (e.g., PAM50-50, targeted ~300–500 breast cancer gene panel, or filtered mRNA z-scores) are fused with sparse clinical variables (`~12–18` features), while staying 100% within `RF20`'s tabular clinical-molecular scope!

## 4.2 Target & Outcome Leakage Firewall (`UD04`, `UD05`)

Every single column in the candidate dataset must pass a formal classification in `04_Features_Endpoints/features.csv` before entering preprocessing:

| Category | Examples in METABRIC | Mandatory firewall rule |
|---|---|---|
| **Identifiers / linkage** | `Patient ID`, `Sample ID`, `Cohort` | Used strictly for grouping/deduplication (`SPLIT####`); **HARD BLOCKED** from model feature tensors |
| **Outcome / Leakage variables (`RF06`)** | `Relapse Free Status`, `Relapse Free Status (Months)`, `Overall Survival Status`, `Overall Survival (Months)`, `Patient's Vital Status`, `Death from Cancer`, follow-up durations/dates | **HARD BLOCKED** from predictors $X$; only the designated endpoint tuple $(T, E)$ serves as training target $Y$ |
| **Clinical predictors (Modality A)** | `Age at Diagnosis`, `Menopausal State`, `Tumor Stage`, `Neoplasm Histologic Grade`, `Tumor Size`, `Lymph nodes examined positive`, `Nottingham prognostic index`, `Cellularity`, `Type of Breast Surgery`, `Laterality`, baseline adjuvant plan (`Chemotherapy`, `Hormone Therapy`, `Radio Therapy` — *with baseline-timing check!*) | Validated for baseline availability, unit consistency, and domain bounds; split into continuous vs. categorical sub-pathways (`RF10`) |
| **Molecular predictors (Modality B)** | `ER Status`, `ER status measured by IHC`, `PR Status`, `HER2 Status`, `HER2 status measured by SNP6`, `3-Gene classifier subtype`, `Pam50 + Claudin-low subtype`, `Integrative Cluster` (`IntClust 1–10`), `Mutation Count`, `TMB (nonsynonymous)`, plus tabular gene-level mRNA/CNA/mutations if adopted | Validated for genomic assay consistency and missingness; separated cleanly from Clinical Modality A |

**Special Q1 safeguard — Treatment & Composite Score Leakage:**
- Verify whether `Chemotherapy`, `Hormone Therapy`, `Radio Therapy`, or `NPI` could encode post-baseline information or missingness correlated with survival (`immortal-time` or `outcome-proxy` artifacts). Document clinical timing assumptions explicitly in `04_Features_Endpoints/leakage_firewall.md`.
- Note mathematical collinearity between `Nottingham prognostic index (NPI)` and `(0.2 × Tumor_Size_cm + Lymph_Node_Stage + Grade)`: document collinearity explicitly in `STEP-016` and verify how SHAP handles correlated predictors (e.g., TreeSHAP/interventional vs. conditional SHAP caveats).

## 4.3 Survival endpoint, right-censoring, and competing risks (`UD05`)

For primary survival formulation on METABRIC:
- Let $T_i > 0$ denote observed relapse-free follow-up duration in months (`Relapse Free Status (Months)`), and $E_i \in \{0, 1\}$ denote relapse status (`1 = Recurred`, `0 = Not Recurred / Censored`).
- **Boundary & data hygiene rules:**
  - Identify records with missing $T_i$, missing $E_i$, or $T_i \le 0$. Never silently assign $T_i = 0$ or drop rows without reconciling counts (`acquired = retained + excluded`). Document exact handling (e.g., small $\epsilon$ only if same-day surgery/relapse verified, otherwise exclude missing-outcome cases under pre-registered rule).
- **Competing-risk audit (`DeepHit` vs. `DeepSurv`):**
  - Check whether METABRIC `Not Recurred` (`E = 0`) patients include patients who **died of breast cancer or other causes without recorded relapse** (`Overall Survival Status == Deceased` while `Relapse Free Status == Not Recurred`)!
  - If non-trivial death-without-relapse occurs, treating those deaths as standard non-informative right-censoring in a Kaplan-Meier / Cox / DeepSurv model overestimates cumulative relapse incidence! Therefore:
    - **Primary single-event RFS formulation (`DeepSurv` / single-risk `DeepHit`):** Event = Relapse ($E=1$); all non-relapse exits censored ($E=0$), clearly labeled **Cause-Specific Relapse Hazard**.
    - **Competing-risk sensitivity / `DeepHit` dual-event formulation (`UD05`):** Event 1 = Relapse, Event 2 = Death without Relapse, Censored = Alive & Relapse-Free at last follow-up — directly exploiting `DeepHit`'s native competing-risk design (`[14]`)!
- **Reconciling Proposal Form binary classification (`RF07`):**
  - When benchmarking Proposal baselines (`LR`, `RF`, `SVM`, `XGBoost`) on binary relapse (`Recurred` vs. `Not Recurred`), **prohibit** naive all-time binary labels unless adjusted for censoring! Evaluate binary comparators on fixed clinical horizons $t^* \in \{36, 60, 120\}$ months using either (a) **IPCW-weighted binary evaluation** across all patients, or (b) **uncensored-by-$t^*$ landmark cohort** with explicit disclosure of sample attrition and sensitivity comparison against IPCW.

## 4.4 Leakage-safe preprocessing contract (`UD06`)

1. **Pre-split deterministic harmonization only:** Schema renaming, canonical category string cleanup (e.g., merging case/whitespace variants in `PAM50` or `IntClust`), unit standardization, and structural type casting may precede splitting because they use **zero** cross-patient statistics.
2. **Strict training-only fitted transforms (`PP####`):** Every statistical parameter is computed on the **training partition only** (and inside each inner CV fold during tuning!):
   - Missing-value indicators (`is_missing_<col>`) generated per approved rule, plus training-fitted imputation (`IterativeImputer`/MICE, KNN, or median/mode; with explicit `"Missing"` category level for categorical molecular/clinical attributes so MNAR missingness is preserved rather than erased!).
   - Numerical transformations (e.g., `log1p` for right-skewed `Mutation Count`, `Lymph nodes examined positive`, `Tumor Size`) and training-fitted scaling (`StandardScaler` / `RobustScaler` / `QuantileTransformer`).
   - Categorical vocabulary freeze (`CLS/CAT` integer IDs with dedicated `<UNK>` and `<MISSING>` tokens for entity embeddings).
   - High-dimensional molecular filtering/encoding (if gene matrices adopted: training-only variance filter / MAD selection / training-fitted PCA or autoencoder; **never** select top-$k$ prognostic genes using validation or test outcomes!).
3. **Serialization & verification:** Save the complete fitted `PP####` pipeline artifact + SHA-256 hash; verify zero NaNs, finite ranges, unchanged raw hashes, and invariant output schemas across validation and locked test sets.

## 4.5 Leakage-safe grouped splitting & lockbox protocol (`UD07`)

1. **Connected-component grouping first:** Build a linkage graph connecting rows sharing `Patient ID`, `Sample ID`, or exact/near-duplicate feature signatures. Allocate **connected components**, never individual rows, across partitions.
2. **Partition architecture (`UD07`):**
   - Primary split structure: **70% Training / 15% Validation / 15% Held-Out Final Test** (or **80% Development [5-fold stratified grouped CV] / 20% Locked Held-Out Final Test**, reconciled under `UD07`), stratified jointly on **event status ($E$)**, **follow-up time quantile**, and **molecular subtype (`PAM50` / `ER` status)** so rare relapse/subtype strata are balanced across splits.
   - If multi-seed stability is tested via repeated splits vs. fixed locked test: keep **one strictly sealed final test lockbox (`15%–20%`)** completely untouched until `G11`, and run multi-seed / cross-validation comparisons inside the development pool!
3. **Diagnostic balance & lockbox checks:** Before `G07` PASS, prove mathematically: (i) zero patient/duplicate overlap across splits, (ii) consistent event rates, median follow-up (reverse Kaplan-Meier censoring distribution), and clinical/molecular feature distributions across train/val/test, and (iii) cryptographic sealing / access logging of the final test partition until `G11`.

## 4.6 Versioned dataset release and change-control protocol

Every `REL####` manifest binds `DS####`, `FEATREL####`, `SPLIT####`, `PP####` (plus serialized training-only fit state SHA-256), sample counts, excluded record IDs, and code git commit. No derived release overwrites an earlier release.

| Material change event | Mandatory recovery & re-gating action |
|---|---|
| Upstream dataset or duplicate correction (`15,054` audit) | Issue new `DS####`; re-run leakage/endpoint audit (`G04`–`G06`) and rebuild `SPLIT####` (`G07`) |
| Predictor inclusion/exclusion or modality reassignment | Issue new `FEATREL####`; mark `G05–G14` `STALE`; rerun affected splits, preprocessing, and experiments |
| Change in grouping graph or split membership | Issue new `SPLIT####` and `REL####`; reassess `G07` onward; **any prior test observation remains permanently disclosed** |
| Change in imputation, scaling, or molecular dimensionality filter | Issue new `PP####` and `REL####`; run new `EXP####` for any fair comparison |
| Discovery of leaked duration/outcome column post-training | Halt reporting immediately; invalidate affected `MODEL####`/`EVAL####`; purge leaky feature under new `FEATREL####` |

<a id="os-05"></a>
# 5. Multimodal survival modeling and experiment operating system

## 5.1 Fair benchmarking & ablation ladder (`UD08`, `UD09`, `UD13`)

To establish Q1-grade causal/mechanistic clarity for `RQ1` and `RQ2`, models must follow a strictly controlled **Ablation & Baseline Ladder** using identical `REL####` splits, identical anti-leakage features, and fair validation-only hyperparameter budgets:

| Tier | Model family | Purpose (`RQ` link) | Required implementation / parity controls |
|---|---|---|---|
| **T1: Classical Survival** | `Cox-PH` (ElasticNet/Ridge); `Random Survival Forest (RSF)`; `XGBoost-Cox / AFT` | Clinical survival state-of-the-art (`O5`, `RQ1`) | Regularized Cox via `lifelines`/`scikit-survival`; tuned tree depth/min-samples/regularization on validation |
| **T2: Proposal Binary Comparators** | `Logistic Regression`; `Random Forest`; `SVM`; `XGBoost` | Reconcile Proposal Form (`RF07`) cleanly (`O5`) | Evaluated on censoring-honest $t^*$-month horizon / IPCW cohorts; never compared unfairly on mismatched sample counts |
| **T3: Unimodal Deep Survival** | `Clinical-Only DeepSurv/DeepHit`; `Molecular-Only DeepSurv/DeepHit` | Quantify individual modality predictive ceilings (`RQ1`) | Matched depth, dropout, optimizer, and embedding widths relative to proposed branches |
| **T4: Naive Multimodal Fusion** | `Early Concatenation DNN`; `Late Score/Feature Fusion DNN` | Control benchmarks to isolate value of attention/gating (`RQ2`) | Identical dual encoders; differs **only** in fusion mechanism (concat vs. score average vs. cross-attention+gate) |
| **T5: Proposed Architecture** | **Dual-Branch Feature-Embedded Cross-Attention & Gated Fusion Survival Network (`DeepSurv` & `DeepHit` heads)** | Primary contribution (`O2–O4`, `RQ1–RQ2`) | Separate continuous numerical projections + categorical entity embeddings + molecular profile encoder → bidirectional/asymmetric cross-modal attention → learnable sigmoid/softmax modality gate → survival head |

## 5.2 Mathematical & architectural specification contract

Before `G09`, `06_Models/architecture_spec.md` must resolve without placeholders:
1. **Input Representation Pathways (`RF10`):**
   - *Continuous Clinical Tokens:* e.g., per-feature linear/periodic embedding or residual MLP ($d_{\text{model}}$ width) with missingness masks so each clinical indicator (`Age`, `NPI`, `Tumor Size`, `Lymph nodes`) retains an interpretable token identity for cross-attention and attention maps!
   - *Categorical Clinical & Molecular Subtype Embeddings:* learned lookup embeddings (`nn.Embedding`) for `Grade`, `Stage`, `Cellularity`, `ER/PR/HER2`, `PAM50`, `IntClust 1–10` (with dedicated `<MISSING>` index).
   - *Molecular Omics Encoder (if high-dim gene panels adopted under `UD02`/`UD04`):* pathway-grouped or regularized bottleneck projection compressing $D_{\text{mol}} \gg D_{\text{clin}}$ down to $K_{\text{mol}}$ semantic tokens matching embedding dimension $d_{\text{model}}$—directly preventing raw parameter imbalance!
2. **Cross-Modal Attention & Gated Fusion (`RF11`):**
   - Multi-head cross-attention where Clinical tokens query Molecular tokens ($C \leftarrow \text{MHA}(Q_C, K_M, V_M)$) and Molecular tokens query Clinical tokens ($M \leftarrow \text{MHA}(Q_M, K_C, V_C)$), followed by residual LayerNorm and a **learnable modality gate** $g = \sigma(W_g [z_C \parallel z_M] + b_g)$ producing $z_{\text{fused}} = g \odot z_{C \to M} + (1 - g) \odot z_{M \to C}$ (or bimodal gated tensor interaction).
   - Export attention matrices $\mathbf{A}_{C \to M}, \mathbf{A}_{M \to C}$ and gate distributions $g$ per patient for `RQ2` dominance audits and `RQ3` visualizations!
3. **Survival-Aware Loss Formulations (`RF12`, `UD09`):**
   - **DeepSurv (Continuous-Time Cox Proportional Hazards):** Let $\hat{\eta}_\theta(x_i)$ be the fused log-risk prediction, $E_i \in \{0, 1\}$ the relapse indicator, and $\mathcal{R}(T_i) = \{j : T_j \ge T_i\}$ the risk set at observed time $T_i$. Minimize regularized negative Cox partial log-likelihood:
     $$\mathcal{L}_{\text{Cox}}(\theta) = -\frac{1}{N_{E=1}} \sum_{i : E_i = 1} \left( \hat{\eta}_\theta(x_i) - \log \sum_{j \in \mathcal{R}(T_i)} \exp(\hat{\eta}_\theta(x_j)) \right) + \lambda \|\theta\|_2^2$$
     Pair with training-fitted **Breslow cumulative baseline hazard** $\hat{H}_0(t) = \sum_{T_i \le t, E_i=1} \frac{1}{\sum_{j \in \mathcal{R}(T_i)} \exp(\hat{\eta}_\theta(x_j))}$ (fitted strictly on training split) to yield calibrated survival curves $\hat{S}(t \mid x) = \exp(-\hat{H}_0(t) \exp(\hat{\eta}_\theta(x)))$.
   - **DeepHit (Discrete-Time Survival / Competing Risks):** Discretize follow-up horizon into $M$ ordered intervals $\{t_1, \dots, t_M\}$; output joint probability mass $\hat{p}(t_m, k \mid x)$ over time bin $m$ and cause $k \in \{1, \dots, K\}$ ($K=1$ single relapse event; $K=2$ relapse vs. competing death). Optimize composite likelihood + concordance ranking loss:
     $$\mathcal{L}_{\text{DeepHit}} = \mathcal{L}_{\text{NLL-censored}} + \alpha \sum_{k=1}^{K} \sum_{i \neq j} \mathbb{I}(E_i = k, T_i < T_j) \exp\left(-\frac{\hat{F}_k(T_i \mid x_i) - \hat{F}_k(T_i \mid x_j)}{\sigma}\right)$$
     where $\hat{F}_k(t \mid x) = \sum_{s \le t} \hat{p}(s, k \mid x)$ is the cause-specific cumulative incidence function (CIF).
   - **Batch-Size Caution for Survival Losses:** Cox partial likelihood and DeepHit ranking loss depend on pairwise comparisons inside each minibatch! Small minibatches with few observed relapse events ($E=1$) cause noisy/undefined gradients. Enforce **event-stratified batch sampling** or sufficiently large minibatches (`batch_size >= 128` / full-batch if $N \approx 1400$ training patients!) and fail validation if an empty-event minibatch occurs silently.

## 5.3 Configuration contract (`T14`), multi-seed policy, and checkpoints

Every launched `EXP####` stores an immutable `config.yaml` and `run_manifest.json` capturing:
- **Identity & lineage:** `EXP####`, `RQ`, comparison factor, parent `EXP`, git commit hash, `REL####` + `FEATREL####` + `SPLIT####` + `PP####` SHA-256 hashes.
- **Model & loss:** architecture variant, $d_{\text{model}}$, attention heads, dropout, gate type, loss family (`deepsurv` / `deephit`), time-grid bins, ranking weight $\alpha$, regularization.
- **Training & determinism:** fixed random seed(s), `torch.use_deterministic_algorithms` / framework determinism state, optimizer, LR, cosine/plateau schedule, batch size / stratified sampler, max epochs, early stopping criterion (**strictly validation loss / validation C-index, NEVER test!**).
- **Checkpoints (`CKPT####`):** Save model weights, optimizer/scheduler state, training-fitted Breslow estimator (for DeepSurv!), epoch/step, monitored validation metric, and SHA-256 checksum. Verify interruption/restore before launching the multi-seed experiment matrix (`STEP-026`). Retain all diverged, NaN-loss, or OOM attempts honestly in `07_Experiments/experiment_registry.csv`.

## 5.4 Fair comparison invariants and failure recovery

All cross-model claims (`RQ1`, `RQ2`) must satisfy five **fair comparison invariants**: (1) identical `REL####` split and predictor set `FEATREL####`, (2) equal validation-only tuning effort/budget across competing families (`Cox-PH`, `RSF`, `XGBoost`, unimodal MLPs, early/late fusion, proposed cross-attention), (3) identical random seed schedule, (4) identical evaluation code and horizon grid, and (5) explicit disclosure if any hyperparameter or data augmentation differs as the sole intended experimental factor. On OOM, NaN gradient, or Colab disconnect: quarantine the incomplete checkpoint, restore solely from a hash-verified backup, log `T15` `failure_report.md`, and never fabricate interrupted learning curves.

<a id="os-06"></a>
# 6. Feature-modality governance, survival endpoint integrity, and XAI quality assurance

*(Domain-authentic governance for multimodal tabular-molecular cancer survival modeling: in clinical-genomic survival prediction, critical methodological errors arise from **outcome-proxy feature leakage, genomic/clinical ontology mismatches, misclassified censoring/competing deaths, and unfaithful post-hoc XAI narratives**.)*

## 6.1 Clinical-molecular feature taxonomy & biological consistency (`UD04`)

1. **Per-variable specification (`04_Features_Endpoints/features.csv`):** Each accepted predictor defines: `FeatureID (FEAT####)`, canonical column name, `Modality (clinical | molecular)`, `DataType (continuous | ordinal | nominal | binary | high_dim_omics)`, biological unit, permissible range/vocabulary, expected missingness strategy, leakage clearance sign-off, and clinical rationale.
2. **Cross-variable biological coherence audits (`STEP-016`):**
   - Verify `NPI` consistency against tumor size (cm), lymph-node status, and histologic grade where all components are non-missing.
   - Audit concordance between `ER Status` (clinical) vs. `ER status measured by IHC` and `3-Gene classifier` / `PAM50` (`Basal` vs. `ER+` Luminal) to detect corrupt or scrambled rows (a key signature of synthetic/shuffled Kaggle tables!).
   - Verify `IntClust 1–10` (`4ER+`, `4ER-`, etc.) and `Pam50 + Claudin-low` exact category vocabularies. Document discrepancies without silently overwriting raw source files.

## 6.2 Survival endpoint & censoring integrity QA (`UD05`, `STEP-017`)

1. **Follow-up completeness audit (Reverse Kaplan-Meier):** Quantify median follow-up time and censoring patterns overall and across subtypes/cohorts.
2. **Relapse vs. Overall Survival cross-audit:** Cross-tabulate `Relapse Free Status` $\times$ `Overall Survival Status` $\times$ `Death from Cancer` (if present in dataset). Explicitly flag patients coded `Not Recurred` + `Deceased` (potential competing risk or unrecorded relapse prior to death!) and verify duration invariants ($T_{\text{RFS}} \le T_{\text{OS}}$ up to rounding tolerance). Any record where $T_{\text{RFS}} > T_{\text{OS}}$ signals upstream coding corruption and must be audited and documented before `G06` PASS.
3. **Quarantine & exclusion ledger:** Every excluded record (missing target, invalid negative duration, unresolvable coding error) receives an explicit reason code in `04_Features_Endpoints/reviews/endpoint_audit.md`, guaranteeing full sample-count reconciliation ($N_{\text{raw}} = N_{\text{unique\_patients}} = N_{\text{retained}} + N_{\text{excluded}}$).

## 6.3 XAI faithfulness, stability, and biological alignment QA (`UD15`, `STEP-036`)

To meet Q1 standards for `RQ3`, interpretability cannot rely on anecdotal inspection of one beeswarm plot. Every XAI pipeline (`XAI####`) must pass four quantitative QA checks:
1. **Attribution Stability (Cross-Seed & Bootstrap):** Compute pairwise Spearman rank correlation ($\rho$) and Top-$k$ ($k \in \{5, 10\}$) Jaccard similarity of global SHAP feature rankings across independent training seeds (`EXP` replicates) and test bootstrap resamples. Report instability honestly if correlated features (`NPI` vs. `Lymph nodes` vs. `Tumor size`) swap ranks across seeds!
2. **Causal/Predictive Faithfulness (Perturbation Fidelity):** Measure degradation in test C-index and predicted risk score $\Delta \hat{h}$ when masking/permuting the Top-$k$ SHAP-ranked features (or highest cross-attention tokens) vs. equal numbers of randomly selected or bottom-ranked features (`AOPC` / comprehensiveness & sufficiency curves). An explanation whose top features fail to beat random masking fails XAI faithfulness QA!
3. **Cross-Modal Attention Collapse Check (`RQ2`):** Compute Shannon entropy and effective modality weight share of $\mathbf{A}_{C \to M}$, $\mathbf{A}_{M \to C}$, and gate activations $g$ across patients to prove attention does not collapse to near-uniform weights or a single degenerate token.
4. **Biological Alignment & Early vs. Late Trajectory Audit (`RQ3`):** Map top-ranked clinical and molecular drivers to established breast oncology mechanisms (e.g., proliferative/basal early relapse drivers vs. ER+/Luminal late recurrence risk drivers, `NPI`, lymph node burden, `IntClust` high-risk subgroups like `IntClust 5` [HER2] / `IntClust 10` [Basal] / `IntClust 2` [11q13/14 amplifications], `TP53`/`PIK3CA` if gene-level mutations included) with qualified clinical/literature verification (`P####` citations)—explicitly distinguishing **predictive association** from causal biology.

<a id="os-07"></a>
# 7. Survival, classification, calibration, and statistical evaluation protocol

## 7.1 Protocol before training; freeze at `G11`

Draft `09_Evaluation/protocol.md` at `STEP-024` (`G09`). At `STEP-031` (`G11`), freeze permanently before **any** final-test inference:
- Selected `MODEL####` / `CKPT####` (plus exact comparator `MODEL####`s evaluated on the locked test set, selected via pre-declared validation metric!).
- Risk-stratification thresholds (e.g., training/validation tertiles or maximally selected rank statistics cutpoints—**never** tuned on test outcomes!).
- Harmonized binary classification probability threshold (e.g., validation Youden index or pre-fixed target recall/precision operating point at horizon $t^*$).
- Time horizons $t^* \in \{36, 60, 120\}$ months (3-, 5-, and 10-year relapse horizons) and censoring-weighting estimator (`Kaplan-Meier` censoring model for Uno's C / IPCW AUC / Brier).

## 7.2 Mandatory evaluation suite (`RF07`, `RF13`, `UD14`)

All primary results must report **every** mandatory family below on the locked test partition—never selectively hiding weak horizons or poor calibration:

| Metric category | Required measures | Exact mathematical / implementation contract |
|---|---|---|
| **Survival Discrimination** | `Harrell's C-index`; `Uno's IPCW C-index`; `AUC(t)` at $t \in \{36, 60, 120\}$ mo | Specify tie-handling, risk-score sign convention, and censoring survival estimator $\hat{G}(t)$ fitted cleanly without test target leakage; Uno's C corrects Harrell's upward bias under heavy censoring |
| **Calibration & Overall Accuracy** | `Integrated Brier Score (IBS)`; `Brier Score(t)` at $36, 60, 120$ mo; `Calibration Slope` & `Observed vs. Predicted S(t)` plots; `D-calibration` | Quantifies whether $\hat{S}(t \mid x)$ probabilities match observed Kaplan-Meier relapse-free survival across deciles/quartiles; include null Kaplan-Meier reference Brier score / `R²_BS` skill score |
| **Risk Stratification** | Kaplan-Meier curves by validation-frozen risk strata (Low / Int / High); Log-rank $p$-value; Cox Hazard Ratio (`HR`, 95% CI) | Validate separation of early-stage vs. late-stage hazard trajectories (`RF19`); test proportional hazards assumption |
| **Harmonized Binary Metrics (`RF07`)** | `Accuracy`, `Precision`, `Recall`, `F1-Score`, `ROC-AUC`, `PR-AUC`, `Confusion Matrix` | Evaluated at frozen threshold & horizon $t^*$ using IPCW weighting or disclosed uncensored-$t^*$ subcohort; explicitly report TP/FP/FN/TN and censoring exclusions |
| **Modality Dominance (`RQ2`)** | Gate distribution $g$; branch gradient norm ratio $\|\nabla_C \mathcal{L}\| / \|\nabla_M \mathcal{L}\|$; Shapley Modality Attribution Share | Quantifies balance between clinical and molecular branches across Early Concat vs. Late Fusion vs. Cross-Attention Gated Fusion |
| **Compute & Runtime** | Parameter count, training time, single-patient & batch inference latency (ms), peak memory | Separately report hardware context (`GPU`/`CPU`); do not conflate training epochs with inference time |

## 7.3 Uncertainty estimation & paired hypothesis testing

1. **Two levels of uncertainty (Q1 standard):**
   - *Model training stochasticity:* Mean $\pm$ SD (or median + IQR) across $K \ge 5$ pre-registered random initialization seeds.
   - *Finite test-sample uncertainty:* Non-parametric stratified bootstrap ($B = 1000+$ resamples of unique patients in the locked test partition, stratified by $E_i$) yielding 95% bias-corrected/percentile confidence intervals for `C-index`, `Uno's C`, `IBS`, `AUC(t)`, and binary `F1`/`ROC-AUC`.
2. **Paired comparative tests:** Test performance differences ($\Delta \text{C-index}$, $\Delta \text{IBS}$, $\Delta \text{AUC}(t)$) between the proposed model and each primary baseline (`Cox-PH`, `RSF`, `XGBoost`, `Clinical-MLP`, `Molecular-MLP`, `Early-Concat`, `Late-Fusion`) using paired bootstrap confidence intervals / permutation tests (and DeLong test for uncensored fixed-horizon AUCs), applying Holm-Bonferroni correction across planned comparisons (`UD14`).

## 7.4 Subgroup, robustness, and error analysis (`STEP-036`)

- Evaluate stratified performance across clinical/molecular subgroups (`PAM50` subtypes, `ER+` vs. `ER-`, `Stage I/II` vs. `Stage III`, `Age <= 50` vs. `> 50`, low vs. high missingness burden).
- Stress-test missingness & modality dropout (masking clinical subsets or molecular markers at test time) to directly test `RG5` ("fragility under missingness").
- **Audit and exposure failure recovery (`§7.5`):** If an evaluator bug (e.g., inverse risk-score sign in C-index or inverted IPCW weights) is discovered after test evaluation, preserve the defective `EVAL####` record, patch and unit-test `src/relapse_net/`, issue a new `EVAL####`, and disclose the software bug transparently. Conversely, if **any** model selection, architecture tweak, threshold change, or feature pruning occurs after observing test scores, the test partition is permanently **development-exposed**—report any subsequent run strictly as **post-hoc exploratory analysis** unless an untouched external cohort (e.g., TCGA-BRCA/SCAN-B under compatible features) is validly introduced.

## 7.5 Mathematical definitions & censoring integrity rules

- **Harrell's vs. Uno's IPCW C-index:** Given predicted risk score $\hat{r}_i$ (higher = earlier relapse), Harrell's C measures concordant comparable pairs $(i, j)$ with $E_i = 1, T_i < T_j$:
  $$C_{\text{Harrell}} = \frac{\sum_{i,j} E_i \mathbb{I}(T_i < T_j)\left[\mathbb{I}(\hat{r}_i > \hat{r}_j) + 0.5\mathbb{I}(\hat{r}_i = \hat{r}_j)\right]}{\sum_{i,j} E_i \mathbb{I}(T_i < T_j)}$$
  Uno's IPCW C-index weights each comparable pair by $\hat{G}(T_i)^{-2}$ (Kaplan-Meier censoring survival estimate $\hat{G}(t)$ computed cleanly up to max horizon $\tau$) so censoring distribution shifts do not bias concordance.
- **Time-Dependent Brier Score & IBS:** With IPCW weights accounting for censoring before horizon $t$:
  $$BS(t) = \frac{1}{N} \sum_{i=1}^{N} \left[ \frac{\hat{S}(t \mid x_i)^2 \mathbb{I}(T_i \le t, E_i = 1)}{\hat{G}(T_i)} + \frac{(1 - \hat{S}(t \mid x_i))^2 \mathbb{I}(T_i > t)}{\hat{G}(t)} \right], \quad \text{IBS} = \frac{1}{t_{\max} - t_{\min}} \int_{t_{\min}}^{t_{\max}} BS(t)\,dt$$
  Report alongside the Kaplan-Meier null reference Brier score ($BS_{\text{KM}}(t)$) and Brier Skill Score $BSS(t) = 1 - BS(t)/BS_{\text{KM}}(t)$ so readers immediately verify whether the model beats an uninformative marginal survival curve.

<a id="os-08"></a>
# 8. Research prognostic prototype, TRIPOD+AI alignment, and reproducibility

## 8.1 Prognostic & XAI research prototype contract (`STEP-037`)

Build a clean, config-driven inference & explanation entry point (`src/relapse_net/predict.py` + thin CLI in `13_Automation/`) that:
1. Accepts a schema-validated patient clinical-molecular JSON/CSV record matching `FEATREL####`.
2. Verifies SHA-256 hashes of frozen `PP####`, `MODEL####`, and baseline hazard/time-grid artifacts at startup—failing immediately on mismatch.
3. Outputs: (i) predicted calibrated relapse-free survival trajectory $\hat{S}(t \mid x)$ across horizons (e.g., 1, 3, 5, 10 years), (ii) continuous risk score & validation-frozen risk tier (`Low / Intermediate / High`), (iii) binary horizon flag (if enabled), (iv) patient-level SHAP waterfall attribution + cross-modal attention heatmap, (v) explicit count/names of imputed missing inputs, and (vi) a mandatory persistent warning: **"RESEARCH PROTOTYPE ONLY — NOT VALIDATED FOR CLINICAL DIAGNOSIS, PROGNOSIS, OR TREATMENT DECISIONS."**

## 8.2 Optional interactive defense demonstration (`S16`, `UD21`–`UD24`)

If the researcher and supervisor explicitly confirm under `UD21` that an interactive web dashboard/showcase (e.g., Streamlit/Gradio/FastAPI) will be demonstrated at the CSE499 defense, stage `S16` (`STEP-047`–`STEP-049`, gate `G17`) governs it strictly as a **thin presentation wrapper** calling `STEP-037` unchanged:
- Startup SHA-256 verification of frozen `MODEL####`, `PP####`, `FEATREL####`, and baseline hazard/time-grid artifacts; refuses to start on mismatch.
- Mandatory numerical parity testing comparing live web API outputs against `STEP-037` CLI outputs on permitted inputs within approved tolerance ($\le 10^{-6}$ risk score difference).
- Displays frozen locked-test metrics (`EVAL####`) transparently on an "About this model" panel—never tune thresholds or swap models for visual appeal.
- Zero persistent storage of uploaded patient rows; curated synthetic/de-identified sample cases only (`UD23`); offline local container + screen recording fallback ready before defense (`T30`). If not adopted, record a formal non-adoption `DEC####` so `G16` does not stall.

## 8.3 Clean-environment reproducibility & TRIPOD+AI / PROBAST+AI audit (`STEP-038`)

- Execute clean-environment reproduction (`12_Documentation/reproduce.md`) verifying: (a) **Level 1 (Exact Inference & Metric Replay)** from frozen `REL####` + `MODEL####` producing bitwise/tolerance-matched `EVAL####` & `FIG####` outputs, and (b) **Level 2 (Full Retraining Replay)** verifying convergence within pre-declared seed tolerance.
- Complete full item-by-item **`TRIPOD+AI`** (Collins et al., *BMJ* 2024 transparent reporting of multivariable prediction models using AI) and **`PROBAST+AI`** (risk-of-bias self-audit across Participants, Predictors, Outcome, Analysis) tables in `11_Writing/`, directly elevating the thesis to Q1 journal submission readiness!

<a id="os-09"></a>
# 9. Writing, Q1 manuscript preparation, and submission operating system

## 9.1 Evidence-first Q1 writing discipline

Maintain one canonical claim ledger (`02_Literature/claims.csv`) and one writing registry (`11_Writing/writing_registry.csv`). Every numerical metric, sample count, $p$-value, C-index, or biological driver statement must link to a verified `P####`, `DS####`, `EXP####`, `EVAL####`, `STAT####`, or `XAI####` ID. Never write placeholder "expected C-index ~0.82" text in drafts—mark unresolved sections `Evidence pending` until `G12–G14` pass.

## 9.2 Dual-output pathway: CSE499 thesis (`STEP-043`) & Q1 manuscript (`STEP-044`)

Keep thesis completion (`G15 / thesis` at `STEP-042`) independent of external journal peer-review turnaround (`G15 / paper` at `STEP-044`), while sharing one unified frozen evidence base:

| Writing component | Required verified inputs | Q1-grade acceptance bar |
|---|---|---|
| **Abstract & Introduction** | `O1–O6`, `RQ1–RQ3`, verified `[1]–[16]` + systematic `P####`, `GAP####` | Bounded novelty; explicitly reconciles binary vs. survival literature without fabricated gap claims |
| **Cohort & Anti-Leakage Methods** | `DS####` provenance report (`15,054` audit), `FEATREL####` firewall, `SPLIT####`, `PP####` | Complete patient/row flow diagram (CONSORT/TRIPOD style), exact handling of duplicates/missingness/censoring |
| **Architecture & Training** | `06_Models/`, `EXP####` configs, loss equations, multi-seed & ablation matrix | Reproducible equations, hyperparameter ranges, parity across classical/unimodal/fusion baselines |
| **Results & Statistical Inference** | `EVAL####`, `STAT####`, `FIG####`, `TAB####` | Discrimination (`C`, `Uno's C`, `AUC(t)`), calibration (`IBS`, curves), strata KM/HR, paired tests, negative results included |
| **XAI & Biological Discussion** | `XAI####`, `XAIQA####`, subgroup & failure analysis, `PROBAST+AI` | Faithfulness + seed stability reported alongside biological alignment; observational confounding & limitations explicit |
| **Supplements & Availability** | `TRIPOD+AI` checklist, `reproduce.md`, Git/Zenodo pointers | Lawful data-access instructions (e.g., cBioPortal/EGA) and full code/config availability |

## 9.3 Figures, tables, citations, and feedback governance

- Generate all plots (`FIG####`: Kaplan-Meier survival curves, calibration reliability curves, time-dependent `AUC(t)` / `Brier(t)` trajectories, ablation forest plots, SHAP summary/waterfall plots, cross-modal attention heatmaps) programmatically from frozen CSV/JSON outputs in `09_Evaluation/`, storing generation commands and SHA-256 data hashes in `10_Figures_Tables/assets.csv`.
- Verify 100% of citations in `11_Writing/` against the audited `02_Literature/references.bib` (`UD19`).
- Track real supervisor/reviewer comments in `11_Writing/reviews/` (`T24`). Because `Title Defense Evaluation Report.pdf` p. 10 is blank (`RF22`), generate zero fabricated comments.

## 9.4 Revision, peer-review rebuttal, and document-scoped `G15` separation

Execute technical review, evidence/claim audit, citation check, terminology reconciliation (`DeepSurv`/`DeepHit`, `Uno's C`, `IBS`), formatting inspection, and supervisor review. **`G15` is assessed independently per document:** `G15 / thesis` at `STEP-042` gates CSE499 thesis submission (`STEP-043`) and never awaits journal drafting; `G15 / paper` at `STEP-044` gates Q1 journal submission. If journal submission is deferred post-defense, record a formal supervisor-approved deferral disposition rather than inventing a premature `PASS`. If journal reviewers request new ablations or subgroup checks, re-enter the gated workflow under new `EXP####` / `EVAL####` IDs without silently overwriting archived thesis evidence.

<a id="os-10"></a>
# 10. Version control, two-phase environment, and artifact storage

## 10.1 Storage tiers & Git safety

| Tier | Contents | Policy |
|---|---|---|
| **Source & Metadata (Git)** | `src/relapse_net/`, `tests/`, `environment/` locks, `config.yaml`s, registries (`.csv`), docs, specs, aggregate metrics, figure scripts | Versioned with semantic commit prefixes (`docs:`, `data:`, `feature:`, `split:`, `model:`, `exp:`, `eval:`, `xai:`, `writing:`, `fix:`) |
| **Restricted Data** | Raw dataset files (`15,054` CSV / cBioPortal / EGA files), linkage ID maps, derived `REL####` matrices | Access-controlled local/encrypted drive; **excluded** from public Git via `.gitignore` unless dataset license explicitly permits public mirroring (`UD03`) |
| **Artifact Store** | Trained checkpoints (`CKPT####`), exported models, full patient-level prediction/SHAP matrices | Versioned external/artifact storage with SHA-256 verification and backup; never solely in ephemeral Google Colab `/content` scratch! |
| **Immutable Archive (`15_Archive/`)** | Final thesis PDF, Q1 manuscript bundle, submission receipts, frozen code tag, `TRIPOD+AI` supplement | Tag-locked immutable release (`ARCH####`) with tested restore proof |

## 10.2 Two-phase environment readiness

- **Phase 1 (`STEP-002` → `G02`):** Minimal pinned data-audit environment (`environment/data/`: Python, `pandas`, `numpy`, `scipy`, `pyarrow`/CSV tools, `scikit-learn` non-DL utilities, checksum/schema validator) tested on synthetic fixtures *before* raw data inspection.
- **Phase 2 (`STEP-023` → `G09`):** Full modeling, survival & XAI environment (`environment/model/`: `PyTorch` or `TensorFlow`, `pycox`/`torchtuples`, `scikit-survival`, `lifelines`, `xgboost`, `shap`, `matplotlib`/`seaborn`, pinned CUDA/cuDNN or CPU determinism locks), preserving `environment/data/` hashes so earlier preprocessing manifests never drift silently.

## 10.3 Synchronization, Colab persistence, and recovery

Before launching remote/Colab compute: verify Git commit, authorized `REL####` manifest hash, exact `environment/model/` versions, and persistent destination storage (e.g., mounted Drive/institutional storage with automated periodic checkpoint sync). **Never leave sole weights or metrics inside ephemeral Colab `/content` scratch.** After compute: verify downloaded `CKPT####` / prediction SHA-256 hashes and update registries. On accidental sensitive-file commit or credential exposure, halt distribution immediately, rotate keys, and execute controlled Git history remediation.

<a id="os-11"></a>
# 11. Roles, clinical boundaries, and human decisions

| Role | Primary responsibility | Non-overridable decision boundary |
|---|---|---|
| **Lead Researcher (`Jahidul Islam`)** | Literature audit, data forensics, pipeline implementation, experiment execution, XAI analysis, drafting | Must not invent data provenance, alter configs post-launch, tune thresholds on test, or fabricate citations |
| **Supervisor & Co-Supervisor (`Dr. Md. Ali Hossain`, `Ms. Nazmun Nessa Moon`)** | Scope reconciliation (`UD01`), RQ/methodology approval, gate sign-off, thesis & Q1 submission authorization | Ratify any departure from `70/15/15`, endpoint choice, or novelty framing |
| **Clinical / Oncology Advisor (to be consulted/assigned if available)** | Validate clinical predictor eligibility (`UD04`), relapse/competing-death coding (`UD05`), biological plausibility of XAI (`UD15`) | AI metrics and SHAP plots never substitute for qualified oncology review on clinical wording |
| **Method / Evaluation Reviewer** | Audit leakage firewall, split overlap=0, baseline parity, survival metric implementations, freeze integrity (`G11`) | Zero tuning allowed after test exposure |

**Human-Task & AI-Assisted Contracts:** Every human sign-off request states the exact `UD##`/`G##`, empirical options/tradeoffs, blocking step, and target evidence file. Any AI coding/drafting session operates under explicit constraints: verified inputs only, no unrequested predictor inclusion, no invented metrics/DOIs, and zero restricted patient data pasted into unapproved external services.

<a id="os-12"></a>
# 12. Daily research operations and risk governance

- **Session discipline (`T03`):**
  - *Start:* inspect `dashboard.md`, active `gates.csv`, open `UD##` blockers, and `git status`; select one bounded `STEP-###` whose exit prerequisites hold.
  - *Execute:* record commands, config hashes, random seeds, and anomalies as they occur; use dated batch IDs for literature/QA and `RUN####` IDs for training attempts.
  - *Closeout:* run automated validators, verify backup hashes for any newly created checkpoints/artifacts, preserve failures (`T15`), and write the exact next unblocked action.
- **Weekly review checklist:** verify `RQ1–RQ3` alignment, open `UD##` deadlines, `STALE` gate propagation, Colab/compute quota health, `XAIQA` stability checks, and backup restore readiness.

| Risk ID | Initial project risk theme | Early trigger | Mitigation / contingency |
|---|---|---|---|
| `RISK01` | `15,054`-row file reflects duplicated/synthetic patients (`UD02`) | Duplicate IDs/signatures or synthetic distribution artifacts at `STEP-013` | Deduplicate to canonical real patients; align with cBioPortal METABRIC (`N ≈ 1,980–2,509`); quarantine synthetics from test |
| `RISK02` | Compact 34-col biomarkers lack dimensional asymmetry for `RQ2` | `D_mol` $\approx$ `D_clin` at `STEP-014` | Integrate cBioPortal tabular mRNA/CNA/mutation panels (`UD02`/`UD04`) or explicitly bound `RQ2` to structured subtype vs. clinical fusion |
| `RISK03` | High non-relapse mortality biases single-event Cox/DeepSurv | Substantial `Not Recurred + Deceased` at `STEP-017` | Run `DeepHit` competing-risks + IPCW sensitivity (`UD05`) |
| `RISK04` | Ephemeral Colab session timeout loses long multi-seed runs | Runtime eviction prior to completion | Periodic `CKPT####` sync to persistent Drive/store + tested exact-restore (`STEP-026`) |
| `RISK05` | Correlated clinical covariates (`NPI`, `Tumor Size`, `Lymph nodes`) destabilize SHAP | Low cross-seed Spearman $\rho$ in `STEP-036` | Report grouped/interventional SHAP + stability metrics honestly (`§6.3`) |
| `RISK06` | Unverified seed references `[1]–[16]` propagate into thesis/paper | Mismatched DOIs/titles (`RF21`) | Mandatory forensic audit (`citation_audit.csv`, `UD19`) before `G03` |

<a id="os-13"></a>
# 13. Quality gates and completion criteria

## 13.1 Gate assessment rules

Every gate `G01–G17` begins `NOT ASSESSED` and evaluates strictly to **PASS** or **FAIL** in `01_Project_Management/gates.csv` and `reviews/G##_assessment_<date>.md`. `NOT ASSESSED`, `FAIL`, and `STALE` (when an upstream dataset, feature list, split, or preprocessor changes) all **block** dependent steps. Missing mandatory evidence = `FAIL` (no conditional passes). Low experimental performance on a valid, leakage-free run is **not** a gate failure; invalid methodology or leaked splits **are** gate failures.

## 13.2 Canonical gate matrix (`G01`–`G17`)

| Gate / step | Mandatory PASS evidence | Blocks if FAIL / STALE / NOT ASSESSED | Human approver |
|---|---|---|---|
| `G01` Scope & mandate / `001` | Verbatim titles; Proposal vs. Report delta reconciliation (`RF01–RF22`); `UD01–UD24` owners/deadlines; feedback status (`RF22`) | Repo policy adoption & research work | Supervisors + Researcher |
| `G02` Repository readiness / `003` | Folder contracts, `.gitignore`, blank `T01–T30`, canonical Appendix B CSVs (zero dummy rows), tested `environment/data/` | All operational data/literature intake | Lead Researcher |
| `G03` Literature & RQ lock / `009` | Logged PRISMA search/screening, audited `[1]–[16]` (`UD19`), supporting+contradicting `GAP####`, bounded `RQ1–RQ3` to metric map | Final dataset & architecture commitment | Supervisor |
| `G04` Dataset provenance & quality / `013` | `UD02–UD03` resolved (license, ethics waiver, `15,054` vs. METABRIC audit), SHA-256 raw inventory, duplicate/missingness/quality report | Feature engineering & splitting | Data Steward + Supervisor |
| `G05` Ontology, firewall & endpoint / `015` | `UD04–UD05` resolved: `features.csv` modality map, zero outcome/duration leakage firewall, censoring/competing-risk & horizon spec | Feature/endpoint QA & splitting | Clinical/Method Reviewer + Supervisor |
| `G06` Feature & endpoint QA / `018` | Cross-variable biological coherence (`ER`/`IHC`/`PAM50`, `NPI`), RFS vs. OS duration consistency, clean `FEATREL####` manifest & exclusions | Splitting & preprocessing | Clinical/Data Reviewer |
| `G07` Leakage-safe split / `020` | Connected-component patient/duplicate grouping, zero overlap proof, event/subtype/censoring balance report, sealed test lockbox | Fitted preprocessing & training | Supervisor + Data Lead |
| `G08` Preprocessing & release integrity / `021` | Raw unchanged, train-only fitted imputation/scaling/encoders, zero-NaN/schema tests, immutable `REL####` manifest & hashes | Model environment & baseline training | Data + Model Leads |
| `G09` Pipeline & baseline readiness / `026` | Approved `UD08–UD16`, pinned `environment/model/`, complete config validator, synthetic metric unit tests, smoke run + checkpoint restore proof | Full experiment matrix | Method Reviewer + Researcher |
| `G10` Experiment completion / `029` (repeated `030`) | Valid stopping rule, complete logs/config, verified `CKPT####` reload & Breslow/PMF integrity, `MODEL####` card, failed attempts retained | Eligibility for validation selection | Experiment Reviewer |
| `G11` Validation selection & test freeze / `031` | Complete ablation/baseline matrix on validation ONLY, frozen `MODEL####`/cutpoints/thresholds/protocol hashes, clean test-custody audit | Final held-out test execution | Supervisor + Evaluation Reviewer |
| `G12` Final quantitative evaluation / `035` | Locked-test `C-index`, `Uno's C`, `IBS`, `BS(t)`, `AUC(t)`, calibration, KM/HR, harmonized binary P/R/F1/AUC, bootstrap CIs, paired stats | Error/XAI synthesis & result claims | Evaluation Reviewer |
| `G13` XAI, error & limitations / `036` | XAI faithfulness & seed-stability (`XAIQA`), modality-dominance audit (`RQ2`), biological alignment (`RQ3`), subgroups, `PROBAST+AI`, bounded claims | Final prototype & manuscript writing | Clinical Advisor + Supervisor |
| `G14` Reproducibility & `TRIPOD+AI` / `038` | Fresh-environment replay matching `EVAL####`/`FIG####` within tolerance, documented retraining repeatability, complete `TRIPOD+AI` checklist | Thesis/paper submission readiness | Reproduction Reviewer |
| `G15` Submission readiness / `042` thesis; `044` paper | Complete document, verified claims/citations/assets, supervisor feedback resolution, institutional/journal format check, formal approval (assessed separately per document) | Respective submission (`043` or `044`) | Supervisor + Authors |
| `G16` Project completion / `046` | `G01–G15` current PASS, thesis receipt, paper submission or formal deferral, `G17` PASS or `UD21` non-adoption, verified `ARCH####` restore proof | Final project closure | Researcher + Supervisors |
| `G17` Optional web defense demo / `049` | Required **only if `UD21` confirms**: hash-verified `DEPLOY####` over `STEP-037`, parity vs. `EVAL`, privacy/disclaimer compliance, tested offline fallback, supervisor rehearsal | Live defense web demo (and `G16` if `UD21` required) | Supervisor + Deployment Owner |

## 13.3 Gate failure, STALE propagation, and completion deliverables

On any `FAIL` or upstream change (`DS`, `FEATREL`, `SPLIT`, `PP`, `protocol`): record failed criterion, evidence/hashes, owner, and mark all dependent downstream gates `STALE` in `01_Project_Management/gates.csv`. Return to the **earliest responsible step** rather than silently patching downstream metrics. Preserve failed assessments permanently and append new dated `ASSESS####` rows.

**Final project completion deliverables (`G16`):** verified source repository & two-phase environment locks; `DS####` provenance report (`15,054` vs. METABRIC resolved); zero-leakage `FEATREL####` & competing-risk audit; overlap-zero `SPLIT####` & train-fitted `PP####`; complete classical/unimodal/fusion/proposed `EXP####` & `CKPT####` records (including negative runs); frozen `EVAL####`, `STAT####`, and `XAI####`/`XAIQA####` reports; `STEP-037` prototype + `STEP-038` clean reproduction & `TRIPOD+AI`/`PROBAST+AI` audits; optional `G17` defense demo or non-adoption `DEC`; submitted CSE499 thesis + receipt; Q1 manuscript submission or approved deferral; immutable `ARCH####` snapshot with verified restore proof.

<a id="os-14"></a>
# 14. Template library (`T01`–`T30`)

Materialize blank, versioned templates under `14_Templates_Prompts/` at `STEP-003`. Every template carries header fields: `TemplateID, template_version, entity_id, owner, date, status, source_inputs, governing_section, sensitivity, reviewer`. Never prefill observations, metrics, or approvals.

| ID / template | Purpose / domain instance location | Required body fields |
|---|---|---|
| `T01` `readme.md` | Folder contract / each folder | Purpose; owner; inputs; contents; workflow/commands; outputs; sensitivity; related paths; governing section |
| `T02` `decision.md` | Resolve `UD##` / `01_Project_Management/decision_log/DEC####.md` | UD ref; question; PDF/source facts; options; evidence; tradeoffs; recommendation; actual human decision; approver/date; affected gates |
| `T03` `session.md` | Session log / `01_Project_Management/diary/` | Step/batch; objective; prerequisites; intended vs. actual outputs; checks; blockers; decisions; artifact sync; next unblocked action |
| `T04` `search.md` | Reproducible literature query / `02_Literature/searches/` | Database; exact syntax; date; coverage; filters; hit counts; export pointer; deduplication; limitations |
| `T05` `paper_summary.md` | Verified extraction / `02_Literature/summaries/P####.md` | Verified citation/DOI; cohort (`METABRIC`/other); sample size; modality features; leakage controls; split method; survival/ML model; censoring handling; metrics (`C-index`/`IBS`/`AUC`); XAI; locators; critique |
| `T06` `gap.md` | Gap verification / `02_Literature/gap_notes/GAP####.md` | Report/Proposal gap ref; hypothesis; search coverage; supporting & contradicting `P####`; feasibility; refined boundary; status; `RQ` links |
| `T07` `claim.md` | Claim audit / `02_Literature/claim_notes/CLAIM####.md` | Exact statement; scope; evidence IDs/locators; contradictions; uncertainty; allowed wording; verification status; writing locations |
| `T08` `dataset_card.md` | Source provenance & EDA / `03_Datasets/reports/DS####_card.md` | Origin/version; license/ethics; `15,054` vs. unique-patient audit; duplicate graph; event/censoring counts; missingness profile; biases; SHA-256 |
| `T09` `feature_endpoint_spec.md` | Ontology & firewall / `04_Features_Endpoints/endpoint_spec.md` | Modality map; predictor table; leakage firewall blacklist; target $(T, E)$ & competing-risk rules; clinical horizons; coherence rules; clinical sign-off |
| `T10` `feature_qa_batch.md` | Data/endpoint QA log / `04_Features_Endpoints/reviews/` | Audit scope; coding coherence checks (`NPI`, `ER`/`PAM50`); RFS vs. OS discrepancies; exclusions count reconciliation; `FEATREL####` hash; reviewer |
| `T11` `preprocessing.md` | Fit-isolated transform / `05_Preprocessing/reports/PP####.md` | Ordered transforms; missingness indicators; fit partition (`train` only); fit-state hash; transformed schemas/zero-NaN checks; limitations |
| `T12` `split.md` | Grouped split approval / `03_Datasets/splits/SPLIT####/report.md` | Input hash; connected-component patient/duplicate graph; algorithm/seed; target vs. actual counts; event/subtype/censoring balance; zero-overlap check; lockbox rule |
| `T13` `experiment.md` | Immutable run log / `07_Experiments/EXP####/README.md` | `RQ`/hypothesis; comparison factor; `REL####` & code hashes; config; budget/stopping; `RUN####` IDs; training/val trajectories; failures; conclusion |
| `T14` `config.yaml` | Executable config / `07_Experiments/EXP####/config.yaml` | Identity, data hashes, dual-branch/fusion/loss params, optimizer/seed/stopping, runtime lock, evaluation settings (nulls fail launch) |
| `T15` `failure.md` | Preserved failure report / owning folder `failure_report.md` | Symptoms/timestamp; affected IDs; logs; suspected cause; impact; recovery action; lost compute; prevention rule; status |
| `T16` `checkpoint.md` | Checkpoint & restore / `08_Checkpoints/manifests/` | `CKPT`/`EXP`/`RUN`; epoch; state components (weights, optimizer, Breslow/PMF state); SHA-256; backup pointer; restore-test evidence |
| `T17` `model_card.md` | Bounded model scope / `06_Models/cards/MODEL####.md` | Architecture, fusion/loss, `EXP`/`CKPT`/`REL`, feature-map hash, `EVAL` IDs, intended research use, clinical exclusions, subgroup limits |
| `T18` `evaluation.md` | Master evaluation / `09_Evaluation/EVAL####/report.md` | Freeze hashes; test coverage; `C-index`/`Uno's C`/`IBS`/`AUC(t)`/Calibration/KM-HR/Binary P-R-F1; bootstrap CIs; paired `STAT`; timing; deviations |
| `T19` `xai_error_review.md` | XAI QA & failure review / `09_Evaluation/EVAL####/xai_error_review.md` | `XAIQA` stability ($\rho$, Jaccard) & perturbation fidelity; attention-collapse check; biological concordance (`RQ3`); subgroup disparity & FN/FP case audit |
| `T20` `figure_table.md` | Reproducible asset / `10_Figures_Tables/specs/FIG####.md` | Purpose; source `EVAL`/`XAI`/`STAT` hash; command/script; units/CIs/aggregation; caption; visual inspection; writing links |
| `T21` `gate_audit.md` | Explicit gate outcome / `01_Project_Management/reviews/` | Gate ID; entity versions/hashes; criterion-by-criterion evidence & PASS/FAIL; corrective actions; assessor/date; human sign-off; invalidated descendants |
| `T22` `reproduce.md` | Clean replay & `TRIPOD+AI` / `12_Documentation/` | Clean environment; artifact checksums; replay commands; observed vs. archived metric agreement; `TRIPOD+AI`/`PROBAST+AI` summary |
| `T23` `writing_unit.md` | Evidence-linked section / `11_Writing/` | `WR####`; audience (`thesis` vs. `Q1 paper`); `RQ`s; `CLAIM`/`P`/`EVAL`/`FIG`/`TAB` IDs; limitations; unresolved items; review version |
| `T24` `review_response.md` | Supervisor/peer rebuttal / `11_Writing/reviews/` | Comment source/date; verbatim comment; technical analysis; edit location; added evidence/experiments; response text; status |
| `T25` `submission.md` | Submission verification / `11_Writing/` | Target (DIU CSE vs. Q1 journal); guidelines compliance; file SHA-256s; author sign-offs; disclosure statements; submission date & receipt |
| `T26` `archive.md` | Immutable release / `15_Archive/` | `ARCH####`; source tag; code/config/model/data hashes; access/license tiers; retention; restore test proof; owner |
| `T27` `prompt.md` | Auditable AI prompt / `14_Templates_Prompts/` | Role; objective; inputs; allowed outputs; prohibited edits; anti-hallucination constraints; verification checklist; human sign-off |
| `T28` `risk_meeting.md` | Milestone/risk review / `01_Project_Management/meetings/` | Attendees; gate progress; active `RISK####` triggers; decisions; action owners/dates; provisional forecast updates |
| `T29` `web_deployment.md` | Optional defense deployment / `16_Web_Demo/DEPLOY####.md` | `DEPLOY####`; platform; URL; commit/image digest; `MODEL`/`PP`/`FEATREL` hashes; privacy rules; parity & smoke reports; status |
| `T30` `demo_runbook.md` | Optional defense script / `16_Web_Demo/demo_runbook.md` | Defense date/venue; URL/access; curated sample IDs; talking points & research-only disclaimer; offline fallback command; recording path |

```yaml
# T14 Planning Skeleton Only — Null values prohibit experiment launch.
experiment_id: null
research_question_id: null
comparison_factor: null
approval_record: null
source_commit: null
data:
  release_id: null
  feature_release_id: null
  split_id: null
  preprocessing_id: null
  manifest_sha256: null
  feature_map_sha256: null
model:
  family: null           # cox_ph | rsf | xgboost | lr | rf | svm | unimodal_mlp | early_concat | late_fusion | dual_cross_attn_gated
  loss_type: null        # deepsurv | deephit | cox | binary_ipcw
  d_model: null
  n_heads: null
  dropout: null
  fusion_gate: null
  discrete_time_bins: null
training:
  seed: null
  batch_size: null       # Enforce event-stratified batching for survival losses
  max_epochs: null
  optimizer: null
  learning_rate: null
  weight_decay: null
  early_stopping_metric: null
runtime:
  environment_lock: null
  hardware_record: null
  deterministic_mode: null
evaluation:
  protocol_sha256: null
  horizons_months: [36, 60, 120]
  censoring_estimator: kaplan_meier
  bootstrap_resamples: null
checkpoint_policy: null
artifact_destination: null
```

## 14.3 Copy-ready governance skeletons (`DEC`, `G##`, Leakage Audit)

```markdown
# DEC#### — [Decision Question]
Status: Unresolved / Human Decision Required
UD Reference / Owner / Blocking Step:
PDF Source Facts & Locators (RF##):
Empirical Options & Quantitative Tradeoffs:
Recommendation & Rejected Alternatives:
Actual Human Decision / Date / Approver Sign-off:
Affected Entities & Invalidated Gates (STALE triggers):
```

```markdown
# G## Assessment — [Entity / Version]
Initial Status: NOT ASSESSED
Assessor / Date / Human Sign-off:
| Mandatory Criterion | Evidence Path & SHA-256 | Outcome (PASS/FAIL) | Corrective Action |
|---|---|---|---|
Overall Outcome: [PASS only if ALL mandatory criteria PASS]
Invalidated Downstream Work:
```

Traceability & Split Manifest Contract (`03_Datasets/splits/SPLIT####/manifest.csv`): mandatory columns `PatientID,GroupID,ConnectedComponentID,Partition,SourceHash,DuplicateGroup,StratificationBin,AssignmentReason`, accompanied by `report.md` and overlap assertion log (`assert len(train_groups & val_groups) == 0` etc.).

<a id="appendix-a"></a>
# Appendix A. Canonical definitions

## A.1 Identifiers and naming

Never reuse or recycle assigned IDs; supersede erroneous records with explicit lineage pointers.

| Entity | ID pattern | Canonical registry / home |
|---|---|---|
| Paper / screening / citation audit | `P####` / `SCR####` / `CIT####` | `02_Literature/papers.csv`, `screening.csv`, `citation_audit.csv` |
| Gap / claim | `GAP####` / `CLAIM####` | `02_Literature/gaps.csv`, `claims.csv` |
| Decision / risk / gate assessment | `DEC####` / `RISK####` / `ASSESS####` | `01_Project_Management/decisions.csv`, `risk_register.csv`, `gates.csv` |
| Dataset candidate / raw dataset | `CAND####` / `DS####` | `03_Datasets/candidates.csv`, `datasets.csv` |
| Feature / feature-endpoint release | `FEAT####` / `FEATREL####` | `04_Features_Endpoints/features.csv`, `feature_releases.csv` |
| Split / preprocessing / prepared release | `SPLIT####` / `PP####` / `REL####` | `03_Datasets/splits/`, `05_Preprocessing/preprocessing_registry.csv`, `03_Datasets/releases.csv` |
| Model candidate / trained model | `MC####` / `MODEL####` | `06_Models/candidates.csv`, `model_registry.csv` |
| Experiment / run attempt / checkpoint | `EXP####` / `RUN####` / `CKPT####` | `07_Experiments/experiment_registry.csv`, `run_manifest.json`, `08_Checkpoints/checkpoint_registry.csv` |
| Evaluation / stat test / XAI audit | `EVAL####` / `STAT####` / `XAI####` | `09_Evaluation/evaluation_registry.csv`, `EVAL####/` |
| Patient / group entity | `PAT########` / `GRP########` | Restricted `03_Datasets/manifests/` & `splits/` |
| Figure / table / writing unit | `FIG####` / `TAB####` / `WR####` | `10_Figures_Tables/assets.csv`, `11_Writing/writing_registry.csv` |
| Archive / optional web deployment | `ARCH####` / `DEPLOY####` | `15_Archive/archive_manifest.csv`, `16_Web_Demo/deployment_registry.csv` |

## A.2 Versioning and Universal Definition of Done (`DoD`)

- Documents/schemas use `vMAJOR.MINOR.PATCH`. Material changes to `FEATREL`, `SPLIT`, `PP`, `REL`, or model config require new IDs and invalidate downstream gates (`STALE`).
- **Universal Step DoD:** A step is Done only when: (1) objective and outputs exist with verifiable paths/hashes; (2) inputs and execution procedure are logged; (3) automated & human checks pass; (4) applicable gates are current PASS; (5) blocking `UD##` decisions are recorded in `decisions.csv`; (6) owning registries are updated; (7) artifacts are backed up in their approved tier; and (8) next researcher handoff is unambiguous.

## A.3 Registry conventions

All `.csv` registries use UTF-8, single header row, quoted commas, ISO 8601 timestamps, SHA-256 hashes, semicolon-delimited multi-ID fields, and mandatory trailing governance columns: `Owner,Version,Status,Created,Updated,EvidencePath`. Zero (`0`) means measured numerical zero—never use `0` for `not reported`, `unknown`, or `Unresolved / Human Decision Required`. Initialize empty (header-only) except evidenced records.

<a id="appendix-b"></a>
# Appendix B. Registry catalog and schemas

| Registry / canonical path | Key / owner | Required domain columns (plus A.3 governance columns) |
|---|---|---|
| Decisions — `01_Project_Management/decisions.csv` | `DEC` / Lead Researcher | `UD,Question,Decision,Approver,ApprovalDate,BlocksStep,OptionsEvidence,Supersedes,AffectedGates` |
| Risks — `01_Project_Management/risk_register.csv` | `RISK` / Lead Researcher | `Description,Trigger,Probability,Impact,Mitigation,Contingency,ReviewDate` |
| Gates — `01_Project_Management/gates.csv` | `AssessmentID` / Reviewer | `GateID,EntityVersions,Outcome,CriteriaReport,Assessor,Approval,AssessmentDate,Supersedes,Invalidates` |
| Papers — `02_Literature/papers.csv` | `P` / Literature Lead | `ReportRef,Title,Authors,Year,Venue,DOI,SourceURL,Access,FullTextPath,MetadataVerified,ReadingStatus,Cohort,SampleSize,Modalities,SurvivalLoss,XAI,Limitations,CitationKey` |
| Citation Audit — `02_Literature/citation_audit.csv` | `CIT` / Literature Lead | `ReportRef,ReportCitationText,VerifiedDOI,VerifiedAuthorsTitleVenueYear,DiscrepancyType,ResolutionPaperID` |
| Screening — `02_Literature/screening.csv` | `SCR` / Literature Lead | `PaperID,SearchRecord,Stage,Decision,Reason,Reviewer,ConflictResolution,DuplicateOf` |
| Research Gaps — `02_Literature/gaps.csv` | `GAP` / Literature Lead | `SourceGapRef,Statement,SupportingPapers,ContradictingPapers,SearchCoverage,Feasibility,ApprovedRQ,DecisionRecord` |
| Claims — `02_Literature/claims.csv` | `CLAIM` / Writing Lead | `Statement,Scope,PaperIDs,SourceLocators,ExperimentIDs,EvaluationIDs,AssetIDs,Contradictions,Uncertainty,Verification,WritingIDs` |
| Dataset Candidates — `03_Datasets/candidates.csv` | `CAND` / Data Lead | `Name,SourceURL,PatientCountReported,FeatureCountReported,ModalitiesAvailable,Access,LicenseEvidence,GroupingKeys,ProvenanceStatus,DuplicateOf,SelectionDecision` |
| Datasets — `03_Datasets/datasets.csv` | `DS` / Data Steward | `CandidateID,SourceVersion,Provenance,PermissionRecord,EthicsRecord,LicenseRecord,ManifestHash,RawRowCount,UniquePatientCount,DuplicateCount,CardPath,RestrictedLocation` |
| Features — `04_Features_Endpoints/features.csv` | `FEAT` / Feature Lead | `ColumnName,Modality,DataType,Unit,ValidRange,MissingRateTrain,LeakageStatus,TreatmentConfoundingFlag,TransformRule,ClinicalApprover,FeatureReleaseID` |
| Feature Releases — `04_Features_Endpoints/feature_releases.csv` | `FEATREL` / Feature Lead | `DatasetID,EndpointFormula,HorizonsMonths,CompetingRiskMode,PredictorCountClinical,PredictorCountMolecular,LeakageBlacklistHash,FeatureMapHash,QAReportPath` |
| Prepared Releases — `03_Datasets/releases.csv` | `REL` / Data Lead | `DatasetID,FeatureReleaseID,SplitID,PreprocessingID,ManifestHash,TrainCount,ValCount,TestCount,EventCount,RestrictedLocation,ParentRelease,ChangeReason` |
| Preprocessing — `05_Preprocessing/preprocessing_registry.csv` | `PP` / Implementer | `InputManifest,Operations,ConfigPath,ConfigHash,FitPartition,FitStateHash,SchemaContract,CodeRevision,ValidationReport,OutputManifest` |
| Model Candidates — `06_Models/candidates.csv` | `MC` / Model Lead | `Tier,Implementation,Framework,Version,FusionType,SurvivalLoss,XAIHook,Compatibility,Limitations,SelectionDecision` |
| Models — `06_Models/model_registry.csv` | `MODEL` / Model Lead | `CandidateID,ExperimentID,RunID,CheckpointID,ReleaseID,FeatureMapHash,PreprocessingID,BreslowOrGridHash,ArtifactLocation,CardPath,EvaluationIDs,IntendedUse` |
| Experiments — `07_Experiments/experiment_registry.csv` | `EXP` / Experiment Lead | `RQ,ComparisonFactor,ParentComparison,ReleaseID,ModelCandidate,ConfigPath,ConfigHash,SourceCommit,Seed,RunIDs,Start,End,StoppingReason,ValEvaluationIDs,FailureReport,Conclusion` |
| Checkpoints — `08_Checkpoints/checkpoint_registry.csv` | `CKPT` / Experiment Lead | `ExperimentID,RunID,EpochStep,Role,StateComponents,ConfigHash,ModelHash,ArtifactPath,SHA256,Bytes,BackupPath,RestoreEvidence` |
| Evaluations — `09_Evaluation/evaluation_registry.csv` | `EVAL` / Evaluation Lead | `ExperimentID,ModelID,CheckpointID,ReleaseID,Partition,ProtocolHash,PredictionHash,MetricPath,CalibrationPath,StatPath,XAIPath,FreezeRecord,ReportPath,Deviations` |
| Assets — `10_Figures_Tables/assets.csv` | `FIG` or `TAB` / Analyst | `Kind,SourceIDs,DataHash,SpecPath,GeneratorCommand,CodeRevision,OutputPath,Caption,Units,Permission,VisualReview,WritingIDs` |
| Writing — `11_Writing/writing_registry.csv` | `WR` / Author | `Document,Section,Topic,ClaimIDs,PaperIDs,EvaluationIDs,AssetIDs,DraftPath,Reviewer,ReviewState,Revision,MissingEvidence` |
| Archive — `15_Archive/archive_manifest.csv` | `ArchiveItemID` / Release Owner | `ArchiveID,ReleaseTag,ItemType,SourcePath,StoredLocation,Version,SHA256,Bytes,Sensitivity,License,Retention,RestoreEvidence,SubmissionReceipt` |
| Deployments — `16_Web_Demo/deployment_registry.csv` | `DEPLOY` / Deployment Owner | `Platform,Tier,URL,AccessMode,SourceCommit,ImageDigest,ModelID,ExportHash,PreprocessingID,FeatureMapHash,DataPolicyRecord,ParityCheckPath,SmokeCheckPath,DeployedAt,TakenDownAt` |

Traceability invariant: every foreign key (`DS`, `FEATREL`, `SPLIT`, `PP`, `REL`, `EXP`, `CKPT`, `MODEL`, `EVAL`, `FIG`/`TAB`, `CLAIM`, `WR`) must resolve unambiguously in automated checks (`13_Automation/`).

<a id="appendix-c"></a>
# Appendix C. Stage map and dependency chain

| Stage | Steps | Governing OS sections | Exit gate(s) |
|---|---|---|---|
| `S01` Foundation, PDF reconciliation & UD governance | `001` | §1, §11 | `G01` |
| `S02` Repository, storage & registry bootstrap | `002–003` | §2, §10, §14, A–B | `G02` |
| `S03` Literature search, `[1]–[16]` forensics & extraction | `004–007` | §3 | Feeds `G03` |
| `S04` Gap testing, hypothesis & RQ lock | `008–009` | §1, §3 | `G03` |
| `S05` Dataset discovery, DUA/ethics & raw intake | `010–012` | §4, §10 | Permissions before intake; feeds `G04` |
| `S06` Dataset provenance audit (`15,054` vs. METABRIC) | `013` | §4 | `G04` |
| `S07` Clinical-molecular ontology, firewall & endpoint lock | `014–015` | §4, §6 | `G05` |
| `S08` Biological coherence & survival endpoint QA | `016–018` | §6 | `G06` |
| `S09` Preprocessing, grouped split & release freeze | `019–021` | §4 | `G07`, `G08` |
| `S10` Stack lock, baselines/protocol & smoke recovery | `022–026` | §5, §7, §10 | `G09` |
| `S11` Controlled baselines, ablations & multi-seed training | `027–030` | §5 | `G10` per qualifying run |
| `S12` Validation selection, threshold freeze & final test | `031–032` | §7 | `G11` before test access |
| `S13` Survival, calibration, classification & paired stats | `033–035` | §7 | `G12` |
| `S14` XAI faithfulness/biology, errors, prototype & TRIPOD+AI | `036–038` | §6–§8 | `G13`, `G14` |
| `S15` Thesis/Q1 paper writing, submission & archive | `039–046` | §9, §10, §13 | `G15` (thesis/paper), `G16` |
| `S16` Optional defense interactive showcase (if `UD21`) | `047–049` | §8.2, §10, §13 | `G17` (or non-adoption `DEC`) |

```text
001/G01 → 002–003/G02 → 004–009/G03 → 010–013/G04
→ 014–015/G05 → 016–018/G06 → 019–020/G07 → 021/G08
→ 022–026/G09 → [027 → 028 → 029/G10] → 030 approved matrix
→ 031/G11 → 032 → [033 metrics + 034 paired stats/timing] → 035/G12
→ 036/G13 → 037 prototype → 038/G14
→ 039–042/G15(thesis) → 043 thesis → 044 [G15(paper) OR approved disposition]
→ 045 archive → 046/G16

Optional parallel defense showcase branch (S16, if UD21 confirms):
037 → 047 → 048 + parity → (G14 PASS) → 049/G17 → 045 archive → 046/G16
```

<a id="appendix-d"></a>
# Appendix D. Glossary

- **Right-censoring:** Observation stops before cancer relapse occurs (patient alive and relapse-free at last follow-up, or lost to follow-up); discarding right-censored cases biases relapse probabilities.
- **Competing risk:** An event (such as death prior to recorded relapse) that precludes observing the primary event of interest (cancer relapse).
- **Modality dominance:** Failure mode in multimodal fusion where a high-dimensional or high-variance branch (e.g., genomic features) overwhelms gradients/representations of a sparser clinical branch (`RQ2`).
- **Harrell's vs. Uno's C-index:** Concordance rank correlation between predicted risk and survival time; Uno's C applies Inverse Probability of Censoring Weights (IPCW) to remain consistent when censoring is substantial.
- **Integrated Brier Score (IBS):** Time-averaged squared difference between predicted relapse-free survival probability $\hat{S}(t \mid x)$ and observed status, jointly capturing discrimination and calibration.
- **Target/outcome leakage:** Inclusion of variables directly or indirectly encoding survival duration, recurrence outcomes, or post-baseline clinical events inside predictor features $X$.
- **XAI faithfulness:** Quantitative verification (via perturbation/masking tests) that features ranked highest by SHAP or attention truly drive the model's risk predictions.

<a id="appendix-e"></a>
# Appendix E. Acronyms

| Acronym | Meaning |
|---|---|
| METABRIC | Molecular Taxonomy of Breast Cancer International Consortium |
| RFS / OS | Relapse-Free Survival / Overall Survival |
| NPI | Nottingham Prognostic Index |
| PAM50 | Prediction Analysis of Microarray 50-gene intrinsic breast cancer subtype classifier |
| IntClust | Integrative Clusters (1–10 molecular subgroups defined in METABRIC) |
| ER / PR / HER2 | Estrogen Receptor / Progesterone Receptor / Human Epidermal Growth Factor Receptor 2 |
| IHC / CNA / TMB | Immunohistochemistry / Copy Number Alteration / Tumor Mutational Burden |
| DeepSurv / DeepHit | Deep Cox proportional hazards network / Deep discrete-time competing-risks survival network |
| RSF / Cox-PH | Random Survival Forests / Cox Proportional Hazards |
| C-index / IBS | Concordance Index / Integrated Brier Score |
| IPCW / KM | Inverse Probability of Censoring Weighting / Kaplan-Meier |
| HR / CI / IQR | Hazard Ratio / Confidence Interval / Interquartile Range |
| XAI / SHAP | Explainable Artificial Intelligence / SHapley Additive exPlanations |
| MAR / MNAR | Missing At Random / Missing Not At Random |
| WSI / EHR | Whole-Slide Image / Electronic Health Record |
| TRIPOD+AI / PROBAST+AI | Transparent Reporting of a multivariable prediction model for Individual Prognosis Or Diagnosis (+AI) / Prediction model Risk Of Bias ASsessment Tool (+AI) |

<a id="appendix-f"></a>
# Appendix F. Source coverage, inter-document audit, and self-review

<a id="source-status"></a>
## F.1 Inspected source provenance & coverage record — 2026-11-27

Both primary source PDFs are stored locally under `00_Source_Documents/` (excluded from public Git via `.gitignore` to protect handwritten signatures and Student ID) and were visually rendered and inspected page-by-page (16 total pages across both PDFs) during authoring. Recorded SHA-256 checksums:

```text
Proposal approval Form.pdf (6 pages, 2,144,738 bytes)
SHA256: D71F4DDCED995F1CE314C96F86EF3905A4D9C8F4499E7BDF4A01E0E0E17616EF

Title Defense Evaluation Report.pdf (10 pages, 4,347,926 bytes)
SHA256: 722F8804D2E9488E664301B34AC1545D48CC1BDBD28D3A95419FE0810307F9A6
```

| Source & pages | Inspected contents | Operational integration |
|---|---|---|
| `Proposal approval Form.pdf` p. 1 | Student ID `232-15-258`, `Jahidul Islam`, `Summer-2026`, `16.08.2026`, title, `Dr. Md. Ali Hossain` signature | `RF01`, `RF02` |
| `Proposal approval Form.pdf` pp. 2–6 | Objective, Motivation, Background (`LR/RF/SVM/XGBoost`), 5 Gaps, Methodology (`15,054` records / `34` variables, `Relapse Free Status`, leakage note), Tools (`TensorFlow/Keras`), 7-step Workflow, Expected Outcomes, Conclusion | `RF04–RF09`, `UD02`, `UD04`, `UD10` |
| `Title Defense Evaluation Report.pdf` p. 1 | Title, `Jahidul Islam`, `Dr. Md. Ali Hossain`, Co-supervisor `Ms. Nazmun Nessa Moon`, `16.08.2026`, Certificate | `RF01`, `RF02` |
| `Title Defense Evaluation Report.pdf` p. 2 | CO1–CO3 (`PO1, PO2, PO4`), variant title capitalization, Abstract (cross-attention, gated fusion, DeepSurv/DeepHit, C-index, Brier, ROC-AUC, SHAP) | `RF01`, `RF03`, `RF10–RF14` |
| `Title Defense Evaluation Report.pdf` pp. 3–5 | Introduction, Background (`NPI`, `IntClust 1–10`, `PAM50`, MultiSurv/MCAT/PORPOISE), 5 Gaps (`RG1–RG5`), 4 Preliminary Novelty pillars | `RF11–RF16`, `RG1–RG5` |
| `Title Defense Evaluation Report.pdf` pp. 6–7 | `RQ1–RQ3`, Objectives `O1–O6`, Expected Outcomes, Scope of Work (`Cox-PH`, `RSF`, `XGBoost`, unimodal MLPs; explicitly excludes WSIs and raw sequencing files) | `RF17–RF20` |
| `Title Defense Evaluation Report.pdf` pp. 8–9 | References `[1]–[16]` (exact irregularities logged for `UD19`) | `RF21`, `§3.2` |
| `Title Defense Evaluation Report.pdf` p. 10 | Blank Supervisor Feedback lines (`1–3`), examiner initial, date `16.08.26` | `RF22`, `UD01` |

## F.2 Planning-document self-review

| Audit dimension | Status in `v1.0.0` |
|---|---|
| Source fidelity across both PDFs | Verbatim titles, names, dates, CO/PO, gaps, RQs, objectives, baselines, metrics, and exclusions preserved without invention |
| Inter-document reconciliations | Explicit provenance audit (`15,054` vs. METABRIC), binary-to-survival reconciliation, `TensorFlow` vs. `PyTorch` choice, `[1]–[16]` citation audit, and blank feedback acknowledgment |
| Domain depth (Q1 oncology survival & XAI) | Anti-leakage firewall, competing risks, IPCW Uno's C & IBS calibration, fair baseline parity, modality-dominance tests, XAI faithfulness/stability QA, `TRIPOD+AI` / `PROBAST+AI` |
| Architectural alignment with Blueprint | 16 stages (`S01–S16`), 49 steps (`STEP-001–049`), 17 gates (`G01–G17`), 24 decisions (`UD01–UD24`), 30 templates (`T01–T30`), 23 canonical registries |
| Execution honesty | **All gates `NOT ASSESSED`; all steps `NOT STARTED`; zero fabricated metrics or clinical claims** |

**Initial project state:** planning document only; begin execution at [STEP-001](./CANCER_RELAPSE_PROJECT_EXECUTION_BLUEPRINT.md#step-001).

*End of Cancer Relapse Research Operating System — v1.0.0.*
