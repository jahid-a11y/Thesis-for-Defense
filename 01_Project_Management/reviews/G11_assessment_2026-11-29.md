# G11 Assessment — Pre-Test Model Selection, Threshold Freeze & Custody Audit (`STEP-031`)

- **TemplateID:** `T21` (`v1.0.0`)
- **AssessmentID:** `ASSESS0011`
- **GateID:** `G11`
- **Entity Versions Assessed:** `MODEL0001–MODEL0019`, `CKPT0001–CKPT0075`, `EXP0005` (`LR/RF/SVM/XGB`), `REL0001` (`PP0001`), `protocol.md`, `xai_protocol.md`, `freeze.json` (`B4DF02DCEB950BD860D58ACA163D18FD7FF03509E2671D54B19519C6FB69CA4E`)
- **Outcome:** **`PENDING_SIGN_OFF`** *(All technical verification checks `C1–C4` verified locally `2026-11-29`; awaiting Supervisor / Evaluation Reviewer / Researcher `G11 PASS` ratification & `DEC0014–DEC0016` lock before unsealing `REL0001/test_*.npz`)*
- **Assessor / Target Date:** Jahidul Islam (`232-15-258`) / `2026-11-29`
- **Human Approvers Required:** Jahidul Islam (`232-15-258`), Dr. Md. Ali Hossain (Supervisor), Ms. Nazmun Nessa Moon (Co-Supervisor / Evaluation Reviewer)
- **Prerequisite Gates:** `G01`–`G10` (`ALL PASS`), `STEP-030` (`EXP0015–EXP0018` Complete)

---

## 1. Pre-Test Freeze Audit Summary (`Zero Test Exposure`)

| Verification Criterion (`STEP-031`, `OS §7.1`) | Evidence & Quantitative Proof | Technical Status | Approval Status |
|---|---|---|---|
| **C1. Pre-Declared Validation Model Selection** | **`MODEL0013`** (`EXP0010:primary`, `MC0013 CrossAttnGate_DeepSurv`, `CKPT0041–CKPT0045`) confirmed as primary proposed model (`Val Ens Uno C = 0.6943`, `IBS = 0.1729`) alongside `7` Holm-Bonferroni comparators (`MODEL0001–0004, 0005, 0009, 0011`) + secondary suite (`MODEL0006–0008, 0010, 0012, 0014–0019` & `EXP0005`) | **VERIFIED** | Pending Sign-Off |
| **C2. Zero-Test-Peeking Cutpoints & Thresholds** | `Train` predicted risk tertiles (`MODEL0013: q33.33 = -0.941612, q66.67 = -0.101057`) & `Val` IPCW Youden binary cutoffs (`MODEL0013: 36m = 0.258969, 60m = 0.167822, 120m = 0.241683`) frozen for all `19` models + `EXP0005` in [freeze.md](../../09_Evaluation/freeze.md) & [freeze.json](../../09_Evaluation/freeze.json) | **VERIFIED** | Pending Sign-Off |
| **C3. Cryptographic Integrity & Fail-Closed Guard** | **`97`** artifacts SHA-256 locked (`REL0001` manifest + 6 `.npz`, `75` `.pt`, `5` frozen classical `.pkl`, `10` core modules & `PP0001`/evaluation protocols); `verify_g11_freeze_before_test()` (`tests/test_freeze_g11.py`) aborts on any hash drift or missing `G11 PASS` | **VERIFIED** | Pending Sign-Off |
| **C4. Untouched `Sealed Test` Custody Verification** | `REL0001/test_clinical.npz` (`9,599 B`, `mtime = 2026-11-28T07:07:13Z`, `SHA-256 = C4FBB5A2...`) & `test_omics.npz` (`4,906,814 B`, `mtime = 2026-11-28T07:07:13Z`, `SHA-256 = 35D572A1...`) verified untouched since `G08` release creation via raw byte digest only | **VERIFIED** | Pending Sign-Off |

---

## 2. Sign-Off Action Required to Unlock `STEP-032`
Confirming **`G11 PASS`** permanently ratifies `DEC0014–DEC0016` and authorizes single-shot evaluation on locked `REL0001/test` (`n = 295`, `119` relapse events) under [freeze.json](../../09_Evaluation/freeze.json).
