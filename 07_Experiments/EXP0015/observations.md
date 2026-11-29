# Observations — `EXP0015` Preprocessing Ablations (`PP0002`) (`Val` Only, `STEP-030`)

- **Device / Release Policy:** `cuda` / `zero_test_access: true` (Parent Baseline: `EXP0010` `MODEL0013` `Ens Uno C = 0.6943`, `IBS = 0.1729`)

| Variant | `n_cat` / `genes` | Mean Uno C ± SD | Ens Uno C | Ens IBS | Logit60 Slope | Δ Uno C vs `EXP0010` (95% CI, p) | Max Reload Diff |
|---|---|---:|---:|---:|---:|---|---:|
| `PP0002_iter_quantile_4096` | `7` / `4096` | `0.6741 ± 0.0081` | `0.6831` | `0.1748` | `0.576` | `-0.0112` (`[-0.0273, +0.0036]`, `p=0.1440`) | `6.26e-07` |
| `PP0002_knn_std_2048` | `7` / `2048` | `0.6743 ± 0.0071` | `0.6832` | `0.1759` | `0.602` | `-0.0111` (`[-0.0251, +0.0016]`, `p=0.0970`) | `6.11e-07` |
| `PP0002_median_std_1024` | `7` / `1024` | `0.6770 ± 0.0077` | `0.6814` | `0.1753` | `0.618` | `-0.0129` (`[-0.0290, +0.0029]`, `p=0.1200`) | `5.96e-07` |
