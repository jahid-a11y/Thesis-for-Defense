# T04 — Systematic Literature Search & Seed Intake Log (`STEP-005`)

- **TemplateID:** `T04` (`v1.0.0`)
- **SearchRecordID:** `SEARCH-2026-11-27-01`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Date:** `2026-11-27`
- **Governing Protocol:** [protocol.md](./protocol.md) (`STEP-004`)
- **Status:** Seed Forensic Audit Complete + Web Discovery Logged; Local Full-Text PDF Intake Pending (`02_Literature/papers/` currently holds `0` PDFs)

---

## 1. Executed Queries & Verification Sources

| Query / Source | Execution Date | Exact Target / String | Outcome Summary |
|---|---|---|---|
| **Crossref REST API (`api.crossref.org/works/<DOI>`)** | `2026-11-27` | Direct DOI forensic audit of Report references `[1]–[16]` + key competing survival/XAI papers | Verified primary metadata for `[1]–[11]`, `[13]–[16]`, `Kayikci 2023`, `Arya & Saha 2021/2022/2023`, `SurvSHAP(t) 2023`, `RSF 2008`, `Uno 2011`, `TRIPOD+AI 2024`; exposed 404/mismatched DOIs in `[6]`, `[9]`, `[12]`, `[13]`, `[15]` (`citation_audit.csv`) |
| **Web Query W1 (METABRIC Multimodal Attention + SHAP)** | `2026-11-27` | `METABRIC breast cancer relapse prediction multimodal deep learning cross-attention survival SHAP 2023 2024 2025` | Identified direct gated-attention METABRIC competitor (`Kayikci & Khoshgoftaar 2023`, *J. Big Data*) alongside Arya & Saha (`2021`, `2022`, `2023`) and FT-Transformer/adaptive frameworks |
| **Web Query W2 (Survival XAI & Tabular Transformers)** | `2026-11-27` | `SurvSHAP time-dependent SHAP survival analysis tabular transformer deep learning DeepSurv DeepHit METABRIC` | Identified `SurvSHAP(t)` (`Krzyzinski et al. 2023`, *Knowl.-Based Syst.*), `Cox-Time`/`pycox` (`Kvamme et al. 2019`, *JMLR*), and `FT-Transformer` (`Gorishniy et al. 2021`, *NeurIPS*) |
| **Local PDF Folder Scan (`02_Literature/papers/`)** | `2026-11-27` | `02_Literature/papers/*.pdf` | `0` downloaded PDFs present yet; researcher intends to supply 25–30 full-text PDFs next |

---

## 2. Deduplication & Provenance Accounting (`STEP-005`)

- **Seed records (`[1]–[16]`):** Split hybrid `[1]` into `P0001` (`Katzman 2018 DeepSurv`) and `P0002` (`Curtis 2012 METABRIC`). Replaced corrupted DOIs (`[6]`, `[9]`, `[12]`, `[13]`, `[15]`) with Crossref-verified primary records (`P0006`, `P0009`, `P0012`+`P0017`+`P0025`, `P0013`, `P0015`).
- **Reading honesty rule (`OS §3.2`):** All 25 registered records (`P0001–P0025`) carry `ReadingStatus = MetadataVerified_AwaitingFullTextPDF` until lawful full-text PDFs arrive in `02_Literature/papers/` and are read in `STEP-007`.

---

## 3. Retrieval Limitations & Next Batch Action

- Institutional full-text PDFs (e.g., *Nature*, *Cancer Cell*, *IEEE/ACM TCBB*, *Knowledge-Based Systems*) have not yet been downloaded locally.
- **Next action:** Researcher places 25–30 downloaded full-text PDFs into `02_Literature/papers/`, runs `python 13_Automation/register_pdfs.py` to hash and index them, and proceeds to `STEP-006` (screening) and `STEP-007` (full-text `T05` extraction).
