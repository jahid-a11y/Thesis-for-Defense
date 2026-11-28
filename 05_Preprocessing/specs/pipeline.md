# Fit-Isolated Preprocessing & Heterogeneous Representation Specification (`STEP-019`, `UD06`)

- **TemplateID:** `T11` (`v1.0.0`)
- **EntityID:** `PP0001` (`Candidate Spec Pending Train Split SPLIT0001 at STEP-020 -> Fit Execution at STEP-021`)
- **Date:** `2026-11-28`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Stage / Gate:** `S09 / STEP-019` (`UD06`) — Prerequisites `FEATREL0001–0003` (`G06 PASS`, `05d6521`)
- **Governing Section:** `CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md` §4.4; `CANCER_RELAPSE_PROJECT_EXECUTION_BLUEPRINT.md` `STEP-019`
- **Config & Modules:** [PP0001.yaml](../configs/PP0001.yaml), [tabular.py](../../src/relapse_net/preprocessing/tabular.py), [omics.py](../../src/relapse_net/preprocessing/omics.py), [test_preprocessing.py](../../tests/test_preprocessing.py)

---

## 1. Strict Split-Before-Fit Chronology (Zero Leakage Guarantee)

1. **Deterministic Per-Record Only (`STEP-016` — Pre-Split Safe):** `"Positve" -> "Positive"`, `"BRCA_LumA" -> "LumA"`, `"G1/G2/G3" -> 1/2/3`, sentinel `NA -> NaN`, `compute_canonical_npi()`, `SCAN-B tumor size <= 0 -> NaN`, duplicate gene symbol reduction (`median` per sample).
2. **Grouped Stratified Split FIRST (`STEP-020` / `G07`):** Partition `FEATREL0001` (`n = 1,975`) into `Train / Val / Sealed Test` (`SPLIT0001`) **before fitting any cross-sample statistic**.
3. **Train-Only Fit & Frozen Transform (`STEP-021` / `REL0001`):** Every imputer, scaler, quantile grid, categorical vocabulary, gene NaN filter, winsor bound, and unsupervised MAD gene selector in `PP0001` is `.fit()` **strictly on `SPLIT0001/train`** (and inside inner CV folds), serialized with exact `FitStateHash`, and applied verbatim via `.transform()` to `Train`, `Val`, and `Test`.

---

## 2. Heterogeneous Branch Pipeline (`PP0001` Baseline + `STEP-030` Ablations)

| Branch / Domain | Baseline (`PP0001`, `UD06`) | Ablation Candidates (`STEP-030`) | Specific Audit Issues Cured (`STEP-013/016`) |
|---|---|---|---|
| **Clinical Numeric (`Modality A`)** | `log1p` on right-skewed `TUMOR_SIZE`, `LYMPH_NODES_EXAMINED_POSITIVE`; binary flags `is_missing_<col>`; train-only **`median`** imputer + **`standard`** scaler | **`knn` (`k=5`)**, **`iterative_ridge` (`MICE`-like)**; **`robust`** & **`quantile`** (`101`-bin) scalers | Preserves structured missingness (`TUMOR_STAGE` `28.74%`, `CELLULARITY` `23.60%`, `SCAN-B` `0`mm `size` outliers) without test leakage |
| **Clinical & Struct. Molecular Categoricals** | Token `0 = <MISSING>`, `1 = <UNK>`, train-only frequency vocabulary (`min_freq = 5`) for `nn.Embedding` lookup | `min_freq in {1, 3, 5}` sensitivity | Preserves `21.08%` WES-block missingness explicitly as embedding token `0` (`MNAR` signal!) |
| **Tabular `mRNA` & `CNA` (`Modality B`, `Regime A`)** | Per-sample duplicate gene median -> exclude genes w/ `train NaN > 20%` -> train `[0.1%, 99.9%]` winsorization -> train median cell fill -> **strictly unsupervised `train` MAD top-`4,096` genes** (zero target peeking!) -> train z-score + **`block_present_mask`** | Top-`k in {1024, 2048, 4096}` or `variance` vs `all` (or `18,725`/`17,908` cross-cohort shared intersection for `Option C` external transfer) | Excludes `DS0002` `457` genes `>50%` NaN (`2.23%` overall) using train rule; clips TCGA `38,010.11` outliers using train quantiles; handles missing `CNA` in `DS0003` cleanly via `block_present_mask = 0` |
