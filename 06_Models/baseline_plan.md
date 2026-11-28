# Tier 1–5 Baseline, Parity & Ablation Plan (`STEP-022`, `UD08–UD13`)

- **Authority:** `OS §5.1`, `OS §5.4`, `research_questions.md` (`RQ1–RQ3`), `DEC0001` (`UD01`), `DEC0005` (`UD05`)
- **Date:** `2026-11-28`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Status:** `Locked (UD08–UD10 Researcher Confirmed 2026-11-28; Supervisor Ratification at G09)`
- **Fixed Data Contract:** Strictly identical `REL0001` splits (`Train = 1,385 / Val = 295 / Sealed Test = 295`, `G08 PASS`); zero `Test` touching before `G11` freeze.

---

## 1. Purpose of the Five-Tier Ladder (`GAP0001`, `GAP0006`, `GAP0008`, `DEC0001`)

Literature audits (`P0008, P0018, P0019, P0022, P0027, P0034`) proved two critical facts: **(a)** clean METABRIC discrimination resides around `C ≈ 0.58–0.70` (not leaked `0.84–0.99`), and **(b)** clinical-only Cox (`P0034 C=0.673`) and regularized classical survival (`BEN-Cox/RSF 0.684–0.701`, `P0019`) frequently match poorly-regularized deep networks. Therefore, **no single comparison suffices**—each Tier isolates one exact causal claim in `RQ1–RQ3`:

| Tier | Candidates (`candidates.csv`) | Scientific Hypothesis Isolated | Fair Parity Requirement |
|---|---|---|---|
| **Tier 1: Classical Survival (`P0018, P0019, P0034` Guards)** | `MC0001` (`Clinical Cox`), `MC0002` (`ElasticNet Coxnet`), `MC0003` (`RSF`), `MC0004` (`XGBoost-Cox`) | Does multimodal deep survival genuinely improve over regularized linear/tree clinical & genomic baselines (`RQ1` $H_0$ vs $H_1$)? | Equal `Val`-only tuning budget (`N_trials` matched); high-dim omics (`8,192` features) allowed optional train-only PCA/MAD tuning inside hyperparameter grid for `MC0002/MC0003` parity |
| **Tier 2: Proposal Binary Reconciliation (`DEC0001`, `RF07`)** | `MC0005` (`IPCW LR`), `MC0006` (`IPCW RF`), `MC0007` (`IPCW SVM`), `MC0008` (`IPCW XGB`) | Satisfies Proposal Form benchmark promise (`LR, RF, SVM, XGBoost`) **without censoring bias** at fixed horizons $t^* \in \{36, 60, 120\}$m (`O5`) | Evaluated strictly with IPCW censoring weights + matched uncensored-$t^*$ subcohort disclosure; never mixed naively with full survival C-index |
| **Tier 3: Unimodal Deep Encoders** | `MC0009` (`Clinical-Only`), `MC0010` (`Molecular-Only`) | Quantifies incremental prognostic gain of Modality B over Modality A alone (and vice versa) inside identical DL optimization (`RQ1`) | Uses **exact** `MC0013` clinical tokenizer / molecular bottleneck widths, dropout range, AdamW optimizer, and seed schedule |
| **Tier 4: Naive Multimodal Fusion Controls** | `MC0011` (`Early Concat DNN`), `MC0012` (`Late Fusion DNN`) | **Mechanistic proof for `RQ2`:** differs from Tier 5 **only** in fusion architecture (`concat` vs `score avg` vs `cross-attn + gate`) | Exact same unimodal encoders, losses (`DeepSurv` & `LogisticHazard`), batch size, seeds, and `N_trials` budget |
| **Tier 5: Proposed Cross-Attention + Gated Survival** | `MC0013` (`DeepSurv`), `MC0014` (`LogisticHazard`), `MC0015` (`DeepHit K=1 & K=2`) | Tests full proposed contribution (`O2–O4`, `RQ1–RQ3`): balanced token parity (`12 : 17`), cross-attn maps, gate dominance control, calibration, & competing-risk CIF (`K=2`) | Tuned exclusively on `Val` (`N_trials` matched to Tiers 1–4); `K >= 5` random seeds locked before Test freeze (`G11`) |

---

## 2. Sensitivity & Robustness Arms Pre-Registered for `S11` (`STEP-028` & `STEP-030`)

1. **Adjuvant/Surgical Treatment Confounding Sensitivity (`UD04` / `DEC0004`):**
   - Primary `REL0001` excludes `CHEMOTHERAPY`, `HORMONE_THERAPY`, `RADIO_THERAPY`, `BREAST_SURGERY`.
   - Sensitivity arm (`REL0001_TxSens`) adds the `4` variables via `allow_treatment_sensitivity=True` **strictly as an explicitly labeled secondary sensitivity experiment** (comparing $\Delta C$ & treatment-confounded SHAP shifts).
2. **`T_RFS == 0` Epsilon & `Stage 4` Sensitivity (`UD05` / `DEC0005`):**
   - Re-evaluate locked `MC0013/MC0014` on `epsilon=0.01` (`n=1,978`) and `Stage 0–3 only` (`n=1,965`) sensitivity checks.
3. **`MCAR / MAR / MNAR` & Whole-Omics Block Dropout (`GAP0005`, `UD06`, `UD16`):**
   - Benchmark native missingness tokens/masks (`<MISSING>=0`, `is_missing_*`, `-1e9` missing-omics attention mask) vs train-fitted `iterative_ridge` (`MICE`) and `kNN` (`PP0002` / `STEP-030`) under `17.5% / 35% / 52.5%` clinical corruption and single-block (`mRNA=0` or `CNA=0`) dropout.
4. **External Validation Transfer (`FEATREL0002 TCGA Option A n=1,016` & `FEATREL0003 SCAN-B OS n=3,273`):**
   - Shared-gene intersection pipeline (`18,136` `DS0001` / `18,725` `DS0002` / `18,505` `DS0003`) prepared as **`REL0002_ExternalTransfer`** in `S11` if `UD16` includes external cohort validation, auditing `P0033`-style post-shift recalibration (`SCAN-B` `OS` vs `METABRIC`).

---

## 3. Fair Comparison Invariants (`OS §5.4`, Blocking `STEP-024` / `G09`)

1. **Equal Validation Tuning Budget (`UD12`/`UD13`):** Every model family (`Coxnet`, `RSF`, `XGBoost`, `EarlyConcat`, `LateFusion`, `CrossAttnGate`) receives the identical pre-declared Optuna/grid trial budget on `SPLIT0001/train -> val` (`K >= 5` seeds on deep models; zero Test evaluation during tuning!).
2. **Identical Horizon & Calibration Reporting:** Every Tier 1, 3, 4, 5 model outputs `(r_hat, S_hat(t))` evaluated by identical `lifelines`/`sksurv`/custom evaluators on `Harrell C`, `Uno IPCW C`, `C^td`, `IPCW IBS`, `Brier(t)` & `AUC(t)` at `36/60/120`m, `calibration slope`, `O:E`, and `DCA`.
3. **Null-Result Publishing Commitment (`GAP0008`):** If `MC0001` (`Clinical Cox`), `MC0002` (`ElasticNet Cox`), `MC0003` (`RSF`), or `MC0012` (`LateFusion`) equals or outperforms `MC0013/MC0014` within paired bootstrap 95% CI (Holm-adjusted $p \ge 0.05$), publish the honest parsimony/calibration finding rather than tuning against `Sealed Test`.
