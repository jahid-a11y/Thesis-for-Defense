# Pre-Registered Experiment Matrix, Hyperparameter Budgets & Multi-Seed Schedule (`STEP-024`, `UD12–UD16`)

- **Authority:** `OS §5.1, §5.3–5.4`, `Blueprint STEP-024`, [research_questions.md](../02_Literature/research_questions.md), [architecture_spec.md](../06_Models/architecture_spec.md), [baseline_plan.md](../06_Models/baseline_plan.md)
- **Date:** `2026-11-28`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Fixed Data & Compute Contract:** `REL0001` (`Train = 1,385 / Val = 295`, `G08 PASS`); primary training & tuning strictly on **Kaggle GPU** (`DEC0011 / UD11`); **zero `Sealed Test` evaluation prior to `STEP-031` (`G11` Freeze)**.
- **Status:** `Locked (UD12–UD16 Researcher Confirmed 2026-11-28; Supervisor & Reviewer Ratification Bundled at G09)`

---

## 1. Multi-Seed & Fair Validation Tuning Policy (`UD12`, `UD13`)

1. **Fixed Seed Schedule (`UD12`):**
   - Single-seed smoke / Optuna hyperparameter selection seed: `seed = 42` (`early_stopping_partition = "val"`, `patience = 20`, max `120` epochs on Kaggle GPU, selecting best `Val` Uno IPCW C-index / composite C-index - 0.5*IBS tie-breaker — **never** `Test`!).
   - Official multi-seed evaluation replicates (**`K = 5` fixed seeds**): **`[42, 101, 202, 303, 404]`** across every deep model (`Tier 3–5`) and randomized classical tree/gradient model (`RSF`, `XGBoost`, `RF`) to quantify model stochasticity alongside $B = 1,000$ test bootstrap CIs.
2. **Fair Validation Tuning Budget (`UD13`):**
   - Every comparator family receives an **identical Optuna `TPESampler(seed=42)` budget of `N_trials = 25`** evaluated strictly on **`SPLIT0001/train -> val`** (zero unequal hand-tuning of Tier 5 without matching classical/Tier-4 budgets!).
   - Classical survival search spaces cover exact capacity/regularization axes (`Coxnet`: `l1_ratio`, `alphas`, optional train-PCA `k in {64, 128, 256}`; `RSF`: `n_estimators in {200, 400}`, `min_samples_leaf`, `max_features`; `XGBoost-Cox`: `max_depth`, `learning_rate`, `subsample`, `colsample_bytree`, `reg_lambda`, `n_estimators`).
   - Deep network search spaces (`Tier 3–5`) cover matched shared ranges (`d_model in {32, 64, 128}`, `omics_dropout in [0.4, 0.7]`, `head_dropout in [0.2, 0.5]`, `weight_decay in [1e-3, 5e-2]`, `lr in [1e-4, 2e-3]`, `batch_size in {256, 512}` event-stratified).

---

## 2. Pre-Registered Controlled Experiment Matrix (`EXP0001–EXP0020`)

