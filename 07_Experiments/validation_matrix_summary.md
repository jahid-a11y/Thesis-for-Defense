# S11 Validation Matrix & G10 Audit Summary (`STEP-029`, Zero Test Exposure)

- **Verified Checkpoints (`75/75` Deep + Classical):** Max reload prediction/survival diff across all `75` fresh CPU reloads = **`1.22e-04`**.

| ModelID | Exp:Arm | Tier | Uno C (Mean ± SD) | Ens Uno C | IBS | Logit60 Slope | O:E@60m | D-cal p | Grad C/M |
|---|---|---|---|---|---|---|---|---|---|
| `MODEL0001` | `EXP0001:primary` | `T1_Classical` | `0.6214 ± 0.0000` | `0.6214` | `0.1852` | `1.371` | `0.977` | `0.074` | `-` |
| `MODEL0002` | `EXP0002:primary` | `T1_Classical` | `0.6618 ± 0.0000` | `0.6618` | `0.1779` | `0.830` | `0.950` | `0.005` | `-` |
| `MODEL0003` | `EXP0003:primary` | `T1_Classical` | `0.6840 ± 0.0031` | `0.6854` | `0.1750` | `1.062` | `0.991` | `0.002` | `-` |
| `MODEL0004` | `EXP0004:primary` | `T1_Classical` | `0.6636 ± 0.0041` | `0.6642` | `0.1795` | `0.599` | `0.952` | `0.045` | `-` |
| `MODEL0005` | `EXP0006:primary` | `T3_UnimodalDeep` | `0.6225 ± 0.0055` | `0.6254` | `0.1851` | `0.720` | `0.991` | `0.144` | `-` |
| `MODEL0006` | `EXP0006:logistic_hazard` | `T3_UnimodalDeep` | `0.6211 ± 0.0082` | `0.6243` | `0.1837` | `0.623` | `1.060` | `0.456` | `-` |
| `MODEL0007` | `EXP0007:primary` | `T3_UnimodalDeep` | `0.6663 ± 0.0086` | `0.6687` | `0.1786` | `0.702` | `0.922` | `0.049` | `-` |
| `MODEL0008` | `EXP0007:logistic_hazard` | `T3_UnimodalDeep` | `0.6672 ± 0.0095` | `0.6758` | `0.1824` | `0.404` | `1.077` | `0.042` | `-` |
| `MODEL0009` | `EXP0008:primary` | `T4_NaiveFusion` | `0.6808 ± 0.0065` | `0.6878` | `0.1776` | `0.647` | `0.926` | `0.014` | `0.086` |
| `MODEL0010` | `EXP0008:logistic_hazard` | `T4_NaiveFusion` | `0.6757 ± 0.0086` | `0.6842` | `0.1798` | `0.412` | `1.039` | `0.244` | `0.152` |
| `MODEL0011` | `EXP0009:primary` | `T4_NaiveFusion` | `0.6804 ± 0.0064` | `0.6841` | `0.1752` | `0.652` | `0.926` | `0.130` | `0.214` |
| `MODEL0012` | `EXP0009:logistic_hazard` | `T4_NaiveFusion` | `0.6819 ± 0.0074` | `0.6882` | `0.1766` | `0.383` | `0.922` | `0.212` | `0.533` |
| `MODEL0013` | `EXP0010:primary` | `T5_Proposed` | `0.6861 ± 0.0049` | `0.6943` | `0.1766` | `0.568` | `0.961` | `0.072` | `0.255` |
| `MODEL0014` | `EXP0011:primary` | `T5_Proposed` | `0.6778 ± 0.0088` | `0.6872` | `0.1777` | `0.506` | `1.021` | `0.085` | `0.203` |
| `MODEL0015` | `EXP0012:primary` | `T5_Proposed` | `0.6646 ± 0.0204` | `0.6765` | `0.1856` | `1.919` | `1.014` | `0.062` | `0.135` |
| `MODEL0016` | `EXP0012:single_risk_k1` | `T5_Proposed` | `0.6761 ± 0.0040` | `0.6909` | `0.1791` | `0.643` | `0.857` | `0.016` | `0.123` |
| `MODEL0017` | `EXP0013:primary` | `T5_Proposed` | `0.6679 ± 0.0058` | `0.6743` | `0.1821` | `0.576` | `0.932` | `0.133` | `0.418` |
| `MODEL0018` | `EXP0014:primary` | `T5_Proposed` | `0.6846 ± 0.0054` | `0.6940` | `0.1767` | `0.569` | `0.960` | `0.068` | `0.254` |
| `MODEL0019` | `EXP0014:gated_learnable_token` | `T5_Proposed` | `0.6861 ± 0.0049` | `0.6943` | `0.1766` | `0.568` | `0.961` | `0.072` | `0.255` |

