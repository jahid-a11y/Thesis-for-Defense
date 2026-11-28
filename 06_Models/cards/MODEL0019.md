# `MODEL0019` — `EXP0014:gated_learnable_token` (`MC0013` / `T5_Proposed`)

- **TemplateID:** `T17` (`v1.0.0`)
- **Owner:** Jahidul Islam (`232-15-258`) | **Date:** `2026-11-29`
- **Status:** `G10_Audited_Eligible` *(Validation audit only; `Sealed Test` locked prior to `G11`)*
- **Traceability:** Experiment `EXP0014`, Commit `2205d5f`, Release `REL0001` (`PP0001`), Checkpoints `CKPT0071;CKPT0072;CKPT0073;CKPT0074;CKPT0075`
- **Validation Discrimination:** `Uno C = 0.6861 +/- 0.0049` | `Harrell C = 0.6827` | `AUC@60m = 0.7416` | `AUC@120m = 0.6997`
- **Validation Calibration:** `IBS = 0.1766` (`BSS = 0.1040`) | `O:E@60m = 0.961` | `D-cal p = 0.072` | `Logit@60m Slope = 0.568`
- **Limitations & Bounded Scope:** Evaluated exclusively on `METABRIC REL0001 Val (n=295)` prior to `G11` freeze; predictive risk association only (no causal claims).
