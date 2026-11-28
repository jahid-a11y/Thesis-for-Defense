# Dual-Branch Cross-Attention & Gated Survival Architecture Specification (`STEP-022`, `UD08–UD10`)

- **TemplateID / Authority:** `OS §5.1–5.2`, `Blueprint STEP-022`, `research_questions.md` (`RQ1–RQ3`), `PP0001.yaml` / `REL0001` (`G08 PASS`)
- **Date:** `2026-11-28`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Status:** `Locked (UD08–UD10 Researcher Confirmed 2026-11-28; Supervisor Ratification Bundled at G09)`

---

## 1. Software Stack Decision Basis (`UD10`)

Before specifying model modules, `UD10` reconciles the `Proposal Approval Form.pdf` (p. 4: `TensorFlow / Keras`) against the survival, cross-attention, and XAI demands of `Title Defense Evaluation Report.pdf` (`RF10–RF14`) and `OS §5`:

| Criterion | **Option A (Recommended): `PyTorch + pycox + scikit-survival + lifelines + xgboost + shap`** | **Option B: `TensorFlow / Keras + scikit-learn`** |
|---|---|---|
| **Survival Losses (`DeepSurv`, `LogisticHazard`, `DeepHit CR`)** | Native in `pycox` (`Kvamme et al., JMLR 2019` — same library used by clean Tier A `P0008, P0018`), with built-in train-only **Breslow** baseline hazard & `LogisticHazard` NLL calibration | No official `pycox` / `CoxTime` / `LogisticHazard` / `DeepHit` competing-risk suite; requires error-prone manual TF graph risk-set implementations |
| **Cross-Attention & Modality Hooks (`RQ2`)** | Clean `nn.MultiheadAttention` hooks returning per-head $\mathbf{A}_{C \to M}, \mathbf{A}_{M \to C}$, sigmoid gate $g$, key-padding masks (`-1e9` for missing blocks), & branch gradient-norm telemetry | Possible via custom `keras.layers.MultiHeadAttention`, but lacks ecosystem alignment with `pycox` discretization & `GradientExplainer`/`SurvSHAP(t)` |
| **Classical Survival Benchmarks (`T1–T2`)** | Unified Python workflow combining `lifelines` (`CoxPH`), `scikit-survival` (`Coxnet`, `RSF`), `xgboost` (`survival:cox`), & `scikit-learn` (`IPCW` `LR/RF/SVM`) | Compatible with `scikit-learn`/`sksurv` separately, splits model evaluation pipelines across two DL frameworks |
| **Hardware & Python Version (`Local Env Audit`)** | Observed local host uses `Python 3.14.8` CPU-only (no NVIDIA GPU); `environment/model/` in `STEP-023` will isolate `Python 3.11/3.12` + `PyTorch` (`Colab T4/L4 GPU` or deterministic local CPU via `UD11`) | TensorFlow `>=2.11` dropped native Windows GPU support; no advantage locally or in Colab |

> **Compatibility with `REL0001` (`G08 PASS`):** Every model in [candidates.csv](./candidates.csv) consumes exact frozen `REL0001` `.npz` arrays directly (`05_Preprocessing/processed/REL0001/`). No re-preprocessing (`PP0002`) is required to launch `STEP-023`–`STEP-026`. *(Quantile-transformed `PP0002` / `iterative_ridge` remain clean `STEP-030` ablations.)*

---

## 2. Exact `REL0001` Input Tensor Mapping & Anti-Dominance Branch Partition

`REL0001` (`Train = 1,385`, `Val = 295`, `Sealed Test = 295`) provides identical split tensors with strict modality isolation enforced by `assert_valid_predictor_partition` (`G05` / `G08`):

