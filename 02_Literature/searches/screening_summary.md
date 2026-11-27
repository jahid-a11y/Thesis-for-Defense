# PRISMA-2020 Screening & Relevance Tier Summary (`STEP-006`)

- **Owner:** Jahidul Islam (`232-15-258`)
- **Date:** `2026-11-28` (Scope Reset Applied: User Option 2 — Google Scholar Local Full-Text Corpus Only)
- **Governing Protocol:** [protocol.md](./protocol.md) (`T04`) | [STEP-005 Search Log](./2026-11-27_STEP-005_search_log.md)
- **Authoritative Registries:** [papers.csv](../papers.csv) (`34` full-text records `P0001–P0034`) | [screening.csv](../screening.csv) (`37` records: `SCR0001–SCR0037`) | [local_pdf_inventory.csv](./local_pdf_inventory.csv) (`34` local PDFs) | [citation_audit.csv](../citation_audit.csv) (archived `[1]–[16]` forensic log)
- **Gate / Next Step:** Feeds `STEP-007` (`T05` full-text extraction & Risk-of-Bias / Leakage audit starting from `P0001`) -> `STEP-008` (`RG1–RG5` gap testing) -> `G03` (`STEP-009`)

> **Scope Reset Record (`2026-11-28`):** Per researcher instruction, the `25` unretrieved Defense Report / metadata-only seed entries (`former P0001–P0025`) were removed from the active screening and extraction pool ([papers.csv](../papers.csv) and [screening.csv](../screening.csv)), while keeping the `[1]–[16]` discrepancy evidence archived in [citation_audit.csv](../citation_audit.csv) for `UD19` traceability. All `34` unique locally downloaded Google Scholar PDFs were atomically renumbered sequentially **`P0001–P0034`** across `02_Literature/papers/GS-Q1..GS-Q6/`.

---

## 1. Reconciled PRISMA-2020 Flow Summary (`P0001–P0034`)

| PRISMA Stage | Count | Exact Accounting & Record IDs |
|---|---:|---|
| **Identification: Researcher Google Scholar PDFs (`SEARCH-2026-11-27-02`)** | **`37`** | `GS-Q1` (`12`) + `GS-Q2` (`5`) + `GS-Q3` (`5`) + `GS-Q4` (`5`) + `GS-Q5` (`5`) + `GS-Q6` (`5`) |
| **Duplicates Removed in `STEP-005` (`E1_DuplicateOrSupersededVersion`)** | **`3`** | `SCR0001` (`GS-Q5/csbj.0243.pdf -> P0006`), `SCR0002` (`GS-Q6/S001048252501529X -> P0018`), `SCR0003` (`GS-Q6/biology-14-00539.pdf -> P0029`) |
| **Unique Full-Text PDFs Screened (`SCR0004–SCR0037`)** | **`34`** | `37 - 3 = 34` (`P0001–P0034`; every record visually & textually inspected page-by-page) |
| └─ **Excluded at Full-Text (`E1–E3`)** | **`12`** | `E1` (`3`: `P0009, P0012, P0015`) + `E2` (`5`: `P0002, P0014, P0020, P0021, P0026`) + `E3` (`4`: `P0003, P0006, P0013, P0024`) |
| └─ **Included Full-Text Studies Ready for `STEP-007`** | **`22`** | **`Tier A` (`15`) + `Tier B` (`1`) + `Tier C` (`6`) = `22`** |

**Arithmetic Verification:**
- `37 - 3 = 34` unique PDFs (`P0001–P0034`)
- `22 Included + 12 Excluded = 34 Screened` (`0` pending/unretrieved PDFs, `0` orphan IDs, `0` duplicate primary keys).

---

## 2. Included Full-Text Corpus Stratified by Relevance Tier (`n = 22`)

Strict comparator separation ensures tabular-only METABRIC survival/relapse benchmarks (`Tier A`) are **never conflated numerically** with spatial/WSI/pan-cancer studies (`Tier C`) or non-breast missing-modality methods (`Tier B`).

### 2.1 `Tier A` — Direct Tabular METABRIC Survival & Relapse Comparators (`n = 15`)

