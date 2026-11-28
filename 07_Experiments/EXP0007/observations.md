# Observations — `EXP0007` (`MC0010`, `STEP-028/029`)

- **Device / Release:** `Tesla T4` / `REL0001` (`zero_test_access: true`)

## Arm `primary` (`MODEL0007`, `cox_ph`)
- **Best Val Hyperparameters:** `{'d_model': 64, 'omics_hidden_dim': 128, 'omics_in_dropout': 0.5242537938991867, 'omics_hidden_dropout': 0.23813565482158144, 'attn_dropout': 0.24860157033156016, 'head_dropout': 0.4187520565835702, 'lr': 0.0006586343421754678, 'weight_decay': 0.003214417999055068, 'omics_wd_mult': 1.0, 'batch_size': 512}`
- **Val Multi-Seed (`n=5`):** `Uno C = 0.6663 +/- 0.0086` (Ensemble `Uno C = 0.6687`), `IBS = 0.1786`, `O:E@60m = 0.922`, `D-cal p = 0.049`, `Logit60 Slope = 0.702`
- **Checkpoints Verified (`5`):** `CKPT0011;CKPT0012;CKPT0013;CKPT0014;CKPT0015` (`max_reload_diff = 3.58e-07`)

## Arm `logistic_hazard` (`MODEL0008`, `logistic_hazard`)
- **Best Val Hyperparameters:** `{'d_model': 128, 'omics_hidden_dim': 64, 'omics_in_dropout': 0.4214882487474858, 'omics_hidden_dropout': 0.4451971231231051, 'attn_dropout': 0.278520160446609, 'head_dropout': 0.3015163942847343, 'lr': 0.0013308330354811558, 'weight_decay': 0.026707649893276463, 'omics_wd_mult': 5.0, 'batch_size': 256}`
- **Val Multi-Seed (`n=5`):** `Uno C = 0.6672 +/- 0.0095` (Ensemble `Uno C = 0.6758`), `IBS = 0.1824`, `O:E@60m = 1.077`, `D-cal p = 0.042`, `Logit60 Slope = 0.404`
- **Checkpoints Verified (`5`):** `CKPT0016;CKPT0017;CKPT0018;CKPT0019;CKPT0020` (`max_reload_diff = 1.07e-04`)
