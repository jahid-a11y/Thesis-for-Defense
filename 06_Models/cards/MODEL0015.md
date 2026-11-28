# `MODEL0015` — `EXP0012:primary` (`MC0015` / `T5_Proposed`)

- **TemplateID:** `T17` (`v1.0.0`)
- **Owner:** Jahidul Islam (`232-15-258`) | **Date:** `2026-11-29`
- **Status:** `G10_Audited_Eligible` *(Validation audit only; `Sealed Test` locked prior to `G11`)*
- **Traceability:** Experiment `EXP0012`, Commit `2205d5f`, Release `REL0001` (`PP0001`), Checkpoints `CKPT0051;CKPT0052;CKPT0053;CKPT0054;CKPT0055`
- **Validation Discrimination:** `Uno C = 0.6646 +/- 0.0204` | `Harrell C = 0.6559` | `AUC@60m = 0.7026` | `AUC@120m = 0.6849`
- **Validation Calibration:** `IBS = 0.1856` (`BSS = 0.0584`) | `O:E@60m = 1.014` | `D-cal p = 0.062` | `Logit@60m Slope = 1.919`
- **Limitations & Bounded Scope:** Evaluated exclusively on `METABRIC REL0001 Val (n=295)` prior to `G11` freeze; predictive risk association only (no causal claims).
