# 03_Datasets

- **Purpose:** Dataset discovery, provenance audit (15,054 vs METABRIC), DUA, grouped splits, releases
- **Owner:** Data Steward
- **Governing OS section:** OS §4, §10
- **Expected inputs:** Authorized cohorts
- **Expected outputs:** `DS0001–0003` (`G04 PASS`), `SPLIT0001` (`70/15/15` grouped stratified split in `splits/SPLIT0001/report.md`, `manifest.csv` `.gitignore`d & read-only), `REL0001` (`releases.csv` & `.gitignore`d `05_Preprocessing/processed/REL0001/`, **`G08 PASS 2026-11-28`**)
- **Storage & sensitivity policy:** Raw data & patient IDs strictly gitignored
