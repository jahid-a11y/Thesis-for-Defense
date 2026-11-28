# Observations — `EXP0012` (`MC0015`, `STEP-028/029`)

- **Device / Release:** `Tesla T4` / `REL0001` (`zero_test_access: true`)

## Arm `primary` (`MODEL0015`, `deephit_competing`)
- **Best Val Hyperparameters:** `{'d_model': 64, 'omics_hidden_dim': 64, 'omics_in_dropout': 0.531569285643721, 'omics_hidden_dropout': 0.2430824270716306, 'attn_dropout': 0.21439730978122742, 'head_dropout': 0.43632781335867565, 'lr': 0.0004835238561434062, 'weight_decay': 0.04046374790954123, 'omics_wd_mult': 1.0, 'batch_size': 512, 'alpha_rank': 0.0, 'sigma_rank': 0.05}`
- **Val Multi-Seed (`n=5`):** `Uno C = 0.6646 +/- 0.0204` (Ensemble `Uno C = 0.6765`), `IBS = 0.1856`, `O:E@60m = 1.014`, `D-cal p = 0.062`, `Logit60 Slope = 1.919`
- **Checkpoints Verified (`5`):** `CKPT0051;CKPT0052;CKPT0053;CKPT0054;CKPT0055` (`max_reload_diff = 4.58e-05`)

## Arm `single_risk_k1` (`MODEL0016`, `deephit_single`)
- **Best Val Hyperparameters:** `{'d_model': 64, 'omics_hidden_dim': 64, 'omics_in_dropout': 0.49411958387692956, 'omics_hidden_dropout': 0.20660114804609941, 'attn_dropout': 0.20805651995378124, 'head_dropout': 0.42444151117217366, 'lr': 0.0005964023692954997, 'weight_decay': 0.027492599824369798, 'omics_wd_mult': 1.0, 'batch_size': 512, 'alpha_rank': 0.0, 'sigma_rank': 0.05}`
- **Val Multi-Seed (`n=5`):** `Uno C = 0.6761 +/- 0.0040` (Ensemble `Uno C = 0.6909`), `IBS = 0.1791`, `O:E@60m = 0.857`, `D-cal p = 0.016`, `Logit60 Slope = 0.643`
- **Checkpoints Verified (`5`):** `CKPT0056;CKPT0057;CKPT0058;CKPT0059;CKPT0060` (`max_reload_diff = 1.07e-04`)
