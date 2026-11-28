# `MODEL0018` — `EXP0014:primary` (`MC0013` / `T5_Proposed`)

- **TemplateID:** `T17` (`v1.0.0`)
- **Owner:** Jahidul Islam (`232-15-258`) | **Date:** `2026-11-29`
- **Status:** `G10_Audited_Eligible` *(Validation audit only; `Sealed Test` locked prior to `G11`)*
- **Traceability:** Experiment `EXP0014`, Commit `2205d5f`, Release `REL0001` (`PP0001`), Checkpoints `CKPT0066;CKPT0067;CKPT0068;CKPT0069;CKPT0070`
- **Validation Discrimination:** `Uno C = 0.6846 +/- 0.0054` | `Harrell C = 0.6816` | `AUC@60m = 0.7392` | `AUC@120m = 0.6980`
- **Validation Calibration:** `IBS = 0.1767` (`BSS = 0.1038`) | `O:E@60m = 0.960` | `D-cal p = 0.068` | `Logit@60m Slope = 0.569`
- **Limitations & Bounded Scope:** Evaluated exclusively on `METABRIC REL0001 Val (n=295)` prior to `G11` freeze; predictive risk association only (no causal claims).
