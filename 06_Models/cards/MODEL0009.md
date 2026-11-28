# `MODEL0009` — `EXP0008:primary` (`MC0011` / `T4_NaiveFusion`)

- **TemplateID:** `T17` (`v1.0.0`)
- **Owner:** Jahidul Islam (`232-15-258`) | **Date:** `2026-11-29`
- **Status:** `G10_Audited_Eligible` *(Validation audit only; `Sealed Test` locked prior to `G11`)*
- **Traceability:** Experiment `EXP0008`, Commit `2205d5f`, Release `REL0001` (`PP0001`), Checkpoints `CKPT0021;CKPT0022;CKPT0023;CKPT0024;CKPT0025`
- **Validation Discrimination:** `Uno C = 0.6808 +/- 0.0065` | `Harrell C = 0.6785` | `AUC@60m = 0.7419` | `AUC@120m = 0.6932`
- **Validation Calibration:** `IBS = 0.1776` (`BSS = 0.0989`) | `O:E@60m = 0.926` | `D-cal p = 0.014` | `Logit@60m Slope = 0.647`
- **Limitations & Bounded Scope:** Evaluated exclusively on `METABRIC REL0001 Val (n=295)` prior to `G11` freeze; predictive risk association only (no causal claims).
