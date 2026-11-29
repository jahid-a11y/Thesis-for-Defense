# Observations — `EXP0016` Treatment Confounding Sensitivity (`REL0001_TxSens`) (`Val` Only, `STEP-030`)

- **Device / Release Policy:** `cuda` / `zero_test_access: true` (Parent Baseline: `EXP0010` `MODEL0013` `Ens Uno C = 0.6943`, `IBS = 0.1729`)

| Variant | `n_cat` / `genes` | Mean Uno C ± SD | Ens Uno C | Ens IBS | Logit60 Slope | Δ Uno C vs `EXP0010` (95% CI, p) | Max Reload Diff |
|---|---|---:|---:|---:|---:|---|---:|
| `REL0001_TxSens` | `11` / `4096` | `0.6733 ± 0.0099` | `0.6843` | `0.1741` | `0.648` | `-0.0100` (`[-0.0252, +0.0032]`, `p=0.1560`) | `4.77e-07` |
