# Project Dashboard

**Title:** A Multi Modal Deep Learning Approach for Predicting Cancer Relapse: Integrating Heterogenous Clinical and Molecular features  
**Researcher:** Jahidul Islam (`232-15-258`)  
**Supervisors:** Dr. Md. Ali Hossain (Supervisor), Ms. Nazmun Nessa Moon (Co-Supervisor)  
**Last updated:** 2026-11-28  

## Execution Summary

- **Completed Gates:** `G01` (`PASS`, `DEC0001`, `DEC0021`), `G02` (`PASS`), `G03` (`PASS`, `DEC0019`, `2026-11-28`), `G04` (`PASS`, `DEC0002`, `DEC0003`, `2026-11-28`), `G05` (`PASS`, `DEC0004`, `DEC0005`, `2026-11-28`), `G06` (`PASS`, `FEATREL0001–0003`, `2026-11-28`), `G07` (`PASS`, `SPLIT0001`, `DEC0007`, `2026-11-28`), and **`G08` (`PASS`, `PP0001`, `REL0001`, `DEC0006`, `2026-11-28`)**.
- **Completed Steps:** `STEP-001`–`STEP-025` **COMPLETE (`G01–G08 PASS`; Modular `src/relapse_net/` + `53/53` Tests Passing)**; **`STEP-026` Kaggle GPU Execution PASS** ([EXP0000_SMOKE_summary.json](../07_Experiments/EXP0000_SMOKE/EXP0000_SMOKE_summary.json), `CKPT0000` `0.0` restore diff on `Tesla T4`).
- **Immediate Action (`G09` Sign-Off -> `STEP-027–028`):** Confirm Method Reviewer + Researcher + Supervisor **`G09 PASS`** sign-off on [G09_assessment_2026-11-28.md](./reviews/G09_assessment_2026-11-28.md) to unlock **`S11 / STEP-027–028`** full training & validation hyperparameter tuning.
- **Active Open Decisions Blocking Future Gates:** Formal Supervisor/Reviewer ratification on `UD08–UD16` (`G09`); `UD17–UD20`, `UD22–UD24` (`S13–S16`).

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
| `G09` Pipeline & smoke readiness | `NOT ASSESSED` *(Kaggle GPU Smoke PASS; Awaiting Sign-Off)* | [G09_assessment_2026-11-28.md](./reviews/G09_assessment_2026-11-28.md), [EXP0000_SMOKE_summary.json](../07_Experiments/EXP0000_SMOKE/EXP0000_SMOKE_summary.json), [checkpoint_registry.csv](../08_Checkpoints/checkpoint_registry.csv) |
| `G10–G17` | `NOT ASSESSED` | Downstream scientific evidence & assessments in `gates.csv` |