| ExpID | Target `RQ` | Tier & Candidate (`MC####`) | Comparison Factor Isolated | Tuning / Seeds (`UD12–UD13`) |
|---|---|---|---|---|
| **`EXP0001`** | `RQ1` | `T1` `MC0001` (`ClinicalOnly_CoxPH`) | Routine `12`-var clinical Cox-PH guard (`P0034` benchmark) | `25` Val grid/Optuna trials; deterministic fit |
| **`EXP0002`** | `RQ1` | `T1` `MC0002` (`ElasticNet_CoxPH`) | Regularized linear multimodal baseline (`P0019` `BEN-Cox` guard) | `25` Val Optuna trials (`PCA/full`); deterministic |
| **`EXP0003`** | `RQ1` | `T1` `MC0003` (`RandomSurvivalForest`) | Non-linear tree survival baseline (`P0018/P0022/P0032` guard) | `25` Val Optuna trials + `K=5` seeds |
| **`EXP0004`** | `RQ1` | `T1` `MC0004` (`XGBoost_Cox`) | Boosted survival tree baseline + train Breslow | `25` Val Optuna trials + `K=5` seeds |
| **`EXP0005`** | `RQ1` (`DEC0001`) | `T2` `MC0005–MC0008` (`IPCW LR/RF/SVM/XGB`) | Proposal Form binary comparators at $t^* \in \{36, 60, 120\}$m (`IPCW`-clean) | `25` Val trials per family (`SVM` CPU/Kaggle Linux) |
| **`EXP0006`** | `RQ1` | `T3` `MC0009` (`ClinicalOnly DeepSurv + LogHaz`) | Deep clinical unimodal ceiling (`Mod A` `12` tokens only) | `25` Val trials + `K=5` seeds (`loss` in `{Cox, LH}`) |
| **`EXP0007`** | `RQ1` | `T3` `MC0010` (`MolecularOnly DeepSurv + LogHaz`) | Deep molecular unimodal ceiling (`Mod B` `17` tokens only) | `25` Val trials + `K=5` seeds |
| **`EXP0008`** | `RQ2` | `T4` `MC0011` (`EarlyConcat_DNN`) | **Control 1:** Direct feature concat fusion (`no CrossAttn/Gate`) | `25` Val trials + `K=5` seeds |
| **`EXP0009`** | `RQ2` | `T4` `MC0012` (`LateFusion_DNN`) | **Control 2:** Isolated dual encoders fused strictly at logit/hazard | `25` Val trials + `K=5` seeds |
| **`EXP0010`** | `RQ1, RQ2, RQ3` | `T5` `MC0013` (`CrossAttnGate_DeepSurv`) | **Proposed Primary Cox:** Bidirectional Cross-Attn + Gate + train Breslow | `25` Val trials + `K=5` seeds |
| **`EXP0011`** | `RQ1, RQ2, RQ3` | `T5` `MC0014` (`CrossAttnGate_LogisticHazard`) | **Proposed Calibrated Non-PH:** Discrete proper NLL ($M=20, \alpha=0$) | `25` Val trials + `K=5` seeds |
| **`EXP0012`** | `RQ1` (`DEC0005`) | `T5` `MC0015` (`CrossAttnGate_DeepHit_CR`) | Discrete single-risk `K=1` & **competing-risk `K=2` (`431` other deaths)** ($\alpha \in \{0, 0.1, 0.2\}$) | `25` Val trials + `K=5` seeds |
| **`EXP0013`** | `RQ2` | `T5` Tokenizer Ablation (`PLR` vs `Linear+SiLU`) | Continuous tokenizer choice (`UD08` Option A vs Option B) on winning `T5` loss | Fixed best `T5` hparams + `K=5` seeds |
| **`EXP0014`** | `RQ2` | `T5` Fusion/Mask Ablation (`-1e9` vs `LearnMissToken`, Gate vs NoGate) | Isolates sigmoid gate & missing-block token contributions (`P0023/P0025/P0027`) | Fixed best `T5` hparams + `K=5` seeds |
| **`EXP0015`** | `RQ1, RQ2` (`UD06`) | Preprocessing Ablation (`PP0002`: `iterative_ridge`, `knn`, `quantile`, `top_k in {1024,2048,4096}`) | Impact of train-fitted imputation, scaling & omics gene budget (`STEP-030`) | Matched hparams + `K=5` seeds on `T1` & `T5` |
| **`EXP0016`** | `UD04` | Adjuvant/Surgical Treatment Sensitivity (`REL0001_TxSens`) | Effect of adding `CHEMO/HORMONE/RT/SURGERY` (`+4` cols, post-baseline confound check) | Winning `T1` & `T5` + `K=5` seeds |
| **`EXP0017`** | `UD05` | Endpoint Boundary Sensitivity (`T=0 eps=0.01` `n=1978`, `Stage 0–3` `n=1965`) | Sensitivity to `3` zero-duration relapses & `10` Stage IV records | Evaluate frozen `T5` & `T1` |
| **`EXP0018`** | `RQ2, RQ3` (`UD16`) | Missingness & Block-Dropout Stress (`MCAR/MAR/MNAR` `17.5/35/52.5%` + `mRNA=0`/`CNA=0`) | Native missing tokens vs train-fitted `MICE/kNN` imputation resilience (`GAP0005`) | `Val` dev + locked `Test` post-`G11` |
| **`EXP0019`** | `RQ3` (`UD15`) | Quantitative XAI & Attention QA (`GradientSHAP`, `SurvSHAP(t)`, `Deletion/Insertion`) | Faithfulness vs random, $K=5$ rank stability, early `<=60`m vs late `>60`m drivers | Run on frozen `MODEL####` (`STEP-036`) |
| **`EXP0020`** | `UD16` (`Opt C`) | External Validation & Domain Shift Calibration (`DS0002 TCGA n=1016` & `DS0003 SCAN-B OS n=3273`) | Zero-refit transfer & post-shift recalibration (`P0033` / `P0034` external guard) | Frozen `REL0002_ExtTransfer` (`G11+`) |

---

## 3. Immutable `T14` Config Validation Rule (`STEP-024`)

Before any `EXP####` launches (`STEP-027+`), [validate_config.py](../src/relapse_net/configs/validate_config.py) must pass with zero `null` required keys, explicit `early_stopping_partition == "val"`, and valid `REL####`/`FEATREL####` SHA-256 lineage (rejecting [T14_config.yaml](../14_Templates_Prompts/T14_config.yaml) cleanly by design).