| PaperID | Query | Study & Venue | Screened METABRIC Cohort & Modalities | Endpoint & Model / Loss | Pre-`STEP-007` Methodological / Audit Flag |
|---|---|---|---|---|---|
| **`P0004`** | `GS-Q1` | Othman et al. 2023 (*BDCC*) | METABRIC `N=1,980` (`1,489 >=5yr / 491 <5yr`), `25` clin + `400` mRNA + `200` CNA | Binary 5-yr OS (`CNN+LSTM+GRU` voting; `Acc 98.0%`) | **CRITICAL LEAKAGE AUDIT:** Table 7/8 (`p. 10`) list `Overall survival (months)` & `Patients vital status`; binarizes OS |
| **`P0005`** | `GS-Q1` | Mahmoud et al. 2024 (*IEEE Access*) | METABRIC Kaggle (cites `1,980 / 1,904 / 1,405`) | Binary OS (`SGD-LSTM`; `Acc 98.7%`) | **HIGH-ROB AUDIT TARGET:** Claims `Fastq` input on Kaggle CSV, confusion sum `601` mismatch, unrelated peptide refs `[34–37]` |
| **`P0007`** | `GS-Q1` | Nasarudin et al. 2026 (*F1000Res* v3) | METABRIC `N=1,980` + TCGA `1,080`, `25` clin + `200` CNA + `400` mRNA | Binary 5-yr OS (`BiLSTM+CNN` + Stacked RF; `Acc 0.98`) | **COMPETING BINARY AUDIT:** No censoring; explicitly admits calibration omitted (`p. 21`); check Table 1 clinical leakage |
| **`P0008`** | `GS-Q1` | Mesinovic et al. 2026 (*JAMIA*, `DySurv`) | METABRIC `N=1,904` (`9` features, `57.7%` death) + GBSG + clinical | Right-censored OS (`CVAE`, `DeepHit`, `CoxTime`, `DeepSurv`; `Ctd 64.5, IBS 0.120`) | **GOLD-STANDARD DL BENCHMARK:** Clean right-censored METABRIC `IBS`/`IBLL` baseline (OS, `9`-feature `pycox` subset) |
| **`P0010`** | `GS-Q1` | Noman et al. 2025 (*Sci. Rep.*) | METABRIC RFS (`N=2,509`, `1,403` events) + MSK + Duke + SEER -> Baheya (`469`) | CoxPH RFS (`C=0.837`) + Binary recurrence (`LGBM AUC 92%`) + SHAP | **CRITICAL LEAKAGE AUDIT:** Table 1/3 (`pp. 4, 13`) leak `Overall survival status (Month)` / `Rec free status (Month)`; no Brier |
| **`P0011`** | `GS-Q1` | Malik et al. 2026 (*Sci. Rep.*) | METABRIC `N=1,981` (`21` clin + `16,384` genes) + GSE/BCSC/Coimbra | Dual CoxPH + 4-class recurrence (`C=0.912`, 10y Brier `0.072`) + Attention + SHAP | **PRIORITY CHALLENGER + FORENSIC AUDIT:** Table 7 `(simulated data)` caption; Fig. 12 KM `p=3.73e-01` vs Table 10 contradiction |
| **`P0018`** | `GS-Q3;Q6` | Birolo et al. 2025 (*CBM*, `SurvHive`) | METABRIC `N=1,903` (`9` features, `42.0%` censored) + GBSG2 + FLChain | Nested CV (`CoxPH, CoxNet, GrBSA, RSF, FastCPH, DeepHit, DSM, SurvTRACE`) | **GOLD-STANDARD CALIBRATION BENCHMARK:** Proves PH violates on METABRIC & `DeepHit` has poor Brier calibration |
| **`P0019`** | `GS-Q3` | Yilmaz 2026 (*IEEE Access*) | METABRIC `N=1,903` (`clin + 440` genes, `c=0.58/0.70`) + TCGA + SUPPORT | `CoxPH, Lasso/BEN-Cox, RSF, XGB-Cox` vs `DeepSurv, Cox-Time` | **LOW-EPV & CALIBRATION BENCHMARK:** Regularized Cox/RSF beat deep nets in low EPV & deep nets overconfident (`slope 0.37–0.47`) |
| **`P0022`** | `GS-Q3` | Nads & Andrade 2026 (*Sci. Rep.*) | METABRIC `N=1,904` (`9` features, `57.93%` events) + MIMIC-IV | `MNAR-SVAE` + `RSF, XGBoost, DeepSurv, DeepHit` (`C, IBS, AUC`) | **DIRECT `RG5` MISSINGNESS BENCHMARK:** Tests survival imputation under threshold-interaction MNAR missingness on METABRIC |
| **`P0029`** | `GS-Q5;Q6` | Wei et al. 2025 (*Biology*) | TCGA (`1,095`) -> METABRIC (`N=1,906`) + 8 cohorts (`6,907` total) | `IRRS` 7-gene LASSO Cox + Nomogram (`PAM50+IRRS` METABRIC `C=0.59`, DCA) | **METABRIC NOMOGRAM + CALIBRATION:** Also TreeSHAP on binary IRRS; flags cross-cohort univariate gene selection touching METABRIC |
| **`P0030`** | `GS-Q5` | Kivrak et al. 2025 (*Biology*) | METABRIC Luminal A (`N=458`: `313` Alive / `145` Died) | Binary OS (`XGBoost Acc 98%, AUC 0.86`, Brier `0.038`; train SMOTE) | **CRITICAL LEAKAGE AUDIT:** Fig. 5 & Sec. 3.5 (`p. 13`) retain `Overall Survival Months` (`100.0` Boruta); Luminal A binary only; no SHAP |
| **`P0031`** | `GS-Q5` | Asfaw & Tegaw 2025 (*Sci. Rep.*) | METABRIC Kaggle (`N=2,509`, `2,007` pre-SMOTE) Mastectomy vs BCS | Binary OS (`Gradient Boosting Acc 86.4%/82.8%`) + SHAP | **CRITICAL LEAKAGE AUDIT:** Fig. 2–3 rank `Relapse Free Status` #1 SHAP (`+0.88/+1.04`); Table 1 & `p. 4` pre-CV imputation & SMOTE |
| **`P0032`** | `GS-Q6` | Babas et al. 2026 (*Cancers*) | TCGA (`942`) -> External METABRIC (`N=1,979`, `1,143` events, locked RSF) | Right-censored OS (`Age+Stage+15` ECM proteases; ext METABRIC `C=0.581`) | **HONEST EXTERNAL METABRIC BENCHMARK:** Exposes cross-platform `deltaC ~ -0.22` drop without retraining |
| **`P0033`** | `GS-Q6` | Lovelace & Benos 2026 (*GigaScience*) | METABRIC ER+/ER− complete cases (`clin + 437` genes) + `8` ext cohorts | `CausalCoxMGM` / `Causal MSM` vs `LASSO-Cox` & `RSF` (`DSS, OD, DR, LR, DFS`) | **GOLD-STANDARD MULTI-STATE RELAPSE + CALIBRATION:** Competing events (`DSS` vs `OD`), relapse (`DR/LR/DFS`), 5-yr Brier |
| **`P0034`** | `GS-Q6` | Nan et al. 2026 (*Sci. Rep.*) | GSE58812 TNBC (`101`) -> METABRIC TNBC (`N=320 / 293`, `121` RFS events) | Leakage-safe `L2-LR/Cox`, `SHAP` stability + Clinical Cox (`C=0.673`) | **GOLD-STANDARD NEGATIVE-VALUE & LEAK AUDIT:** Gene signature adds zero value over METABRIC clinical covariates (`p=0.13`); TRIPOD |