### 2.1 `Modality A`: Clinical Tabular Branch ($N_C = 12$ Interpretable Tokens)
1. **Clinical Numeric + Missingness Flags (`5` columns from `numeric_matrix[:, 0:5]` + `missing_flags[:, 0:5]`):**
   - `0`: `AGE_AT_DIAGNOSIS` (`standard`) + `is_missing_AGE_AT_DIAGNOSIS`
   - `1`: `TUMOR_SIZE` (`log1p -> standard`) + `is_missing_TUMOR_SIZE`
   - `2`: `LYMPH_NODES_EXAMINED_POSITIVE` (`log1p -> standard`) + `is_missing_LYMPH_NODES_EXAMINED_POSITIVE`
   - `3`: `NPI` (`standard`) + `is_missing_NPI`
   - `4`: `NPI_CANONICAL` (`standard`) + `is_missing_NPI_CANONICAL`
   - **Per-Feature Continuous Tokenizer (`UD08`):** For feature $j \in \{0,\dots,4\}$, input $v_j = [x_j^{\text{scaled}}, m_j] \in \mathbb{R}^2$:
     - **Recommended Option A (`Periodic-Linear-Residual`, `PLR`):**Concatenate raw $[x_j^{\text{scaled}}, m_j]$ with trainable/fixed-scale Fourier frequencies $[\sin(2\pi f_{j,k} x_j^{\text{scaled}}), \cos(2\pi f_{j,k} x_j^{\text{scaled}})]_{k=1}^{F}$ ($F=8 \implies 18$-dim), project linearly $W_j^{(C)} \in \mathbb{R}^{18 \times d_{\text{model}}}$, add residual $W_{\text{res}, j} v_j$, apply `SiLU` + `LayerNorm`, producing token $h_j^{(C)} \in \mathbb{R}^{d_{\text{model}}}$.
     - **Option B (`Linear + Missingness + SiLU`):** $h_j^{(C)} = \text{LayerNorm}(W_j^{(1)} v_j + W_j^{(2)} \text{SiLU}(W_j^{(1)} v_j)) \in \mathbb{R}^{d_{\text{model}}}$ (simpler, fewer parameters for $N_{\text{train}}=1,385$; zero-periodicity risk — tested as ablation in `UD08`/`STEP-028`!).
2. **Clinical Categorical Entity Embeddings (`7` columns from `categorical_ids[:, 0:7]`):**
   - `GRADE (V=5)`, `TUMOR_STAGE (V=7)`, `CELLULARITY (V=5)`, `INFERRED_MENOPAUSAL_STATE (V=4)`, `LATERALITY (V=4)`, `HISTOLOGICAL_SUBTYPE (V=9)`, `ONCOTREE_CODE (V=8)`.
   - Each uses `nn.Embedding(V_c, d_model)` (`id=0` = `<MISSING>`, `id=1` = `<UNK>` — never dropped!) + learned field positional embedding $e_c \in \mathbb{R}^{d_{\text{model}}}$.
3. **Assembled Clinical Sequence:** $\mathbf{H}_C^{(0)} \in \mathbb{R}^{B \times 12 \times d_{\text{model}}}$. *(Why per-feature tokens? Attention matrix columns keep 1-to-1 clinical names [`Age`, `Size`, `LN_pos`, `NPI`, `NPI_can`, `Grade`, `Stage`, `Cellularity`, ...] for `RQ3`!)*

### 2.2 `Modality B`: Structured Biomarkers + High-Dim Multi-Omics ($N_M = 17$ Tokens)
1. **Structured Molecular Markers (`9` semantic tokens):**
   - Continuous (`1`): `TMB_NONSYNONYMOUS` (`numeric_matrix[:, 5:6]` + `missing_flags[:, 5:6]`) tokenized identically to clinical continuous features $\to (B, 1, d_{\text{model}})$.
   - Categoricals (`8` from `categorical_ids[:, 7:15]`): `ER_STATUS (4)`, `ER_IHC (4)`, `PR_STATUS (4)`, `HER2_STATUS (4)`, `HER2_SNP6 (5)`, `THREEGENE (6)`, `CLAUDIN_SUBTYPE (9)`, `INTCLUST (13)` $\to (B, 8, d_{\text{model}})$.
