# Observations — `EXP0011` (`MC0014`, `STEP-028/029`)

- **Device / Release:** `Tesla T4` / `REL0001` (`zero_test_access: true`)

## Arm `primary` (`MODEL0014`, `logistic_hazard`)
- **Best Val Hyperparameters:** `{'d_model': 128, 'omics_hidden_dim': 256, 'omics_in_dropout': 0.5891142293863665, 'omics_hidden_dropout': 0.4445163764659105, 'attn_dropout': 0.2646882951090994, 'head_dropout': 0.33815561419853113, 'lr': 0.0008043490800902074, 'weight_decay': 0.021738298821312525, 'omics_wd_mult': 5.0, 'batch_size': 256}`
- **Val Multi-Seed (`n=5`):** `Uno C = 0.6778 +/- 0.0088` (Ensemble `Uno C = 0.6872`), `IBS = 0.1777`, `O:E@60m = 1.021`, `D-cal p = 0.085`, `Logit60 Slope = 0.506`
- **Checkpoints Verified (`5`):** `CKPT0046;CKPT0047;CKPT0048;CKPT0049;CKPT0050` (`max_reload_diff = 1.07e-04`)
