# environment

- **Purpose:** Dependency locks & hardware inventory
- **Owner:** Implementer / All executors
- **Governing OS section:** OS §10.2
- **Expected inputs:** source_commit, requirements
- **Expected outputs:** Locked deps (`environment/data/` Phase-1 & `environment/model/` Phase-2 `requirements.lock` + `versions.md` + `verify_model_env.py`), verification logs
- **Storage & sensitivity policy:** Safe metadata only (no tokens/secrets)
