# 05_Preprocessing

- **Purpose:** Fit-on-training-only imputers, scalers, encoders & verification reports
- **Owner:** Implementer
- **Governing OS section:** OS §4.4
- **Expected inputs:** FEATREL#### (`FEATREL0001–0003` frozen `G06 PASS`), SPLIT#### (`STEP-020`)
- **Current artifacts (`STEP-019`):** `specs/pipeline.md` (`T11`), `configs/PP0001.yaml` (`UD06` draft), fit-isolated modules (`src/relapse_net/preprocessing/tabular.py`, `omics.py`) + synthetic isolation tests (`tests/test_preprocessing.py` — **0 real cohort fit prior to `STEP-020` split!**)
- **Expected outputs (`STEP-021` / `G08`):** `PP0001` fit states, validation report `reports/PP0001.md`, `preprocessing_registry.csv` & `REL0001`
- **Storage & sensitivity policy:** Serialized fit states & tensors gitignored
