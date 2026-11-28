# Project Dashboard

**Title:** A Multi Modal Deep Learning Approach for Predicting Cancer Relapse: Integrating Heterogenous Clinical and Molecular features  
**Researcher:** Jahidul Islam (`232-15-258`)  
**Supervisors:** Dr. Md. Ali Hossain (Supervisor), Ms. Nazmun Nessa Moon (Co-Supervisor)  
**Last updated:** 2026-11-28  

## Execution Summary

- **Completed Gates:** `G01` (`PASS`, `DEC0001`, `DEC0021`), `G02` (`PASS`), `G03` (`PASS`, `DEC0019`, `2026-11-28`), `G04` (`PASS`, `DEC0002`, `DEC0003`, `2026-11-28`), and **`G05` (`PASS`, `DEC0004`, `DEC0005`, `2026-11-28`)**.
- **Completed Steps:** `STEP-001`–`STEP-015` **COMPLETE (`G01–G05 PASS`)** ([features.csv](../04_Features_Endpoints/features.csv) `125` entries, [leakage_firewall.csv](../04_Features_Endpoints/leakage_firewall.csv), [endpoint_spec.md](../04_Features_Endpoints/endpoint_spec.md), & unit-tested `leakage_firewall.py` / `endpoint_builder.py`).
- **Immediate Action (`STEP-016`, Stage `S08` -> `G06`):** Audit cross-variable biological coherence (`NPI` arithmetic, `ER` vs `IHC` vs `PAM50`, deterministic string/unit harmonization) and execute censoring/endpoint QA (`STEP-017`) -> freeze `FEATREL0001` (`G06`).
- **Active Open Decisions Blocking Future Gates:** `UD06` (`STEP-019 / G08`), `UD07` (`STEP-020 / G07`).

## Gate Status Overview

| Gates | Current Outcome | Evidence / Blocking Until |
|---|---|---|
| `G01` Scope & mandate | **`PASS`** (`2026-11-27`) | [G01_assessment_2026-11-27.md](./reviews/G01_assessment_2026-11-27.md), [DEC0001.md](./decision_log/DEC0001.md), [DEC0021.md](./decision_log/DEC0021.md) |
| `G02` Repository readiness | **`PASS`** (`2026-11-27`) | [G02_assessment_2026-11-27.md](./reviews/G02_assessment_2026-11-27.md) |
| `G03` Literature & RQ lock | **`PASS`** (`2026-11-28`) | [G03_assessment_2026-11-28.md](./reviews/G03_assessment_2026-11-28.md), [DEC0019.md](./decision_log/DEC0019.md), [research_questions.md](../02_Literature/research_questions.md) |
| `G04` Dataset provenance & ethics | **`PASS`** (`2026-11-28`) | [G04_assessment_2026-11-28.md](./reviews/G04_assessment_2026-11-28.md), [DEC0002.md](./decision_log/DEC0002.md), [DEC0003.md](./decision_log/DEC0003.md), [datasets.csv](../03_Datasets/datasets.csv) |
| `G05` Ontology, firewall & endpoint | **`PASS`** (`2026-11-28`) | [G05_assessment_2026-11-28.md](./reviews/G05_assessment_2026-11-28.md), [DEC0004.md](./decision_log/DEC0004.md), [DEC0005.md](./decision_log/DEC0005.md), [endpoint_spec.md](../04_Features_Endpoints/endpoint_spec.md) |
| `G06–G17` | `NOT ASSESSED` | Downstream scientific evidence & assessments in `gates.csv` |
