# Observations — `EXP0008` (`MC0011`, `STEP-028/029`)

- **Device / Release:** `Tesla T4` / `REL0001` (`zero_test_access: true`)

## Arm `primary` (`MODEL0009`, `cox_ph`)
- **Best Val Hyperparameters:** `{'d_model': 32, 'omics_hidden_dim': 128, 'omics_in_dropout': 0.4366114704534337, 'omics_hidden_dropout': 0.34855307303338107, 'attn_dropout': 0.10687770422304368, 'head_dropout': 0.47279612062363463, 'lr': 0.0002171103454376617, 'weight_decay': 0.01335381908879058, 'omics_wd_mult': 5.0, 'batch_size': 512}`
- **Val Multi-Seed (`n=5`):** `Uno C = 0.6808 +/- 0.0065` (Ensemble `Uno C = 0.6878`), `IBS = 0.1776`, `O:E@60m = 0.926`, `D-cal p = 0.014`, `Logit60 Slope = 0.647`
- **Checkpoints Verified (`5`):** `CKPT0021;CKPT0022;CKPT0023;CKPT0024;CKPT0025` (`max_reload_diff = 6.85e-07`)

## Arm `logistic_hazard` (`MODEL0010`, `logistic_hazard`)
- **Best Val Hyperparameters:** `{'d_model': 128, 'omics_hidden_dim': 256, 'omics_in_dropout': 0.45459488404632664, 'omics_hidden_dropout': 0.42393315822062716, 'attn_dropout': 0.12682923084533987, 'head_dropout': 0.2838999134007646, 'lr': 0.0008428957296586501, 'weight_decay': 0.028816659310760273, 'omics_wd_mult': 2.0, 'batch_size': 512}`
- **Val Multi-Seed (`n=5`):** `Uno C = 0.6757 +/- 0.0086` (Ensemble `Uno C = 0.6842`), `IBS = 0.1798`, `O:E@60m = 1.039`, `D-cal p = 0.244`, `Logit60 Slope = 0.412`
- **Checkpoints Verified (`5`):** `CKPT0026;CKPT0027;CKPT0028;CKPT0029;CKPT0030` (`max_reload_diff = 1.22e-04`)
