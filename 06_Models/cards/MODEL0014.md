# `MODEL0014` — `EXP0011:primary` (`MC0014` / `T5_Proposed`)

- **TemplateID:** `T17` (`v1.0.0`)
- **Owner:** Jahidul Islam (`232-15-258`) | **Date:** `2026-11-29`
- **Status:** `G10_Audited_Eligible` *(Validation audit only; `Sealed Test` locked prior to `G11`)*
- **Traceability:** Experiment `EXP0011`, Commit `2205d5f`, Release `REL0001` (`PP0001`), Checkpoints `CKPT0046;CKPT0047;CKPT0048;CKPT0049;CKPT0050`
- **Validation Discrimination:** `Uno C = 0.6778 +/- 0.0088` | `Harrell C = 0.6723` | `AUC@60m = 0.7239` | `AUC@120m = 0.6908`
- **Validation Calibration:** `IBS = 0.1777` (`BSS = 0.0987`) | `O:E@60m = 1.021` | `D-cal p = 0.085` | `Logit@60m Slope = 0.506`
- **Limitations & Bounded Scope:** Evaluated exclusively on `METABRIC REL0001 Val (n=295)` prior to `G11` freeze; predictive risk association only (no causal claims).