2. **Omics Bottleneck Encoders (`mRNA 4,096` + `CNA 4,096` $\to K_{\text{rna}} + K_{\text{cna}} = 8$ semantic latent tokens):**
   - **Preventing `8192 : 12` Collapse (`GAP0001`):** Rather than passing 8,192 raw gene dimensions directly into attention or concatenating unscaled MLPs, compress each high-dim block via an aggressively regularized bottleneck ($H_{\text{om}} = 256$, `Dropout(p_omics)` with $p_{\text{omics}} \in [0.4, 0.6]$, `LayerNorm`, `SiLU`, weight decay $\ge 10^{-3}$):
     $$\mathbf{Z}_{\text{rna}} = \text{Reshape}_{K_{\text{rna}} \times d_{\text{model}}}\!\left(\text{Linear}_{H_{\text{om}} \to K_{\text{rna}} d_{\text{model}}}\!\left(\text{Drop}(\text{SiLU}(\text{LN}(W_{\text{rna}}\,\text{Drop}(x_{\text{rna}}))))\right)\right) + e_{\text{rna}}$$
     $$\mathbf{Z}_{\text{cna}} = \text{Reshape}_{K_{\text{cna}} \times d_{\text{model}}}\!\left(\text{Linear}_{H_{\text{om}} \to K_{\text{cna}} d_{\text{model}}}\!\left(\text{Drop}(\text{SiLU}(\text{LN}(W_{\text{cna}}\,\text{Drop}(x_{\text{cna}}))))\right)\right) + e_{\text{cna}}$$
     with default $K_{\text{rna}} = K_{\text{cna}} = 4$, $d_{\text{model}} = 64$.
   - **Missing-Modality Block Handling (`GAP0005`, `P0023`/`P0025`/`P0027`):** Given `mrna_block_mask` $m_{\text{rna}} \in \{0, 1\}$ and `cna_block_mask` $m_{\text{cna}} \in \{0, 1\}$:
     - When $m_{\text{block}} = 0$, key-padding mask adds $-\infty$ (`-1e9`) inside cross-attention logits *or* substitutes a learnable missing-block embedding $e_{\text{miss-om}} \in \mathbb{R}^{K_{\text{om}} \times d_{\text{model}}}$.
3. **Assembled Molecular Sequence:** $\mathbf{H}_M^{(0)} \in \mathbb{R}^{B \times 17 \times d_{\text{model}}}$.
   - **Modality Token Parity Check:** $N_M : N_C = 17 : 12$ ($1.42:1$), curing raw $8192 : 21$ ($390:1$) parameter drowning at the fusion interface!

---

## 3. Intra-Modal Contextualization, Bidirectional Cross-Attention & Modality Gate (`UD08`)

1. **Optional Single-Layer Intra-Branch Self-Attention ($L_{\text{intra}} \in \{0, 1\}$, tuned on `Val`):**
   $$\tilde{\mathbf{H}}_C = \text{LN}(\mathbf{H}_C^{(0)} + \text{MHA}_{\text{self}}(\mathbf{H}_C^{(0)})), \qquad \tilde{\mathbf{H}}_M = \text{LN}(\mathbf{H}_M^{(0)} + \text{MHA}_{\text{self}}(\mathbf{H}_M^{(0)}))$$
2. **Bidirectional Multi-Head Cross-Modal Attention ($H = 4$ heads, $d_h = d_{\text{model}}/H = 16$):**
   - *Clinical Queries Molecular ($C \leftarrow M$):*
     $$Q_C = \tilde{\mathbf{H}}_C W_Q^C,\quad K_M = \tilde{\mathbf{H}}_M W_K^M,\quad V_M = \tilde{\mathbf{H}}_M W_V^M$$
     $$\mathbf{A}_{C \to M}^{(h)} = \text{softmax}\!\left(\frac{Q_C^{(h)} (K_M^{(h)})^\top}{\sqrt{d_h}} + \mathcal{M}_M\right) \in \mathbb{R}^{B \times 12 \times 17}$$
     $$\mathbf{Z}_{C \to M} = \text{LN}\!\left(\tilde{\mathbf{H}}_C + \text{Drop}(\text{AttnOut}_{C \to M})\right) \in \mathbb{R}^{B \times 12 \times d_{\text{model}}}$$
   - *Molecular Queries Clinical ($M \leftarrow C$):*
     $$\mathbf{A}_{M \to C}^{(h)} = \text{softmax}\!\left(\frac{Q_M^{(h)} (K_C^{(h)})^\top}{\sqrt{d_h}} + \mathcal{M}_C\right) \in \mathbb{R}^{B \times 17 \times 12}$$
     $$\mathbf{Z}_{M \to C} = \text{LN}\!\left(\tilde{\mathbf{H}}_M + \text{Drop}(\text{AttnOut}_{M \to C})\right) \in \mathbb{R}^{B \times 17 \times d_{\text{model}}}$$
   - Plus residual position-wise Feed-Forward Network (`FFN`: $d_{\text{model}} \to 2 d_{\text{model}} \to d_{\text{model}}$, `SiLU`, `Dropout`) with `Pre-LN` / `Post-LN`.
