# Session Diary — `S08 / STEP-017 & STEP-018` Endpoint QA & `FEATREL0001–0003` Freeze (`2026-11-28`)

- **TemplateID:** `T03` (`v1.0.0`)
- **Date:** `2026-11-28`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Stage / Step:** `S08 / STEP-017–018` -> **`FEATREL0001–0003` Frozen (`G06 PASS`, `2026-11-28`)**

## 1. Key Findings & Deliverables Completed
1. **Reverse-KM Follow-Up & Subtype Symmetry (`STEP-017`, [endpoint_audit.md](../../04_Features_Endpoints/reviews/endpoint_audit.md)):**
   - `DS0001` (`n = 1,975`): Reverse-KM median **`155.40` mo** (`IQR 103.80–211.93` mo); tight symmetry across all `PAM50` strata (`LumA 157.73`, `LumB 153.20`, `Her2 174.80`, `Basal 155.73`, `claudin-low 148.57`, `Normal 152.30`).
   - `DS0002` (`Option A 1,016` / `Full 1,053`): Reverse-KM median **`30.34` mo** / `30.97` mo (`1` `4`-day `PFS>OS` discrepancy documented).
   - `DS0003` (`3,273` deduped `OS`): Reverse-KM median **`54.77` mo** (`IQR 42.64–67.42` mo).
2. **Competing-Risk CIF vs Naive KM (`RISK03` Quantified):**
   - `DS0001` `120` mo: Naive KM = `36.99%` vs Aalen-Johansen Relapse CIF = `35.54%` (`+1.45%` inflation), while Competing Non-Relapse Death CIF = **`11.63%`** (`195/698` `LumA` patients exited via competing non-relapse death!). Confirms parallel `DeepSurv` + `DeepHit` (`K ∈ {0,1,2}`) evaluation protocol.
3. **Immutable `FEATREL0001–0003` Candidate Freeze (`STEP-018`):**
   - Exported local `.gitignore`d manifests inside `04_Features_Endpoints/restricted/` via [endpoint_qa.py](../../src/relapse_net/features/endpoint_qa.py).
   - Populated [feature_releases.csv](../../04_Features_Endpoints/feature_releases.csv) with `LeakageBlacklistHash`, `FeatureMapHash`, and closed **`G06 PASS`** (`ASSESS0006`) in [feature_release_audit.md](../../04_Features_Endpoints/reviews/feature_release_audit.md) & [G06_assessment_2026-11-28.md](../reviews/G06_assessment_2026-11-28.md) with Supervisor (`Dr. Md. Ali Hossain`) approval reported on `2026-11-28`.

## 2. Next Stage (`S09 / STEP-019`)
- Design & unit-test fit-isolated preprocessing (`STEP-019`, `PP0001`, synthetic tests only -> `UD06`) BEFORE executing real Train/Val/Test grouped split (`STEP-020`, `G07`) and train-only fit/transform (`STEP-021`, `REL0001`, `G08`).
