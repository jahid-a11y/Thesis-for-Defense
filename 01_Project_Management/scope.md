# Project Scope & Source Reconciliation Memo (`STEP-001`)

- **Document ID:** `SCOPE-v1.0.0`
- **Status:** Draft prepared (`2026-11-27`); awaiting researcher & supervisor ratification (`G01` currently `NOT ASSESSED`)
- **Lead Researcher:** Jahidul Islam (Student ID: `232-15-258`)
- **Supervisor:** Dr. Md. Ali Hossain (Associate Professor, Dept. of CSE, DIU)
- **Co-Supervisor:** Ms. Nazmun Nessa Moon (Professor, Dept. of CSE, DIU)
- **Institution / Course:** Daffodil International University, Department of Computer Science and Engineering — `CSE499` FYDP (Summer-2026)
- **Governing Authority:** [CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md](../CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md) (`v1.0.0`)

---

## 1. Authoritative Source Files & SHA-256 Provenance

Both Title Phase institutional PDFs were inspected page-by-page (16 total pages) and are preserved unmodified in restricted local storage (`00_Source_Documents/`, excluded from public Git via `.gitignore` to protect handwritten signatures and Student ID):

| Source Document | Pages | Date / Signed | SHA-256 Checksum |
|---|---|---|---|
| `00_Source_Documents/Proposal approval Form.pdf` | 6 | `16.08.2026` (signed `16.08.26`) | `D71F4DDCED995F1CE314C96F86EF3905A4D9C8F4499E7BDF4A01E0E0E17616EF` |
| `00_Source_Documents/Title Defense Evaluation Report.pdf` | 10 | `16.08.2026` (signed `16.08.26`) | `722F8804D2E9488E664301B34AC1545D48CC1BDBD28D3A95419FE0810307F9A6` |

> **Approval Caveat:** The signed certificates on p. 1 of both PDFs endorse the FYDP topic and Title Defense milestone only. They do **not** verify the `15,054`-row dataset provenance claim (`RF05`), validate the seed bibliography `[1]–[16]` (`RF21`), grant clinical/ethics approval (`UD03`), or ratify downstream scientific hyperparameters.

---

## 2. Verbatim Approved Titles & Orthography Reconciliation (`RF01`, `UD01`)

Three minor capitalization/spelling variations appear across institutional documents:

1. **Proposal Approval Form (p. 1, Sec. III):** `"A Multi Modal Deep Learning Approach for Predicting Cancer Relapse: Integrating Heterogenous clinical and Molecular features."`
2. **Title Defense Evaluation Report (p. 1, Sec. I):** `"A Multi Modal Deep Learning Approach for Predicting Cancer Relapse: Integrating Heterogenous Clinical and Molecular features"`
3. **Title Defense Evaluation Report (p. 2, CO2):** `"A Multimodal Deep Learning Approach for Predicting Cancer Relapse: Integrating Heterogeneous Clinical and Molecular Features"`

**Operational Policy (`UD01` Pending Approval):** Preserve the exact signed cover title verbatim in institutional DIU metadata headers, and adopt standardized academic spelling (`Multimodal` / `Heterogeneous` / standard Title Case) for Q1 manuscript and thesis body prose once ratified by `Dr. Md. Ali Hossain` and `Ms. Nazmun Nessa Moon`.

---

## 3. Inter-Document Deltas Requiring Explicit Governance (`RF04–RF22`)

