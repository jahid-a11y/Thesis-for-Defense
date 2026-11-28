# Candidate Dataset Comparison & `UD02` Dimensionality Analysis (`STEP-010`)

- **Date:** `2026-11-28`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Stage / Gate:** `S05` (`STEP-010` -> feeds `G04` at `STEP-013`)
- **Authoritative Context:** `G03 PASS` (`2026-11-28`), locked [research_questions.md](../../02_Literature/research_questions.md) (`Option A` primary + `Option C` external validation), user dataset directive (`2026-11-28T10:49` & `10:59`: exclude user `15,054`-row CSV; acquire canonical public cohorts verified in `P0001–P0034` with pre-checked file sizes).

---

## 1. Decision Summary on `15,054`-Row File vs. Canonical Public Cohorts (`UD02`)

1. **Declining the `15,054 / 34` File (`CAND0001`):** Per researcher instruction (`2026-11-28`), the Proposal-era `15,054`-row local CSV is excluded from acquisition and modeling (`Rejected_UserDirective_STEP010`). Canonical cBioPortal/GEO cohorts from audited `Tier A` studies (`P0008, P0018, P0019, P0022, P0029, P0032, P0033, P0034`) supply verifiable `PATIENT_ID`/`SAMPLE_ID` grouping keys (`zero` undocumented duplication), complete right-censored endpoints, and full multi-omics matrices needed to test `RQ1–RQ3` rigorously.
2. **Modality Dimensionality Resolution (`UD02` / `RQ2` `Regime A` Verified):** Instead of compact `34`-column features (`RISK02` where `p_mol ≈ p_clin`), acquiring official `cBioPortal` tabular **Clinical + `PAM50` + `IntClust 1–10` + `mRNA z-scores` + `CNA`** produces authentic dimensionality asymmetry (`D_mol >> D_clin`) while remaining `100%` within `RF20` (`tabular clinical + molecular biomarkers`, zero WSIs, zero FASTQ/BAM!).

---

## 2. Screened Public Cohort Matrix & Exact Verified Sizes (`2026-11-28`)

| CandidateID | Dataset & Literature Precedent | Patients / Endpoint | Modalities & Grouping Keys | Selective Download Size *(Clin + mRNA z + CNA)* | Full Archive Size | Decision & Role |
|---|---|---|---|---:|---:|---|
| **`CAND0002` (`DS0001`)** | **Canonical `METABRIC`** (`cBioPortal brca_metabric`; `P0004–0011, P0018–19, P0022, P0029–34`) | `~2,509` samples (`~1,980` complete); **`RFS` (`RFS_MONTHS/STATUS`)** + `OS` + `DSS` | Clinical (`Age, NPI, Stage, Grade, Nodes, ER/PR/HER2, Cellularity`), **`PAM50`, `IntClust 1–10`**, **`mRNA z-scores`**, **`CNA`** (`PATIENT_ID`, `SAMPLE_ID`) | **`390.90 MB`** (`0.39 + 0.29 + 289.08 + 101.15 MB`) | `486.68 MB` | **PRIMARY CORE (`Option A`)** |
| **`CAND0003` (`DS0002`)** | **`TCGA-BRCA PanCancer Atlas 2018`** (`cBioPortal brca_tcga_pan_can_atlas_2018`; `P0007, P0019, P0028, P0029, P0032`) | `~1,084` patients; **`PFI` / `DFS`** (relapse proxies) + `DSS` + `OS` | Clinical, **`PAM50`**, **`mRNA RSEM z-scores`**, **`CNA`** (`PATIENT_ID`, `SAMPLE_ID`) | **`218.16 MB`** (`0.33 + 0.19 + 160.13 + 57.51 MB`) | `485.58 MB` | **EXTERNAL PAIR 1 (`Option A/C` multi-omics transfer)** |
| **`CAND0004` (`DS0003`)** | **`SCAN-B` Contemporary RNA-Seq** (`NCBI GEO GSE96058`; `P0029, P0033` shift benchmark) | `3,273` rows (`incl. 136 replicates` -> dedup in `STEP-013`); **`OS` only** | Clinical (`series_matrix`), `PAM50`, log2/FPKM gene RNA-seq (**`0` `CNA`**, **`0` `RFS`**) | **`~564.21 MB`** (`0.21 MB + ~564 MB`) | Same | **EXTERNAL PAIR 2 (`Option C` era-shift calibration test `P0033`)** |
| `CAND0005` | `GSE58812` (`P0034` TNBC) | `107` TNBC (`MFS`) | Microarray + Age only (no `CNA`, no Stage/Nodes/ER+) | `23.40 MB` | `23.40 MB` | Deferred (single-subtype tiny cohort) |
| `CAND0006` | `PyCox` `METABRIC` / `GBSG` (`P0008, P0018, P0022`) | `1,904` / `2,232` (`OS`) | `9` / `6` static clinical cols only (`0` omics matrices, no IDs) | `0.09 + 0.08 MB` | `0.17 MB` | Comparator schema reference only |

- **Total Selective Download Across `DS0001 + DS0002 + DS0003` (Zero Duplicate `METABRIC`):** **`~1.15 GB` (`~1,173 MB`)** stored strictly inside gitignored `03_Datasets/raw/`.
- **Critical Provenance Safeguard (`STEP-013`):** Notice **`GSE96058` (`CAND0004`) explicitly contains `136` technical replicates among `3,273` rows**, and **`METABRIC` (`CAND0002`)** contains sample-to-patient mappings — `STEP-013` must build connected grouping graphs BEFORE splitting (`G04` & `G07`).
