# `EXP0000_SMOKE` — Diagnostic Pipeline & Checkpoint Recovery Check (`STEP-026`)

- **TemplateID:** `T13` (`Diagnostic Smoke Only — Strictly Non-Reportable`)
- **ExperimentID:** `EXP0000` (`EXP0000_SMOKE`)
- **Owner:** Jahidul Islam (`232-15-258`)
- **Target Gate:** **`G09`** (`STEP-026`)
- **Strict Governance Label:** **`DIAGNOSTIC SMOKE ONLY — NEVER REPORT IN THESIS OR Q1 BENCHMARK TABLES`**

---

## 1. Purpose & Verification Objectives
Proves full end-to-end readiness on `REL0001` **`Train` (`n=1,385`) + `Val` (`n=295`) ONLY** (`zero Test access`):
1. Validates `EXP0000_SMOKE/config.yaml` with `T14` `validate_config.py`.
2. Runs `64`-patient tiny-subset memorization check confirming sharp loss reduction and non-zero gradients across BOTH clinical & molecular branches (`grad_clin / grad_mol > 0`).
3. Saves mid-run checkpoint (`CKPT_SMOKE_EXP0000_MID_ep02.pt` w/ `BreslowBaselineHazard` & RNG states), computes SHA-256, deletes model/optimizer, verifies SHA-256 on restore, resumes training, and asserts resume parity vs uninterrupted run.
4. Verifies finite losses & monotonic survival curves across `DeepSurv` (`MC0013`), `LogisticHazard` (`MC0014`), and `DeepHit CR K=2` (`MC0015`) plus `Train`-only gradient attribution extraction.

---

## 2. Verified Kaggle GPU Execution Summary (`2026-11-28`, Commit `b5f1b9d`)

Executed on Kaggle Private GPU (`Tesla T4`, `CUDA 13.0`, `PyTorch 2.11.0+cu130`, `sksurv 0.28.0`, `lifelines 0.30.3`) against `jahid155/rel0001-kaggle-train-val` (`zero_test_access = true`; full output archived in [EXP0000_SMOKE_summary.json](./EXP0000_SMOKE_summary.json)):

- **Tiny-Subset Overfit (`n=64`):** `loss_step0 = 3.7346` -> `loss_step29 = 0.7539` (`79.8%` reduction), `grad_ratio_clin_vs_mol = 0.0504` (`> 0`).
- **Mid-Run Checkpoint & Breslow Recovery (`CKPT0000`):** `CKPT_SMOKE_EXP0000_MID_ep02.pt` (`14,772,937` bytes, SHA-256 `2FF4BE602906C1FBCF2DA15EB3FC075C02116E93150367CBC6BA65427B4B60C7`), `breslow_present = true`, `reload_pred_max_diff = 0.0`, `reload_surv_max_diff = 0.0`, and bit-exact resumed epochs 3–4 (`max_resume_weight_diff = 0.0`).
- **Val Diagnostic Snapshot (4 epochs — strictly non-reportable):** `Harrell C = 0.6670`, `Uno IPCW C = 0.6709`, `IBS = 0.1839`, `BSS_IBS = 0.0670`, `attn_max_row_err = 9.31e-08`, `attn_norm_entropy_cm = 0.9898`, `LogisticHazard loss = 4.8782`, `DeepHit CR K=2 loss = 2.5356` (`max_total_cif = 0.9552 <= 1.0`).
- **Diagnostic Optimization Insight for `STEP-028`:** Gradient attribution share on the 4-epoch smoke model was `98.36%` molecular (`79.15%` mRNA + `19.21%` CNA) vs `1.64%` clinical+struct; full training/tuning (`STEP-028`) should search separate omics weight decay/dropout and clinical scaling/fusion regularization strictly on `Val` to preserve strong clinical discrimination alongside molecular features.