## Val-Only Pre-G11 Paired Bootstrap (`EXP0010` 5-Seed Ensemble vs Comparators, `B=1000`)

| Comparator | Delta Uno C | 95% Bootstrap CI | Raw p | Holm p | Delta IBS |
|---|---|---|---|---|---|
| `EXP0001:primary` | `+0.0729` | `[+0.0271, +0.1204]` | `0.0010` | `0.0110` | `-0.0123` |
| `EXP0002:primary` | `+0.0325` | `[+0.0074, +0.0617]` | `0.0210` | `0.1890` | `-0.0050` |
| `EXP0003:primary` | `+0.0089` | `[-0.0220, +0.0354]` | `0.5300` | `1.0000` | `-0.0019` |
| `EXP0004:primary` | `+0.0301` | `[-0.0034, +0.0617]` | `0.0720` | `0.5040` | `-0.0063` |
| `EXP0006:primary` | `+0.0689` | `[+0.0280, +0.1137]` | `0.0010` | `0.0110` | `-0.0115` |
| `EXP0007:primary` | `+0.0256` | `[-0.0107, +0.0639]` | `0.1630` | `0.9780` | `-0.0044` |
| `EXP0008:primary` | `+0.0065` | `[-0.0093, +0.0220]` | `0.4200` | `1.0000` | `-0.0030` |
| `EXP0009:primary` | `+0.0103` | `[-0.0101, +0.0318]` | `0.3230` | `1.0000` | `-0.0012` |
| `EXP0011:primary` | `+0.0071` | `[-0.0099, +0.0239]` | `0.3930` | `1.0000` | `-0.0010` |
| `EXP0013:primary` | `+0.0200` | `[+0.0011, +0.0385]` | `0.0370` | `0.2960` | `-0.0052` |
| `EXP0014:primary` | `+0.0004` | `[-0.0019, +0.0029]` | `0.7530` | `1.0000` | `-0.0001` |

## `STEP-030` Deep Sensitivity & Missingness Audit (`EXP0015–EXP0018`, Zero Test Exposure)

- **Checkpoint Coverage Extended:** Added `20/20` Kaggle `.pt` checkpoints (`CKPT0076–CKPT0095`, `EXP0015–EXP0016`, `results.zip`) verified by SHA-256 & local CPU reload (`max diff = 6.26e-07`, total `95/95` neural checkpoints verified across `S11`).
- **Dispositions (`EXP0015–EXP0018`, details in [step030_sensitivity_summary.md](./step030_sensitivity_summary.md)):**
  - `EXP0015 (PP0002)`: Alternative `iterative_quantile (0.6831)`, `knn_std_2048 (0.6832)`, and `median_std_1024 (0.6814)` all trail `PP0001 (0.6943)`, `p >= 0.0970`.
  - `EXP0016 (TxSens)`: Adding `4` adjuvant/surgical indicators lowers `Ens Uno C` to `0.6843` (`-0.0100`, `p = 0.1560`), validating `DEC0004`.
  - `EXP0017 (Stage 0–3)`: Excluding Stage IV shifts `MODEL0013` `Ens Uno C` by `-0.0006` (`0.6937`) with lower `IBS = 0.1713`.
  - `EXP0018 (Stress)`: Under `52.5% MNAR` and omics block-dropout, native `-1e9` masking (`MODEL0013`) outperforms `RSF_MICE/KNN` (`+0.014–0.015` `Uno C`) and `LearnableToken` (`+0.016–0.021` `Uno C`).
