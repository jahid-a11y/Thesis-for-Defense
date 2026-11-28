# Project Dashboard

**Title:** A Multi Modal Deep Learning Approach for Predicting Cancer Relapse: Integrating Heterogenous Clinical and Molecular features  
**Researcher:** Jahidul Islam (`232-15-258`)  
**Supervisors:** Dr. Md. Ali Hossain (Supervisor), Ms. Nazmun Nessa Moon (Co-Supervisor)  
**Last updated:** 2026-11-28  

## Execution Summary

- **Completed Gates:** `G01` (`PASS`, `DEC0001`, `DEC0021`), `G02` (`PASS`), `G03` (`PASS`, `DEC0019`, `2026-11-28`), `G04` (`PASS`, `DEC0002`, `DEC0003`, `2026-11-28`), `G05` (`PASS`, `DEC0004`, `DEC0005`, `2026-11-28`), and **`G06` (`PASS`, `FEATREL0001–0003`, `2026-11-28`)**.
- **Completed Steps:** `STEP-001`–`STEP-018` **COMPLETE (`G01–G06 PASS`)** ([biological_coherence_qa.md](../04_Features_Endpoints/reviews/biological_coherence_qa.md), [endpoint_audit.md](../04_Features_Endpoints/reviews/endpoint_audit.md), [feature_releases.csv](../04_Features_Endpoints/feature_releases.csv) **`FEATREL0001–0003`** frozen).
- **Immediate Action (`STEP-019`, Stage `S09` -> `UD06`):** Design fit-isolated preprocessing pipeline (`PP0001`, synthetic tests ONLY — **never fitting on real cohorts until `STEP-020` `SPLIT0001` locks `G07`**) -> then execute `STEP-020` (`G07`) and `STEP-021` (`REL0001`, `G08`).
- **Active Open Decisions Blocking Future Gates:** `UD06` (`STEP-019 / G08`), `UD07` (`STEP-020 / G07`).

## Gate Status Overview

| Gates | Current Outcome | Evidence / Blocking Until |
|---|---|---|
| `G01` Scope & mandate | **`PASS`** (`2026-11-27`) | [G01_assessment_2026-11-27.md](./reviews/G01_assessment_2026-11-27.md), [DEC0001.md](./decision_log/DEC0001.md), [DEC0021.md](./decision_log/DEC0021.md) |
| `G02` Repository readiness | **`PASS`** (`2026-11-27`) | [G02_assessment_2026-11-27.md](./reviews/G02_assessment_2026-11-27.md) |
| `G03` Literature & RQ lock | **`PASS`** (`2026-11-28`) | [G03_assessment_2026-11-28.md](./reviews/G03_assessment_2026-11-28.md), [DEC0019.md](./decision_log/DEC0019.md), [research_questions.md](../02_Literature/research_questions.md) |
| `G04` Dataset provenance & ethics | **`PASS`** (`2026-11-28`) | [G04_assessment_2026-11-28.md](./reviews/G04_assessment_2026-11-28.md), [DEC0002.md](./decision_log/DEC0002.md), [DEC0003.md](./decision_log/DEC0003.md), [datasets.csv](../03_Datasets/datasets.csv) |
| `G05` Ontology, firewall & endpoint | **`PASS`** (`2026-11-28`) | [G05_assessment_2026-11-28.md](./reviews/G05_assessment_2026-11-28.md), [DEC0004.md](./decision_log/DEC0004.md), [DEC0005.md](./decision_log/DEC0005.md), [endpoint_spec.md](../04_Features_Endpoints/endpoint_spec.md) |
| `G06` Bio coherence & `FEATREL` | **`PASS`** (`2026-11-28`) | [G06_assessment_2026-11-28.md](./reviews/G06_assessment_2026-11-28.md), [feature_releases.csv](../04_Features_Endpoints/feature_releases.csv), [endpoint_audit.md](../04_Features_Endpoints/reviews/endpoint_audit.md) |
| `G07–G17` | `NOT ASSESSED` | Downstream scientific evidence & assessments in `gates.csv` |