### 2.2 `Tier B` — Methodological Missing-Modality / Survival Attention Seed (`n = 1`)

| PaperID | Query | Study & Venue | Cohort & Modalities | Architectural Contribution & Separation Rule |
|---|---|---|---|---|
| **`P0027`** | `GS-Q4` | Ruffini et al. 2026 (*npj Digit. Med.*) | Stage II–III NSCLC (`N=179`, `77.1%` trimodal missing; CT-FM + WSI TITAN + Tabular) | Double-sided masked Transformer (`NAIM`) + `ODST` + `ConcatODST` (`C=74.42`) + progressive modality-dropout XAI. Strictly **non-breast method seed** (`RG1/RG5`). |

### 2.3 `Tier C` — Contextual WSI / Spatial / Multi-Omics / Non-METABRIC Breast (`n = 6`)

| PaperID | Query | Study & Venue | Cohort & Modalities | Endpoint & Reported Performance | Separation Rationale |
|---|---|---|---|---|---|
| **`P0001`** | `GS-Q1` | Fu et al. 2023 (*CBM*, `DMGN`) | METABRIC `N=456`, `50-ch` IMC spatial graphs + `9` clin/gene PVs | Cox OS (`C=0.7484`; `PVs-only 0.7147`) | Requires 50-ch spatial IMC tissue images (`N=456` subset) |
| **`P0016`** | `GS-Q2` | Wen & Li 2026 (*PLOS Comput. Biol.*, `CoFormerSurv`) | 8 TCGA cancers incl. BRCA (`6k` mRNA + `600` miRNA + `6k` meth) + PCAWG | Cox-PH OS (`BRCA C=0.741, AUC 0.769`) | Omics-only Transformer; omits clinical variables & METABRIC |
| **`P0017`** | `GS-Q2` | Liu & Abisado 2026 (*IEEE Access*, `MMBCSurv`) | TCGA-BRCA (`1,097`) + CPTAC (`122`), WSI `GATv2` + mRNA + Mut + CNA + IG | Survival + 3-yr OS (`C=0.746/0.741`) | Uses WSI on TCGA/CPTAC; admits selection bias dropping `<3yr` censored |
| **`P0023`** | `GS-Q4` | Song et al. 2026 (*Brief. Bioinform.*) | 10 TCGA cohorts incl. BRCA, WSI anchor + RNA + text (`-1e9` masking) | Discrete survival (`BRCA C=0.719/0.696`) | Anchored on TCGA WSI; omits METABRIC |
| **`P0025`** | `GS-Q4` | Wu et al. 2026 (*Research*, `MRRP`) | WCH HR+/HER2- early BC (`N=768`, `125` RFS events), WSI + US + reports + clinical | RFS survival (`C=0.840`, Brier, DCA) | Requires WSI + ultrasound imaging in external Chinese cohort |
| **`P0028`** | `GS-Q5` | Wang et al. 2025 (*ESWA*, `MaskedNet`) | TCGA-BRCA (`918`) + NCCTG-N9831 (`1,211`), BioCarta pathway DNN + Clinical | Cox OS (`C=0.872–0.879`) + `DeepLiftSHAP` | TCGA-BRCA RNAseq & NCCTG-N9831 trial (no METABRIC, no calibration) |

