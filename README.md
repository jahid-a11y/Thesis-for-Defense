# A Multi-Modal Deep Learning Approach for Predicting Cancer Relapse: Integrating Heterogeneous Clinical and Molecular Features

[![Project Phase](https://img.shields.io/badge/Phase-CSE499%20Title%20Approved%20%7C%20Planning%20Complete-blue)](#project-status)
[![Execution Gates](https://img.shields.io/badge/Gates%20G01--G17-NOT%20ASSESSED-lightgrey)](#project-status)
[![Standards](https://img.shields.io/badge/Reporting-TRIPOD%2BAI%20%7C%20PROBAST%2BAI-informational)](#scientific-standards)

> **Research Governance Repository** for Daffodil International University (DIU), Department of Computer Science and Engineering — **CSE499 Final Year Design Project (FYDP)**.  
> **Researcher:** Jahidul Islam (`232-15-258`) · **Supervisor:** Dr. Md. Ali Hossain (Associate Professor) · **Co-Supervisor:** Ms. Nazmun Nessa Moon (Professor) · **Period:** Summer-2026.

---

## Core Governing Documents

1. **[CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md)** (`v1.0.0`) — Project constitution, source-facts ledger (`RF01–RF22`), unresolved decision register (`UD01–UD24`), anti-leakage firewall rules, survival & competing-risks math, XAI faithfulness/stability QA, 23 canonical CSV schemas, 30 operational templates (`T01–T30`), and 17 blocking quality gates (`G01–G17`).
2. **[CANCER_RELAPSE_PROJECT_EXECUTION_BLUEPRINT.md](./CANCER_RELAPSE_PROJECT_EXECUTION_BLUEPRINT.md)** (`v1.0.0`) — Step-by-step sequential execution manual across **16 stages (`S01–S16`)** and **49 steps (`STEP-001`–`STEP-049`)**, each specifying prerequisites, procedures, review/implementation prompts, verification checklists, recovery paths, and Definitions of Done.

---

## Scientific Scope & Q1 Methodological Pillars

- **Clinical & Molecular Scope:** Exclusively tabular clinical covariates (e.g., Age, Stage, Grade, Tumor Size, Positive Lymph Nodes, NPI, Cellularity) and molecular biomarker profiles (e.g., ER/PR/HER2, PAM50 subtypes, Integrative Clusters `IntClust 1–10`, Mutation Count, and optional tabular gene matrices under `UD02`/`UD04`) from **METABRIC**. Explicitly excludes whole-slide histopathology images (WSIs) and raw sequencing (`FASTQ`/`BAM`) files.
- **Provenance & Anti-Leakage Safeguards:**
  - Mandatory forensic reconciliation (`UD02`, `STEP-010–013`) of the Proposal's `15,054` record count vs. canonical METABRIC (`~1,980–2,509` primary tumors) via connected-component patient/duplicate deduplication.
  - Programmatic **Target & Outcome Leakage Firewall** (`STEP-014`) blocking relapse durations, overall survival durations, vital status, and post-baseline proxies from predictors.
  - Strictly **fit-on-training-only** imputation, scaling, vocabularies, and baseline hazards under patient-grouped stratified splitting (`G07`, `G08`).
- **Dual-Branch Cross-Attention & Survival Modeling:** Dedicated continuous numerical tokenizers, categorical entity embeddings, and molecular encoders fused via bidirectional cross-modal attention + learnable gating under `DeepSurv` (Cox partial likelihood + Breslow hazard) and `DeepHit` (discrete survival / competing risks), benchmarked fairly against `Cox-PH`, `RSF`, `XGBoost`, censoring-honest `LR`/`RF`/`SVM`/`XGBoost`, unimodal MLPs, early concatenation, and late fusion.
- **Evaluation, XAI QA & Reporting:** Reports `Harrell's C-index`, `Uno's IPCW C-index`, `Integrated Brier Score (IBS)`, time-dependent `Brier(t)` & `AUC(t)` (`36/60/120` months), calibration slope/`D-calibration`, Kaplan-Meier risk strata (`HR`, log-rank), stratified bootstrap 95% CIs, Holm-Bonferroni paired tests, SHAP cross-seed stability + perturbation faithfulness (`Comprehensiveness`/`Sufficiency`), modality-dominance quantification (`RQ2`), `PROBAST+AI`, and `TRIPOD+AI`.

---

<a id="project-status"></a>
## Current Project Status

- **Planning & Repository Bootstrap:** Complete (governance manuals, folder contracts, registry schemas, template specifications, and schema validator initialized).
- **Scientific Execution:** `NOT STARTED` — All steps begin at [STEP-001](./CANCER_RELAPSE_PROJECT_EXECUTION_BLUEPRINT.md#step-001) and all quality gates `G01–G17` remain `NOT ASSESSED` in `01_Project_Management/gates.csv`.
- **Note on Local Restricted Files:** Signed institutional Title Defense PDFs (`00_Source_Documents/`) and restricted patient/genomic tables (`03_Datasets/raw/`) are intentionally excluded from public Git commits via `.gitignore`.

---

## Repository Structure

| Path | Purpose |
|---|---|
| `environment/` | Two-phase dependency locks (`data/` audit environment; `model/` DL/survival/XAI environment) |
| `src/relapse_net/` | Modular Python package (loaders, leakage guards, grouped splits, preprocessors, models, losses, evaluators, XAI, prototype CLI) |
| `tests/` | Automated schema, anti-leakage, split-overlap, survival-metric, and prototype verification tests |
| `01_Project_Management/` | Decision logs (`UD01–UD24`), risk register, gate assessments (`G01–G17`), dashboard, timeline |
| `02_Literature/` | PRISMA search logs, `[1]–[16]` citation forensic audit (`UD19`), paper extractions, gap tests, claim ledger, `.bib` |
| `03_Datasets/` | Dataset candidate comparisons, DUA/ethics records, immutable raw manifests, patient/group split manifests, releases |
| `04_Features_Endpoints/` | Clinical-molecular ontology, `Leakage Firewall`, competing-risk & censoring endpoint spec, biological coherence QA |
| `05_Preprocessing/` | Train-fitted imputation/scaling/encoding specs, configs, and verification reports |
| `06_Models/` | Tier 1–5 model candidates, mathematical architecture spec, baseline plan, bounded model cards |
| `07_Experiments/` | Preregistered experiment plan, immutable `EXP####` configs, run logs, failure preservation |
| `08_Checkpoints/` | Checkpoint/recovery policy, SHA-256 manifests, restore evidence |
| `09_Evaluation/` | Frozen protocol, `G11` freeze manifest, test predictions, survival/calibration/binary metrics, paired stats, `XAIQA`, error review |
| `10_Figures_Tables/` | Programmatic Q1 asset specs, source hashes, scripts, rendered figures/tables |
| `11_Writing/` | Claim-linked DIU CSE thesis drafts, Q1 manuscript drafts, `TRIPOD+AI` / `PROBAST+AI` audits, review responses |
| `12_Documentation/` | Installation, pipeline usage, prototype guide, clean reproduction audit |
| `13_Automation/` | Thin CLI validators (`validate_registries.py`) and reproducible workflow entry points |
| `14_Templates_Prompts/` | Blank operational templates (`T01–T30`) and auditable prompt contracts |
| `15_Archive/` | Immutable release snapshots, checksums, and restore proofs (`ARCH####`) |

---

## Quick Verification

Validate all repository schemas, CSV headers, foreign-key consistency, and anti-dummy-status rules locally:

```bash
python 13_Automation/validate_registries.py
python -m unittest discover -s tests -v
```

> **Disclaimer:** Any prototype or model artifact produced under this repository is strictly for retrospective academic research and methodological evaluation (`CSE499 FYDP`) and is **not** validated for clinical diagnosis, prognosis, or treatment recommendations.
