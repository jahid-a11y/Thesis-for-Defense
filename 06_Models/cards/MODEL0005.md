# `MODEL0005` — `EXP0006:primary` (`MC0009` / `T3_UnimodalDeep`)

- **TemplateID:** `T17` (`v1.0.0`)
- **Owner:** Jahidul Islam (`232-15-258`) | **Date:** `2026-11-29`
- **Status:** `G10_Audited_Eligible` *(Validation audit only; `Sealed Test` locked prior to `G11`)*
- **Traceability:** Experiment `EXP0006`, Commit `2205d5f`, Release `REL0001` (`PP0001`), Checkpoints `CKPT0001;CKPT0002;CKPT0003;CKPT0004;CKPT0005`
- **Validation Discrimination:** `Uno C = 0.6225 +/- 0.0055` | `Harrell C = 0.6199` | `AUC@60m = 0.6552` | `AUC@120m = 0.6235`
- **Validation Calibration:** `IBS = 0.1851` (`BSS = 0.0612`) | `O:E@60m = 0.991` | `D-cal p = 0.144` | `Logit@60m Slope = 0.720`
- **Limitations & Bounded Scope:** Evaluated exclusively on `METABRIC REL0001 Val (n=295)` prior to `G11` freeze; predictive risk association only (no causal claims).