| Reconciliation Area | Proposal Approval Form | Title Defense Evaluation Report | Governing Resolution Track (`UD##`) |
|---|---|---|---|
| **Task Formulation & Censoring** | Binary classification (`Relapse Free Status`: `Recurred` vs. `Not Recurred`; pp. 3, 5) with `Accuracy, Precision, Recall, F1, ROC-AUC, Confusion Matrix` against `LR, RF, SVM, XGBoost` | Right-censored time-to-event survival modeling (`DeepSurv`/`DeepHit`; pp. 2, 5–7) with `C-index, Brier Score, Precision, Recall, ROC-AUC` against `Cox-PH, RSF, XGBoost, unimodal MLPs` | **`UD05` / `UD09`:** Adopt survival-aware modeling as primary (`Harrell's C`, `Uno's IPCW C`, `IBS`, `AUC(t)`), while evaluating Proposal binary baselines strictly via censoring-honest IPCW or fixed-horizon cohorts |
| **Dataset Size & Provenance** | States METABRIC has **`15,054` patient records and `34` variables** (pp. 3, 5) | Cites canonical METABRIC cohort (`Curtis 2012` ~2,000; `Pereira 2016` 2,433/2,509) with `PAM50`, `IntClust 1–10`, `NPI`, `Mutation Count` | **`UD02` (Blocking `G04`):** Audit `15,054` file vs. canonical cBioPortal METABRIC at `STEP-010–013` before splitting; deduplicate/quarantine duplicates or synthetics |
| **Modality Dimensionality (`RQ2`)** | `34` variables total (compact clinical + molecular biomarkers) | `RQ2` tests preventing *"high-dimensional genomic features [from overpowering] sparse clinical records"* (p. 6); excludes WSIs & raw sequencing (p. 7) | **`UD02` / `UD04`:** Confirm whether compact 34-col biomarkers alone or integrated canonical cBioPortal tabular `mRNA/CNA/mutation` panels form Modality B |
| **Software Stack** | Lists `TensorFlow / Keras`, `Scikit-learn`, `Google Colab` (p. 4) | Requires dual-branch continuous/categorical embeddings, cross-modal attention + gated fusion, `DeepSurv`/`DeepHit` loss, `SHAP`, `Cox-PH`, `RSF` | **`UD10`:** Formally choose between `PyTorch + pycox/scikit-survival/lifelines/shap` vs. `TensorFlow/Keras` at `STEP-022` without defaulting silently |
| **Seed Bibliography `[1]–[16]`** | No numbered reference list | References `[1]–[16]` (pp. 8–9) contain concrete text-vs-list shifts & hybrid DOIs (`[1]`, `[2]/[3]`, `[6]`, `[16]`; `RF21`) | **`UD19` (Blocking `G03`):** Audit all 16 entries against primary publisher records in `02_Literature/citation_audit.csv` (`STEP-005`) |
| **Supervisor / Examiner Feedback** | Signed `16.08.26`, no separate feedback box | Page 10 feedback lines `1–3` are **blank**; examiner initialed `16.08.26` (`RF22`) | **`UD01`:** Ask supervisors whether separate unwritten feedback exists; **never invent feedback** |

---

## 4. Binding Scope & Exclusions (`OS §1.3`)

- **In Scope:** Breast cancer relapse prediction using **exclusively tabular clinical and molecular biomarker features** from METABRIC (`RF04`, `RF20`); leakage-safe preprocessing & grouped splitting (`RF06`); dual-branch continuous/categorical/molecular embeddings with cross-attention & gated fusion (`RF10–RF11`); survival-aware training & calibration (`RF12–RF13`); quantitative XAI (`SHAP`, attention attribution, faithfulness & biological alignment, `RF14`); research prototype (`STEP-037`); optional defense web showcase only if confirmed under `UD21`.
- **Out of Scope (`RF20`):** Whole-slide histopathological images (`WSIs`), medical imaging (`MRI/mammography`), raw sequencing bioinformatics (`FASTQ`/`BAM`/`VCF`), causal biomarker discovery claims, individualized clinical treatment recommendation, or clinical deployment.

---

## 5. Objectives (`O1–O6`), CO/PO Alignment & Research Questions (`RQ1–RQ3`)

- **Course/Program Outcomes (`RF03`):** `CO1 → PO1` (complex engineering problem identification), `CO2 → PO2` (problem analysis), `CO3 → PO4` (literature-grounded investigation).
- **Objectives (`RF18`, Report p. 6):** `O1` preprocess/curate METABRIC clinical & molecular features; `O2` dual-branch continuous/categorical/molecular embedding DNN; `O3` attention-driven multimodal fusion module; `O4` survival-aware objective (`DeepSurv`/`DeepHit`) handling right-censoring; `O5` rigorous benchmarking (`C-index`, `Brier Score`, `Precision`, `Recall`, `ROC-AUC`) against `Cox-PH`, `RSF`, `XGBoost`, unimodal MLPs (& Proposal `LR/RF/SVM`); `O6` XAI (`SHAP` + attention visualization).
- **Research Questions (`RF17`, Report p. 6):**
  - **`RQ1` (Multi-Modal Performance Gains):** Quantitative survival discrimination & calibration improvement over unimodal and classical baselines.
  - **`RQ2` (Cross-Modal Attention Dynamics):** Effectiveness of cross-attention + gated fusion in preventing modality dominance vs. early concatenation and late fusion.
  - **`RQ3` (Clinical Interpretability & Biological Alignment):** Faithfulness, stability, and oncological alignment of patient-specific SHAP & attention attributions.

---

## 6. Unresolved Decision Governance Summary (`UD01–UD24`)

All 24 scientific, technical, and governance decisions (`DEC0001–DEC0024`) are tracked in [decisions.csv](./decisions.csv) with `Jahidul Islam` as operational owner and `Dr. Md. Ali Hossain` / `Ms. Nazmun Nessa Moon` as academic ratifiers, bound to their blocking steps (`STEP-001` through `STEP-049`) and gates (`G01–G17`). No downstream scientific hyperparameter, dataset choice, or threshold is prematurely locked here.
