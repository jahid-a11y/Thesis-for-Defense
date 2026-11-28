# Observations — `EXP0014` (`MC0013`, `STEP-028/029`)

- **Device / Release:** `Tesla T4` / `REL0001` (`zero_test_access: true`)

## Arm `primary` (`MODEL0018`, `cox_ph`)
- **Best Val Hyperparameters:** `{'d_model': 64, 'omics_hidden_dim': 64, 'omics_in_dropout': 0.6729256862999368, 'omics_hidden_dropout': 0.35089148877585585, 'attn_dropout': 0.24692433942864492, 'head_dropout': 0.22629007319515862, 'lr': 0.0013909642412841085, 'weight_decay': 0.03128703835583099, 'omics_wd_mult': 2.0, 'batch_size': 256}`
- **Val Multi-Seed (`n=5`):** `Uno C = 0.6846 +/- 0.0054` (Ensemble `Uno C = 0.6940`), `IBS = 0.1767`, `O:E@60m = 0.960`, `D-cal p = 0.068`, `Logit60 Slope = 0.569`
- **Checkpoints Verified (`5`):** `CKPT0066;CKPT0067;CKPT0068;CKPT0069;CKPT0070` (`max_reload_diff = 4.99e-07`)

## Arm `gated_learnable_token` (`MODEL0019`, `cox_ph`)
- **Best Val Hyperparameters:** `{'d_model': 64, 'omics_hidden_dim': 64, 'omics_in_dropout': 0.6729256862999368, 'omics_hidden_dropout': 0.35089148877585585, 'attn_dropout': 0.24692433942864492, 'head_dropout': 0.22629007319515862, 'lr': 0.0013909642412841085, 'weight_decay': 0.03128703835583099, 'omics_wd_mult': 2.0, 'batch_size': 256}`
- **Val Multi-Seed (`n=5`):** `Uno C = 0.6861 +/- 0.0049` (Ensemble `Uno C = 0.6943`), `IBS = 0.1766`, `O:E@60m = 0.961`, `D-cal p = 0.072`, `Logit60 Slope = 0.568`
- **Checkpoints Verified (`5`):** `CKPT0071;CKPT0072;CKPT0073;CKPT0074;CKPT0075` (`max_reload_diff = 4.77e-07`)
