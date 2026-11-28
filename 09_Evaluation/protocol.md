# Master Quantitative Survival, Calibration, Binary & Statistical Evaluation Protocol (`STEP-024`, `UD14`, `UD16`)

- **Authority:** `OS §7.1–7.5`, `Blueprint STEP-024`, [research_questions.md](../02_Literature/research_questions.md), `DEC0001` (`UD01`), `DEC0005` (`UD05`)
- **Date:** `2026-11-28`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Freeze Rule (`OS §7.1`):** Locked **prior to training** (`UD14/UD16`, `G09`); selected `MODEL####`s, risk cutpoints, & thresholds freeze permanently at **`STEP-031` (`G11`)** before touching `Sealed Test`.

---

## 1. Unified Sign Convention, Baseline Hazard & Horizon Grid (`UD14`)

1. **Risk Score Convention (`Zero Sign-Inversion Guarantee`):**
   Every model outputs `(risk_score, surv_probs)` where **higher `risk_score` $\hat{r}_i$ strictly indicates higher hazard / earlier relapse** (`lifelines.utils.concordance_index(T, -risk_score, E)` and `sksurv.metrics.concordance_index_censored(E.bool(), T, +risk_score)`). Unit tests (`STEP-025`) verify identical concordance on synthetic monotonic risk fixtures!
2. **Primary Evaluation Horizons (`DEC0005`):** $t^* \in \{36, 60, 120\}$ months (`3`-, `5`-, and `10`-year RFS).
3. **Train-Fitted Censoring Distribution $\hat{G}(t)$:** For `Uno's IPCW C`, `IPCW Brier(t)`, `IPCW IBS`, and `IPCW AUC(t)`, estimate censoring survival $\hat{G}(t)$ using Kaplan-Meier on **`SPLIT0001/train`** (`reversed event indicator 1 - E_i`) capped strictly at $t_{\max}$ (`max train/eval horizon with >= 10% at-risk`, guarded away from $\hat{G}(t) < 0.05$) — **never** fit $\hat{G}(t)$ using `Test` outcomes during validation!

---

## 2. Mandatory Evaluation Suite (`OS §7.2` — Never Selective!)

Every `EVAL####` report on locked `Test` (`n = 295`, `119` relapse events) MUST report **all** categories below:

| Category | Exact Metrics | Mathematical & Implementation Contract |
|---|---|---|
| **1. Survival Discrimination** | `Harrell's C-index`, **`Uno's IPCW C-index`**, **`Antolini time-dependent C^td`**, `AUC(36m)`, `AUC(60m)`, `AUC(120m)` | Handles non-proportional hazards (`C^td` for discrete heads, `P0018`); Uno's C weights pairs by $\hat{G}(T_i)^{-2}$ (`tau = 120`m); `cumulative_dynamic_auc` from `sksurv` |
| **2. Calibration & Overall Accuracy** | **`IPCW IBS`** ($[1, 120]$m & $[1, T_{\max}]$), `Brier(36/60/120m)`, **`Brier Skill Score BSS(t)` vs KM null**, **`Calibration Slope`**, **`O:E` ratio**, **`D-calibration`** ($\chi^2$ `10`-bin deciles), **`DCA`** (censoring-aware net benefit at `36/60/120`m) | Guards directly against `DeepHit` Brier degradation (`P0018`) & `DeepSurv` slope overconfidence (`P0019`, healthy target slope $\approx [0.85, 1.15]$); checks clinically meaningful `DCA` net benefit over *Treat-All / Treat-None / Clinical Cox* |
| **3. Risk Stratification** | Kaplan-Meier curves (`Low / Intermediate / High`), Log-rank $p$-value, Cox Hazard Ratio (`HR`, 95% CI), Schoenfeld PH check | **Tertile cutpoints frozen strictly on `Train` predictions** (never `Test` tertiles!) before `G11`; quantifies early (`<=60`m) vs late (`>60`m) separation |
| **4. Proposal Harmonized Binary (`DEC0001`)** | `Accuracy`, `Precision`, `Recall`, `F1`, `ROC-AUC`, `PR-AUC`, exact `TP/FP/FN/TN` at $36, 60, 120$m | Binary labels $Y_i(t^*) = \mathbb{I}(T_i \le t^*, E_i=1)$ weighted cleanly via IPCW on uncensored/event subjects (with explicit censored-$<t^*$ exclusion table!); threshold $\tau_{\text{bin}}$ selected strictly via `Val` Youden's $J$ |
| **5. Modality Dominance (`RQ2`)** | Gate $g$ summary (mean, SD, entropy), branch gradient ratio $\|\nabla_C\|/\|\nabla_M\|$, representation CKA, Shapley modality attribution share | Directly proves/disproves whether `CrossAttn + Gate` balances `12` Clinical vs `17` Molecular tokens better than `EarlyConcat` (`EXP0008`) & `LateFusion` (`EXP0009`) |
| **6. Competing Risks (`DEC0005`, `MC0015`)** | Cause-specific `C^td`, cause-specific `Brier_k(t)` & `Aalen-Johansen` vs predicted CIF $\hat{F}_{k=1}(t)$ (`Relapse`) & $\hat{F}_{k=2}(t)$ (`431` Non-Relapse Deaths) | Checks whether ignoring `K=2` competing mortality biases cumulative 10-year relapse calibration |
| **7. Compute Telemetry** | Parameter count, Kaggle GPU training time, checkpoint size, single-patient & batch inference latency (ms), peak VRAM/RAM | Hardware context logged explicitly (`Kaggle GPU` vs `.venv_model/` CPU) |

