# Observations — `EXP0013` (`MC0013`, `STEP-028/029`)

- **Device / Release:** `Tesla T4` / `REL0001` (`zero_test_access: true`)

## Arm `primary` (`MODEL0017`, `cox_ph`)
- **Best Val Hyperparameters:** `{'d_model': 64, 'omics_hidden_dim': 64, 'omics_in_dropout': 0.6729256862999368, 'omics_hidden_dropout': 0.35089148877585585, 'attn_dropout': 0.24692433942864492, 'head_dropout': 0.22629007319515862, 'lr': 0.0013909642412841085, 'weight_decay': 0.03128703835583099, 'omics_wd_mult': 2.0, 'batch_size': 256}`
- **Val Multi-Seed (`n=5`):** `Uno C = 0.6679 +/- 0.0058` (Ensemble `Uno C = 0.6743`), `IBS = 0.1821`, `O:E@60m = 0.932`, `D-cal p = 0.133`, `Logit60 Slope = 0.576`
- **Checkpoints Verified (`5`):** `CKPT0061;CKPT0062;CKPT0063;CKPT0064;CKPT0065` (`max_reload_diff = 5.07e-07`)
