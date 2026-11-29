# Project Dashboard

**Title:** A Multi Modal Deep Learning Approach for Predicting Cancer Relapse: Integrating Heterogenous Clinical and Molecular features  
**Researcher:** Jahidul Islam (`232-15-258`)  
**Supervisors:** Dr. Md. Ali Hossain (Supervisor), Ms. Nazmun Nessa Moon (Co-Supervisor)  
**Last updated:** 2026-11-29  

## Execution Summary

- **Completed Gates:** `G01` (`PASS`, `DEC0001`, `DEC0021`), `G02` (`PASS`), `G03` (`PASS`, `DEC0019`, `2026-11-28`), `G04` (`PASS`, `DEC0002`, `DEC0003`, `2026-11-28`), `G05` (`PASS`, `DEC0004`, `DEC0005`, `2026-11-28`), `G06` (`PASS`, `FEATREL0001–0003`, `2026-11-28`), `G07` (`PASS`, `SPLIT0001`, `DEC0007`, `2026-11-28`), **`G08` (`PASS`, `PP0001`, `REL0001`, `DEC0006`, `2026-11-28`)**, **`G09` (`PASS`, `UD08–16`, `EXP0000_SMOKE`, `CKPT0000`, `2026-11-28`)**, and **`G10` (`PASS`, `EXP0001–0014`, `75/75` Checkpoints, `MODEL0001–0019`, `2026-11-29`)**.
- **Completed Steps:** `STEP-001`–`STEP-029` **COMPLETE (`G01–G10 PASS`; `EXP0001–0014` Kaggle + `75/75` CPU Reload Verified)**; **`STEP-030` `EXP0015–EXP0018` Completed (`95/95` Neural Checkpoints SHA-256 & CPU Reload Verified)** — see [validation_matrix_summary.md](../07_Experiments/validation_matrix_summary.md) & [step030_sensitivity_summary.md](../07_Experiments/step030_sensitivity_summary.md).
- **Immediate Action (`STEP-031` -> `G11` Freeze):** Select winning validation models (`MODEL0013` primary + benchmarks), freeze `Train+Val` risk tertiles & binary thresholds inside `09_Evaluation/freeze.md`, verify untouched `Sealed Test` custody, and sign **`G11` PASS** prior to single-shot `Sealed Test` inference (`STEP-032–036`).
- **Active Open Decisions Blocking Future Gates:** `UD17–UD20`, `UD22–UD24` (`S13–S16`).

## Gate Status Overview

| Gates | Current Outcome | Evidence / Blocking Until |
|---|---|---|
| `G01` Scope & mandate | **`PASS`** (`2026-11-27`) | [G01_assessment_2026-11-27.md](./reviews/G01_assessment_2026-11-27.md), [DEC0001.md](./decision_log/DEC0001.md), [DEC0021.md](./decision_log/DEC0021.md) |
| `G02` Repository readiness | **`PASS`** (`2026-11-27`) | [G02_assessment_2026-11-27.md](./reviews/G02_assessment_2026-11-27.md) |
| `G03` Literature & RQ lock | **`PASS`** (`2026-11-28`) | [G03_assessment_2026-11-28.md](./reviews/G03_assessment_2026-11-28.md), [DEC0019.md](./decision_log/DEC0019.md), [research_questions.md](../02_Literature/research_questions.md) |
| `G04` Dataset provenance & ethics | **`PASS`** (`2026-11-28`) | [G04_assessment_2026-11-28.md](./reviews/G04_assessment_2026-11-28.md), [DEC0002.md](./decision_log/DEC0002.md), [DEC0003.md](./decision_log/DEC0003.md), [datasets.csv](../03_Datasets/datasets.csv) |
| `G05` Ontology, firewall & endpoint | **`PASS`** (`2026-11-28`) | [G05_assessment_2026-11-28.md](./reviews/G05_assessment_2026-11-28.md), [DEC0004.md](./decision_log/DEC0004.md), [DEC0005.md](./decision_log/DEC0005.md), [endpoint_spec.md](../04_Features_Endpoints/endpoint_spec.md) |
| `G06` Bio coherence & `FEATREL` | **`PASS`** (`2026-11-28`) | [G06_assessment_2026-11-28.md](./reviews/G06_assessment_2026-11-28.md), [feature_releases.csv](../04_Features_Endpoints/feature_releases.csv), [endpoint_audit.md](../04_Features_Endpoints/reviews/endpoint_audit.md) |
| `G07` Grouped split `SPLIT0001` | **`PASS`** (`2026-11-28`) | [G07_assessment_2026-11-28.md](./reviews/G07_assessment_2026-11-28.md), [DEC0007.md](./decision_log/DEC0007.md), [report.md](../03_Datasets/splits/SPLIT0001/report.md) |
| `G08` Train-fitted `REL0001` | **`PASS`** (`2026-11-28`) | [G08_assessment_2026-11-28.md](./reviews/G08_assessment_2026-11-28.md), [DEC0006.md](./decision_log/DEC0006.md), [PP0001.md](../05_Preprocessing/reports/PP0001.md), [releases.csv](../03_Datasets/releases.csv) |
| `G09` Pipeline & smoke readiness | **`PASS`** (`2026-11-28`) | [G09_assessment_2026-11-28.md](./reviews/G09_assessment_2026-11-28.md), [EXP0000_SMOKE_summary.json](../07_Experiments/EXP0000_SMOKE/EXP0000_SMOKE_summary.json), [checkpoint_registry.csv](../08_Checkpoints/checkpoint_registry.csv) |
| `G10` Experiment & checkpoint audit | **`PASS`** (`2026-11-29`) | [G10_assessment_2026-11-29.md](./reviews/G10_assessment_2026-11-29.md), [validation_matrix_summary.md](../07_Experiments/validation_matrix_summary.md), [model_registry.csv](../06_Models/model_registry.csv) |
| `G11–G17` | `NOT ASSESSED` | Downstream scientific evidence & assessments in `gates.csv` |
