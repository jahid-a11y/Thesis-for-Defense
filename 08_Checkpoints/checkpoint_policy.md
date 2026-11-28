# Checkpoint Persistence, SHA-256 Verification & Recovery Policy (`STEP-026`, `UD11`)

- **TemplateID:** `T16` Policy Anchor (`OS §5.3`, `OS §10.3`)
- **Date:** `2026-11-28`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Primary Compute Runtime (`UD11`):** Kaggle Cloud GPU (`nvidiaTeslaT4` / `P100`, Private Notebook) attached strictly to `Train + Val` (`jahid155/rel0001-kaggle-train-val`).

---

## 1. Immutable Checkpoint Naming & Registry Contract (`CKPT####`)

Every saved checkpoint is registered in [checkpoint_registry.csv](./checkpoint_registry.csv) and backed by Git-ignored local / persistent storage (`08_Checkpoints/*.pt` & `.pth` are excluded via `.gitignore`):
- **Naming Convention:** `CKPT####_<EXPID>_<RUNID>_<ROLE>_ep<EEE>.pt` (`ROLE in {best_val, last_epoch, mid_smoke, pre_abort}`).
- **Kaggle Persistence (`OS §10.3`):** Inside Kaggle notebooks, write all checkpoints to `/kaggle/working/checkpoints/` and export/download matching SHA-256 bundles immediately upon run completion (no reliance on ephemeral scratch across session timeouts).

---

## 2. Mandatory Serialized Payload Components (`weights_only=True` Safe)

To guarantee zero silent drift across `DeepSurv` survival probabilities, optimizer momentum, or learning-rate schedules across PyTorch versions (`local 2.15` vs `Kaggle CUDA`):

1. **`model_state_dict`:** Exact `nn.Module` parameters.
2. **`optimizer_state_dict`:** Optimizer step counters & adaptive moments (`AdamW`).
3. **`scheduler_state_dict`:** LR schedule state (`None` if constant LR).
4. **`breslow_baseline` *(Mandatory for `DeepSurv` / `MC0013`)*:** Training-fitted cumulative baseline hazard (`unique_times`, `cum_hazard` lists) so $\hat{S}(t \mid x)$ calibration survives reload untouched.
5. **`discrete_time_grid` *(Mandatory for `LogisticHazard` / `DeepHit`)*:** Frozen quantile bin edges $\tau_0, \dots, \tau_M$.
6. **`rng_states`:** `torch_cpu_rng`, optional `torch_cuda_rng`, `numpy_rng` bit-state, & `python_rng` state.
7. **`lineage`:** `experiment_id`, `run_id`, `epoch`, `config_hash`, `release_manifest_sha256`, `val_metrics`, & `model_config` kwargs.

---

## 3. Integrity Verification & Interruption Recovery Protocol

1. **Pre-Restore SHA-256 Check:** `load_and_verify_checkpoint()` computes file SHA-256 before loading tensors and **raises `ValueError` immediately** on hash mismatch (`corrupted download / truncated upload`).
2. **Mid-Run Interruption Recovery:** On Kaggle disconnect or timeout:
   - Never overwrite failed logs or mutate `EXP####/config.yaml`.
   - Allocate next `RUN####`, verify backup `.pt` SHA-256, restore `(model, optimizer, scheduler, breslow, rng_states)`, and log exact restoration event & parity check (`T16`).
3. **Zero `Sealed Test` Contamination:** Neither saving nor checkpoint selection (`best_val`) may ever access `SPLIT0001/test` before `STEP-031` (`G11` PASS).
