# Survival Endpoint, Censoring & Competing-Risks Specification (`STEP-015`, `UD05`)

- **TemplateID:** `T09` (`v1.0.0`)
- **Entity / Document:** `endpoint_spec` (`v1.0.0` — Candidate Freeze Pending **`G05`** Supervisor & Method Reviewer Sign-Off)
- **Date:** `2026-11-28`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Stage / Gate:** `S07 / STEP-015` -> Blocks **`UD05`** (`DEC0005`) & **`G05`** (`ASSESS0005`)
- **Governing Sections:** `CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md` §4.3, §6.2; `DEC0001` (`UD01`); `DEC0004` (`UD04`)
- **Sensitivity:** Safe aggregate specification (`0` patient IDs, `0` individual clinical rows)

---

## 1. Primary Discovery Cohort (`DS0001` `METABRIC`) Endpoint Tuples

All models on primary `DS0001` operate on strictly verified unique patients with complete multi-omics (`mRNA ∩ CNA`, `n = 1,980` pre-endpoint filter) under two harmonized target representations sharing exact time-to-event partitions:

### 1.1 Cause-Specific Single-Event `RFS` Tuple (`DeepSurv`, `Cox-PH`, `RSF`, `XGBoost-Cox`, `Discrete NLL`)
- **Time-to-Event $T_i > 0$:** `RFS_MONTHS` (`months` from primary diagnosis/surgery to first breast cancer relapse or last relapse-free contact).
- **Event Indicator $E_i \in \{0, 1\}$:**
  - $E_i = 1$ if `RFS_STATUS == "1:Recurred"`
  - $E_i = 0$ if `RFS_STATUS == "0:Not Recurred"` *(censors both alive patients and deaths without recorded relapse under standard cause-specific hazard semantics)*.
- **Target Interpretation:** **Cause-Specific Relapse Hazard** (`all non-relapse exits treated as right-censored`; see §1.2 for competing-risk correction per `OS §4.3` & `RISK03`).

### 1.2 Competing-Risk Dual-Event Tuple (`DeepHit` Dual-Event & Cumulative Incidence Sensitivity)
Because **`431` of `1,975` (`21.82%`)** multi-omics METABRIC patients died of other causes without recorded relapse, standard single-event KM/Cox overestimates cumulative relapse incidence (`OS §4.3`, `RISK03`). Define competing-risk code $K_i \in \{0, 1, 2\}$ over the same duration $T_i = \text{RFS\_MONTHS} > 0$:
- **$K_i = 1$ (Target Event — Relapse):** `RFS_STATUS == "1:Recurred"` (**`n = 800` [`40.51%`]**: `643` Died of Disease + `92` Living + `65` Died of Other Causes after relapse).
- **$K_i = 2$ (Competing Event — Death Without Relapse):** `RFS_STATUS == "0:Not Recurred"` **AND** `VITAL_STATUS == "Died of Other Causes"` (**`n = 431` [`21.82%`]**). *(Note: `0` patients in the `1,975` subset have `0:Not Recurred` + `Died of Disease`.)*
- **$K_i = 0$ (Right-Censored):** `RFS_STATUS == "0:Not Recurred"` **AND** `VITAL_STATUS == "Living"` (**`n = 744` [`37.67%`]**).

### 1.3 `DS0001` Boundary, `T <= 0`, Stage 4 & `T_RFS <= T_OS` Audit Ledger
Every row entering `1,980` (`clin ∩ mRNA ∩ CNA`) reconciles exactly (`1,980 = 1,975 + 5`):

| Category | Count | Exact Reason & Protocol Disposition |
|---|---:|---|
| **Retained Primary Multi-Omics Core** | **`1,975`** | Valid `RFS_STATUS`, `RFS_MONTHS > 0` (`min=0.10`, med=`102.07`, max=`351.00` mo), `100%` valid `VITAL_STATUS` & `OS_MONTHS > 0`. |
| **Excluded: Unknown Relapse Event (`NA`)** | `1` | `RFS_STATUS = NA` (`RFS_MONTHS=255`, `OS=1:DECEASED`, missing `VITAL_STATUS`). **Hard Excluded.** |
| **Excluded: Zero Follow-Up (`T=0, E=0`)** | `1` | `RFS_MONTHS=0`, `RFS_STATUS=0:Not Recurred`, `OS=0:LIVING`. **Hard Excluded** (zero observation time). |
| **Excluded Primary / Logged Sensitivity (`T=0, E=1`)** | `3` | `RFS_MONTHS=0`, `RFS_STATUS=1:Recurred`, `VITAL_STATUS=Died of Disease` (`OS_MONTHS = 52.47, 74.80, 16.70` mo). Excluded from strict $T > 0$ Cox/NLL likelihood (`Primary n = 1,975`); retained in optional **`Sensitivity_Epsilon_ZeroTime` (`T = 0.01` mo -> `n = 1,978`)** at `STEP-017`. |
| **Total Reconciled (`mRNA ∩ CNA`)** | **`1,980`** | `1,975 + 1 + 1 + 3 = 1,980`; **`T_RFS > T_OS` Count = `0`** across all `2,509` METABRIC patients. |

