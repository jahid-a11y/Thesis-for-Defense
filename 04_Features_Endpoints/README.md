# 04_Features_Endpoints

- **Purpose:** Clinical-molecular ontology, Target & Outcome Leakage Firewall, endpoint QA
- **Owner:** Feature & Clinical Leads
- **Governing OS section:** OS §4.2-§4.3, §6.1-§6.2
- **Expected inputs:** DS#### schema (`DS0001–DS0003` audited at `G04 PASS`)
- **Current artifacts (`STEP-014`–`STEP-015`):** `features.csv` (`125` classified variables/omics tensors), `leakage_firewall.csv` (`100` rules), `biological_reference.md`, `endpoint_spec.md` (`T09`, `UD05` draft), programmatic modules (`src/relapse_net/features/leakage_firewall.py`, `endpoint_builder.py`) + unit tests
- **Expected outputs (`STEP-016–018`):** `biological_coherence_qa.md`, `endpoint_audit.md`, `FEATREL0001` (`feature_releases.csv`), `G05`/`G06` QA reports
- **Storage & sensitivity policy:** No leaked outcomes; restricted tables excluded
