# `MODEL0007` — `EXP0007:primary` (`MC0010` / `T3_UnimodalDeep`)

- **TemplateID:** `T17` (`v1.0.0`)
- **Owner:** Jahidul Islam (`232-15-258`) | **Date:** `2026-11-29`
- **Status:** `G10_Audited_Eligible` *(Validation audit only; `Sealed Test` locked prior to `G11`)*
- **Traceability:** Experiment `EXP0007`, Commit `2205d5f`, Release `REL0001` (`PP0001`), Checkpoints `CKPT0011;CKPT0012;CKPT0013;CKPT0014;CKPT0015`
- **Validation Discrimination:** `Uno C = 0.6663 +/- 0.0086` | `Harrell C = 0.6652` | `AUC@60m = 0.7384` | `AUC@120m = 0.6849`
- **Validation Calibration:** `IBS = 0.1786` (`BSS = 0.0938`) | `O:E@60m = 0.922` | `D-cal p = 0.049` | `Logit@60m Slope = 0.702`
- **Limitations & Bounded Scope:** Evaluated exclusively on `METABRIC REL0001 Val (n=295)` prior to `G11` freeze; predictive risk association only (no causal claims).
