# `MODEL0006` — `EXP0006:logistic_hazard` (`MC0009` / `T3_UnimodalDeep`)

- **TemplateID:** `T17` (`v1.0.0`)
- **Owner:** Jahidul Islam (`232-15-258`) | **Date:** `2026-11-29`
- **Status:** `G10_Audited_Eligible` *(Validation audit only; `Sealed Test` locked prior to `G11`)*
- **Traceability:** Experiment `EXP0006`, Commit `2205d5f`, Release `REL0001` (`PP0001`), Checkpoints `CKPT0006;CKPT0007;CKPT0008;CKPT0009;CKPT0010`
- **Validation Discrimination:** `Uno C = 0.6211 +/- 0.0082` | `Harrell C = 0.6208` | `AUC@60m = 0.6578` | `AUC@120m = 0.6262`
- **Validation Calibration:** `IBS = 0.1837` (`BSS = 0.0683`) | `O:E@60m = 1.060` | `D-cal p = 0.456` | `Logit@60m Slope = 0.623`
- **Limitations & Bounded Scope:** Evaluated exclusively on `METABRIC REL0001 Val (n=295)` prior to `G11` freeze; predictive risk association only (no causal claims).
