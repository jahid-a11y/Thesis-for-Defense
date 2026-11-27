# Project Dashboard

**Title:** A Multi Modal Deep Learning Approach for Predicting Cancer Relapse: Integrating Heterogenous Clinical and Molecular features  
**Researcher:** Jahidul Islam (`232-15-258`)  
**Supervisors:** Dr. Md. Ali Hossain (Supervisor), Ms. Nazmun Nessa Moon (Co-Supervisor)  
**Last updated:** 2026-11-28  

## Execution Summary

- **Completed Gates:** `G01` (`PASS`, `DEC0001`, `DEC0021`) and `G02` (`PASS`).
- **Completed Steps:** `STEP-001`–`STEP-006` complete (Option 2 active scope: user-downloaded Google Scholar PDF corpus): `37` PDFs retrieved -> `3` duplicates removed (`SCR0001–SCR0003`) -> `34` unique full-text PDFs numbered sequentially **`P0001–P0034`** and screened in `screening.csv` (`22` Included [`15` Tier A + `1` Tier B + `6` Tier C] + `12` Excluded [`3 E1 + 5 E2 + 4 E3`]; Defense `[1]–[16]` seeds dropped from active pool while error forensics remain archived in `citation_audit.csv`).
- **Immediate Action (`STEP-007`):** Sequential `T05` full-text extraction (`02_Literature/summaries/P####.md`) + Leakage/RoB audit across the `22` PRISMA-included studies (`P0001–P0034`): **`1/22` complete (`P0001`)**; next included study **`P0004`** (`Tier A`).
- **Active Open Decisions Blocking Future Gates:** `UD19` (`G03` — archived Defense `[1]–[16]` forensic disposition & `STEP-007/STEP-008` closure), `UD02–UD03` (`G04`), `UD04–UD05` (`G05`).

## Gate Status Overview

| Gates | Current Outcome | Evidence / Blocking Until |
|---|---|---|
| `G01` Scope & mandate | **`PASS`** (`2026-11-27`) | [G01_assessment_2026-11-27.md](./reviews/G01_assessment_2026-11-27.md), [DEC0001.md](./decision_log/DEC0001.md), [DEC0021.md](./decision_log/DEC0021.md) |
| `G02` Repository readiness | **`PASS`** (`2026-11-27`) | [G02_assessment_2026-11-27.md](./reviews/G02_assessment_2026-11-27.md) |
| `G03` Literature & RQ lock | `NOT ASSESSED` (`S03` in progress) | Full-text extraction (`STEP-007`), `GAP####` synthesis (`STEP-008`), `UD19` closure (`STEP-009`) |
| `G04–G17` | `NOT ASSESSED` | Downstream scientific evidence & assessments in `gates.csv` |
