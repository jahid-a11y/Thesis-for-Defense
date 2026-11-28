# Censoring Integrity, `RFS`-vs-`OS` Consistency & Competing-Events Audit (`STEP-017`)

- **TemplateID:** `T10` (`v1.0.0`)
- **Stage / Gate:** `S08 / STEP-017` -> Feeds `FEATREL0001–0003` (`STEP-018`) & Gate **`G06`**
- **Date:** `2026-11-28`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Governing Section:** `CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md` §4.3, §6.2
- **Verification Script & Tests:** [endpoint_qa.py](../../src/relapse_net/features/endpoint_qa.py), [test_endpoint_qa.py](../../tests/test_endpoint_qa.py)

---

## 1. Full `DS0001` `RFS` × `OS` × `VITAL_STATUS` Reconciliation (`100%` Traceable)

| Partition Tier | `N` | `1:Recurred` (`K=1`) | `0:Not Recurred + Died of Other Causes` (`K=2`) | `0:Not Recurred + Living` (`K=0`) | Other / Excluded Reasons (`Exact Ledger`) |
|---|---:|---:|---:|---:|---|
| **Full Clinical (`2,509` raw)** | `2,509` | `1,002` (`646` disease death, `65` other death, `92` living, `199` missing vital) | **`432`** (`all OS=1:DECEASED`) | `745` (`all OS=0:LIVING`) | `309` `0:Not Recurred` missing `OS`/`VITAL`; `21` missing `RFS_STATUS` (`1` `OS=1:DECEASED`, `20` missing `OS`) |
| **Pre-Filter Multi-Omics (`mRNA ∩ CNA`)** | **`1,980`** | `803` (`3` w/ `T=0`) | `431` | `745` (`1` w/ `T=0`) | `1` missing `RFS_STATUS` (`RFS_MO=255, OS=1:DECEASED`) |
| **Primary `FEATREL0001` (`T_RFS > 0`)** | **`1,975`** | **`800`** (`40.51%`) | **`431`** (`21.82%`) | **`744`** (`37.67%`) | `1,975 + 5 = 1,980` (`1` `RFS=NA`, `1` `T=0 alive`, `3` `T=0 recurred` kept for `epsilon=0.01` sensitivity `n=1,978`); **`0` `T_RFS > T_OS` violations across all `2,509`** |

---

## 2. Reverse Kaplan-Meier Follow-Up Completeness & Subtype Symmetry

| Cohort / Stratum | `N` | Events (`E=1`) | Competing Deaths (`K=2`) | Reverse-KM Median Follow-Up (`IQR`, mo) | Notes |
|---|---:|---:|---:|---|---|
| **`DS0001` Primary (`METABRIC`)** | **`1,975`** | `800` | `431` | **`155.40` mo** (`103.80–211.93`) | ~`13.0` years mature follow-up |
| — `LumA` (`DS0001`) | `698` | `230` | **`195`** (`27.9%`!) | `157.73` mo | High late non-relapse mortality in ER+ |
| — `LumB` (`DS0001`) | `475` | `227` | `107` | `153.20` mo | Tightly symmetric censoring |
| — `Her2` (`DS0001`) | `224` | `116` | `43` | `174.80` mo | Symmetric |
| — `Basal` (`DS0001`) | `208` | `92` | `29` | `155.73` mo | Symmetric |
| — `claudin-low` (`DS0001`) | `217` | `68` | `31` | `148.57` mo | Symmetric |
| — `Normal` / `NC` (`DS0001`) | `147` / `6` | `64` / `3` | `24` / `2` | `152.30` / `170.27` mo | Symmetric across all `7` strata |
| **`DS0002` `TCGA` (`Option A 1,016`)** | **`1,016`** | `126` (`PFS`) | `55` | **`30.34` mo** (`15.68–63.29`) | Full sensitivity `1,053`: `30.97` mo (`15.68–63.32`); **`1` `4`-day `PFS>OS` curation offset** |
| **`DS0003` `SCAN-B` (Deduped `OS`)** | **`3,273`** | `336` (`OS`) | N/A (`OS` endpoint) | **`54.77` mo** (`42.64–67.42`) | Zero `RFS`; excludes `136 *repl` |

---

## 3. Competing-Risk Inflation (`Naive KM` vs. `Aalen-Johansen CIF`) & Horizon Coverage

Because **`431 / 1,975` (`21.82%`)** METABRIC patients exited via non-relapse death (`195` in `LumA` alone), treating competing deaths as right-censored slightly inflates naive Kaplan-Meier (`1 - S(t)`) relapse estimates at late horizons (`RISK03` Confirmed):

| Cohort & Horizon | Naive KM Relapse (`1 - S`) | Aalen-Johansen Relapse CIF (`K=1`) | Aalen-Johansen Competing Death CIF (`K=2`) | Censored Alive `< t*` (Binary IPCW Required!) | Verdict |
|---|---:|---:|---:|---:|---|
| **`DS0001` (`1,975`) `36` mo** | `18.39%` | `18.25%` | `1.90%` | `39` (`2.0%`) | `IPCW` minor (`1,543` relapse-free at `36`m) |
| **`DS0001` (`1,975`) `60` mo** | `25.70%` | `25.31%` | `4.14%` | `63` (`3.2%`) | `IPCW` minor (`1,340` relapse-free at `60`m) |
| **`DS0001` (`1,975`) `120` mo** | **`36.99%`** | **`35.54%`** (`-1.45%` inflation!) | **`11.63%`** | **`260` (`13.2%`)** (`+ 210` comp deaths) | **`DeepHit` (`K∈{0,1,2}`) + `IPCW` mandatory (`RISK03`)** |
| **`DS0002` `1,016` `36` / `60` mo** | — | `10.40%` / `19.42%` | `2.57%` / `6.42%` | `531` (`52.3%`) / `664` (`65.4%`) | `36/60`m usable (`394`/`215` at risk); **`120`m exploratory (`33` at risk)** |
| **`DS0003` `3,273` `36` / `60` mo (`OS`)** | `5.75%` / `11.89%` | N/A (`OS` endpoint) | N/A | `374` (`11.4%`) / `1,791` (`54.7%`) | `36/60`m calibration valid (`max=81.28`m -> `0` at `120`m) |

---

## 4. Adjudication Summary (`G06` Hand-Off)
1. **Restricted Cleaned Manifests Exported Locally (`.gitignore`d `04_Features_Endpoints/restricted/`):** `FEATREL0001_DS0001_endpoints_cleaned.csv` (`1,975`), `FEATREL0002_DS0002_endpoints_cleaned.csv` (`1,053` w/ `Option A` flag `1,016`), and `FEATREL0003_DS0003_endpoints_cleaned.csv` (`3,273`).
2. **Competing-Risk Requirement Locked (`UD05`):** Both `DeepSurv`/Discrete NLL (cause-specific `E ∈ {0,1}`) and `DeepHit` competing-risk (`K ∈ {0,1,2}`) MUST run in parallel across Phase-2 evaluation, particularly at `t* = 120` months and in `LumA` subgroups.
