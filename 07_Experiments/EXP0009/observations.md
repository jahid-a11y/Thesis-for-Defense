# Observations — `EXP0009` (`MC0012`, `STEP-028/029`)

- **Device / Release:** `Tesla T4` / `REL0001` (`zero_test_access: true`)

## Arm `primary` (`MODEL0011`, `cox_ph`)
- **Best Val Hyperparameters:** `{'d_model': 64, 'omics_hidden_dim': 128, 'omics_in_dropout': 0.46697953145100074, 'omics_hidden_dropout': 0.46860682821661, 'attn_dropout': 0.24867427158523772, 'head_dropout': 0.267601308231902, 'lr': 0.0013162209738573826, 'weight_decay': 0.005268634820422728, 'omics_wd_mult': 1.0, 'batch_size': 512}`
- **Val Multi-Seed (`n=5`):** `Uno C = 0.6804 +/- 0.0064` (Ensemble `Uno C = 0.6841`), `IBS = 0.1752`, `O:E@60m = 0.926`, `D-cal p = 0.130`, `Logit60 Slope = 0.652`
- **Checkpoints Verified (`5`):** `CKPT0031;CKPT0032;CKPT0033;CKPT0034;CKPT0035` (`max_reload_diff = 2.98e-07`)

## Arm `logistic_hazard` (`MODEL0012`, `logistic_hazard`)
- **Best Val Hyperparameters:** `{'d_model': 64, 'omics_hidden_dim': 128, 'omics_in_dropout': 0.6215528445859241, 'omics_hidden_dropout': 0.23985703805034453, 'attn_dropout': 0.22614373754545386, 'head_dropout': 0.36051047593306057, 'lr': 0.0016491316123872339, 'weight_decay': 0.020107203367855514, 'omics_wd_mult': 1.0, 'batch_size': 512}`
- **Val Multi-Seed (`n=5`):** `Uno C = 0.6819 +/- 0.0074` (Ensemble `Uno C = 0.6882`), `IBS = 0.1766`, `O:E@60m = 0.922`, `D-cal p = 0.212`, `Logit60 Slope = 0.383`
- **Checkpoints Verified (`5`):** `CKPT0036;CKPT0037;CKPT0038;CKPT0039;CKPT0040` (`max_reload_diff = 1.07e-04`)
