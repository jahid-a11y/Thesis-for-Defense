# `MODEL0011` — `EXP0009:primary` (`MC0012` / `T4_NaiveFusion`)

- **TemplateID:** `T17` (`v1.0.0`)
- **Owner:** Jahidul Islam (`232-15-258`) | **Date:** `2026-11-29`
- **Status:** `G10_Audited_Eligible` *(Validation audit only; `Sealed Test` locked prior to `G11`)*
- **Traceability:** Experiment `EXP0009`, Commit `2205d5f`, Release `REL0001` (`PP0001`), Checkpoints `CKPT0031;CKPT0032;CKPT0033;CKPT0034;CKPT0035`
- **Validation Discrimination:** `Uno C = 0.6804 +/- 0.0064` | `Harrell C = 0.6775` | `AUC@60m = 0.7436` | `AUC@120m = 0.6971`
- **Validation Calibration:** `IBS = 0.1752` (`BSS = 0.1112`) | `O:E@60m = 0.926` | `D-cal p = 0.130` | `Logit@60m Slope = 0.652`
- **Limitations & Bounded Scope:** Evaluated exclusively on `METABRIC REL0001 Val (n=295)` prior to `G11` freeze; predictive risk association only (no causal claims).
