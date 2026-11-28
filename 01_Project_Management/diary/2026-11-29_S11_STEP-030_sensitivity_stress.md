# Research Diary — S11 / STEP-030: `EXP0017` Boundary, `EXP0018` Stress & `PP0002/TxSens` Releases

- **Date:** `2026-11-29`
- **Stage / Step:** `S11` / `STEP-030` (`G10 PASS` commit `9589ccc`)
- **Owner:** Jahidul Islam (`232-15-258`)

## Executed Results & Scientific Takeaways (`Val` Only, Zero Test Exposure)

1. **`EXP0018` (`MCAR/MAR/MNAR` + `Whole-Omics Block-Dropout` Stress Suite):**
   - Under `52.5%` MNAR missingness (`mnar_525permille`), frozen `MODEL0013` (`0.6681`) and `MODEL0011` (`0.6701`) preserve clear margin over `RSF_Zero` (`0.6554`), `RSF_MICE` (`0.6532`), and `RSF_KNN` (`0.6540`).
   - Under whole-omics dropout (`mrna_drop`, `cna_drop`, `dual_omics_drop`), `-1e9` key masking (`MODEL0013`) cleanly beats untrained `learnable_token` (`MODEL0019`: `0.6536 vs 0.6371`, `0.6756 vs 0.6594`, `0.6294 vs 0.6089`), resolving `GAP0005` on real `METABRIC` data.
2. **`EXP0017` (Boundary Sensitivity):**
   - Excluding `Stage 4` (`Train=5, Val=3`) preserves `MODEL0013` stability (`0.6943 -> 0.6937`, `IBS 0.1729 -> 0.1713`); audited exact `3` `T=0` recurred patients omitted from `1,975` (`-> 1,978`).
3. **`EXP0015 (PP0002)` & `EXP0016 (REL0001_TxSens)`:**
   - Materialized strictly `Train+Val`-only archive `05_Preprocessing/processed/S11_STEP030_kaggle_train_val.zip` (`75.2 MB`, zero `Test` files) and verified Tier 1 `RSF` (`PP0001 0.6850` vs `IterQuant 0.6779` vs `kNN2048 0.6777` vs `Med1024 0.6612` vs `TxSens 0.6766`).
   - Full summaries archived in [step030_sensitivity_summary.md](../../07_Experiments/step030_sensitivity_summary.md).
