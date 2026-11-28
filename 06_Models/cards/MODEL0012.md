# `MODEL0012` — `EXP0009:logistic_hazard` (`MC0012` / `T4_NaiveFusion`)

- **TemplateID:** `T17` (`v1.0.0`)
- **Owner:** Jahidul Islam (`232-15-258`) | **Date:** `2026-11-29`
- **Status:** `G10_Audited_Eligible` *(Validation audit only; `Sealed Test` locked prior to `G11`)*
- **Traceability:** Experiment `EXP0009`, Commit `2205d5f`, Release `REL0001` (`PP0001`), Checkpoints `CKPT0036;CKPT0037;CKPT0038;CKPT0039;CKPT0040`
- **Validation Discrimination:** `Uno C = 0.6819 +/- 0.0074` | `Harrell C = 0.6788` | `AUC@60m = 0.7484` | `AUC@120m = 0.6987`
- **Validation Calibration:** `IBS = 0.1766` (`BSS = 0.1041`) | `O:E@60m = 0.922` | `D-cal p = 0.212` | `Logit@60m Slope = 0.383`
- **Limitations & Bounded Scope:** Evaluated exclusively on `METABRIC REL0001 Val (n=295)` prior to `G11` freeze; predictive risk association only (no causal claims).
