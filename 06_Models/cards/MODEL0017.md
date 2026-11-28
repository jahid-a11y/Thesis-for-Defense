# `MODEL0017` — `EXP0013:primary` (`MC0013` / `T5_Proposed`)

- **TemplateID:** `T17` (`v1.0.0`)
- **Owner:** Jahidul Islam (`232-15-258`) | **Date:** `2026-11-29`
- **Status:** `G10_Audited_Eligible` *(Validation audit only; `Sealed Test` locked prior to `G11`)*
- **Traceability:** Experiment `EXP0013`, Commit `2205d5f`, Release `REL0001` (`PP0001`), Checkpoints `CKPT0061;CKPT0062;CKPT0063;CKPT0064;CKPT0065`
- **Validation Discrimination:** `Uno C = 0.6679 +/- 0.0058` | `Harrell C = 0.6642` | `AUC@60m = 0.7271` | `AUC@120m = 0.6703`
- **Validation Calibration:** `IBS = 0.1821` (`BSS = 0.0763`) | `O:E@60m = 0.932` | `D-cal p = 0.133` | `Logit@60m Slope = 0.576`
- **Limitations & Bounded Scope:** Evaluated exclusively on `METABRIC REL0001 Val (n=295)` prior to `G11` freeze; predictive risk association only (no causal claims).