---

## 3. Dual Uncertainty Quantification & Paired Statistical Tests (`UD14`)

1. **Two Levels of Uncertainty:**
   - **Seed Stochasticity:** Mean $\pm$ SD (and median/IQR) across all **`K = 5` pre-registered seeds** (`[42, 101, 202, 303, 404]`).
   - **Test-Sample Uncertainty:** **`B = 1,000` stratified bootstrap resamples** of locked `Test` (`n = 295`, stratified by $E_{\text{RFS}} \in \{0, 1\}$ so each bootstrap resample preserves exact `119/176` event proportion!) yielding 95% percentile confidence intervals for every headline metric.
2. **Pre-Planned Paired Significance Comparisons (against `T5` primary model):**
   - Paired differences $\Delta \text{Uno C}$, $\Delta C^{td}$, and $\Delta \text{IBS}$ on identical `B = 1,000` test bootstrap resamples against the `7` core comparators:
     `MC0001 (Clin Cox)`, `MC0002 (ElasticNet Cox)`, `MC0003 (RSF)`, `MC0004 (XGBoost-Cox)`, `MC0009 (Clin Deep)`, `MC0011 (Early Concat)`, `MC0012 (Late Fusion)`.
   - Apply **Holm-Bonferroni adjusted $p$-values** across those $7$ planned tests ($\alpha = 0.05$), plus **DeLong test** on uncensored $36/60/120$-mo ROC-AUCs.
   - **Scientific Parsimony Rule:** If no adjusted comparison reaches $p < 0.05$ or `Clinical Cox` / `ElasticNet Cox` / `RSF` matches `T5`, report that null/parsimony result honestly without post-hoc Test re-tuning (`OS §7.4` development-exposure safeguard).

---

## 4. Subgroup, Stress-Test & External Transfer Scope (`UD16`)

1. **Mandatory Clinical/Molecular Subgroups (`Test`, descriptive 95% CIs):**
   - `CLAUDIN_SUBTYPE` (`LumA`, `LumB`, `Her2`, `Basal`, `claudin-low`), `ER_STATUS` (`Positive` vs `Negative`), `TUMOR_STAGE` (`I/II` vs `III`), `AGE_AT_DIAGNOSIS` (`<= 50` vs `> 50`), and missingness burden (`0` missing fields vs `>= 1` missing fields).
2. **Missingness & Block-Dropout Stress Suite (`GAP0005`):**
   - Controlled clinical corruption at `17.5%`, `35.0%`, and `52.5%` under `MCAR`, `MAR`, and `MNAR` (masking high-risk/`TUMOR_STAGE`/`LN` tails) + full-omics block dropout (`mrna_block_mask = 0` or `cna_block_mask = 0`), comparing native tokens/masks vs train-fitted `MICE`/`kNN` on `Delta C^td` and `Delta IBS`.
3. **External Cohort Transfer Scope (`Option C`, `DEC0002/DEC0005`):**
   - Harmonized shared-gene transfer (`18,136/18,725/18,505` shared panel `REL0002_ExtTransfer`) testing zero-refit generalization on **`DS0002 TCGA-BRCA Option A`** (`n = 1,016`, `PFS` at `36/60`m only) and **`DS0003 SCAN-B`** (`n = 3,273`, `OS` at `36/60`m only), auditing `P0033`-style post-shift slope/baseline recalibration transparently.