3. **Attention Pooling & Learnable Sigmoid Modality Gate ($g$):**
   - Pool token sequences to summary vectors $z_{C \to M} \in \mathbb{R}^{B \times d_{\text{model}}}$ and $z_{M \to C} \in \mathbb{R}^{B \times d_{\text{model}}}$ via learned softmax pooling weights $\alpha_C \in \Delta^{11}, \alpha_M \in \Delta^{16}$.
   - **Gated Fusion Mechanism (`UD08`):**
     $$g = \sigma\!\left(W_g [z_{C \to M} \parallel z_{M \to C}] + b_g\right) \in (0, 1)^{B \times d_{\text{model}}}$$
     $$z_{\text{gated}} = g \odot z_{C \to M} + (1 - g) \odot z_{M \to C}$$
     $$z_{\text{fused}} = \text{LN}\!\left(z_{\text{gated}} + \text{Drop}(\text{Linear}_{2 d_{\text{model}} \to d_{\text{model}}}([z_{C \to M} \odot z_{M \to C} \parallel z_{\text{gated}}]))\right)$$
   - **Mandatory `RQ2` Telemetry Export:** Forward pass exports `(A_CM, A_MC, g_mean, z_C_norm, z_M_norm)` without changing predictions, enabling exact gradient-norm ratio $\|\nabla_{\theta_C}\mathcal{L}\|_2 / \|\nabla_{\theta_M}\mathcal{L}\|_2$, attention Shannon entropy, and Shapley modality share audits!

---

## 4. Survival-Aware Heads & Exact Loss Equations (`UD09`, `DEC0005`)

Every loss below shares the exact same encoded tensor pipeline up to $z_{\text{fused}} \in \mathbb{R}^{B \times d_{\text{model}}}$, paired with an explicit `2`-layer survival prediction MLP (`d_model -> d_model -> out_dim`, `SiLU`, `Dropout`).

### 4.1 Model `MC0013` — `DeepSurv` Continuous-Time Cox PH + Train-Fitted Breslow
- **Output:** Log-hazard scalar $\hat{\eta}_\theta(x_i) = w^\top \phi(z_{\text{fused}, i}) \in \mathbb{R}$.
- **Objective (Breslow negative Cox partial log-likelihood over training risk set $\mathcal{R}(T_i) = \{j : T_j \ge T_i\}$):**
  $$\mathcal{L}_{\text{Cox}}(\theta) = -\frac{1}{\max(1, \sum_{i} E_i)} \sum_{i : E_i = 1} \left(\hat{\eta}_\theta(x_i) - \log \sum_{j \in \mathcal{R}(T_i)} \exp(\hat{\eta}_\theta(x_j))\right) + \lambda_{\text{L2}} \|\theta\|_2^2$$
- **Train-Only Breslow Cumulative Baseline Hazard (`STEP-022` / `P0019` Calibration Fix):**
  Using frozen training rows $(x_i, T_i, E_i)_{i \in \text{train}}$, sort unique observed relapse times $t_1 < \dots < t_r$:
  $$\hat{H}_0(t) = \sum_{u : t_u \le t} \frac{d_u}{\sum_{j \in \mathcal{R}(t_u)} \exp(\hat{\eta}_\theta(x_j))}, \qquad \hat{S}(t \mid x) = \exp\!\left(-\hat{H}_0(t)\exp(\hat{\eta}_\theta(x))\right)$$
  yielding exact $\hat{S}(36\text{m} \mid x), \hat{S}(60\text{m} \mid x), \hat{S}(120\text{m} \mid x)$ for `IBS`, `Brier(t)`, `AUC(t)`, slope, and `DCA`.
  *(If validation calibration slope falls outside $[0.85, 1.15]$, post-hoc scalar temperature shrinking $\hat{\eta}_{\text{cal}} = \gamma \hat{\eta}$ fitted strictly on `train/val` Cox offset is recorded transparently under `UD09/STEP-028`!)*

