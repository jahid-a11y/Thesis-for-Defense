# 04_Features_Endpoints

- **Purpose:** Clinical-molecular ontology, Target & Outcome Leakage Firewall, endpoint QA
- **Owner:** Feature & Clinical Leads
- **Governing OS section:** OS §4.2-§4.3, §6.1-§6.2
- **Expected inputs:** DS#### schema (`DS0001–DS0003` audited at `G04 PASS`)
- **Current artifacts (`STEP-014`–`STEP-018`):** `features.csv` (`125` entries), `leakage_firewall.csv` (`100` rules), `feature_releases.csv` (`FEATREL0001–0003`, **`G06 PASS`**), `biological_reference.md`, `endpoint_spec.md` (`G05 PASS`), `reviews/biological_coherence_qa.md`, `reviews/endpoint_audit.md`, `reviews/feature_release_audit.md`, restricted `.gitignore`d cleaned endpoint exports (`restricted/`), programmatic modules (`leakage_firewall.py`, `endpoint_builder.py`, `feature_harmony.py`, `endpoint_qa.py`) + unit tests
- **Next stage (`STEP-019`–`STEP-021` / `S09`, Unlocked via `G06 PASS`):** Fit-isolated preprocessing design (`UD06`) & grouped stratified split (`STEP-020` / `G07`) -> fit-on-train `REL0001` (`STEP-021` / `G08`)
- **Storage & sensitivity policy:** No leaked outcomes; restricted tables excluded