---

## 3. Excluded Full-Text Records (`n = 12` under `E1–E3`)

| Exclusion Code | Count | PaperIDs | Verified Reason |
|---|---:|---|---|
| **`E1_NoSurvivalOrRelapseEndpoint`** | `3` | `P0009`, `P0012`, `P0015` | `P0009` (Abbasi 2025: 5-class subtype classification); `P0012` (`AdaMixNet` Dai 2026: METABRIC `N=1,980` continuous traits `PLN/NPI/TS` only — `p<<q` insight noted as `RG1` background); `P0015` (Ather 2026: WDBC/Coimbra benign-vs-malignant biopsy diagnosis) |
| **`E2_NonBreastOrImagingOnly`** | `5` | `P0002`, `P0014`, `P0020`, `P0021`, `P0026` | `P0002` (`MeD-3D`: ccRCC kidney); `P0014` (Albalawi 2026: H&E patch receptor prediction only); `P0020` (Tran 2023: Medicare hospital readmissions — `ECE` background noted); `P0021` (Norouzi 2025: heart failure `N=435`); `P0026` (Cui 2026: Alzheimer's & MCI MRI/SNP) |
| **`E3_ReviewOrSimulatedWithoutEmpiricalBenchmarks`** | `4` | `P0003`, `P0006`, `P0013`, `P0024` | `P0003` (Halab 2026: 59-p. review); `P0006` (Pilodiya 2026: 70-study BC subtype systematic review — leakage gaps useful for `STEP-008` context); `P0013` (`TriFuse-BC` Sahoo 2026: COI `p. 425` discloses simulated results); `P0024` (Nawaz 2026: clinical diagnosis survey) |

---

## 4. Sequential `STEP-007` Extraction Queue (`P0001 -> P0034`)

All `34` PDFs live locally under `02_Literature/papers/GS-Q1..GS-Q6/` matching **`P0001–P0034`** cleanly:
- **Ready immediately for `STEP-007` (`T05` Extraction & Leakage Audit):** `22` Included PDFs (`P0001`, `P0004`, `P0005`, `P0007`, `P0008`, `P0010`, `P0011`, `P0016–P0019`, `P0022`, `P0023`, `P0025`, `P0027–P0034`).
- `12` Excluded PDFs (`P0002, P0003, P0006, P0009, P0012–P0015, P0020, P0021, P0024, P0026`) retain verified screening rationales in [screening.csv](../screening.csv) (and optional spot-review if requested).
