# T04 — Systematic Literature Search & Seed Intake Log (`STEP-005`)

- **TemplateID:** `T04` (`v1.0.0`)
- **SearchRecordID:** `SEARCH-2026-11-27-01`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Date:** `2026-11-27`
- **Governing Protocol:** [protocol.md](./protocol.md) (`STEP-004`)
- **Status:** Seed Forensic Audit Complete (`P0001–P0025`) + User Google Scholar Full-Text Intake Deduplicated & Organized (`P0026–P0059`; `37` downloaded -> `3` duplicates removed -> `34` unique PDFs local-only under `02_Literature/papers/`)

---

## 1. Executed Queries & Verification Sources

| Query / Source | Execution Date | Exact Target / String | Outcome Summary |
|---|---|---|---|
| **Crossref REST API (`api.crossref.org/works/<DOI>`)** | `2026-11-27` | Direct DOI forensic audit of Report references `[1]–[16]` + key competing survival/XAI papers | Verified primary metadata for `[1]–[11]`, `[13]–[16]`, `Kayikci 2023`, `Arya & Saha 2021/2022/2023`, `SurvSHAP(t) 2023`, `RSF 2008`, `Uno 2011`, `TRIPOD+AI 2024`; exposed 404/mismatched DOIs in `[6]`, `[9]`, `[12]`, `[13]`, `[15]` (`citation_audit.csv`) |
| **Web Query W1 (METABRIC Multimodal Attention + SHAP)** | `2026-11-27` | `METABRIC breast cancer relapse prediction multimodal deep learning cross-attention survival SHAP 2023 2024 2025` | Identified direct gated-attention METABRIC competitor (`Kayikci & Khoshgoftaar 2023`, *J. Big Data*) alongside Arya & Saha (`2021`, `2022`, `2023`) and FT-Transformer/adaptive frameworks |
| **Web Query W2 (Survival XAI & Tabular Transformers)** | `2026-11-27` | `SurvSHAP time-dependent SHAP survival analysis tabular transformer deep learning DeepSurv DeepHit METABRIC` | Identified `SurvSHAP(t)` (`Krzyzinski et al. 2023`, *Knowl.-Based Syst.*), `Cox-Time`/`pycox` (`Kvamme et al. 2019`, *JMLR*), and `FT-Transformer` (`Gorishniy et al. 2021`, *NeurIPS*) |
| **User Google Scholar Intake (`GS-Q1`–`GS-Q6`, `SEARCH-2026-11-27-02`)** | `2026-11-27` | Researcher-downloaded PDFs across 6 `GS-Q1`–`GS-Q6` query folders (`12+5+5+5+5+5 = 37` files) | Removed `3` duplicate PDFs (`SCR0001` `csbj.0243.pdf` `Q5->Q1`, `SCR0002` `S001048252501529X` `Q6->Q3`, `SCR0003` `biology-14-00539.pdf` `Q6->Q5`); organized `34` unique PDFs (`P0026–P0059`) into `02_Literature/papers/GS-Q1..GS-Q6/` and hashed in `local_pdf_inventory.csv` |

---

## 2. Deduplication & Provenance Accounting (`STEP-005`)

- **Seed records (`[1]–[16]`):** Split hybrid `[1]` into `P0001` (`Katzman 2018 DeepSurv`) and `P0002` (`Curtis 2012 METABRIC`). Replaced corrupted DOIs (`[6]`, `[9]`, `[12]`, `[13]`, `[15]`) with Crossref-verified primary records (`P0006`, `P0009`, `P0012`+`P0017`+`P0025`, `P0013`, `P0015`).
- **Google Scholar Intake (`SEARCH-2026-11-27-02`, `37 -> 34` unique PDFs):**
  - **`SCR0001` (`E1_DuplicateOrSupersededVersion`):** Removed `GS-Q5/csbj.0243.pdf` (`4,394,690 B`, SHA-256 `26a49134...`); kept `GS-Q1` primary copy (`P0031`, Pilodiya et al. 2026, `4,394,654 B`, SHA-256 `29c34147...`; same article, distinct PDF export timestamp).
  - **`SCR0002` (`E1_DuplicateOrSupersededVersion`):** Removed `GS-Q6/1-s2.0-S001048252501529X-main.pdf` (`990,497 B`, SHA-256 `d6ea60d2...`); kept `GS-Q3` primary copy (`P0043`, Birolo et al. 2025, `1,006,970 B`, SHA-256 `528a273d...`; same ScienceDirect article, distinct download).
  - **`SCR0003` (`E1_DuplicateOrSupersededVersion`):** Removed `GS-Q6/biology-14-00539.pdf` (`5,022,740 B`, exact byte match SHA-256 `f6f044975e3b9a7f67ff9ef572db9eed07a1f3112cb879c688626904e9be5c73`); kept `GS-Q5` primary copy (`P0054`, Wei et al. 2025).
  - **Overlap vs. `P0001–P0025`:** Checked all `34` DOIs/titles against `P0001–P0025` -> `0` overlaps; registered as `P0026–P0059`.
- **Reading honesty & Git hygiene rules (`OS §3.2`, `02_Literature/README.md`):** Newly organized papers carry `ReadingStatus = PDF_Organized_AwaitingScreening` until formal `STEP-006` eligibility screening and `STEP-007` full-text `T05` extraction. Both `02_Literature/papers/` and `Paper/` are excluded recursively in `.gitignore` so zero `.pdf` files are tracked or pushed to GitHub.

---

## 3. Retrieval Limitations, Pre-Screening Flags & Next Action

- **Institutional seed full texts (`P0001–P0025`):** Paywalled/external full-text PDFs for `P0001–P0025` remain separate from the `34` newly organized `P0026–P0059` PDFs unless supplied later.
- **Preliminary domain-mismatch / quality flags observed during intake check (to adjudicate formally in `STEP-006`/`STEP-007`):**
  - Clear non-breast/non-cancer cohorts: `P0027` (`MeD-3D` ccRCC kidney), `P0045` (Tran 2023 Medicare hospital readmissions — method/calibration benchmark), `P0046` (Norouzi 2025 heart failure), `P0051` (Cui 2026 Alzheimer's & MCI — gating method only), `P0052` (Ruffini 2026 NSCLC lung survival — missing-modality Tier B/C).
  - High-scrutiny quality flags: `P0030` (Mahmoud 2024 `10.1109/ACCESS.2024.3449814` — verify methodology anomalies), `P0038` (`TriFuse-BC`, Sahoo 2026 — Conflict of Interest p. 425 discloses Section 4 experimental results are simulated).
- **Next action:** Execute `STEP-006` eligibility screening (`E1–E4` & Tier A/B/C tagging in `02_Literature/screening.csv`) across `P0001–P0059`, followed by `STEP-007` full-text `T05` extraction.
