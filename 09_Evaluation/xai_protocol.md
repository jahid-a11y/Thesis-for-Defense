# Quantitative XAI Faithfulness, Stability & Biological Alignment Protocol (`STEP-024`, `UD15`)

- **Authority:** `OS §6.3`, `Blueprint STEP-024`, [research_questions.md](../02_Literature/research_questions.md) (`RQ2`, `RQ3`, `GAP0003`, `RISK05`)
- **Date:** `2026-11-28`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Anti-Leakage Rule:** Every SHAP background reference distribution MUST be drawn **exclusively from `SPLIT0001/train` (`n = 256` stratified by `E_RFS`)** — **NEVER** from `Val` or `Sealed Test`!

---

## 1. Attribution Methods by Model Family & Horizon Separation (`UD15`)

1. **Deep Multimodal & Unimodal Networks (`MC0009–MC0015`):**
   - **Time-Resolved `SurvSHAP(t)` & `GradientSHAP`:** Compute `GradientSHAP` (expected gradients w/ `n_samples = 50` noise/baseline draws against **`n = 256` Train stratified background**) for:
     - *Overall Cox log-hazard* $\hat{\eta}(x)$ (`DeepSurv` `MC0013`) and
     - ***Horizon-resolved* survival risk `1 - S_hat(t* | x)` at early ($t^* = 36, 60$ mo) vs late ($t^* = 120$ mo) trajectories** (`LogisticHazard` `MC0014` & `DeepHit` `MC0015`) — testing `RF19` / `RQ3` drivers separating early basal relapse from late luminal recurrence!
   - **Cross-Modal Attention & Gating Telemetry (`RQ2`):** Extract patient-level normalized attention weights $\mathbf{A}_{C \to M} \in \mathbb{R}^{12 \times 17}$ and $\mathbf{A}_{M \to C} \in \mathbb{R}^{17 \times 12}$ alongside gate activation $g_i \in (0, 1)^{d_{\text{model}}}$ (`compute Shannon entropy H(A) relative to uniform log(N_tokens)` to rule out attention collapse!).
   - **Aggregated Branch Attribution Share:** Sum $|\phi_j|$ across (`Clinical 12 vars`, `Struct Mol 9 vars`, `mRNA 4096 genes`, `CNA 4096 genes`) so modality balance can be audited fairly without letting `8,192` small gene weights visually hide `Clinical` drivers.
2. **Classical & Boosted Comparators:**
   - `TreeSHAP` (`Exact` / interventional with `Train` background) for `MC0004 (XGBoost-Cox)`, `MC0006 (RF)`, `MC0008 (XGB Bin)`.
   - `LinearSHAP / KernelSHAP` (`Train` background) for `MC0001–MC0002` — explicitly logging `P0034 Eq. 6` linear SHAP-vs-coefficient proportionality so tautological SHAP interpretation is flagged honestly.

---

## 2. Quantitative Faithfulness & Stability Gates (`STEP-036 / G13`)

Every `XAI####` evaluation report must compute ALL four quantitative audits **prior** to qualitative biological narrative:

| QA Check | Exact Quantitative Metric | Required Passing / Reporting Contract |
|---|---|---|
| **1. Cross-Seed Rank Stability (`UD15`, `RISK05`)** | Pairwise **`Spearman rho`**, **`Kendall tau`**, and **`Top-k Jaccard` ($k \in \{5, 10, 20\}$)** across all $\binom{5}{2} = 10$ seed pairs (`[42, 101, 202, 303, 404]`) | Report **BOTH**: *(a)* raw individual features AND *(b)* **clinically collinear grouped clusters** (`Tumor Burden/NPI = {NPI, NPI_CANONICAL, TUMOR_SIZE, LN_POS, GRADE}`, `Hormone/Subtype = {ER_STATUS, ER_IHC, PR_STATUS, CLAUDIN_SUBTYPE, THREEGENE}`, `mRNA`, `CNA`) per `RISK05` / `P0034` (`52.5%` instability lesson)! |
| **2. Deletion Faithfulness (`Comprehensiveness`)** | Mask Top-$k$ features ($k \in \{1, 3, 5, 10, 20\}$, categorical $\to$ `<MISSING>=0`, numeric $\to$ Train median `0` + flag `1`, omics latent/gene $\to$ `0`) and measure $\Delta C^{td}_{\text{drop}}(k)$ and $|\Delta \hat{r}|(k)$ | Ranked feature masking MUST produce **strictly larger performance/risk degradation** ($\text{AOPC}_{\text{del}}$) than `10` random-mask repeats and bottom-$k$ masking (paired Wilcoxon/bootstrap $p < 0.05$). |
| **3. Insertion Faithfulness (`Sufficiency`)** | Start from blank Train-baseline profile (`<MISSING>` / `0`) and sequentially insert **only** Top-$k$ attributed features ($k \in \{1, 3, 5, 10, 20\}$), measuring recovered $C^{td}(k)$ | Model recovery curve $\text{AOPC}_{\text{ins}}$ MUST significantly exceed random insertion order! |
| **4. Attention Collapse & `MNAR` Attribution Drift** | Normalized attention entropy $H(\mathbf{A}) / \log N_{\text{tok}}$, effective rank, & `Spearman rho` between clean vs `35% MNAR`-perturbed test attributions | Confirms cross-attention does not collapse to a single token or uniform noise (`OS §6.3.3`) and quantifies explanation stability under missingness (`P0022`). |

---

## 3. Oncology Alignment & Strict Scope Guardrails (`RQ3`)

- **Pre-Specified Oncology Driver Audit (`Literature Cross-Check`, `P0001–P0034`):**
  Verify directional concordance (`mean SHAP sign` across quartiles) of established markers: positive risk direction for higher `NPI` / `LN_POS` / `TUMOR_SIZE` / high `GRADE` / `IntClust 5 (HER2)` / `IntClust 10 (Basal)` / `IntClust 2`, protective early-horizon direction for `LumA` / `ER+`, and horizon divergence (`Basal/Her2` dominating `<=60`m early hazard vs `ER+/Luminal` persistent hazard beyond `60`m).
- **Zero Leakage & Zero Causality Claims (`OS §1.3, §6.3`):**
  1. Hard check confirming zero blacklisted columns (`RFS_*`, `OS_*`, `VITAL_STATUS`, `COHORT`) appear anywhere in attribution vectors.
  2. Every XAI summary explicitly labels attributions strictly as **predictive model associations**, never biological or therapeutic causality.
