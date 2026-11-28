# `MODEL0016` — `EXP0012:single_risk_k1` (`MC0015` / `T5_Proposed`)

- **TemplateID:** `T17` (`v1.0.0`)
- **Owner:** Jahidul Islam (`232-15-258`) | **Date:** `2026-11-29`
- **Status:** `G10_Audited_Eligible` *(Validation audit only; `Sealed Test` locked prior to `G11`)*
- **Traceability:** Experiment `EXP0012`, Commit `2205d5f`, Release `REL0001` (`PP0001`), Checkpoints `CKPT0056;CKPT0057;CKPT0058;CKPT0059;CKPT0060`
- **Validation Discrimination:** `Uno C = 0.6761 +/- 0.0040` | `Harrell C = 0.6701` | `AUC@60m = 0.7277` | `AUC@120m = 0.6901`
- **Validation Calibration:** `IBS = 0.1791` (`BSS = 0.0916`) | `O:E@60m = 0.857` | `D-cal p = 0.016` | `Logit@60m Slope = 0.643`
- **Limitations & Bounded Scope:** Evaluated exclusively on `METABRIC REL0001 Val (n=295)` prior to `G11` freeze; predictive risk association only (no causal claims).
