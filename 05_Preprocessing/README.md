# 05_Preprocessing

- **Purpose:** Fit-on-training-only imputers, scalers, encoders & verification reports
- **Owner:** Implementer
- **Governing OS section:** OS §4.4
- **Expected inputs:** FEATREL#### (`FEATREL0001–0003` frozen `G06 PASS`), SPLIT#### (`STEP-020`)
- **Current artifacts (`STEP-019`–`STEP-021`):** `specs/pipeline.md` (`T11`), `configs/PP0001.yaml` (`UD06`), fit-isolated modules (`src/relapse_net/preprocessing/tabular.py`, `omics.py`, `materialize_release.py`), `reports/PP0001.md`, `preprocessing_registry.csv` (`PP0001` train-fitted only), and `.gitignore`d fit states / `REL0001`
- **Expected outputs (`STEP-021` / `G08`):** `PP0001` fit states (`fit_states/`), validation report `reports/PP0001.md`, `preprocessing_registry.csv`, & `REL0001` (`03_Datasets/releases.csv`, **`G08 PASS 2026-11-28`**)
- **Storage & sensitivity policy:** Serialized fit states & tensors gitignored
