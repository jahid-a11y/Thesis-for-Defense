# T04 — Systematic Literature Search & Google Scholar Intake Log (`STEP-005`)

- **TemplateID:** `T04` (`v1.0.0`)
- **SearchRecordID:** `SEARCH-2026-11-27-02` (with archived historical audit `SEARCH-2026-11-27-01`)
- **Owner:** Jahidul Islam (`232-15-258`)
- **Date:** `2026-11-27` (Scope Reset Applied `2026-11-28`: User Option 2)
- **Governing Protocol:** [protocol.md](./protocol.md) (`STEP-004`)
- **Status:** User Google Scholar Full-Text Intake Deduplicated, Organized, & Indexed sequentially as **`P0001–P0034`** (`37` downloaded -> `3` duplicates removed -> `34` unique local-only PDFs under `02_Literature/papers/`).

---

## 1. Executed Searches & Active Corpus Scope

| Query / Source | Execution Date | Exact Target / Scope | Outcome Summary |
|---|---|---|---|
| **Google Scholar Intake (`GS-Q1`–`GS-Q6`, `SEARCH-2026-11-27-02`)** | `2026-11-27` | Researcher-downloaded PDFs across 6 `protocol.md` queries (`12+5+5+5+5+5 = 37` files) | Removed `3` cross-query duplicate PDFs (`SCR0001–SCR0003`); organized `34` unique PDFs into `02_Literature/papers/GS-Q1..GS-Q6/`, sequentially renumbered **`P0001–P0034`** per User Option 2 (`2026-11-28`), and hashed in [local_pdf_inventory.csv](./local_pdf_inventory.csv). |
| **Defense Report `[1]–[16]` Forensic Audit (`SEARCH-2026-11-27-01`, Archived Only)** | `2026-11-27` (Archived `2026-11-28`) | Crossref REST API forensic verification of `Title Defense Evaluation Report.pdf` refs `[1]–[16]` | Exposed corrupted/mismatched DOIs in `[6]`, `[9]`, `[12]`, `[13]`, `[15]` and hybrid `[1]` ([citation_audit.csv](../citation_audit.csv)). Per researcher directive (`"defense er gula lagbe na, ami ajker gulo niye kaaj koirbo"`), those `25` unretrieved metadata/Defense records were dropped from active [papers.csv](../papers.csv) & [screening.csv](../screening.csv). |

---

## 2. Deduplication & Renumbering Provenance Accounting (`37 -> 34` PDFs)

- **`SCR0001` (`E1_DuplicateOrSupersededVersion`):** Removed `GS-Q5/csbj.0243.pdf` (`4,394,690 B`, SHA-256 `26a49134...`); kept `GS-Q1` primary copy (**`P0006`**, Pilodiya et al. 2026, `4,394,654 B`, SHA-256 `29c34147...`).
- **`SCR0002` (`E1_DuplicateOrSupersededVersion`):** Removed `GS-Q6/1-s2.0-S001048252501529X-main.pdf` (`990,497 B`, SHA-256 `d6ea60d2...`); kept `GS-Q3` primary copy (**`P0018`**, Birolo et al. 2025, `1,006,970 B`, SHA-256 `528a273d...`).
- **`SCR0003` (`E1_DuplicateOrSupersededVersion`):** Removed `GS-Q6/biology-14-00539.pdf` (`5,022,740 B`, identical SHA-256 `f6f044975e3b9a7f67ff9ef572db9eed07a1f3112cb879c688626904e9be5c73`); kept `GS-Q5` primary copy (**`P0029`**, Wei et al. 2025).
- **Sequential Numbering (`P0001–P0034`):**
  - `GS-Q1_METABRIC_Multimodal_Relapse`: **`P0001–P0012`** (`12` PDFs)
  - `GS-Q2_CrossAttention_GatedFusion_Transformers`: **`P0013–P0017`** (`5` PDFs)
  - `GS-Q3_DeepSurv_DeepHit_Calibration`: **`P0018–P0022`** (`5` PDFs; after `GS-Q6` dup kept in `GS-Q3`)
  - `GS-Q4_ModalityImbalance_MissingModalities`: **`P0023–P0027`** (`5` PDFs)
  - `GS-Q5_SurvivalXAI_SurvSHAP_Biomarkers`: **`P0028–P0031`** (`4` PDFs after `SCR0001` dedup)
  - `GS-Q6_ClassicalML_Calibration_Leakage`: **`P0032–P0034`** (`3` PDFs after `SCR0002` & `SCR0003` dedup)
- **Git Privacy Rule (`02_Literature/README.md`):** Both `02_Literature/papers/` and `Paper/` remain recursively gitignored (`0` tracked PDFs).

---

## 3. Next Action (`STEP-007`)

Execute `STEP-007` (`T05` deep extraction + Risk-of-Bias / Leakage audit) across the `22` PRISMA-included full-text papers from **`P0001–P0034`** (documented in [screening_summary.md](./screening_summary.md)), producing `02_Literature/summaries/P####.md` and `02_Literature/claims.csv` entries.
