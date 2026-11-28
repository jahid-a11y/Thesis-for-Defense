# Feature & Endpoint Release Audit — `FEATREL0001–0003` (`STEP-018`, `G06 PASS`)

- **TemplateID:** `T10` (`v1.0.0`)
- **Entity Versions Assessed:** `FEATREL0001` (`DS0001` Primary), `FEATREL0002` (`DS0002` External Multi-Omics), `FEATREL0003` (`DS0003` External `OS` Calibration)
- **Date:** `2026-11-28`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Stage / Gate:** `S08 / STEP-018` -> **`G06 PASS`** (`Supervisor Approval Reported 2026-11-28`)
- **Prerequisite QA Reports:** [biological_coherence_qa.md](./biological_coherence_qa.md) (`STEP-016`), [endpoint_audit.md](./endpoint_audit.md) (`STEP-017`)

---

## 1. Immutable Lineage & Cryptographic Checksums (`Zero Outcome Feature Screening`)

- **`LeakageBlacklistHash` (`04_Features_Endpoints/leakage_firewall.csv`):** `D8D4291BE579A4FAA2BCEF62454C4A66CCEB047A7C1AD688A0D8BE5B276948A7`
- **`FeatureMapHash` (`04_Features_Endpoints/features.csv`):** `3F74BDE28A791BD22892D7348ED75BC1CD73DD4725CEF20062561FE0C849FCAB`

| ReleaseID | Cohort | Eligible `N` (Primary / Sens.) | `D_clin` | `D_mol` (Structured + Omics) | Restricted Endpoint Artifact (`.gitignore`d) & Exact SHA-256 |
|---|---|---|---:|---|---|
| **`FEATREL0001`** | `DS0001` (`METABRIC`) | **`1,975`** (`800` relapse, `431` comp. death, `744` alive; sens `1,978` / `1,965` / `2,376`) | **`11`** | **`9` + `20,384` mRNA + `22,542` CNA** (`18,136` overlap) | `restricted/FEATREL0001_DS0001_endpoints_cleaned.csv` (`53694EBBCD78E23B500200A9975CA22AF0F15EFE539531090B0E7622E7EFA9A9`) |
| **`FEATREL0002`** | `DS0002` (`TCGA-BRCA`) | **`1,016`** Option A (`126` PFS events; full sens **`1,053`** [`143`]) | **`7`** | **`6` + `20,430` mRNA (`18,725` shared) + `25,087` CNA (`21,996` shared)** | `restricted/FEATREL0002_DS0002_endpoints_cleaned.csv` (`A861854514B0954CD19389F6695256256AA1326AA091B09374E29051BB0CBBB6`) |
| **`FEATREL0003`** | `DS0003` (`SCAN-B`) | **`3,273`** deduped (`336` OS events; `136 *repl` dropped) | **`5`** | **`5` + `30,865` RNA (`18,505` shared; `0` CNA)** | `restricted/FEATREL0003_DS0003_endpoints_cleaned.csv` (`B34E4F5565BD8C1BF85B7935306BAEBA080969684DAD6F9B3C6FA4913F50151F`) |

---

## 2. Pre-Split Integrity & Reconciliation Sign-Off Checks

1. **Zero Outcome/Target/Treatment Leakage in `X_primary`:** Verified via [test_leakage_firewall.py](../../tests/test_leakage_firewall.py) (`100%` of raw columns mapped; `assert_valid_predictor_partition` passes on all 3 releases; treatment indicators excluded in primary tensors under `UD04`).
2. **Biological Coherence & Unit Normalization Resolved (`STEP-016`):**
   - `DS0001` raw `NPI` mixed scaling (`1,833` at `0.002*mm` vs `161` at `0.02*mm`) documented & resolved via deterministic `compute_canonical_npi()` alongside `"Positve" -> "Positive"` `ER_IHC` normalization.
   - `DS0003` `5` rows with `tumor size == 0.0` mm flagged/quarantined deterministically without peeking at outcomes.
3. **Survival Endpoint Completeness & Competing Risks Verified (`STEP-017`):**
   - `DS0001` `1,980 = 1,975 + 5` reconciled; `0` `T_RFS > T_OS` violations; Reverse-KM follow-up `155.40` mo (`148.6–174.8` mo across all `PAM50` strata); `120`-mo competing death CIF `11.63%` mandates parallel `DeepHit` (`K ∈ {0,1,2}`) + `IPCW` horizons `{36, 60, 120}` mo.
   - `DS0002` Option A (`1,016`) & `DS0003` (`3,273`) restricted strictly to `36/60` mo confirmatory external checks (`120` mo exploratory in TCGA due to `n_at_risk = 33`).
4. **Zero Pre-Split Cross-Patient Statistical Fitting:** Zero imputers, scalers, gene variance filters, or PCA components computed in `FEATREL0001–0003` (reserved cleanly for `STEP-019` / `STEP-021` strictly on `SPLIT0001/train`).
