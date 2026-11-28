# `MODEL0008` — `EXP0007:logistic_hazard` (`MC0010` / `T3_UnimodalDeep`)

- **TemplateID:** `T17` (`v1.0.0`)
- **Owner:** Jahidul Islam (`232-15-258`) | **Date:** `2026-11-29`
- **Status:** `G10_Audited_Eligible` *(Validation audit only; `Sealed Test` locked prior to `G11`)*
- **Traceability:** Experiment `EXP0007`, Commit `2205d5f`, Release `REL0001` (`PP0001`), Checkpoints `CKPT0016;CKPT0017;CKPT0018;CKPT0019;CKPT0020`
- **Validation Discrimination:** `Uno C = 0.6672 +/- 0.0095` | `Harrell C = 0.6665` | `AUC@60m = 0.7365` | `AUC@120m = 0.6867`
- **Validation Calibration:** `IBS = 0.1824` (`BSS = 0.0748`) | `O:E@60m = 1.077` | `D-cal p = 0.042` | `Logit@60m Slope = 0.404`
- **Limitations & Bounded Scope:** Evaluated exclusively on `METABRIC REL0001 Val (n=295)` prior to `G11` freeze; predictive risk association only (no causal claims).
