# Provisional Project Timeline

> All durations below are provisional active-work estimates from `CANCER_RELAPSE_PROJECT_EXECUTION_BLUEPRINT.md`; human review turnaround and GPU compute times are excluded.

| Stage | Steps | Exit Gate | Status |
|---|---|---|---|
| `S01` Foundation & PDF Reconciliation | `STEP-001` | `G01` | **`DONE — G01 PASS (2026-11-27)`** |
| `S02` Repository & Registries | `STEP-002–003` | `G02` | **`DONE — G02 PASS (2026-11-27)`** |
| `S03` Literature Search & Intake | `STEP-004–007` | Feeds `G03` | **`DONE — STEP-006 & STEP-007 COMPLETE (34/34: 22/22 Included + 12/12 Excluded; CLAIM0001–CLAIM0087)`** |
| `S04` Gap Testing & RQ Lock | `STEP-008–009` | `G03` | **`DONE — G03 PASS (2026-11-28)`** |
| `S05–S06` Dataset Provenance (`Public DS0001–0003`) | `STEP-010–013` | `G04` | **`COMPLETE — G04 PASS (`UD02` & `UD03` Approved `2026-11-28`)`** |
| `S07–S08` Ontology, Leakage Firewall & Endpoint QA | `STEP-014–018` | `G05`, `G06` | **`COMPLETE — G05 & G06 PASS (`FEATREL0001–0003` Approved `2026-11-28`)`** |
| `S09` Grouped Split & Train-Fitted Release | `STEP-019–021` | `G07`, `G08` | **`COMPLETE — G07 & G08 PASS (`SPLIT0001` & `REL0001` Approved `2026-11-28`)`** |
| `S10` DL/Survival Stack & Smoke Recovery | `STEP-022–026` | `G09` | **`COMPLETE — G09 PASS (Kaggle Tesla T4 EXP0000_SMOKE Verified `b5f1b9d`, `2026-11-28`)`** |
| `S11` Controlled Baselines & Ablations | `STEP-027–030` | `G10` | **`COMPLETE — G10 PASS & STEP-030 Complete (`EXP0001–EXP0018`, `95/95` CKPTS Verified)` -> `STEP-031` `G11` Freeze** |
| `S12–S14` Freeze, Final Test, XAI QA & `TRIPOD+AI` | `STEP-031–038` | `G11–G14` | **`IN PROGRESS` — `STEP-031` Freeze Package Ready (`97` SHA-256 Hashes Locked); Pending `G11` Sign-Off to Unseal Test** |
| `S15` Thesis, Q1 Paper & Archive | `STEP-039–046` | `G15–G16` | `NOT STARTED` |
| `S16` Defense Web Showcase (`UD21 = Adopted`) | `STEP-047–049` | `G17` | `REQUIRED AT DEFENSE — Queued after STEP-037` |