### 4.2 Model `MC0014` — `LogisticHazard` Discrete-Time Calibrated NLL (`P0008` / `P0018`)
- **Why Separate from `DeepHit` (`P0018` Guard):** Pure discrete-time hazard cross-entropy ($\alpha_{\text{rank}} = 0$) is a **strictly proper scoring rule** handling non-proportional hazards (`C^td`) without `DeepHit`'s calibration-slope/Brier distortion!
- **Time Grid:** Partition $[0, T_{\max}]$ into $M = 20$ training-event quantile intervals $[\tau_{m-1}, \tau_m]$ (spanning $36, 60, 120$ months via monotonic constant-density interpolation in `pycox`).
- **Objective:** Output logit $z_m(x_i)$, conditional relapse hazard $h_m(x_i) = \sigma(z_m(x_i))$, survival $\hat{S}(\tau_m \mid x_i) = \prod_{s=1}^{m} (1 - h_s(x_i))$:
  $$\mathcal{L}_{\text{LH}}(\theta) = -\frac{1}{N} \sum_{i=1}^{N} \left[E_i \log h_{\kappa(T_i)}(x_i) + \sum_{s=1}^{\kappa(T_i) - 1} \log(1 - h_s(x_i)) + (1 - E_i)\log(1 - h_{\kappa(T_i)}(x_i)) \right] + \lambda_{\text{L2}}\|\theta\|_2^2$$
  *(where $\kappa(T_i)$ is patient $i$'s interval index — zero ranking penalty $\alpha_{\text{rank}} = 0$).*

### 4.3 Model `MC0015` — `DeepHit` Single-Risk (`K=1`) & Competing-Risk (`K=2`) CIF Head (`DEC0005`)
- **Cause Encoding (`FEATREL0001`):** `K=1` single-risk `RFS` (`E in {0, 1}`), AND **`K=2` competing risks (`K_COMPETING in {0: Censored [744], 1: Relapse [800], 2: Non-Relapse Death [431]}`)** — directly resolving `P0033` / `RISK03` informative other-cause mortality!
- **Joint PMF & CIF:** Softmax over $K \cdot M + 1$ cells outputs joint probability mass $\hat{p}(m, k \mid x)$ with residual survival cell $1 - \sum_{k=1}^K \sum_{m=1}^M \hat{p}(m, k \mid x)$, and CIF $\hat{F}_k(\tau_m \mid x) = \sum_{s=1}^m \hat{p}(s, k \mid x)$.
- **Composite Loss (`UD09` Calibration Control):**
  $$\mathcal{L}_{\text{DeepHit}} = (1 - \alpha_{\text{rank}})\,\mathcal{L}_{\text{NLL-censored}} + \alpha_{\text{rank}} \sum_{k=1}^{K} \sum_{i \neq j} \mathbb{I}(K_i = k, T_i < T_j) \exp\!\left(-\frac{\hat{F}_k(T_i \mid x_i) - \hat{F}_k(T_i \mid x_j)}{\sigma_{\text{rank}}}\right)$$
  Default tuning explores $\alpha_{\text{rank}} \in \{0.0, 0.1, 0.2\}$ and $\sigma_{\text{rank}} = 0.1$ on `Val` to explicitly guard against `P0018` Brier inflation.

### 4.4 Survival Minibatch & Regularization Guardrails
- `N_train = 1,385` (`563` relapse events). Enforce `batch_size >= 256` (default `512` or full-batch `1385` weighted AdamW) with **event-stratified batch sampling** (`40.6%` events per minibatch guaranteed; runtime assertion fails if any batch has `< 5` events!).
- Weight decay (`[1e-4, 1e-2]`), modality-specific omics dropout (`[0.3, 0.6]`), gradient clipping (`norm = 1.0`), early stopping strictly on `Val` composite criterion (NEVER Test!).