- **Additional Pre-Registered Sensitivity Subsets (`DS0001`):**
  1. `Sensitivity_ClinicalOnly_RFS` (`n = 2,376` valid clinical `RFS > 0` across `2,509`).
  2. `Sensitivity_NonMetastatic_Stage0to3` (`n = 1,965` inside `1,975` excluding `10` `TUMOR_STAGE == 4` baseline cases [all `10` relapsed], mirroring `DS0002 Option A`).

---

## 2. Evaluation Horizons & Censoring-Aware Binary Comparator Rules (`DEC0001`, `RF07`, `RF19`)

- **Fixed Clinical Horizons:** $t^* \in \{36, 60, 120\}$ months (`3`, `5`, and `10` years) capturing early aggressive (`<= 60` mo) vs. late luminal (`> 60` mo) relapse risk. *(Evaluation cutpoints/thresholds are NOT tuned in `STEP-015` — frozen solely from Train/Val in `STEP-024/031`.)*
- **Exact `DS0001` (`n = 1,975`) Partition at Each Horizon $t^*$:**

| Horizon $t^*$ | Relapse $\le t^*$ (`Y_h = 1`) | Competing Death $\le t^*$ | Alive Censored $< t^*$ | Event-Free $\ge t^*$ (`Y_h = 0`) | Sum (`= N`) |
|---|---:|---:|---:|---:|---:|
| **`36` months (3 yr)** | `356` (`18.0%`) | `37` | `39` (`2.0%`) | `1,543` (`78.1%`) | `1,975` |
| **`60` months (5 yr)** | `492` (`24.9%`) | `80` | `63` (`3.2%`) | `1,340` (`67.8%`) | `1,975` |
| **`120` months (10 yr)** | `673` (`34.1%`) | `210` | `260` (`13.2%`) | `832` (`42.1%`) | `1,975` |

- **Mandatory Protocol for Proposal Binary Baselines (`LR`, `RF`, `SVM`, `XGBoost` — `PROHIBIT` Naive All-Time Labels):**
  1. **Primary Binary Rule — IPCW-Weighted Evaluation at $t^* \in \{36, 60, 120\}$ mo:** Predict $P(T_i \le t^*, E_i=1 \mid X_i)$ and score across **all** patients via **Inverse Probability of Censoring Weighting (`IPCW`)** using Kaplan-Meier censoring survival $\hat{G}(t)$ fitted without test outcome leakage (`OS §4.3`).
  2. **Secondary Binary Sensitivity — Uncensored-$t^*$ Landmark Cohort:** Restrict binary fit/eval to patients known relapsed by $t^*$ (`1`) vs. known relapse-free at $t^*$ (`0`), excluding patients censored alive before $t^*$ (`39 / 63 / 260`) AND explicitly disclosing how early competing deaths (`37 / 80 / 210`) are handled (`competing_death_excluded_vs_0`).

---

## 3. External Validation Cohort Endpoint Mapping (`Option C` + `UD04`)

| External Cohort | Endpoint Tuple `(T, E)` | Retained Cohort & Sensitivity (`UD04 Option A`) | Pre-Registered External Horizons & Audit Limits |
|---|---|---|---|
| **`DS0002` (`TCGA-BRCA`)** | **`PFS`** (`PFS_MONTHS > 0`, `1:PROGRESSION`) primary external; **`DFS`** (`DFS_MONTHS > 0`, `1:Recurred/Progressed`) secondary; `OS`/`DSS` competing checks | **Primary (`Option A`):** **`n = 1,016`** (`126` `PFS` events, `55` non-PFS `OS` deaths; `n = 898` `DFS`, `81` events; excludes `37` [`21` Stage IV/M1, `12` Male, `6` Neoadjuvant=Yes]).<br>**Sensitivity (`Full`):** **`n = 1,053`** (`143` `PFS` events, `58` non-PFS `OS` deaths; `n = 916` `DFS`, `83` events). | **`36` & `60` months ONLY as confirmatory** (`394` & `215` progression-free at-risk at `36/60`m in `1,016`). **`120` mo is strictly exploratory/underpowered** (`only 33 at-risk`). Document `1` row w/ `PFS_MONTHS (9.041) > OS_MONTHS (8.909, 0:LIVING)` (`4`-day curation offset) in `STEP-017` QA. |
| **`DS0003` (`SCAN-B GSE96058`)** | **`OS` ONLY** (`T = overall survival days / 30.4375 > 0`, `E = overall survival event`). **ZERO `RFS/DFS/PFS` claims permitted.** | **Deduped Primary:** **`n = 3,273`** unique biological patients (`336` deaths [`10.27%`], `2,937` alive; excludes all **`136` `*repl` technical replicates** prior to evaluation). | **`36` & `60` months `OS` calibration ONLY** (`2,715` alive at `36`m [`184` deaths]; `1,171` alive at `60`m [`311` deaths]; `max = 81.28` mo -> **`0` at `120`m**). Direct testbed for **`P0033`** `METABRIC -> SCAN-B` calibration shift. |
