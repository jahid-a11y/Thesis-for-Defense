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
