# Observations — `EXP0006` (`MC0009`, `STEP-028/029`)

- **Device / Release:** `Tesla T4` / `REL0001` (`zero_test_access: true`)

## Arm `primary` (`MODEL0005`, `cox_ph`)
- **Best Val Hyperparameters:** `{'d_model': 64, 'omics_hidden_dim': 128, 'omics_in_dropout': 0.5167196765143398, 'omics_hidden_dropout': 0.335743559079246, 'attn_dropout': 0.16948793958277153, 'head_dropout': 0.20606616641575673, 'lr': 0.0002467368118108378, 'weight_decay': 0.025410832956314452, 'omics_wd_mult': 5.0, 'batch_size': 512}`
- **Val Multi-Seed (`n=5`):** `Uno C = 0.6225 +/- 0.0055` (Ensemble `Uno C = 0.6254`), `IBS = 0.1851`, `O:E@60m = 0.991`, `D-cal p = 0.144`, `Logit60 Slope = 0.720`
- **Checkpoints Verified (`5`):** `CKPT0001;CKPT0002;CKPT0003;CKPT0004;CKPT0005` (`max_reload_diff = 2.98e-07`)

## Arm `logistic_hazard` (`MODEL0006`, `logistic_hazard`)
- **Best Val Hyperparameters:** `{'d_model': 32, 'omics_hidden_dim': 64, 'omics_in_dropout': 0.4679446038451823, 'omics_hidden_dropout': 0.457598251035389, 'attn_dropout': 0.1311460270416473, 'head_dropout': 0.2924269042346117, 'lr': 0.0008853732124553205, 'weight_decay': 0.04688067438070497, 'omics_wd_mult': 2.0, 'batch_size': 512}`
- **Val Multi-Seed (`n=5`):** `Uno C = 0.6211 +/- 0.0082` (Ensemble `Uno C = 0.6243`), `IBS = 0.1837`, `O:E@60m = 1.060`, `D-cal p = 0.456`, `Logit60 Slope = 0.623`
- **Checkpoints Verified (`5`):** `CKPT0006;CKPT0007;CKPT0008;CKPT0009;CKPT0010` (`max_reload_diff = 1.22e-04`)
