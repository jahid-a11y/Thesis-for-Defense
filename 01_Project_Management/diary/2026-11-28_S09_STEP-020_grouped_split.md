# Session Diary — `S09 / STEP-020` Leakage-Safe Grouped Split `SPLIT0001` (`2026-11-28`)

- **TemplateID:** `T03` (`v1.0.0`)
- **Date:** `2026-11-28`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Stage / Step:** `S09 / STEP-020` -> **`G07 PASS`** (`ASSESS0007`, `SPLIT0001` Approved `2026-11-28`) -> Launching `STEP-021` (`REL0001`)

## 1. Actions Executed
1. **Ratified `UD06` Operational Choices & `UD07` `70/15/15` Ratio:**
   - Locked `PP0001` baseline choices in [DEC0006.md](../decision_log/DEC0006.md) (`UD06`, Supervisor at `G08`) and selected `70% / 15% / 15%` grouped stratified split in [DEC0007.md](../decision_log/DEC0007.md) (`UD07`).
2. **Materialized & Verified `SPLIT0001` ([grouped_split.py](../../src/relapse_net/splits/grouped_split.py), [report.md](../../03_Datasets/splits/SPLIT0001/report.md)):**
   - Connected-component Union-Find graph identified `1,974` components across `1,975` `FEATREL0001` patients (`1` identical clinical-signature pair kept atomically in the same partition).
   - **Balance Proof:** `Train = 1,385` (`40.65%` relapse, `21.81%` comp. death, `154.00`m Rev-KM) | `Val = 295` (`40.00%`, `21.69%`, `160.90`m) | `Sealed Test = 295` (`40.34%`, `22.03%`, `154.70`m).
   - **Custody Seal:** `SPLIT0001/manifest.csv` `.gitignore`d & read-only (`0o444`, `SHA256 = B64193DC2A4B3DBE8A908F3CC78A659FBC278A6D1B9D05718AFB679BECEDD08A`); `Test` lockbox hash = `2816E9F26AC73C8B57CEC855DC357DD7822772D2C311D4FE7847FE4DFB8B3691`.
3. **Closed `G07 PASS` (`ASSESS0007`):** Authored [test_splits.py](../../tests/test_splits.py) and ratified **`G07 PASS`** in [G07_assessment_2026-11-28.md](../reviews/G07_assessment_2026-11-28.md) with Supervisor (`Dr. Md. Ali Hossain`) & Data Lead approval reported on `2026-11-28`.

## 2. Next Step (`STEP-021` -> `G08`)
- Execute **`STEP-021`**: Fit `PP0001` strictly on `SPLIT0001/train` (`n = 1,385`), transform `Train`/`Val`/`Sealed Test` cleanly into `.gitignore`d `REL0001`, run `tests/test_release_integrity.py`, & prepare **`G08`**.
