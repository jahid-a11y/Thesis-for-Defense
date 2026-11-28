# `MODEL0010` — `EXP0008:logistic_hazard` (`MC0011` / `T4_NaiveFusion`)

- **TemplateID:** `T17` (`v1.0.0`)
- **Owner:** Jahidul Islam (`232-15-258`) | **Date:** `2026-11-29`
- **Status:** `G10_Audited_Eligible` *(Validation audit only; `Sealed Test` locked prior to `G11`)*
- **Traceability:** Experiment `EXP0008`, Commit `2205d5f`, Release `REL0001` (`PP0001`), Checkpoints `CKPT0026;CKPT0027;CKPT0028;CKPT0029;CKPT0030`
- **Validation Discrimination:** `Uno C = 0.6757 +/- 0.0086` | `Harrell C = 0.6715` | `AUC@60m = 0.7332` | `AUC@120m = 0.6891`
- **Validation Calibration:** `IBS = 0.1798` (`BSS = 0.0877`) | `O:E@60m = 1.039` | `D-cal p = 0.244` | `Logit@60m Slope = 0.412`
- **Limitations & Bounded Scope:** Evaluated exclusively on `METABRIC REL0001 Val (n=295)` prior to `G11` freeze; predictive risk association only (no causal claims).
