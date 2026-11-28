# Project Dashboard

**Title:** A Multi Modal Deep Learning Approach for Predicting Cancer Relapse: Integrating Heterogenous Clinical and Molecular features  
**Researcher:** Jahidul Islam (`232-15-258`)  
**Supervisors:** Dr. Md. Ali Hossain (Supervisor), Ms. Nazmun Nessa Moon (Co-Supervisor)  
**Last updated:** 2026-11-28  

## Execution Summary

- **Completed Gates:** `G01` (`PASS`, `DEC0001`, `DEC0021`), `G02` (`PASS`), `G03` (`PASS`, `DEC0019`, `2026-11-28`), and **`G04` (`PASS`, `DEC0002`, `DEC0003`, `2026-11-28`)**.
- **Completed Steps:** `STEP-001`–`STEP-013` **COMPLETE (`G01–G04 PASS`)** (`DS0001` `brca_metabric` [`390.90 MiB`, `1,975` `RFS∩mRNA∩CNA`], `DS0002` `brca_tcga_pan_can_atlas_2018` [`218.16 MiB`, `1,053` `PFS∩mRNA∩CNA`], `DS0003` `SCAN-B GSE96058` [`564.52 MiB`, `3,273` unique patients + `136 *repl` quarantined]; `T08` Cards, [cohort_fit_and_eda_summary.md](../03_Datasets/reports/cohort_fit_and_eda_summary.md), & `UD02/UD03` ratified).
- **Immediate Action (`STEP-014`, Stage `S07` -> `UD04`):** Classify every column in `DS0001–DS0003` into Clinical vs. Molecular ontology (`04_Features_Endpoints/features.csv`), freeze automated Target/Duration/Post-Baseline `leakage_firewall.csv`, confirm treatment-confounding sensitivity policy (`UD04`), and proceed to `STEP-015` (`G05`).
- **Active Open Decisions Blocking Future Gates:** `UD04–UD05` (`G05`).

## Gate Status Overview

| Gates | Current Outcome | Evidence / Blocking Until |
|---|---|---|
| `G01` Scope & mandate | **`PASS`** (`2026-11-27`) | [G01_assessment_2026-11-27.md](./reviews/G01_assessment_2026-11-27.md), [DEC0001.md](./decision_log/DEC0001.md), [DEC0021.md](./decision_log/DEC0021.md) |
| `G02` Repository readiness | **`PASS`** (`2026-11-27`) | [G02_assessment_2026-11-27.md](./reviews/G02_assessment_2026-11-27.md) |
| `G03` Literature & RQ lock | **`PASS`** (`2026-11-28`) | [G03_assessment_2026-11-28.md](./reviews/G03_assessment_2026-11-28.md), [DEC0019.md](./decision_log/DEC0019.md), [research_questions.md](../02_Literature/research_questions.md) |
| `G04` Dataset provenance & ethics | **`PASS`** (`2026-11-28`) | [G04_assessment_2026-11-28.md](./reviews/G04_assessment_2026-11-28.md), [DEC0002.md](./decision_log/DEC0002.md), [DEC0003.md](./decision_log/DEC0003.md), [datasets.csv](../03_Datasets/datasets.csv) |
| `G05–G17` | `NOT ASSESSED` | Downstream scientific evidence & assessments in `gates.csv` |
