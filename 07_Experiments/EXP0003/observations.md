# Observations — `EXP0003` (`MC0003`, `STEP-028/029`)

- **Device / Release:** `Tesla T4` / `REL0001` (`zero_test_access: true`)

## Arm `primary` (`MODEL0003`, `classical_rsf`)
- **Best Val Hyperparameters:** `{'omics_svd_k': 32, 'n_estimators': 200, 'min_samples_leaf': 25, 'max_features': 'sqrt'}`
- **Val Multi-Seed (`n=5`):** `Uno C = 0.6840 +/- 0.0031` (Ensemble `Uno C = 0.6854`), `IBS = 0.1750`, `O:E@60m = 0.991`, `D-cal p = 0.002`, `Logit60 Slope = 1.062`
- **Checkpoints Verified (`0`):** `InMemory_Classical` (`max_reload_diff = 0.00e+00`)
