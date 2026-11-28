# Research Diary — S10 / STEP-022: Survival Software Stack & Architecture Specifications (`UD08–UD10` + `UD11–UD15` Roadmap)

- **Date:** `2026-11-28`
- **Stage / Step:** `S10` / `STEP-022`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Prerequisite Commit:** `7356f95` (`G08 PASS`, `PP0001` & `REL0001` locked)

## Summary of Work Prepared

1. **Software Stack Reconciliation & Local Hardware Reality Check (`UD10` / `DEC0010`):**
   - Verified local Windows host uses `Python 3.14.8` on 12 CPU cores without NVIDIA GPU (`nvidia-smi` unavailable) and Phase-1 `environment/data/` holds only `numpy 2.5.3`, `pandas 3.0.6`, `PyYAML 6.0.3`.
   - Documented formal Option A (`PyTorch + pycox + torchtuples + scikit-survival + lifelines + xgboost + shap + optuna` in an isolated `Python 3.11/3.12` Phase-2 `environment/model/` + optional Colab GPU under `UD11`) vs Option B (`TensorFlow/Keras` per Proposal p. 4) in [DEC0010.md](../decision_log/DEC0010.md).
2. **Tier 1–5 Candidate Roster & Fair Comparison Plan (`MC0001–MC0015`):**
   - Populated [candidates.csv](../../06_Models/candidates.csv) (`15` candidates spanning Classical Survival `T1`, Proposal IPCW Binary `T2`, Unimodal Deep `T3`, Early/Late Fusion Controls `T4`, and Proposed Cross-Attention + Gated Survival `T5`).
   - Authored [baseline_plan.md](../../06_Models/baseline_plan.md) locking clean `P0018/P0019/P0034` parity controls, treatment/epsilon/MNAR/external-transfer sensitivity tracks, and honest null-result rules.
3. **Complete Dual-Branch Cross-Attention + Survival Equations (`UD08`, `UD09`):**
   - Authored [architecture_spec.md](../../06_Models/architecture_spec.md) aligning exact `REL0001` dimensions (`12` Modality A clinical tokens vs `17` Modality B molecular tokens via `K=4+4` bottleneck over `4,096 mRNA + 4,096 CNA` + block masks), bidirectional cross-attention + sigmoid modality gate, `DeepSurv` (`Cox + train-only Breslow`), `LogisticHazard` (`M=20`, $\alpha=0$), and `DeepHit` (`K=1` & `K=2` competing risks).
   - Verified `100%` `REL0001` compatibility (`0` re-preprocessing needed prior to `STEP-023`).
   - Logged and operationally locked [DEC0008.md](../decision_log/DEC0008.md), [DEC0009.md](../decision_log/DEC0009.md), and [DEC0010.md](../decision_log/DEC0010.md) (`Status: Approved` operational selection `2026-11-28` by Jahidul Islam; formal Supervisor & Reviewer ratification scheduled at `G09`), unblocking `STEP-023` (`environment/model/` & `UD11`).
