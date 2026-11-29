# `STEP-030` Sensitivity & Missingness Stress Summary (`Val`, Zero Test Exposure)

## 1. `EXP0018` Key Findings (`MCAR / MAR / MNAR` + `Omics Block-Dropout`)
- **MNAR (`52.5%` clinical tail corrupted):** `MODEL0013` (`0.6681`) & `MODEL0011` (`0.6701`) retain `+0.015–0.017` higher `Uno C` over `RSF_MICE` (`0.6532`) and `RSF_KNN` (`0.6540`).
- **Whole-Omics Block Dropout (`-1e9` mask vs `LearnableToken`):** `MODEL0013` (`-1e9` mask) outperforms `MODEL0019` (`learnable_token`) by **`+0.0165`** on `mRNA_Drop` (`0.6536 vs 0.6371`), **`+0.0162`** on `CNA_Drop` (`0.6756 vs 0.6594`), and **`+0.0205`** on `Dual_Omics_Drop` (`0.6294 vs 0.6089`).

## 2. `EXP0017` Stage 0–3 & `T=0` Boundary Check
- Removing `Stage IV` (`Train=5`, `Val=3`) changes `MODEL0013` by `-0.0006` `Uno C` (`0.6943 -> 0.6937`) while improving `IBS` (`0.1729 -> 0.1713`).

## 3. `EXP0015 (PP0002)` & `EXP0016 (REL0001_TxSens)` Kaggle `MC0013` + Tier 1 RSF Results (`20/20` CKPTS CPU-Verified)
- **Baseline Reference (`MODEL0013 / EXP0010 PP0001`, `4096` genes, `n_clin_cat = 7`):** `Mean Uno C = 0.6861 ± 0.0049`, **`Ens Uno C = 0.6943`**, `Ens IBS = 0.1729`.
- **Fresh CPU Checkpoint Verification:** `20/20` `STEP-030` Kaggle `.pt` checkpoints (`CKPT0076–CKPT0095`, `results.zip`) verified by SHA-256 and deterministic CPU reload (`max diff = 6.26e-07`, zero test exposure).

| Variant (`ExpID`) | `n_cat` / `genes` | Tier 1 RSF Uno C | `MC0013` Mean Uno C ± SD | `MC0013` Ens Uno C | `MC0013` Ens IBS | `B=1000` Δ Uno vs `EXP0010` (p) |
|---|---:|---:|---:|---:|---:|---|
| `PP0002_iter_quantile_4096` (`EXP0015`) | `7` / `4096` | `0.6779` | `0.6741 ± 0.0081` | `0.6831` | `0.1748` | `-0.0112` (`p=0.1440`) |
| `PP0002_knn_std_2048` (`EXP0015`) | `7` / `2048` | `0.6777` | `0.6743 ± 0.0071` | `0.6832` | `0.1759` | `-0.0111` (`p=0.0970`) |
| `PP0002_median_std_1024` (`EXP0015`) | `7` / `1024` | `0.6612` | `0.6770 ± 0.0077` | `0.6814` | `0.1753` | `-0.0129` (`p=0.1200`) |
| `REL0001_TxSens` (`EXP0016`) | `11` / `4096` | `0.6766` | `0.6733 ± 0.0099` | `0.6843` | `0.1741` | `-0.0100` (`p=0.1560`) |

- **Scientific Conclusion:** Neither `PP0002` preprocessing perturbations (`p >= 0.097`) nor post-baseline treatment indicators (`REL0001_TxSens`, `p = 0.156`) outperform the frozen `DEC0004/DEC0006 PP0001` baseline (`REL0001`), confirming `MODEL0013` selection prior to `STEP-031` (`G11` Freeze).
