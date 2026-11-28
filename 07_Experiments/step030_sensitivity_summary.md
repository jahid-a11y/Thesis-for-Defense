# `STEP-030` Sensitivity & Missingness Stress Summary (`Val`, Zero Test Exposure)

## 1. `EXP0018` Key Findings (`MCAR / MAR / MNAR` + `Omics Block-Dropout`)
- **MNAR (`52.5%` clinical tail corrupted):** `MODEL0013` (`0.6681`) & `MODEL0011` (`0.6701`) retain `+0.015–0.017` higher `Uno C` over `RSF_MICE` (`0.6532`) and `RSF_KNN` (`0.6540`).
- **Whole-Omics Block Dropout (`-1e9` mask vs `LearnableToken`):** `MODEL0013` (`-1e9` mask) outperforms `MODEL0019` (`learnable_token`) by **`+0.0165`** on `mRNA_Drop` (`0.6536 vs 0.6371`), **`+0.0162`** on `CNA_Drop` (`0.6756 vs 0.6594`), and **`+0.0205`** on `Dual_Omics_Drop` (`0.6294 vs 0.6089`).

## 2. `EXP0017` Stage 0–3 & `T=0` Boundary Check
- Removing `Stage IV` (`Train=5`, `Val=3`) changes `MODEL0013` by `-0.0006` `Uno C` (`0.6943 -> 0.6937`) while improving `IBS` (`0.1729 -> 0.1713`).

## 3. `EXP0015 (PP0002)` & `EXP0016 (REL0001_TxSens)` Releases + Tier 1 RSF (`Train/Val` Only)
| Variant | `n_clin_cat` | `top_k_genes` | Manifest SHA-256 | Tier 1 RSF Val Uno C | Tier 1 RSF Val IBS |
|---|---:|---:|---|---:|---:|
| `PP0002_iter_quantile_4096` | `7` | `4096` | `376BFA83347A...` | `0.6779` | `0.1755` |
| `PP0002_knn_std_2048` | `7` | `2048` | `B88FF9F3B4BC...` | `0.6777` | `0.1767` |
| `PP0002_median_std_1024` | `7` | `1024` | `8569D8B4DAE0...` | `0.6612` | `0.1789` |
| `REL0001_TxSens` | `11` | `4096` | `7D7D19612415...` | `0.6766` | `0.1754` |
