# G10 Assessment — Experiment Completion, Checkpoint Reload & Candidate Model Audit (`STEP-029`)

- **TemplateID:** `T21` (`v1.0.0`)
- **AssessmentID:** `ASSESS0010`
- **GateID:** `G10`
- **Entity Versions Assessed:** `EXP0001–EXP0014` (`3497bab`), `CKPT0001–CKPT0075`, `MODEL0001–MODEL0019`, `REL0001` (`PP0001`)
- **Outcome:** **`PASS`** *(Verified locally `2026-11-29`: `75/75` checkpoints SHA-256 matched & reload-verified; Experiment Reviewer & Researcher `G10 PASS` confirmed `2026-11-29`)*
- **Assessor / Approval Date:** Jahidul Islam (`232-15-258`) / `2026-11-29`
- **Human Approvers:** Jahidul Islam (`232-15-258`); Experiment Reviewer confirmation reported `2026-11-29`
- **Prerequisite Gates:** `G01`–`G09` (`ALL PASS`)

---

## 1. Audited Artifact Ledger (`Zero Test Exposure`)

| Registry / Summary | Scope Verified | Integrity / Scope Proof |
|---|---|---|
| [experiment_registry.csv](../../07_Experiments/experiment_registry.csv) | `EXP0001–EXP0014` (`RUN0001–RUN0014`), `Status = G10_Audited_Eligible` | `100%` immutable `T14` configs matched `ConfigHash` & `zero_test_access: true` |
| [checkpoint_registry.csv](../../08_Checkpoints/checkpoint_registry.csv) | `CKPT0001–CKPT0075` (`75/75` `.pt` weights + Breslow / discrete time grid) | Fresh CPU `weights_only=True` SHA-256 `75/75` exact match; max reload diff `1.22e-04` (`surv_diff <= 1e-4`) |
| [model_registry.csv](../../06_Models/model_registry.csv) | `MODEL0001–MODEL0019` across Tier 1 Classical, Tier 3 Unimodal, Tier 4 Controls, Tier 5 Proposed & Ablations | `19/19` bounded `T17` Model Cards in `06_Models/cards/MODEL0001.md`–`MODEL0019.md` |
| [validation_matrix_summary.md](../../07_Experiments/validation_matrix_summary.md) | Multi-seed `Val` metrics (`mean ± SD`), 5-seed ensembles, & `B=1,000` paired bootstrap | Compiled cleanly with `s11_val_leaderboard.csv` & `s11_val_paired_stats.json` |

---

## 2. Criteria Verification Checklist (`OS §5.5`, `Blueprint STEP-029`)

| Mandatory Criterion | Verification Evidence & Status | Technical Status | Approval Status |
|---|---|---|---|
| **C1. Reconciled Logs & Preserved Runs (`EXP0001–EXP0014`)** | All `14` experiments (`23` variants, `123` final fits including `EXP0005` `LR/RF/SVM/XGB` IPCW binary suite & `EXP0012 K=2` CR) completed cleanly on Kaggle `Tesla T4`; zero hidden/deleted failures | **VERIFIED** | **PASS** |
| **C2. Fresh-Process SHA-256 & Reload Verification (`75/75` `CKPT`s)** | [audit_g10.py](../../src/relapse_net/training/audit_g10.py) verified all `75/75` SHA-256 digests and reproduced Kaggle `Val` risk + Breslow/Discrete `S(t)` curves within `max_diff = 1.22e-04` (`surv_diff <= 1e-4`) on local CPU | **VERIFIED** | **PASS** |
| **C3. Bounded `MODEL0001–MODEL0019` Registry & Model Cards (`T17`)** | All `19` survival arms registered in `model_registry.csv` w/ `REL0001`, `PP0001`, `FeatureMapHash`, `BreslowOrGridHash`, & `CKPT####` links; Model Cards explicitly scoped to `Val` only | **VERIFIED** | **PASS** |
| **C4. Strict Pre-`G11` `Sealed Test` Isolation** | `load_rel0001_partitions(..., partitions=("train", "val"))` strictly enforced; `REL0001/test_*.npz` zero access confirmed across Kaggle (`rel0001-kaggle-train-val`) & local `G10` audit | **VERIFIED** | **PASS** |
| **C5. Experiment Reviewer Sign-Off (`G10`)** | Confirmed by Researcher (`Jahidul Islam`) with Experiment Reviewer approval reported on `2026-11-29`; authorizes remaining `STEP-030` runs (`EXP0015–EXP0018`) | **VERIFIED** | **PASS** (`2026-11-29`) |

---

## 3. Overall Outcome
- **Outcome:** **`PASS`** (`2026-11-29` — Experiment Reviewer & Researcher `G10` approval confirmed; clears `EXP0001–EXP0014` & `MODEL0001–0019` for `STEP-030` sensitivity/stress completion prior to `G11` freeze.)
