# Observations — `EXP0004` (`MC0004`, `STEP-028/029`)

- **Device / Release:** `Tesla T4` / `REL0001` (`zero_test_access: true`)

## Arm `primary` (`MODEL0004`, `xgboost_cox`)
- **Best Val Hyperparameters:** `{'omics_svd_k': 32, 'max_depth': 3, 'eta': 0.010785320968640258, 'subsample': 0.668101340722051, 'colsample_bytree': 0.85139662339258, 'reg_lambda': 1.103765476117334, 'n_estimators': 300}`
- **Val Multi-Seed (`n=5`):** `Uno C = 0.6636 +/- 0.0041` (Ensemble `Uno C = 0.6642`), `IBS = 0.1795`, `O:E@60m = 0.952`, `D-cal p = 0.045`, `Logit60 Slope = 0.599`
- **Checkpoints Verified (`0`):** `InMemory_Classical` (`max_reload_diff = 0.00e+00`)
