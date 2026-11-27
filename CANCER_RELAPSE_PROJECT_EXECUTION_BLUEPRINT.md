# CANCER RELAPSE PROJECT EXECUTION BLUEPRINT

## Cover page

**Approved research title (Proposal Approval Form, p. 1):** A Multi Modal Deep Learning Approach for Predicting Cancer Relapse: Integrating Heterogenous clinical and Molecular features.

**Approved research title (Title Defense Evaluation Report, p. 1):** A Multi Modal Deep Learning Approach for Predicting Cancer Relapse: Integrating Heterogenous Clinical and Molecular features.

**Orthographic variant (Evaluation Report, p. 2, CO2):** A Multimodal Deep Learning Approach for Predicting Cancer Relapse: Integrating Heterogeneous Clinical and Molecular Features.

| Field | Value |
|---|---|
| Document | `CANCER_RELAPSE_PROJECT_EXECUTION_BLUEPRINT.md` |
| Version / date | v1.0.0 / 2026-11-27 |
| Type | Sequential Q1-grade research execution manual |
| Governing handbook | [CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md), v1.0.0 |
| Primary scientific authorities | [Proposal approval Form.pdf](./00_Source_Documents/Proposal%20approval%20Form.pdf) (6 pp.) and [Title Defense Evaluation Report.pdf](./00_Source_Documents/Title%20Defense%20Evaluation%20Report.pdf) (10 pp.); SHA-256 checksums recorded in [OS Appendix F](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#source-status) |
| Status | Complete planning document; execution NOT VERIFIED; all steps NOT STARTED; all gates G01–G17 NOT ASSESSED |
| Coverage | 16 stages (`S01–S16`); 49 focused step types (`STEP-001–049`) with repeatable literature, data-QA, experiment, XAI, and writing sessions |
| Researcher & supervisors | Jahidul Islam (`232-15-258`); Supervisor: Dr. Md. Ali Hossain; Co-supervisor: Ms. Nazmun Nessa Moon (DIU CSE, Summer-2026) |
| Intended system | Reproducible multimodal deep survival/relapse prediction framework (dual-branch continuous/categorical/molecular embeddings, cross-modal attention + gated fusion, DeepSurv/DeepHit survival loss, SHAP/attention XAI, prognostic research prototype, and optional defense showcase under `UD21`) |

## Version history

| Version | Date | Change | Approval |
|---|---|---|---|
| v1.0.0 | 2026-11-27 | Initial source-grounded Q1 execution roadmap across 16 stages and 49 steps, reconciling both Title Phase PDFs (`Proposal approval Form.pdf` and `Title Defense Evaluation Report.pdf`) | Proposed; human adoption pending; all gates G01–G17 NOT ASSESSED |

## How to use this blueprint

1. Read the [source-grounded facts ledger (`RF01–RF22`)](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-01) and [unresolved decisions (`UD01–UD24`)](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-01) before running any script. `PROPOSAL FACT`, `REPORT FACT`, `PLANNING RECOMMENDATION`, and **Unresolved / Human Decision Required** carry identical authority in both manuals.
2. Start at `STEP-001`. Every step starts **NOT STARTED**; unchecked verification boxes below are future completion criteria, not completed research. All 17 gates (`G01–G17`) start **NOT ASSESSED**.
3. The Operating System defines scientific/anti-leakage policy; this Blueprint sequences execution. Every step inherits the [folder contracts](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-02), [registry schemas](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-b), [templates](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-14), and [Universal DoD](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).
4. Record dated batches or `RUN####` IDs for repetitive reading, preprocessing, training, XAI, and writing sessions. Provisional time estimates cover focused active work and exclude external ethics/supervisor turnaround and long GPU runtime.
5. "Parallelizable" never authorizes crossing an unpassed/stale gate or editing shared CSV registries concurrently—assign IDs and merge canonical CSV changes serially.
6. Run planning/review prompts before implementation prompts. Never allow an AI assistant or convenience script to invent missing hyperparameters, dataset counts, citations, or approvals.
7. A gate **PASS** requires dated verification evidence and exact entity/hash bindings. `FAIL`, `NOT ASSESSED`, and `STALE` all block downstream dependent steps. A valid experiment with low or null improvement over a strong baseline is scientifically publishable and does **not** fail its execution gate.
8. Only the two planning `.md` files and bootstrap governance files are tracked in Git; both original signed PDFs are kept locally in `00_Source_Documents/` (excluded from public Git via `.gitignore`). Future repository directories below are target execution homes.

## Source-specific execution constraints (`Proposal` + `Evaluation Report`)

- **Reconcile the `15,054` vs. canonical METABRIC discrepancy (`RF05`, `UD02`):** The Proposal Form cites `15,054 patient records and 34 variables`, whereas canonical METABRIC publications contain `~1,980–2,509` patients. Never split raw rows before executing duplicate/provenance forensics (`STEP-010–013`).
- **Enforce the Target & Outcome Leakage Firewall (`RF06`, `UD04`):** Exclude `Relapse Free Status (Months)`, `Overall Survival (Months)`, `Overall Survival Status`, `Vital Status`, `Death from Cancer`, and any post-baseline outcome proxy from predictors $X$. Only $(T, E)$ serves as target.
- **Reconcile Binary Classification vs. Survival Right-Censoring (`RF07`, `RF12`, `UD05`):** Treat time-to-event survival (`DeepSurv` / `DeepHit`, evaluated via `Harrell's C`, `Uno's IPCW C`, `IBS`, `AUC(t)`, calibration) as primary, while running Proposal baselines (`LR`, `RF`, `SVM`, `XGBoost`) on censoring-honest IPCW or fixed-horizon cohorts—never misclassifying early-censored cases as `Not Recurred`.
- **Match Modality Dimensionality to `RQ2` (`RF11`, `RF15`, `UD02`/`UD04`):** Audit whether compact 34-column biomarkers or integrated cBioPortal tabular mRNA/CNA/mutation panels provide the molecular branch so modality-dominance claims in `RQ2` match empirical reality.
- **Audit Seed Bibliography `[1]–[16]` Before Citing (`RF21`, `UD19`):** Verify primary DOIs/titles/venues for every seed entry; resolve observed hybrid/misaligned references (`[1]`, `[2]`, `[3]`, `[6]`, `[16]`) before any literature synthesis or manuscript text.
- **Respect Scope Boundaries (`RF20`) & Blank Feedback (`RF22`):** Stay strictly within tabular clinical + molecular biomarkers (no WSIs, no raw FASTQ/BAM sequencing files). Record blank defense feedback honestly without inventing examiner remarks.
- **Keep Test Lockbox Sealed Until `G11` (`RF09`):** Even though Proposal Diagram step 3 places EDA before step 4 split, limit pre-split EDA strictly to schema, missingness, duplicate-graph, and plausibility checks—zero supervised feature selection, threshold picking, or hyperparameter choices until after split locking (`G07`) and exclusively on train/validation.

<a id="stage-map"></a>
## Stage-to-step map and contents

| Stage | Steps / navigation | Governing OS | Exit gate(s) |
|---|---|---|---|
| `S01` Foundation, PDF reconciliation & UD governance | [001](#step-001) | §1, §11 | `G01` |
| `S02` Repository, storage & registry bootstrap | [002](#step-002)–[003](#step-003) | §2, §10, §14, A–B | `G02` |
| `S03` Literature search, `[1]–[16]` forensics & extraction | [004](#step-004)–[007](#step-007) | §3 | Feeds `G03` |
| `S04` Gap testing, hypothesis & RQ lock | [008](#step-008)–[009](#step-009) | §1, §3 | `G03` |
| `S05` Dataset discovery, DUA/ethics & raw intake | [010](#step-010)–[012](#step-012) | §4, §10 | Permissions before intake |
| `S06` Dataset provenance audit (`15,054` vs. METABRIC) | [013](#step-013) | §4 | `G04` |
| `S07` Clinical-molecular ontology, firewall & endpoint lock | [014](#step-014)–[015](#step-015) | §4, §6 | `G05` |
| `S08` Biological coherence & survival endpoint QA | [016](#step-016)–[018](#step-018) | §6 | `G06` |
| `S09` Preprocessing, grouped split & release freeze | [019](#step-019)–[021](#step-021) | §4 | `G07`, `G08` |
| `S10` Stack lock, baselines/protocol & smoke recovery | [022](#step-022)–[026](#step-026) | §5, §7, §10 | `G09` |
| `S11` Controlled baselines, ablations & multi-seed training | [027](#step-027)–[030](#step-030) | §5 | `G10` per qualifying run |
| `S12` Validation selection, threshold freeze & final test | [031](#step-031)–[032](#step-032) | §7 | `G11` before test |
| `S13` Survival, calibration, classification & paired stats | [033](#step-033)–[035](#step-035) | §7 | `G12` |
| `S14` XAI faithfulness/biology, errors, prototype & TRIPOD+AI | [036](#step-036)–[038](#step-038) | §6–§8 | `G13`, `G14` |
| `S15` Thesis/Q1 paper writing, submission & archive | [039](#step-039)–[046](#step-046) | §9, §10, §13 | `G15` (thesis/paper), `G16` |
| `S16` Optional defense interactive showcase (if `UD21`) | [047](#step-047)–[049](#step-049) | §8.2, §10, §13 | `G17` (feeds `G16`) |

## Master dependency chain

```text
001/G01 → 002–003/G02 → 004–009/G03 → 010–013/G04
→ 014–015/G05 → 016–018/G06 → 019–020/G07 → 021/G08
→ 022–026/G09 → [027 → 028 → 029/G10] → 030 controlled ablation/seed loop
→ 031/G11 → 032 → [033 metrics + 034 paired stats/timing] → 035/G12
→ 036/G13 → 037 prototype → 038/G14
→ 039–042/G15(thesis) → 043 thesis → 044 [G15(paper) before submission OR approved disposition]
→ 045 archive → 046/G16

Optional parallel defense showcase branch (S16, if UD21 confirms):
037 → 047 scope/platform/policy → 048 build + parity → (G14 PASS) → 049 deploy/G17 → defense
049/G17 (or non-adoption DEC) → 045 archive → 046/G16
```

## Universal session and artifact expectations

All steps inherit [Universal DoD](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a). Every session logs actual inputs/SHA-256 hashes, actions, outputs, verification evidence, decisions, deviations, and the next unblocked step. Keep restricted raw patient/genomic tables, linkage keys, and binary checkpoints off ordinary Git remotes; store cryptographic pointers and aggregate metrics under version control. Planning prompts always precede implementation prompts; neither permits inventing missing scientific parameters or test results.

---

<a id="step-001"></a>
## STEP-001 — Reconcile source PDFs, confirm mandate, and assign unresolved decisions

**Objective:** Establish the ratified project scope across both Title Phase PDFs (`Proposal approval Form.pdf` and `Title Defense Evaluation Report.pdf`) and assign named owners/deadlines to `UD01–UD24` without prematurely guessing unknown scientific details.

**Why this step exists:** The Proposal Form (binary classification, `15,054` rows, `TensorFlow/Keras`) and the Evaluation Report (survival right-censoring via `DeepSurv/DeepHit`, cross-attention fusion, `SHAP`, corrupted `[1]–[16]` seeds, blank p. 10 feedback) overlap in topic yet conflict in operational specifics. Running experiments before formal reconciliation causes fatal methodological drift.

**Governing section references:** [OS §1](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-01); [OS §11](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-11); [OS §13](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-13); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** Both local PDFs intact and checksum-verified; researcher (`Jahidul Islam`) and supervisors (`Dr. Md. Ali Hossain`, `Ms. Nazmun Nessa Moon`) available for scope ratification.

**Estimated difficulty and time (provisional):** Moderate; 2–3 hours active preparation plus supervisor turnaround.

**Parallelizable:** No for final scope approval; transcribing `RF01–RF22` verification memos can proceed alongside setting up initial `UD` tracking sheets.

**Inputs:** `Proposal approval Form.pdf` (SHA-256 verified), `Title Defense Evaluation Report.pdf` (SHA-256 verified), `RF01–RF22`, `UD01–UD24`.

**Expected outputs:** Ratified scope-reconciliation memo (`scope.md`), initialized `decisions.csv` and `DEC0001` (`UD01`), confirmed status of unwritten defense feedback (`RF22`), and signed `G01` assessment.

**Repository/file changes:** Create `01_Project_Management/scope.md`, `01_Project_Management/decisions.csv`, `01_Project_Management/decision_log/DEC0001.md`, and `01_Project_Management/reviews/G01_assessment_<date>.md`.

**Execution procedure:**

1. Confirm verbatim title retention across institutional metadata and standardize working orthography for thesis/manuscript prose under `UD01` with supervisor approval.
2. Document the three critical technical reconciliations to be settled at their blocking gates: (a) primary survival formulation (`DeepSurv/DeepHit`) + censoring-honest binary horizon comparator (`UD05`), (b) `15,054`-row provenance check vs. canonical METABRIC (`UD02`), and (c) DL/survival software stack (`UD10`).
3. Verify with `Dr. Md. Ali Hossain` and `Ms. Nazmun Nessa Moon` whether any separate verbal/written feedback exists beyond the blank page 10 feedback sheet (`RF22`); record only genuine comments. Confirm whether an optional interactive defense showcase (`UD21`) is desired.
4. Assign named owners and blocking step deadlines to `UD01–UD24` in `decisions.csv`—leaving later scientific choices explicitly marked `Unresolved / Human Decision Required`—and complete `G01` review.

**Planning/review prompt:**

> Compare `Proposal approval Form.pdf` and `Title Defense Evaluation Report.pdf` against `RF01–RF22`. Draft a scope-reconciliation brief separating verified PDF facts from unresolved scientific decisions (`UD01–UD24`). Do not choose datasets, imputation strategies, or neural hyperparameters here.

**Implementation prompt:**

> Documentation only: instantiate `01_Project_Management/scope.md`, `decisions.csv`, and `DEC0001.md` with exact source locators and SHA-256 hashes. Keep unapproved technical items explicitly `Unresolved / Human Decision Required` and leave `G01` unpassed until supervisor sign-off.

**Human-only actions and decisions:** Researcher and supervisors approve reconciled scope (`UD01`), confirm feedback availability (`RF22`), confirm optional web-demo expectation (`UD21`), and sign `G01`.

**Version-control/artifact expectations:** Preserve both source PDFs unmodified in workspace root; stage `01_Project_Management/` bootstrap records for initial Git commit in `STEP-002`.

**Documentation updates:** Scope record, `UD01–UD24` owner assignments, feedback confirmation log, `G01` review.

**Verification checklist:**

- [ ] Verbatim titles, student ID (`232-15-258`), and supervisor names match both PDFs.
- [ ] Proposal vs. Evaluation Report deltas (`15,054` rows, binary vs. survival, `TF` vs. `PyTorch`, `[1]–[16]` errors) explicitly flagged.
- [ ] All `UD01–UD24` rows have named owners and blocking milestones.
- [ ] Zero fabricated feedback or invented approvals; `G01` backed by signed evidence.

**Common mistakes:** Treating the signed Title Defense certificate as approval of the `15,054` dataset count or unverified `[1]–[16]` citations; silently dropping Proposal baselines or inventing defense feedback.

**Recovery procedure:** Log a superseding `DEC####` preserving prior wording, obtain renewed supervisor endorsement, and re-assess `G01` before starting `STEP-002`.

**Definition of Done:** Scope reconciliation and decision governance ratified with dated `G01` PASS evidence. Universal DoD applies.

**Next step:** [STEP-002](#step-002)

---

<a id="step-002"></a>
## STEP-002 — Build repository skeleton, storage policy, and Phase-1 data environment

**Objective:** Establish canonical folder homes, Git/privacy ignore protections, storage tiers, and a pinned, smoke-tested minimal data-audit runtime (`environment/data/`) prior to touching patient/genomic datasets.

**Why this step exists:** Tabular oncology registries, raw genomic matrices, and checkpoints easily leak onto public Git remotes or break across Colab sessions unless storage tiers and a minimal data-audit stack are locked up front.

**Governing section references:** [OS §2](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-02); [OS §10](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-10); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-001` complete; `G01` PASS; storage/access policy (`UD11`) sufficient for repository setup.

**Estimated difficulty and time (provisional):** Moderate; 4–6 hours including minimal runtime verification.

**Parallelizable:** Drafting folder `README.md` contracts may run in parallel; Git initialization and `.gitignore` rules are serialized.

**Inputs:** `OS §2` folder layout, `OS §10` storage tiers, `STEP-001` artifacts, local/Colab storage constraints (`UD11`).

**Expected outputs:** Canonical folder tree (`01_–15_`, `src/relapse_net/`, `tests/`, `environment/data/`), root governance files (`README.md`, `CHANGELOG.md`, `CONTRIBUTING.md`, `.gitignore`, `.gitattributes`), storage policy, and smoke-tested `environment/data/` lock.

**Repository/file changes:** Create `OS §2.1` folder hierarchy (omit `web/`/`16_Web_Demo/` until `UD21` confirms if deferred); create `environment/data/requirements.lock` (or `environment.yml`) and `environment/data/verification.md`; document in `12_Documentation/installation.md` and `pipeline.md`.

**Execution procedure:**

1. Verify SHA-256 hashes of both source PDFs and planning documents; record baseline workspace inventory.
2. Instantiate canonical folders (`01_Project_Management` through `15_Archive`, `src/relapse_net/`, `tests/`, `environment/data/`) with `T01` `README.md` contracts; keep `LICENSE` uncreated until `UD20` license approval.
3. Configure `.gitignore` and `.gitattributes` to block `03_Datasets/raw/`, `05_Preprocessing/processed/`, `08_Checkpoints/*.pt|*.h5|*.pkl`, `.env`, API tokens, and large notebook outputs from public commits.
4. Pin and install minimal Phase-1 data-audit packages (`python`, `pandas`, `numpy`, `scipy`, `pyyaml`, `pytest`—deferring `PyTorch/TensorFlow`, `pycox`, `shap` until `STEP-023`!), verify checksum/CSV/synthetic-dedup smoke tests, and save exact output in `environment/data/verification.md`.
5. Test `.gitignore` against dummy restricted filenames inside `03_Datasets/raw/` and confirm `git status` excludes them cleanly.

**Planning/review prompt:**

> Translate `OS §2` and `OS §10` into an exact repository setup and data-tier protection checklist. Specify what Phase-1 data-auditing packages are needed now versus deep-learning/survival libraries deferred to `STEP-023`.

**Implementation prompt:**

> Instantiate the canonical repository layout, `.gitignore`, folder contracts, and Phase-1 `environment/data/` dependency lock. Run a smoke test on synthetic tabular fixtures only and save exact version/verification outputs in `environment/data/verification.md`. Do not acquire raw datasets or install DL frameworks yet.

**Human-only actions and decisions:** Researcher confirms Git remote privacy level (private vs. public) and persistent artifact backup destination (`UD11`).

**Version-control/artifact expectations:** Commit `STEP-001` records, skeleton, ignores, and `environment/data/` lock; verify `git status` contains zero sensitive files or large binaries before pushing.

**Documentation updates:** Root `README.md`, `CHANGELOG.md`, `12_Documentation/installation.md`, `12_Documentation/pipeline.md`.

**Verification checklist:**

- [ ] Folder tree matches `OS §2.1` and every folder has an accurate `README.md`.
- [ ] `.gitignore` verified against dummy restricted dataset/checkpoint paths.
- [ ] `environment/data/` lock pinned and smoke-tested on synthetic data.
- [ ] No fabricated license, no unapproved model framework lock yet.

**Common mistakes:** Installing unstable unpinned `pip install` packages in Colab without lockfiles; tracking raw `.csv` datasets directly in Git before verifying DUA terms (`UD03`).

**Recovery procedure:** Remove mistakenly staged restricted files (`git rm --cached` + history scrub if pushed), tighten `.gitignore`, re-test dummy ignores, and re-verify environment lock.

**Definition of Done:** Secure repository skeleton and verified Phase-1 data-audit runtime ready for registry initialization. Universal DoD applies.

**Next step:** [STEP-003](#step-003)

---

<a id="step-003"></a>
## STEP-003 — Initialize blank templates, canonical CSV registries, and schema validator (`G02`)

**Objective:** Instantiate all 30 blank templates (`T01–T30`), header-only Appendix B registries, automated registry/foreign-key validator, and pass `G02`.

**Why this step exists:** A Q1-grade pipeline spanning 23 interrelated entities (`P`, `CIT`, `DS`, `FEATREL`, `SPLIT`, `PP`, `REL`, `EXP`, `CKPT`, `MODEL`, `EVAL`, `CLAIM`, `WR`) collapses into broken spreadsheets unless schemas, foreign keys, and governance columns are enforced from day one.

**Governing section references:** [OS §2](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-02); [OS §13](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-13); [OS §14](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-14); [Appendix B](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-b).

**Prerequisites:** `STEP-002` complete; `environment/data/` smoke-tested.

**Estimated difficulty and time (provisional):** Moderate; 3–5 hours.

**Parallelizable:** Drafting blank `T01–T30` templates can be split; generating CSV headers and validator script must align strictly with Appendix B.

**Inputs:** `OS §14` template specifications (`T01–T30`), `Appendix B` schemas, `Appendix A.3` common governance columns, `STEP-001` `DEC0001`.

**Expected outputs:** Blank versioned `T01–T30` in `14_Templates_Prompts/`, all Appendix B CSV registries initialized header-only (except ratified `DEC0001` & `G01`), initialized `gates.csv`, `dashboard.md`, `timeline.md`, lightweight validator in `13_Automation/`, and `G02` PASS assessment.

**Repository/file changes:** Populate `14_Templates_Prompts/`, create all Appendix B CSVs across `01_`–`15_`, create `13_Automation/validate_registries.py` + `tests/test_registries.py`, and write `01_Project_Management/reviews/G02_assessment_<date>.md`.

**Execution procedure:**

1. Create `T01–T30` files cleanly with explicit common headers and zero prefilled scientific outcomes.
2. Create exact UTF-8 CSV headers per `Appendix B` + trailing governance columns (`Owner,Version,Status,Created,Updated,EvidencePath`). Populate only actual `DEC0001`/`G01` evidence; keep `G02–G17` strictly `NOT ASSESSED`.
3. Implement `13_Automation/validate_registries.py` verifying: exact column headers, unique primary IDs, valid ISO timestamps, foreign-key integrity, and absence of placeholder `PASS` flags.
4. Execute validator + `pytest` on empty/permitted synthetic fixtures, inspect `environment/data/verification.md`, and complete `G02` audit.

**Planning/review prompt:**

> Audit every Appendix B registry schema and `T01–T30` template against `OS §14` and `Appendix B`. Flag any duplicate ledger, missing foreign key, or column mismatch before writing validator code.

**Implementation prompt:**

> Materialize `T01–T30` templates, Appendix B header-only CSVs, and `13_Automation/validate_registries.py`. Run pytest on synthetic schema fixtures only; leave all scientific tables empty of dummy experiments or papers.

**Human-only actions and decisions:** Lead researcher reviews and signs `G02` readiness.

**Version-control/artifact expectations:** Commit `docs: initialize Cancer Relapse registries, templates T01-T30, and validator (STEP-003)` after validator passes.

**Documentation updates:** `14_Templates_Prompts/README.md`, `01_Project_Management/dashboard.md`, `timeline.md`, `G02` report.

**Verification checklist:**

- [ ] All 23 Appendix B CSV headers match specification exactly.
- [ ] `T01–T30` exist, versioned, and contain zero fabricated values.
- [ ] `validate_registries.py` passes cleanly with zero broken IDs or dummy science.
- [ ] `G02` PASS documented with validator output and `environment/data/` lock evidence.

**Common mistakes:** Creating separate ad-hoc Excel files alongside CSV registries; inserting placeholder `EXP0001` rows; pre-marking `G02` PASS before running the validator.

**Recovery procedure:** Reconcile divergent headers back into canonical Appendix B definitions, purge any dummy rows, re-run validator, and reassess `G02`.

**Definition of Done:** `G02` PASS with auditable schemas, blank templates, and validated Phase-1 data runtime. Universal DoD applies.

**Next step:** [STEP-004](#step-004)

---

<a id="step-004"></a>
## STEP-004 — Approve systematic literature search and `[1]–[16]` forensic protocol

**Objective:** Establish a PRISMA-aligned multi-database search protocol capable of rigorously testing `RG1–RG5`, `PG1–PG5`, and auditing all 16 seed citations (`[1]–[16]`).

**Why this step exists:** Cherry-picking papers that support multimodal attention while ignoring strong tabular survival baselines (`Cox-PH`, `RSF`, `XGBoost`, `FT-Transformer`, `MultiSurv`, `SurvSHAP`) produces fatal novelty rejection at Q1 journals.

**Governing section references:** [OS §1](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-01); [OS §3](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-03); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-003` complete; `G01–G02` PASS; `O1–O6` and candidate `RQ1–RQ3` available.

**Estimated difficulty and time (provisional):** Moderate; 2–4 hours.

**Parallelizable:** Translating search strings across PubMed, IEEE Xplore, Scopus/WoS, and Google Scholar can run concurrently once core inclusion/exclusion rules are locked.

**Inputs:** `OS §3.1–§3.3`, Report `[1]–[16]`, `RG1–RG5`, `PG1–PG5`, accessible university/open databases.

**Expected outputs:** Approved `02_Literature/searches/protocol.md`, database-adapted search strings, screening eligibility matrix, `T04`/`T05` extraction rules, and `[1]–[16]` forensic audit checklist (`UD19`).

**Repository/file changes:** Create `02_Literature/searches/protocol.md`, `02_Literature/research_questions.md` (draft), and search log templates (`T04`).

**Execution procedure:**

1. Define search queries covering: (a) METABRIC breast cancer relapse/survival prediction, (b) multimodal clinical + molecular/tabular DL (`cross-attention`, `gated fusion`, `tab-transformer`, `DeepSurv`, `DeepHit`), (c) modality-dominance / missingness robustness, and (d) survival XAI (`SHAP`, `SurvSHAP`, attention faithfulness).
2. Establish clear inclusion/exclusion criteria separating **direct tabular clinical-molecular survival/relapse studies** from contextual WSI/radiology or pan-cancer multi-omics studies (`[5], [7]–[11], [13], [15], [16]`).
3. Define quality-appraisal criteria: dataset provenance clarity, duplicate/patient leakage prevention, censoring vs. binary bias handling, calibration reporting (`IBS`/Brier), baseline tuning parity, code availability.
4. Formally specify the `[1]–[16]` primary-source DOI/metadata audit procedure under `UD19`.

**Planning/review prompt:**

> Design a systematic, falsifiable literature search protocol targeting `RG1–RG5` and `RQ1–RQ3`. Include explicit rules to test whether recent tabular-omics cross-attention survival works already exist on METABRIC and to separate WSI+omics papers from tabular-only benchmarks.

**Implementation prompt:**

> Documentation only: save `02_Literature/searches/protocol.md` with exact query syntax, PRISMA screening rules, and quality-appraisal fields. Do not invent search hit counts or verify citations from memory.

**Human-only actions and decisions:** Supervisor reviews query balance and eligibility criteria; researcher records accessible vs. paywalled database constraints.

**Version-control/artifact expectations:** Commit `docs: approve literature search and citation-audit protocol (STEP-004)`.

**Documentation updates:** Search protocol, provisional `research_questions.md`, `UD19` plan.

**Verification checklist:**

- [ ] Search strings seek both supportive and contradicting METABRIC/survival/XAI evidence.
- [ ] Direct tabular clinical-molecular comparators distinguished from WSI/radiology/pan-cancer works.
- [ ] `[1]–[16]` forensic audit rules explicitly defined.
- [ ] Zero fabricated paper counts or pre-executed search numbers.

**Common mistakes:** Relying exclusively on the 16 seed references from the Title Report; using citation count as a quality filter; omitting `Brier`/`calibration` from quality appraisal.

**Recovery procedure:** Amend biased search filters with logged rationale and re-execute affected queries.

**Definition of Done:** Approved reproducible literature search and screening protocol ready for execution. Universal DoD applies.

**Next step:** [STEP-005](#step-005)

---

<a id="step-005"></a>
## STEP-005 — Execute multi-database searches and perform `[1]–[16]` forensic citation audit

**Objective:** Execute reproducible searches, deduplicate candidate records (`P####`), and resolve every bibliographic discrepancy in Report seeds `[1]–[16]` (`UD19`).

**Why this step exists:** [Title Defense Evaluation Report.pdf](./00_Source_Documents/Title%20Defense%20Evaluation%20Report.pdf) contains verifiable citation-index and DOI mismatches (`RF21`: `[1]`, `[2]`, `[3]`, `[6]`, `[16]`). Carrying unverified references into a Q1 manuscript causes immediate editorial rejection.

**Governing section references:** [OS §3](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-03); [OS §10](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-10); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-004` protocol approved; database access and institutional library portals available.

**Estimated difficulty and time (provisional):** Moderate; 2–4 hours per database batch plus forensic publisher lookups.

**Parallelizable:** Searching PubMed, IEEE, Scopus, and Scholar can run concurrently; `P####` ID allocation and deduplication must be serialized.

**Inputs:** `02_Literature/searches/protocol.md`, seed references `[1]–[16]` (`Report pp. 8–9`), `Proposal` background references.

**Expected outputs:** Timestamped search logs (`T04`), deduplicated `02_Literature/papers.csv`, complete `02_Literature/citation_audit.csv` resolving `[1]–[16]` against Crossref/PubMed/publisher pages, and lawful full-text PDFs/links.

**Repository/file changes:** Update `02_Literature/searches/`, `papers.csv`, `citation_audit.csv`, `references.bib`; store permitted open-access PDFs locally (exclude paywalled PDFs from public Git).

**Execution procedure:**

1. Run each approved search query; record date, exact filters, raw hit counts, and RIS/BibTeX export SHA-256 hashes.
2. Perform primary-source forensic lookup on all 16 seed references `[1]–[16]`: split hybridized `[1]` into Curtis et al. (2012) and Katzman et al. (2018); check text-vs-list shift `[2]`/`[3]`; verify `[4]` Kourou year; resolve `[6]` Vale-Silva & Rohr (*MultiSurv* *Sci. Rep.* vs. *LongSurv* `npj Precis. Oncol.`); verify `[16]` Wulczyn histopathology vs. actual EHR survival studies.
3. Deduplicate retrieved records by DOI and normalized title; link preprints (`arXiv`/`bioRxiv`) to peer-reviewed versions rather than double-counting.
4. Assign stable `P####` IDs and retrieve open-access or institutionally licensed full texts; flag inaccessible paywalled papers explicitly.

**Planning/review prompt:**

> Audit all 16 seed references `[1]–[16]` against Crossref/PubMed/publisher records and reconcile search exports into a deduplicated `papers.csv`. Flag every discrepancy (`RF21`), inaccessible full text, and preprint-vs-published pair without guessing missing DOIs.

**Implementation prompt:**

> Populate `02_Literature/papers.csv`, `citation_audit.csv`, `references.bib`, and search logs (`T04`) solely from observed publisher metadata and database exports. Leave unverified fields explicitly marked `unknown`.

**Human-only actions and decisions:** Researcher uses institutional access for paywalled papers and signs `UD19` bibliographic audit; never bypass publisher paywalls or scrape protected portals unlawfully.

**Version-control/artifact expectations:** Commit metadata CSVs, `.bib`, and search logs; keep licensed PDFs out of public Git.

**Documentation updates:** `papers.csv`, `citation_audit.csv`, `references.bib`, `UD19` resolution memo.

**Verification checklist:**

- [ ] Every `[1]–[16]` entry checked against original publisher/DOI metadata (`citation_audit.csv`).
- [ ] All retrieved database batches logged with exact dates, strings, and counts.
- [ ] Duplicate versions linked via `DuplicateOf`, never counted twice.
- [ ] Zero hallucinated DOIs, authors, or publication venues.

**Common mistakes:** Copying `[1]`'s corrupted DOI from the PDF into `.bib`; treating an abstract page as full-text reading; leaving preprints unlinked from final journal publications.

**Recovery procedure:** Re-verify erroneous BibTeX metadata directly from Crossref/PubMed, update `citation_audit.csv`, and flag any downstream summary affected by misidentified studies.

**Definition of Done:** Auditable deduplicated paper intake and resolved `[1]–[16]` bibliographic ledger complete. Universal DoD applies.

**Next step:** [STEP-006](#step-006)

---

<a id="step-006"></a>
## STEP-006 — Screen records via PRISMA flow and classify methodological relevance

**Objective:** Screen retrieved papers transparently at title/abstract and full-text stages, producing reconciled PRISMA counts and strict comparator classification.

**Why this step exists:** Combining WSI+genomics metrics (`MCAT`, `PORPOISE`), pan-cancer multi-omics (`SALMON`, `MultiSurv`), and tabular-only METABRIC classifiers without explicit relevance tiering creates false comparisons in `RG1–RG5`.

**Governing section references:** [OS §3](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-03); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-005` deduplicated `papers.csv` and search logs; `STEP-004` eligibility criteria.

**Estimated difficulty and time (provisional):** Moderate; 2–4 hours per screening batch.

**Parallelizable:** Dual screening by reviewer/researcher across batches permitted; conflicts reconciled jointly before locking inclusions.

**Inputs:** `papers.csv`, abstracts/full texts, `protocol.md` criteria.

**Expected outputs:** Complete `02_Literature/screening.csv` (`SCR####`), PRISMA flow summary (`searches/screening_summary.md`), and relevance stratification (`Direct Tabular METABRIC Survival`, `Tabular Clinical+Genomic Multimodal`, `Methodological Architecture/XAI Seed`, `Contextual WSI/Pan-Cancer`).

**Repository/file changes:** Populate `02_Literature/screening.csv` and `02_Literature/searches/screening_summary.md`; update `papers.csv` reading states.

**Execution procedure:**

1. Screen titles and abstracts against inclusion rules, retaining ambiguous studies for full-text inspection.
2. Perform full-text eligibility screening, assigning one explicit exclusion code per rejected paper (e.g., `E1_NoSurvivalOrRelapseEndpoint`, `E2_ImagingOrWSIOnly`, `E3_ReviewWithoutBenchmarks`, `E4_FullTextInaccessible`).
3. Classify included papers cleanly by modality and task so direct tabular METABRIC relapse comparators are never conflated with WSI-based works (`[5], [13], [15], [16]`).
4. Verify arithmetic PRISMA reconciliation (`Total Retrieved - Duplicates = Screened = Included + Excluded`).

**Planning/review prompt:**

> Audit `screening.csv` against `protocol.md`. Identify any exclusion that removes strong competing tabular-survival papers or mixes WSI+omics baselines improperly with tabular clinical-molecular benchmarks.

**Implementation prompt:**

> Record all screening decisions in `02_Literature/screening.csv` and generate reconciled PRISMA counts programmatically in `screening_summary.md`.

**Human-only actions and decisions:** Researcher and supervisor resolve borderline eligibility conflicts and confirm scope disposition for inaccessible key papers.

**Version-control/artifact expectations:** Commit `screening.csv` and `screening_summary.md`.

**Documentation updates:** PRISMA flow table, exclusion breakdown, relevance tier definitions.

**Verification checklist:**

- [ ] Every record in `papers.csv` has a screening record and explicit reason if excluded.
- [ ] PRISMA counts reconcile arithmetically with zero orphan IDs.
- [ ] Competing/contradictory tabular METABRIC studies retained transparently.
- [ ] Modality tiers cleanly separated.

**Common mistakes:** Excluding high-performing classical baselines (`XGBoost`/`RSF`) or recent METABRIC attention models; inflating included counts by counting preprints separately.

**Recovery procedure:** Re-screen misclassified records, document rationale in `ConflictResolution`, and regenerate PRISMA counts.

**Definition of Done:** PRISMA-reconciled included corpus ready for deep full-text extraction. Universal DoD applies.

**Next step:** [STEP-007](#step-007)

---

<a id="step-007"></a>
## STEP-007 — Read, extract, and audit methodological rigor of included studies

**Objective:** Extract detailed cohort, leakage-control, architecture, censoring, calibration, and XAI evidence (`T05`) from full texts—including checking whether prior METABRIC papers suffered data leakage or omitted calibration!

**Why this step exists:** Reported `C-index` or `ROC-AUC` numbers in published papers are non-comparable unless sample size (`~1,980` vs. `2,509` vs. `15,054`), endpoint (`OS` vs. `RFS` vs. `DSS`), censoring handling, and split discipline are extracted verbatim.

**Governing section references:** [OS §3](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-03); [OS §9](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-09); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-006` included papers (`papers.csv` + lawful full texts/supplements).

**Estimated difficulty and time (provisional):** Hard; 1.5–3 hours per primary paper across extraction batches.

**Parallelizable:** Yes across individual papers (`P####`); critical numerical tables and leakage critiques cross-checked by a reviewer.

**Inputs:** Full texts & supplementary tables (`[1]–[16]` verified targets + systematic search inclusions), `T05` (`paper_summary.md`).

**Expected outputs:** Structured `02_Literature/summaries/P####.md` extraction files, audited `claims.csv` candidate rows, and cross-study benchmark comparison matrix.

**Repository/file changes:** Create `02_Literature/summaries/P####.md`; update `papers.csv`, `claims.csv`, and `references.bib`.

**Execution procedure:**

1. Read full methods, dataset sections, tables, and supplements—never rely solely on abstracts.
2. Extract verbatim with page/table locators: cohort (`METABRIC`/`TCGA`/etc.), exact sample size $N$, relapse vs. OS endpoint definition, feature count & modalities, missingness method, split strategy (patient-grouped vs. random row vs. k-fold), survival vs. binary formulation, censoring handling, calibration reporting (`IBS`/`Brier`), XAI methods + faithfulness validation, and code/data availability.
3. Explicitly audit each prior paper for methodological vulnerabilities: (a) duration/outcome leakage, (b) treating censored cases as non-relapsed negatives, (c) pre-split imputation/normalization, or (d) single-split reporting without CIs.
4. Mark unreported settings `not reported`—never infer undocumented hyperparameters.

**Planning/review prompt:**

> Extract `P####` using `T05`. Cite exact page/table/figure locators for every numerical result (`C-index`, `IBS`, `AUC`, sample size) and evaluate whether its endpoint (`OS` vs. `RFS`) and split protocol are directly comparable to our METABRIC relapse formulation.

**Implementation prompt:**

> Save `02_Literature/summaries/P####.md` and update `papers.csv` and `claims.csv` strictly with verified, locator-backed extractions. Mark all missing experimental parameters `not reported`.

**Human-only actions and decisions:** Literature lead and supervisor resolve ambiguous metric definitions or conflicting numbers between main text and supplements.

**Version-control/artifact expectations:** Commit `summaries/P####.md`, `papers.csv`, and `claims.csv`; keep copyrighted PDFs private.

**Documentation updates:** Paper summaries, extraction status, methodological-flaw matrix.

**Verification checklist:**

- [ ] Every numeric result carries an exact page/table locator.
- [ ] Endpoint (`OS` vs. `RFS` vs. binary), sample count, and leakage risks explicitly recorded.
- [ ] Unreported settings labeled `not reported`, never guessed.
- [ ] Verified seed `[1]–[16]` summaries cleanly separated from corrupted PDF prose.

**Common mistakes:** Comparing `Overall Survival (OS)` C-index directly against `Relapse-Free Survival (RFS)` C-index; adopting claims from unverified secondary citations; overlooking pre-split SMOTE/imputation leakage in prior ML papers!

**Recovery procedure:** Downgrade affected `CLAIM####` records, re-read primary tables/supplements, correct `P####.md` with revision history, and flag synthesis (`STEP-008`) for update.

**Definition of Done:** All included papers have locator-backed `T05` extractions ready for gap falsification. Universal DoD applies.

**Next step:** [STEP-008](#step-008)

---

<a id="step-008"></a>
## STEP-008 — Synthesize literature and stress-test proposed gap hypotheses (`RG1–RG5`, `PG1–PG5`)

**Objective:** Evaluate whether each proposed gap from the Title Report (`RG1–RG5`) and Proposal Form (`PG1–PG5`) holds empirically against verified literature—including counterevidence—and carve out a genuinely defensible Q1 contribution.

**Why this step exists:** Overclaiming ("no prior study combines clinical and molecular features with XAI on METABRIC") gets rejected instantly by Q1 reviewers who know `DeepSurv`, `MultiSurv`, `Cox-nnet`, `PAGE-Net`, `SALMON`, and `SurvSHAP`. Q1 novelty comes from precise, honest, empirically scoped gaps.

**Governing section references:** [OS §1](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-01); [OS §3](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-03); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-007` extraction coverage across all gap themes (`RG1–RG5`, `PG1–PG5`).

**Estimated difficulty and time (provisional):** Hard; 4–6 hours per synthesis iteration.

**Parallelizable:** Drafting individual `GAP####` assessments can proceed in parallel; unified novelty synthesis requires joint review.

**Inputs:** `02_Literature/summaries/P####.md`, `screening_summary.md`, `RF16`, `RG1–RG5`, `PG1–PG5`, `claims.csv`.

**Expected outputs:** Tested gap ledger (`02_Literature/gaps.csv`, `gap_notes/GAP####.md`), balanced `synthesis.md`, and bounded Q1 contribution options.

**Repository/file changes:** Populate `02_Literature/gaps.csv`, `gap_notes/GAP####.md`, `02_Literature/synthesis.md`, and refine `claims.csv`.

**Execution procedure:**

1. Map each `RG1–RG5` and `PG1–PG5` to supporting and **contradicting** `P####` evidence.
2. Examine specifically: (a) how prior METABRIC models handled `1,980` vs. `2,509` vs. `15,054` samples and patient leakage, (b) whether prior clinical+molecular survival papers evaluated **calibration (`IBS`) + competing risks + XAI faithfulness/stability** jointly, and (c) where modality-dominance claims require high-dim omics vs. compact biomarkers.
3. Classify every gap honestly as `supported-within-search`, `narrowed`, `refuted`, or `unresolved`—retaining refuted hypotheses permanently in the record.
4. Formulate 2–3 defensible Q1 contribution framings aligned strictly to `O1–O6` and `RQ1–RQ3`.

**Planning/review prompt:**

> Challenge `RG1–RG5` and `PG1–PG5` using all extracted `P####` evidence. Present the strongest existing counter-papers on METABRIC clinical+molecular survival and XAI, state exact search boundaries, and formulate a tightened, Q1-defensible novelty statement if any broad claim narrows.

**Implementation prompt:**

> Documentation only: save `02_Literature/gaps.csv`, `gap_notes/GAP####.md`, and `synthesis.md` with explicit `P####` IDs and locators. Preserve every negative or contradicting finding honestly.

**Human-only actions and decisions:** Supervisors review gap verdicts and select the defensible Q1 novelty framing.

**Version-control/artifact expectations:** Commit `gaps.csv`, `gap_notes/`, and `synthesis.md`.

**Documentation updates:** Gap registry, claims verification statuses, narrowed novelty bounds, limitations.

**Verification checklist:**

- [ ] Every `GAP####` lists both supporting and contradicting `P####` records.
- [ ] No false claim that multimodal METABRIC survival or SHAP models do not exist.
- [ ] `OS` vs. `RFS` and `WSI` vs. `tabular` distinctions preserved across comparisons.
- [ ] Contribution options trace directly to `O1–O6`.

**Common mistakes:** Cherry-picking older papers while ignoring 2023–2026 tabular-attention/survival studies; erasing narrowed/refuted gaps instead of refining claims.

**Recovery procedure:** Expand targeted searches for under-covered themes, revise `GAP####` statuses transparently, and update synthesis before `STEP-009`.

**Definition of Done:** Evidence-grounded gap verification and Q1 novelty synthesis ready for RQ locking. Universal DoD applies.

**Next step:** [STEP-009](#step-009)

---

<a id="step-009"></a>
## STEP-009 — Finalize research questions, hypothesis matrix, and pass literature gate (`G03`)

**Objective:** Lock falsifiable `RQ1–RQ3` hypotheses, objective-to-metric mappings (`O1–O6`), verified `[1]–[16]` bibliography (`UD19`), and achieve `G03` PASS.

**Why this step exists:** Downstream dataset choices (`UD02`/`UD04`) and neural architecture complexity (`UD08`) must answer rigorously bounded questions rather than meandering post-hoc explorations.

**Governing section references:** [OS §1](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-01); [OS §3](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-03); [OS §13](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-13); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-008` synthesis; `STEP-005` `UD19` audit complete; `G01–G02` current PASS.

**Estimated difficulty and time (provisional):** Moderate; 2–4 hours plus supervisor approval.

**Parallelizable:** No for final scientific ratification; supplementary citation cleanup can accompany drafting.

**Inputs:** `synthesis.md`, `gaps.csv`, `citation_audit.csv`, `O1–O6`, `RQ1–RQ3`.

**Expected outputs:** Locked `02_Literature/research_questions.md` (with formal $H_0/H_1$ hypotheses per RQ and explicit dataset-dimensionality contingencies for `RQ2`), resolved `UD19` `DEC`, updated `claims.csv`, and signed `G03` assessment.

**Repository/file changes:** Finalize `02_Literature/research_questions.md`; update `decisions.csv`, `claims.csv`, `gates.csv`, and `01_Project_Management/reviews/G03_assessment_<date>.md`.

**Execution procedure:**

1. Finalize formal mapping linking `O1–O6` $\leftrightarrow$ `RQ1–RQ3` $\leftrightarrow$ `GAP####` $\leftrightarrow$ required data modalities (`UD02`/`UD04`) $\leftrightarrow$ ablation factors (`UD08`/`UD13`) $\leftrightarrow$ evaluation metrics (`UD14`/`UD15`).
2. Explicitly formalize null/negative outcome interpretations (e.g., if cross-attention does not outperform early concatenation or `RSF` on compact features, specify how that answers `RQ2` honestly!).
3. Close `UD19` ensuring zero unverified seed references `[1]–[16]` remain as evidential support in `claims.csv`.
4. Audit all `G03` mandatory criteria (search logs, PRISMA flow, primary-source verification, counterevidence, RQ lock) and record signed `G03` PASS.

**Planning/review prompt:**

> Audit `research_questions.md` and `claims.csv` against `G03` criteria. Verify that `RQ1–RQ3` include explicit falsifiable hypotheses, required data-modality checks (especially for `RQ2` dimensionality), and zero unverified `[1]–[16]` claims.

**Implementation prompt:**

> Documentation only: finalize `02_Literature/research_questions.md`, close `UD19` in `decisions.csv`, and draft `G03_assessment_<date>.md` with exact artifact paths/hashes. Leave `G03` outcome unpassed until supervisor sign-off.

**Human-only actions and decisions:** Supervisor (`Dr. Md. Ali Hossain`) and Co-supervisor (`Ms. Nazmun Nessa Moon`) ratify `RQ1–RQ3`, bounded novelty framing, and sign `G03`.

**Version-control/artifact expectations:** Commit `research: lock RQ1-RQ3, resolve UD19 citation audit, and record G03 PASS (STEP-009)` with search cutoff date.

**Documentation updates:** `research_questions.md`, `decisions.csv`, `gates.csv`, `dashboard.md`, literature cutoff log.

**Verification checklist:**

- [ ] `O1–O6` and `RQ1–RQ3` link traceably to verified `GAP####` and `CLAIM####` records.
- [ ] `UD19` closed; zero corrupted/unverified `[1]–[16]` citations used for evidence.
- [ ] Both supporting and contradicting prior studies documented transparently.
- [ ] `G03` PASS signed and dated by supervisor.

**Common mistakes:** Requiring favorable novelty outcomes as a condition to pass `G03`; leaving `RQ2`'s modality-imbalance assumption disconnected from actual dataset dimensionality.

**Recovery procedure:** Reopen `STEP-007`/`008` for unsupported claims, refine RQ boundaries with supervisor, and re-assess `G03`.

**Definition of Done:** `G03` PASS; locked RQs govern dataset provenance discovery and feature engineering. Universal DoD applies.

**Next step:** [STEP-010](#step-010)

---

<a id="step-010"></a>
## STEP-010 — Discover METABRIC sources and evaluate modality dimensionality (`UD02`)

**Objective:** Locate the exact `15,054`-record/34-variable dataset referenced in the Proposal Form alongside canonical METABRIC distributions (`cBioPortal` / `EGA` / published supplements), and resolve whether high-dimensional tabular molecular matrices (`mRNA`, `CNA`, `mutations`) will join the clinical covariates.

**Why this step exists:** `RF05` reports `15,054` patient records while landmark METABRIC studies (`[2]`, `[3]`) report `~1,980–2,509` primary tumors. Furthermore, `RQ2` asks whether cross-attention prevents high-dimensional genomic features from dominating sparse clinical variables (`RF11`). Both issues must be evaluated prospectively before acquiring or analyzing restricted data.

**Governing section references:** [OS §3](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-03); [OS §4.1](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-04); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-009` complete; `G03` PASS.

**Estimated difficulty and time (provisional):** Moderate; 3–5 hours.

**Parallelizable:** Source discovery across cBioPortal, Synapse/EGA documentation, and local/coursework files can run concurrently; candidate matrix reconciliation is serialized.

**Inputs:** Locked `RQ1–RQ3`, `RF05`, `RF15`, `RF20`, literature dataset provenance notes (`P####`).

**Expected outputs:** Populated `03_Datasets/candidates.csv` (`CAND####`), source provenance comparison (`reports/candidate_comparison.md`), and modality dimensionality analysis (`compact 34-var biomarkers` vs. `clinical + gene-level tabular mRNA/CNA/mutations`).

**Repository/file changes:** Update `03_Datasets/candidates.csv`; write `03_Datasets/reports/candidate_comparison.md`.

**Execution procedure:**

1. Document the exact origin of the `15,054 / 34` METABRIC file (course-provided CSV, Kaggle mirror, multi-cohort derivative, etc.) without performing supervised modeling on it yet.
2. Catalog canonical cBioPortal `brca_metabric` files (`data_clinical_patient.txt`, `data_clinical_sample.txt`, `data_mrna_illumina_microarray_zscores_ref_diploid_samples.txt`, `data_cna.txt`, `data_mutations.txt`) and EGA accessions (`EGAS00000000083`) as independent primary references.
3. Compare documented sample counts, feature counts, patient-ID availability, relapse-endpoint availability (`RFS_MONTHS`, `RFS_STATUS`), and whether high-dimensional tabular molecular features stay strictly inside `RF20` (`tabular clinical + molecular biomarkers`, zero WSIs/FASTQ).
4. Evaluate candidate external validation cohorts (e.g., `TCGA-BRCA` / `SCAN-B`) purely as optional future external-validity notes (`UD16`) if feature overlap exists.

**Planning/review prompt:**

> Compare all METABRIC data candidates against `RQ1–RQ3` and `RF05`. Explain why `15,054` differs from canonical `~1,980–2,509` cohorts and assess whether adding canonical tabular gene-expression/CNA/mutation panels makes `RQ2`'s modality-dominance test scientifically authentic while respecting `RF20`.

**Implementation prompt:**

> Documentation only: populate `03_Datasets/candidates.csv` and `reports/candidate_comparison.md` with verified URLs, documented sample/variable counts, and unresolved access questions (`UD02`/`UD03`). Do not download restricted files or invent unknown permissions.

**Human-only actions and decisions:** Supervisors and researcher shortlist target cohort(s) and determine whether high-dimensional tabular omics panels are in scope (`UD02`).

**Version-control/artifact expectations:** Commit `candidates.csv` and `candidate_comparison.md` metadata only; zero raw patient tables committed.

**Documentation updates:** `03_Datasets/candidates.csv`, `candidate_comparison.md`, `UD02` status.

**Verification checklist:**

- [ ] Original provenance distinguished from Kaggle/repo mirrors (`DuplicateOf`).
- [ ] `15,054` vs. canonical `~2,000–2,509` gap explicitly documented as an open audit item.
- [ ] `RF20` tabular boundary verified (zero WSI or raw FASTQ/BAM intake).
- [ ] Grouping/patient-ID availability and license unknowns flagged cleanly.

**Common mistakes:** Treating a Kaggle mirror as primary METABRIC ground truth; ignoring `RQ2`'s dimensionality assumption when choosing predictors.

**Recovery procedure:** Reject undocumented mirrors, verify canonical cBioPortal/supplement provenance, and update candidate comparisons before `STEP-011`.

**Definition of Done:** Documented shortlist ready for legal, licensing, and institutional ethics clearance. Universal DoD applies.

**Next step:** [STEP-011](#step-011)

---

<a id="step-011"></a>
## STEP-011 — Clear data licenses, DUA terms, and institutional ethics waiver (`UD03`)

**Objective:** Verify written data-use terms, institutional DIU ethics exemption/determination for secondary de-identified biomedical analysis, and lawful artifact-sharing constraints before downloading raw cohorts.

**Why this step exists:** Secondary genomic-clinical cohorts carry binding Data Use Agreements (`EGA` DAC vs. open `cBioPortal` summary vs. `Kaggle` license restrictions). Q1 journals (`Nature` portfolio, `IEEE`, `Elsevier`) require an explicit Ethics / Data Availability Statement grounded in actual approvals.

**Governing section references:** [OS §1.5](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-01); [OS §4.1](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-04); [OS §10](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-10); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-010` shortlist; written source terms and institutional supervisor/ethics route identified.

**Estimated difficulty and time (provisional):** Moderate to hard; 2–4 hours preparation plus institutional turnaround.

**Parallelizable:** License checks per candidate source can proceed independently; acquisition waits for clearance.

**Inputs:** `candidate_comparison.md`, source license/DUA URLs, DIU CSE research/ethics guidance, `OS §10` storage policy.

**Expected outputs:** Signed/verified `UD03` decision (`DEC####`), license copies/summaries in `03_Datasets/licenses/`, institutional ethics waiver/exemption record, and allowed-compute matrix (`Google Colab` vs. local/institutional machine).

**Repository/file changes:** Create `03_Datasets/licenses/<source>_terms.md` and `03_Datasets/reports/access_decision.md`; update `decisions.csv` (`UD03`).

**Execution procedure:**

1. Inspect exact license and DUA terms for every shortlisted source (public cBioPortal access terms vs. controlled EGA raw access vs. Kaggle competition/CC terms).
2. Obtain formal DIU department/institutional confirmation on ethics exemption/approval for secondary analysis of de-identified breast cancer cohorts (`UD03`).
3. Confirm whether dataset terms permit uploading files to ephemeral cloud GPUs (`Google Colab`) or public Git/Zenodo mirrors (`UD20`), and forbid re-identification attempts.
4. Leave unapproved or restricted-pending sources strictly blocked.

**Planning/review prompt:**

> Audit licensing, DUA obligations, cloud-compute permissibility (`Google Colab`), and ethics-waiver requirements for each candidate METABRIC source. Never fabricate IRB/waiver approvals or assume open download equals unrestricted redistribution.

**Implementation prompt:**

> Documentation only: record actual license URLs, restrictions, and DIU determination status in `03_Datasets/licenses/` and `reports/access_decision.md`. Mark pending approvals explicitly unresolved.

**Human-only actions and decisions:** Supervisors and institutional/ethics custodian issue written determination (`UD03`); researcher signs data-custody compliance.

**Version-control/artifact expectations:** Commit license summaries and access matrix; store any private signed DUA correspondence in restricted tier.

**Documentation updates:** `03_Datasets/licenses/`, `access_decision.md`, `decisions.csv` (`UD03`), `risk_register.csv`.

**Verification checklist:**

- [ ] Acquisition, preprocessing, modeling, and publication uses explicitly permitted.
- [ ] Ethics/waiver status documented with actual institutional basis.
- [ ] Cloud/Colab processing and Git exclusion rules verified against terms.
- [ ] Denied or unclear sources blocked from download.

**Common mistakes:** Assuming Kaggle CSVs carry valid METABRIC redistribution rights; forgetting to verify whether derived weights trained on restricted cohorts can be shared publicly.

**Recovery procedure:** Halt unapproved transfers, request formal clarification or select cBioPortal public curated cohort under compliant terms, and update `DEC####`.

**Definition of Done:** Lawful authorization and ethics determination recorded for selected cohort intake (`UD03` cleared). Universal DoD applies.

**Next step:** [STEP-012](#step-012)

---

<a id="step-012"></a>
## STEP-012 — Acquire, checksum-lock, and register immutable raw datasets (`DS####`)

**Objective:** Download/ingest authorized raw data into read-only restricted storage (`03_Datasets/raw/DS####/`), lock cryptographic SHA-256 hashes, and reconcile raw file inventories.

**Why this step exists:** Silent re-downloads, Excel auto-formatting of gene symbols (`MARCH1`/`SEPT2`), or overwriting raw CSVs destroys reproducibility before modeling begins.

**Governing section references:** [OS §4.2](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-04); [OS §10](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-10); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-011` clearance (`UD03`); `G02` PASS (`environment/data/` ready); restricted storage provisioned.

**Estimated difficulty and time (provisional):** Moderate; 2–4 hours.

**Parallelizable:** Independent authorized sources (`15,054` file vs. canonical `cBioPortal` archive) can be hashed separately; `DS####` registry merges run serially.

**Inputs:** Authorized source URLs/archives, checksum utilities (`environment/data/`), `datasets.csv` schema.

**Expected outputs:** Immutable raw files in `03_Datasets/raw/DS####/`, SHA-256 manifest, verified raw row/column counts, durable encrypted backup, and `DS####` entries in `datasets.csv`.

**Repository/file changes:** Populate restricted `03_Datasets/raw/DS####/`; create `03_Datasets/manifests/DS####_files.csv`; update `03_Datasets/datasets.csv`.

**Execution procedure:**

1. Acquire exact authorized source files and record download URL/timestamp/version/study release tag.
2. Compute SHA-256 checksums immediately and mark `03_Datasets/raw/DS####/` read-only (`chmod`/filesystem lock) — **never** open and save raw `.csv`/`.txt` files in Excel!
3. Generate machine-verified row/column inventories (`RawRowCount`, column names, file encodings) using `environment/data/` tools.
4. Replicate raw files + checksums to approved backup tier and verify restore hash parity.

**Planning/review prompt:**

> Specify a read-only acquisition and SHA-256 locking workflow for the authorized METABRIC files, explicitly guarding against spreadsheet gene-name corruption and unlogged updates.

**Implementation prompt:**

> Write and run read-only intake/checksum scripts in `src/relapse_net/` / `13_Automation/`. Record exact SHA-256 hashes, row counts, and column counts into `03_Datasets/manifests/DS####_files.csv` without modifying raw bytes.

**Human-only actions and decisions:** Data steward/researcher executes authorized download and verifies backup restoration.

**Version-control/artifact expectations:** **Never** commit raw datasets to public Git; commit safe manifest hashes and schema inventories only.

**Documentation updates:** `datasets.csv`, `DS####_files.csv`, backup verification log.

**Verification checklist:**

- [ ] SHA-256 hashes verified for every acquired file.
- [ ] Raw files preserved byte-identical and never altered by spreadsheet editors.
- [ ] Exact `RawRowCount` and column schema recorded without guessing.
- [ ] Verified backup restore test passed.

**Common mistakes:** Opening METABRIC `.csv`/`.txt` files in Excel (corrupting gene symbols or dates); keeping the sole copy inside ephemeral Colab runtime storage.

**Recovery procedure:** Quarantine altered/incomplete files, re-download verified source archive, re-hash, and update `DS####` lineage cleanly.

**Definition of Done:** Immutable checksum-locked raw `DS####` inventory backed up and registered. Universal DoD applies.

**Next step:** [STEP-013](#step-013)

---

<a id="step-013"></a>
## STEP-013 — Execute forensic provenance, deduplication, and quality audit (`G04`)

**Objective:** Resolve the `15,054` vs. canonical METABRIC (`~1,980–2,509`) discrepancy (`UD02`), build the exact patient/duplicate linkage graph, quantify missingness and follow-up integrity, publish the Dataset Card (`T08`), and pass `G04`.

**Why this step exists:** This is the decisive scientific gate preventing duplicated-patient leakage, synthetic-data contamination, or corrupted cohort claims (`RF05`). Any unresolved duplicate structure destroys `C-index` validity.

**Governing section references:** [OS §4.1–§4.2](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-04); [OS §13](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-13); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-012` immutable `DS####`; `environment/data/` tools; `G03` current PASS.

**Estimated difficulty and time (provisional):** Hard; 4–8 hours of deep forensic EDA.

**Parallelizable:** Automated duplicate/missingness/distribution scripts and canonical METABRIC cross-checks run cleanly before joint human review.

**Inputs:** `DS####` raw files, canonical `cBioPortal` reference metadata, `T08` (`dataset_card.md`), `UD02`.

**Expected outputs:** Signed `03_Datasets/reports/DS####_provenance_audit.md` reconciling `15,054` vs. `N_unique`, duplicate/near-duplicate linkage map (`PAT########` / `GRP########`), missingness & anomaly report (`DS####_quality.md`), `DS####_card.md`, resolved `UD02` `DEC`, and `G04` PASS assessment.

**Repository/file changes:** Create `03_Datasets/reports/DS####_provenance_audit.md`, `DS####_quality.md`, `DS####_card.md`, restricted `manifests/DS####_patients.csv`; update `datasets.csv`, `decisions.csv`, and `reviews/G04_assessment_<date>.md`.

**Execution procedure:**

1. Measure exact row counts, unique `Patient ID` / `Sample ID` counts, exact row duplicates, and near-duplicate clinical-molecular signatures (excluding IDs, e.g., identical age + tumor size + NPI + survival time).
2. Compare univariate marginal distributions, category levels, and event rates against canonical published METABRIC (`Curtis 2012`, `Pereira 2016`, `cBioPortal`) to diagnose whether `15,054` is duplicated, synthetically augmented, multi-sample, or a distinct cohort (`§4.1`).
3. Audit missingness percentages per variable, negative/zero follow-up durations, non-numeric artifacts in numeric fields, and extreme outliers—**strictly without performing supervised feature selection or outcome-driven tuning (`RF09`)**.
4. Resolve `UD02` formally with supervisors (e.g., deduplicate to unique canonical real patients; optionally expand with canonical cBioPortal tabular mRNA/CNA/mutations if needed for `RQ2`), reconcile counts (`Raw = RetainedUnique + Deduplicated/Quarantined`), and assess `G04`.

**Planning/review prompt:**

> Design a forensic audit proving whether `DS####` (`15,054` rows) reflects unique patients, repeated/multi-sample expansions, synthetic oversampling, or multi-cohort records relative to canonical METABRIC (`~1,980–2,509`). State exact reconciliation criteria for `UD02` and `G04` without touching supervised model tuning.

**Implementation prompt:**

> Implement read-only forensic EDA in `src/relapse_net/audit/` outputting exact row/patient/duplicate counts, missingness tables, follow-up summaries, and distribution comparisons against canonical METABRIC into `03_Datasets/reports/`. Preserve raw bytes unaltered.

**Human-only actions and decisions:** Supervisors and researcher adjudicate `UD02` disposition (`deduplicated real cohort` + `omics expansion decision`), verify provenance conclusions, and sign `G04`.

**Version-control/artifact expectations:** Commit aggregate provenance/quality reports and `DS####_card.md`; store patient/duplicate linkage tables in restricted tier.

**Documentation updates:** `DS####_provenance_audit.md`, `DS####_card.md`, `decisions.csv` (`UD02`), `gates.csv`, `risk_register.csv`.

**Verification checklist:**

- [ ] `15,054` vs. unique-patient METABRIC discrepancy empirically explained and reconciled.
- [ ] Exact and near-duplicate linkage graph constructed cleanly.
- [ ] Count reconciliation (`RawRowCount = UniqueRetained + Excluded/Duplicates`) verified algebraically.
- [ ] Molecular feature dimensionality assessed against `RQ2` requirements.
- [ ] `G04` PASS signed with verified provenance and lawful `UD02`/`UD03` records.

**Common mistakes:** Splitting `15,054` rows blindly without checking near-duplicates; treating synthetic SMOTE rows as valid test patients; claiming "15,054 METABRIC patients" in paper prose when unique patients are ~1,980–2,509.

**Recovery procedure:** Quarantine synthetic/duplicated records, re-acquire canonical cBioPortal cohort under `STEP-012` if raw file lacks valid patient IDs, and reassess `G04`.

**Definition of Done:** `G04` PASS with verified cohort provenance, deduplicated unique-patient identity table, and resolved `UD02`/`UD03`. Universal DoD applies.

**Next step:** [STEP-014](#step-014)

---

<a id="step-014"></a>
## STEP-014 — Define clinical-molecular ontology and enforce Target & Outcome Leakage Firewall (`UD04`)

**Objective:** Classify every variable in the verified `DS####` into Clinical Branch, Molecular Branch, Target Endpoint, Identifier, or **Blocked Leakage Blacklist**, protecting against subtle clinical/survival leakage (`RF06`).

**Why this step exists:** Including `Relapse Free Status (Months)`, `Overall Survival (Months)`, `Overall Survival Status`, `Patient's Vital Status`, or post-relapse variables inside $X$ produces artificial `C-index > 0.98` models that are scientifically worthless and immediately flagged at Q1 peer review.

**Governing section references:** [OS §4.2](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-04); [OS §6.1](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-06); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-013` complete; `G04` PASS; clinical/domain guidance available.

**Estimated difficulty and time (provisional):** Hard; 3–5 hours plus clinical review.

**Parallelizable:** Clinical variable profiling and molecular panel mapping can run in parallel before joint firewall approval.

**Inputs:** `DS####` column schema, `RF06`, `RF10`, `RF15`, `UD04`, oncology literature definitions.

**Expected outputs:** Complete `04_Features_Endpoints/features.csv` (`FEAT####`), `leakage_firewall.csv` (explicitly blacklisting every post-baseline/outcome variable), modality balance documentation (checking whether `D_mol` vs. `D_clin` supports `RQ2`), and treatment-confounding flag audit.

**Repository/file changes:** Create `04_Features_Endpoints/features.csv`, `leakage_firewall.csv`, `biological_reference.md`; update `decisions.csv` (`UD04`).

**Execution procedure:**

1. Inspect every column's clinical timing and semantic meaning: admit **only** baseline/primary-tumor variables available at or near primary diagnosis/resection into predictor candidates (`Age`, `Menopausal State`, `Stage`, `Grade`, `Tumor Size`, `Lymph nodes positive`, `NPI`, `Cellularity`, `Surgery Type`, `ER/PR/HER2`, `PAM50`, `IntClust 1–10`, `Mutation Count`, `TMB`, plus tabular gene-expression/CNA/mutation features if adopted).
2. Quarantine `Relapse Free Status`, `Relapse Free Status (Months)`, `Overall Survival Status`, `Overall Survival (Months)`, `Patient's Vital Status`, `Cohort` (unless tested as site variable), and IDs inside `leakage_firewall.csv` (`HARD BLOCKED`).
3. Audit adjuvant treatment indicators (`Chemotherapy`, `Hormone Therapy`, `Radio Therapy`) for baseline-assignment vs. immortal-time/confounding-by-indication caveats (`OS §1.5` & `§4.2`); decide whether to run primary models *with* baseline treatment covariates and a sensitivity run *without* treatment covariates (`UD04`)!
4. Document exact continuous vs. categorical vs. high-dimensional molecular token type per `FEAT####` (`RF10`).

**Planning/review prompt:**

> Audit every variable in `DS####` against baseline timing, `RF06` leakage risks, treatment confounding, and `RF10` embedding type (`continuous` vs. `categorical` vs. `high-dim molecular`). Justify every blocked column in `leakage_firewall.csv` and verify `RQ2` modality balance.

**Implementation prompt:**

> Documentation & schema lock: populate `04_Features_Endpoints/features.csv` and `leakage_firewall.csv`, and write unit tests (`tests/test_leakage_firewall.py`) asserting that the feature loader throws a hard exception if any blacklisted column appears in $X$.

**Human-only actions and decisions:** Clinical/oncology advisor and supervisors approve final predictor list, modality assignment, and treatment-covariate sensitivity policy (`UD04`).

**Version-control/artifact expectations:** Commit `features.csv`, `leakage_firewall.csv`, and firewall tests.

**Documentation updates:** `04_Features_Endpoints/README.md`, `features.csv`, `decisions.csv` (`UD04`).

**Verification checklist:**

- [ ] Zero outcome, duration, vital-status, or ID variables appear in predictor tensors.
- [ ] Every predictor unambiguously assigned to Clinical (`Modality A`) or Molecular (`Modality B`) and continuous/categorical pathway.
- [ ] Adjuvant treatment confounding policy explicitly documented.
- [ ] Automated leakage blacklist test fails fast if a blocked variable enters $X$.

**Common mistakes:** Leaving `Overall Survival (Months)` or `Vital Status` in $X$ because only `relapse-duration` was named explicitly in Proposal p. 3; failing to notice composite collinearity (`NPI` vs. `Tumor Size` + `Grade` + `Lymph nodes`).

**Recovery procedure:** Immediately revoke affected `FEATREL`/`REL`, purge leaked columns, mark downstream splits/models `STALE`, and re-verify firewall.

**Definition of Done:** Approved clinical-molecular feature ontology and programmatic leakage firewall ready for survival endpoint freeze (`UD04` resolved). Universal DoD applies.

**Next step:** [STEP-015](#step-015)

---

<a id="step-015"></a>
## STEP-015 — Freeze survival endpoint, censoring rules, and competing-risks protocol (`G05`)

**Objective:** Formalize the mathematical relapse endpoint $(T_i, E_i)$, competing-risk handling (`DeepHit` vs. `DeepSurv`), evaluation horizons (`36, 60, 120` months), harmonized binary comparator cohort rules, and pass `G05`.

**Why this step exists:** Without an unambiguous censoring and competing-risk specification (`UD05`), Cox/DeepSurv, DeepHit competing risks, and Proposal binary classifiers (`LR/RF/SVM/XGBoost`) cannot be compared coherently in one Q1 paper.

**Governing section references:** [OS §4.3](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-04); [OS §6.2](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-06); [OS §13](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-13).

**Prerequisites:** `STEP-014` `features.csv` & `leakage_firewall.csv`; `G04` current PASS.

**Estimated difficulty and time (provisional):** Hard; 3–5 hours plus supervisor/method review.

**Parallelizable:** Mathematical drafting of DeepSurv vs. DeepHit endpoint mappings and binary horizon IPCW rules can run concurrently before joint approval.

**Inputs:** `DS####` outcome columns (`Relapse Free Status`, `Relapse Free Status (Months)`, `Overall Survival Status`, `Overall Survival (Months)`), `RF07`, `RF12`, `RF19`, `UD05`.

**Expected outputs:** Approved `04_Features_Endpoints/endpoint_spec.md` (`T09`), resolved `UD05` `DEC####`, and signed `G05` assessment.

**Repository/file changes:** Create `04_Features_Endpoints/endpoint_spec.md`; update `decisions.csv` (`UD05`) and `reviews/G05_assessment_<date>.md`.

**Execution procedure:**

1. Define primary single-event Relapse-Free Survival (`RFS`) tuple $(T_i, E_i^{\text{relapse}})$ and specify handling of missing, negative, or zero follow-up times (`T_i <= 0`).
2. Cross-check deaths occurring *without* prior recorded relapse (`Not Recurred` + `Deceased`): specify primary cause-specific censoring rule (`DeepSurv`) alongside competing-risks formulation (`Event 1 = Relapse`, `Event 2 = Non-relapse Death`, `0 = Censored` for `DeepHit` sensitivity analysis).
3. Lock fixed evaluation horizons $t^* \in \{36, 60, 120\}$ months (capturing early aggressive relapse vs. late ER+ relapse trajectories, `RF19`) and define censoring-unbiased evaluation for Proposal binary baselines (`LR/RF/SVM/XGBoost`: IPCW-weighted horizon metrics and/or uncensored-$t^*$ subcohort sensitivity).
4. Review and ratify `G05` with supervisors and method reviewer.

**Planning/review prompt:**

> Formalize the RFS endpoint, zero/missing duration exclusion rules, death-without-relapse competing-risk strategy (`DeepSurv` vs. `DeepHit`), and censoring-honest evaluation of Proposal binary baselines (`LR`, `RF`, `SVM`, `XGBoost`) at 3/5/10-year horizons.

**Implementation prompt:**

> Documentation only: finalize `04_Features_Endpoints/endpoint_spec.md` (`T09`) and `DEC####` for `UD05`. Leave numeric evaluation thresholds/cutpoints unchosen until `STEP-024`/`STEP-031`.

**Human-only actions and decisions:** Clinical advisor, method reviewer, and supervisors ratify `UD05` and sign `G05`.

**Version-control/artifact expectations:** Commit `endpoint_spec.md`, `decisions.csv`, and `G05` assessment.

**Documentation updates:** `04_Features_Endpoints/endpoint_spec.md`, `decisions.csv`, `gates.csv`, `dashboard.md`.

**Verification checklist:**

- [ ] Primary $(T, E)$ relapse definition and $T \le 0$ exclusion rule explicit.
- [ ] Death-without-relapse competing risk addressed explicitly for `DeepSurv` vs. `DeepHit`.
- [ ] Early vs. late horizons (`36, 60, 120` months) and binary censoring rule defined.
- [ ] `G05` PASS signed before feature/endpoint QA.

**Common mistakes:** Treating death without relapse as standard non-informative censoring without checking prevalence; evaluating binary `XGBoost`/`LR` on raw all-time `Relapse Free Status` while ignoring censoring time!

**Recovery procedure:** Revise ambiguous endpoint edge cases, reissue `endpoint_spec.md` version, and re-verify `G05`.

**Definition of Done:** `G05` PASS locking predictor ontology, leakage firewall, and survival endpoint rules. Universal DoD applies.

**Next step:** [STEP-016](#step-016)

---

<a id="step-016"></a>
## STEP-016 — Audit cross-variable biological coherence, coding harmony, and modality dimensionality

**Objective:** Verify internal clinical-biological consistency across `DS####` records (e.g., `NPI` consistency, `ER/IHC` vs. `PAM50` alignment, unit integrity) and harmonize categorical vocabularies **without** peeking at test survival outcomes.

**Why this step exists:** Tabular oncology exports—and especially Kaggle/derivative files (`15,054` claim)—often suffer scrambled rows, mixed units (`mm` vs. `cm`), case-variant categories (`lumA` vs. `LumA`), or biologically impossible combinations (`Basal-like` tumors coded `ER+`/`HER2+` at impossible rates, or `NPI` violating its arithmetic definition).

**Governing section references:** [OS §4.4](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-04); [OS §6.1](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-06); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-015` complete; `G05` PASS; deterministic harmonization specs.

**Estimated difficulty and time (provisional):** Moderate to hard; 3–5 hours.

**Parallelizable:** Deterministic coding cleanup and biological plausibility diagnostics can run concurrently on approved read-only scripts.

**Inputs:** `DS####`, `features.csv`, `biological_reference.md`, `T10` (`feature_qa_batch.md`).

**Expected outputs:** Biological coherence audit report (`04_Features_Endpoints/reviews/biological_coherence_qa.md`), deterministic string/unit harmonization map, outlier/impossible-value quarantine ledger, and verified modality feature counts (`D_clinical` vs. `D_molecular`).

**Repository/file changes:** Implement deterministic schema/harmony module in `src/relapse_net/features/`; write `04_Features_Endpoints/reviews/biological_coherence_qa.md`.

**Execution procedure:**

1. Check `NPI` against `0.2 × Tumor_Size(cm) + Lymph_Node_Score + Grade` across complete rows; quantify exact/near concordance vs. discrepancies (flagging corrupted or synthetic rows!).
2. Audit receptor concordance (`ER Status` vs. `ER status measured by IHC`, `HER2 Status` vs. `SNP6`, `PAM50` vs. `ER`/`HER2`) and range bounds (`Age` $\in [18, 105]$, `Tumor Size > 0`, `Lymph nodes >= 0`).
3. Apply strictly **deterministic** per-record string normalization (merging whitespace/casing variants, preserving raw codes in audit logs) and document exact missing/invalid sentinel conversions (`"NA"`, `"?"`, `""` → `NaN`).
4. Verify actual predictor counts (`D_clinical` continuous + categorical vs. `D_molecular` continuous + categorical + omics) and confirm alignment with `RQ2`.

**Planning/review prompt:**

> Specify deterministic biological-coherence checks (NPI arithmetic, ER/PR/HER2 vs. PAM50 concordance, unit bounds) and string harmonization rules for `DS####`. Confirm zero use of target outcome distributions in this step.

**Implementation prompt:**

> Implement deterministic plausibility and string-harmonization checks in `src/relapse_net/` and output `biological_coherence_qa.md` plus unit tests (`tests/test_feature_harmony.py`). Never overwrite raw data or drop outliers silently without logging.

**Human-only actions and decisions:** Clinical/oncology advisor reviews plausibility anomalies (`NPI` mismatches, receptor conflicts) and approves exclusion/retention rules for corrupted records.

**Version-control/artifact expectations:** Commit harmony code, unit tests, and aggregate coherence QA report.

**Documentation updates:** `biological_coherence_qa.md`, `features.csv` notes, `risk_register.csv`.

**Verification checklist:**

- [ ] `NPI`, receptor-subtype concordance, and clinical bounds audited quantitatively.
- [ ] All deterministic category mappings documented and reversible.
- [ ] Zero cross-patient fitted parameters or survival-outcome peeking performed.
- [ ] Exact clinical vs. molecular predictor dimensionalities verified.

**Common mistakes:** Using training+test means/modes during pre-split cleaning; silently dropping biologically unusual patients instead of checking whether data corruption occurred.

**Recovery procedure:** Quarantine faulty harmonization rules, verify raw source encoding, and re-run coherence checks cleanly.

**Definition of Done:** Clinical-molecular feature harmony and biological plausibility audited and verified. Universal DoD applies.

**Next step:** [STEP-017](#step-017)

---

<a id="step-017"></a>
## STEP-017 — Audit censoring integrity, RFS-vs-OS consistency, and competing events

**Objective:** Verify survival endpoint completeness, follow-up censoring symmetry, `RFS` vs. `OS` chronological invariants, and competing death prevalence across `DS####` under `endpoint_spec.md`.

**Why this step exists:** In real METABRIC exports, occasional rows contain missing `Relapse Free Status`, zero follow-up, $T_{\text{RFS}} > T_{\text{OS}}$, or substantial non-relapse mortality (`Not Recurred` + `Deceased`). Unaudited survival targets quietly corrupt both `DeepSurv` partial likelihood and `DeepHit` CIF calibration.

**Governing section references:** [OS §4.3](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-04); [OS §6.2](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-06); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-016` coherence QA; `STEP-015` `endpoint_spec.md`; `G05` current PASS.

**Estimated difficulty and time (provisional):** Moderate to hard; 3–4 hours.

**Parallelizable:** Automated duration-invariant scripts and competing-risk cross-tabulations run together prior to human adjudication.

**Inputs:** `DS####`, `endpoint_spec.md`, `T10`.

**Expected outputs:** Endpoint integrity & competing-risk audit (`04_Features_Endpoints/reviews/endpoint_audit.md`), exact count of `Relapsed`, `Alive-Censored`, `Dead-without-Relapse (Competing Risk)`, and `Excluded (Missing/Invalid T or E)`, plus reverse-KM median follow-up summary.

**Repository/file changes:** Create `04_Features_Endpoints/reviews/endpoint_audit.md` and restricted cleaned endpoint manifest; add endpoint unit assertions in `tests/`.

**Execution procedure:**

1. Cross-tabulate `Relapse Free Status` $\times$ `Overall Survival Status` $\times$ `Death from Cancer` (where present) and measure competing-death incidence.
2. Assert $0 < T_{\text{RFS}} \le T_{\text{OS}}$ (within documented precision tolerance); log every violation (`T <= 0`, missing status, `T_RFS > T_OS`) with exact `PatientID` into an exclusion/adjudication queue.
3. Compute overall reverse Kaplan-Meier median follow-up and verify horizon sample coverage at `36`, `60`, and `120` months (checking censoring attrition for Proposal binary horizon comparators).
4. Adjudicate borderline records strictly under `endpoint_spec.md` rules with supervisor sign-off.

**Planning/review prompt:**

> Audit `Relapse Free Status`, `Relapse Free Status (Months)`, and `Overall Survival` invariants across `DS####`. Quantify competing deaths (`Deceased` without recorded relapse) and recommend whether single-event `DeepSurv` requires a mandatory `DeepHit` competing-risk analysis.

**Implementation prompt:**

> Run deterministic endpoint audit scripts in `src/relapse_net/` outputting aggregate contingency tables, reverse-KM follow-up summaries, and anonymized exclusion counts into `endpoint_audit.md`. Preserve restricted patient IDs off public Git.

**Human-only actions and decisions:** Clinical/method reviewers adjudicate any duration conflict (`T_RFS > T_OS`) or competing-risk coding rule (`UD05`).

**Version-control/artifact expectations:** Commit aggregate `endpoint_audit.md` and exclusion code summary; keep restricted manifests tiered.

**Documentation updates:** `endpoint_audit.md`, `endpoint_spec.md` addendum if needed, `decisions.csv`.

**Verification checklist:**

- [ ] Contingency table reconciles 100% of unique patients (`Retained + Excluded = Unique`).
- [ ] Competing death-without-relapse prevalence quantified explicitly.
- [ ] Reverse-KM median follow-up and horizon (`36/60/120` mo) censoring counts logged.
- [ ] Zero ad-hoc exclusions outside pre-approved `endpoint_spec.md` criteria.

**Common mistakes:** Dropping $T_{\text{RFS}} = 0$ rows silently without reporting sample attrition; ignoring high non-relapse mortality in single-risk Cox/DeepSurv interpretations.

**Recovery procedure:** Re-apply `endpoint_spec.md` exclusions cleanly, document adjudicated anomalies, and update downstream counts before `STEP-018`.

**Definition of Done:** Verified, reconciled survival and competing-risk target ledger ready for feature-release freeze. Universal DoD applies.

**Next step:** [STEP-018](#step-018)

---

<a id="step-018"></a>
## STEP-018 — Freeze verified feature-endpoint release (`FEATREL####`) and pass `G06`

**Objective:** Execute final automated schema/leakage/endpoint integrity checks, bind immutable `FEATREL####` SHA-256 hashes, and pass `G06`.

**Why this step exists:** Freezing the clean, leak-free, biologically coherent feature-and-endpoint contract (`FEATREL####`) before splitting guarantees that every model, baseline, and split operates on identical ground-truth schemas.

**Governing section references:** [OS §4.5](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-04); [OS §6](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-06); [OS §13](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-13).

**Prerequisites:** `STEP-016` & `STEP-017` QA complete; `G04–G05` current PASS.

**Estimated difficulty and time (provisional):** Moderate; 2–4 hours.

**Parallelizable:** Automated schema tests and human sign-off memo prep can accompany final hash verification.

**Inputs:** `DS####`, `features.csv`, `leakage_firewall.csv`, `endpoint_spec.md`, `biological_coherence_qa.md`, `endpoint_audit.md`.

**Expected outputs:** Immutable `FEATREL####` entry in `04_Features_Endpoints/feature_releases.csv` (with `LeakageBlacklistHash`, `FeatureMapHash`, clinical/molecular predictor counts, finalized horizons), `feature_release_audit.md`, and signed `G06` PASS assessment.

**Repository/file changes:** Update `04_Features_Endpoints/feature_releases.csv`; write `reviews/feature_release_audit.md` and `01_Project_Management/reviews/G06_assessment_<date>.md`.

**Execution procedure:**

1. Run full automated QA suite (`tests/test_leakage_firewall.py`, schema range/type validation, `PatientID` uniqueness, zero outcome variables in $X$, exact target $(T, E)$ completeness).
2. Reconcile exact final sample count $N_{\text{eligible}}$, clinical feature count $D_{\text{clin}}$, molecular feature count $D_{\text{mol}}$, and event counts across primary & competing-risk definitions.
3. Compute immutable SHA-256 hashes for predictor schema, blacklist, and harmonized restricted matrix; register `FEATREL0001`.
4. Assess and sign `G06` with Clinical/Data Reviewer.

**Planning/review prompt:**

> Audit `FEATREL0001` readiness against `G06` criteria: zero outcome/duration leakage, biological coherence, reconciled unique-patient exclusions, and verified competing-risk target coding. Report any residual missingness or uncertainty honestly.

**Implementation prompt:**

> Run validation scripts to freeze `FEATREL0001`, record exact SHA-256 checksums into `feature_releases.csv`, and generate `feature_release_audit.md`. Fail immediately if any blacklisted leakage feature or invalid target remains.

**Human-only actions and decisions:** Clinical/Data Reviewer signs `G06`; researcher updates dashboard.

**Version-control/artifact expectations:** Commit `feature_releases.csv`, audit report, and `G06` record; keep restricted harmonized feature table in restricted storage.

**Documentation updates:** `feature_releases.csv`, `gates.csv`, `dashboard.md`, `G06` review.

**Verification checklist:**

- [ ] `LeakageBlacklistHash` and `FeatureMapHash` locked and verified.
- [ ] `N_eligible` reconciles 100% with `STEP-013` and `STEP-017` exclusions.
- [ ] Zero invalid/negative survival durations or unverified column names remain.
- [ ] `G06` PASS signed and dated.

**Common mistakes:** Computing correlation feature screening with survival outcomes prior to splitting; mutating `FEATREL0001` later without incrementing to `FEATREL0002` and marking `G06` stale.

**Recovery procedure:** Quarantine defective release, fix schema/firewall, issue `FEATREL0002`, and repeat `G06`.

**Definition of Done:** `G06` PASS for an immutable, zero-leakage feature-endpoint release ready for grouped splitting (`STEP-020`) and fit-isolated preprocessing design (`STEP-019`). Universal DoD applies.

**Next step:** [STEP-019](#step-019)

---

<a id="step-019"></a>
## STEP-019 — Design fit-isolated preprocessing and heterogeneous representation pipeline (`UD06`)

**Objective:** Specify the exact missingness handling, numerical transformations, categorical entity-embedding preparation, and (if adopted) high-dimensional molecular encoding—enforcing strict **fit-on-training-only** rules (`UD06`).

**Why this step exists:** Fitting imputers, scalers, quantile transforms, or gene variance/PCA filters across all patients leaks test-set distribution geometry into training. Furthermore, naive mean imputation erases informative `MNAR` clinical missingness patterns in METABRIC.

**Governing section references:** [OS §4.4](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-04); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-018` complete (`FEATREL0001` locked, `G06` PASS).

**Estimated difficulty and time (provisional):** Hard; 3–5 hours.

**Parallelizable:** Continuous numeric pipeline specs and categorical/molecular encoder specs can be drafted in parallel before integration review.

**Inputs:** `FEATREL0001`, `biological_coherence_qa.md`, missingness profiles, `RF08`, `RF10`, `UD06`, `T11`.

**Expected outputs:** Approved `05_Preprocessing/specs/pipeline.md`, proposed `configs/PP0001.yaml`, missingness-indicator contract, and transformation unit-test specs for `src/relapse_net/preprocessing/`.

**Repository/file changes:** Create `05_Preprocessing/specs/pipeline.md` and `05_Preprocessing/configs/PP0001.yaml`; implement fit/transform modules + synthetic fit-isolation tests in `tests/test_preprocessing.py`.

**Execution procedure:**

1. Define missingness handling per `FEAT####`: generate binary missingness-indicator flags (`is_missing_<col>`) where missing rate exceeds threshold, map categorical missingness to an explicit `<MISSING>` embedding token, and compare candidate training-only numerical imputers (`IterativeImputer`/MICE vs. KNN vs. median) on validation (`UD06`).
2. Specify distribution transforms for skewed continuous clinical/genomic variables (`log1p` on `Mutation Count`, `Lymph nodes positive`, `Tumor Size`) plus training-fitted scaling (`RobustScaler`/`StandardScaler`/`QuantileTransformer` matching numerical tokenizer needs).
3. Define categorical vocabulary freezing (`<UNK>` and `<MISSING>` indices, minimum frequency rules) mapped explicitly to `nn.Embedding` lookup dimensions.
4. If high-dimensional molecular matrices (`mRNA`/`CNA`/`mutations`) were included under `UD02`/`UD04`, specify **strictly unsupervised** training-only filtering/compression (e.g., variance/MAD threshold or pathway gene-set grouping fitted on `train` only—never outcome-supervised filtering before CV/split!).

**Planning/review prompt:**

> Design a leakage-proof preprocessing specification (`PP0001`) tailored to heterogeneous clinical continuous/categorical covariates and molecular profiles. Explicitly preserve informative missingness and verify zero cross-partition statistic computation.

**Implementation prompt:**

> Implement modular `Preprocessor` classes in `src/relapse_net/preprocessing/` with explicit `.fit(train_df)` and deterministic `.transform(df)` methods plus `tests/test_preprocessing.py` verifying zero test-data dependence on synthetic fixtures. Do not fit on real `FEATREL` splits before `STEP-020` passes `G07`.

**Human-only actions and decisions:** Supervisors and implementer ratify `UD06` baseline preprocessing choices (`PP0001`) while keeping alternative imputation/scaling choices as controlled ablations (`STEP-030`).

**Version-control/artifact expectations:** Commit preprocessing specs, configs, and synthetic unit tests; store serialized fitted artifacts in restricted storage at `STEP-021`.

**Documentation updates:** `05_Preprocessing/specs/pipeline.md`, `decisions.csv` (`UD06`).

**Verification checklist:**

- [ ] Every transform separates `.fit(train)` from `.transform(val/test)` unambiguously.
- [ ] Informative missingness preserved via `<MISSING>` embeddings / missingness indicators.
- [ ] High-dimensional omics filter (if used) never inspects survival targets outside `train`.
- [ ] Synthetic unit tests prove changing validation/test rows leaves fitted state identical.

**Common mistakes:** Calling `StandardScaler().fit_transform(full_df)` or `IterativeImputer().fit_transform(full_df)` before `train_test_split`; encoding missing categories as `0` or mode silently.

**Recovery procedure:** Disable leaked transform, repair `.fit()` isolation, regenerate affected `PP####` / `REL####`, and mark downstream experiments `STALE`.

**Definition of Done:** Approved, unit-tested preprocessing design ready to materialize immediately after split lock (`G07`). Universal DoD applies.

**Next step:** [STEP-020](#step-020)

---

<a id="step-020"></a>
## STEP-020 — Construct and approve the leakage-safe grouped stratified split (`G07`)

**Objective:** Partition `FEATREL0001` by connected patient/duplicate components (`SPLIT0001`), verify event, follow-up, and subtype balance across splits, cryptographically seal the held-out final test lockbox, and pass `G07`.

**Why this step exists:** Random row-level splitting leaks repeated patients/near-duplicates (`RF05`) and induces random imbalance in rare `PAM50`/`IntClust` strata or censoring distributions across Train/Val/Test.

**Governing section references:** [OS §4.5](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-04); [OS §13](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-13); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-018` `FEATREL0001` (`G06` PASS); `STEP-019` preprocessing spec; `UD07` split policy ready for approval.

**Estimated difficulty and time (provisional):** Hard; 3–5 hours plus supervisor sign-off.

**Parallelizable:** No competing split optimization based on downstream scores; grouping-graph verification and balance diagnostics run deterministically.

**Inputs:** `FEATREL0001` unique-patient manifest, duplicate/near-duplicate graph (`STEP-013`), `UD07` target proportions (`70/15/15` primary holdout or `80/20` + 5-fold dev CV), `T12`.

**Expected outputs:** Immutable `03_Datasets/splits/SPLIT0001/manifest.csv`, `report.md` (target vs. actual counts, event rate, reverse-KM follow-up balance, `PAM50`/`ER`/`Stage` distributions across Train/Val/Test, overlap=0 proof), resolved `UD07` `DEC`, sealed test lockbox, and signed `G07` assessment.

**Repository/file changes:** Create restricted `03_Datasets/splits/SPLIT0001/manifest.csv`, public-safe aggregate `report.md`, `decisions.csv` (`UD07`), and `01_Project_Management/reviews/G07_assessment_<date>.md`.

**Execution procedure:**

1. Build the connected-component grouping graph linking any shared `PatientID`, `SampleID`, or near-duplicate feature signature (`STEP-013`).
2. Partition connected components deterministically (`seed` recorded) using multi-way stratification across `EventStatus (E)` $\times$ `FollowUpQuartile` $\times$ `PAM50/ER_Status` (`70% Train / 15% Val / 15% Test`, or `80% 5-Fold Dev / 20% Sealed Test` per `UD07`).
3. Run automated assertions verifying: zero patient/group intersection across partitions, exact patient count reconciliation, statistically balanced event rates, censoring distributions, and molecular subtype proportions.
4. Seal the `Test` partition (separate encrypted/restricted file permissions + custody access log) prohibiting any model tuning or EDA on test until `G11`; ratify `G07`.

**Planning/review prompt:**

> Design and audit `SPLIT0001` using connected-component patient/duplicate grouping and joint stratification on event status, follow-up quartile, and molecular subtype. Verify balance metrics and lockbox sealing rules for `G07`.

**Implementation prompt:**

> Implement deterministic grouped stratified splitting in `src/relapse_net/splits/`, generate `SPLIT0001/manifest.csv` and aggregate `report.md`, and run `tests/test_splits.py` asserting zero cross-partition patient/duplicate overlap. Lock test partition custody immediately.

**Human-only actions and decisions:** Supervisors and data lead approve split design (`UD07`), accept rounding/group-balance tradeoffs, and sign `G07`.

**Version-control/artifact expectations:** Commit aggregate `SPLIT0001/report.md`, split config/seed, and `G07` review; store `manifest.csv` containing `PatientID` in restricted storage.

**Documentation updates:** `SPLIT0001/report.md`, `decisions.csv` (`UD07`), `gates.csv`, `dashboard.md`.

**Verification checklist:**

- [ ] `set(train_groups) & set(val_groups) & set(test_groups) == empty` asserted programmatically.
- [ ] Event rate, median follow-up, and `PAM50`/`Stage` balance verified across all partitions.
- [ ] Re-running script with saved seed reproduces identical partition assignment.
- [ ] Test lockbox sealed (`G07` PASS recorded before any training-fitted preprocessing).

**Common mistakes:** Tuning the split random seed until validation looks favorable; breaking patient/duplicate groups to force exact integer percentages.

**Recovery procedure:** Invalidate defective `SPLIT`, quarantine descendants, fix grouping graph, issue `SPLIT0002`, and disclose any accidental test exposure honestly.

**Definition of Done:** `G07` PASS with reproducible zero-overlap grouped split and sealed test lockbox. Universal DoD applies.

**Next step:** [STEP-021](#step-021)

---

<a id="step-021"></a>
## STEP-021 — Materialize train-fitted prepared release (`REL0001`) and pass `G08`

**Objective:** Fit `PP0001` strictly on the `SPLIT0001` training partition, deterministically transform `Train`, `Validation`, and sealed `Test` tensors without reading test performance, bind immutable `REL0001`, and pass `G08`.

**Why this step exists:** Guarantees that every downstream baseline (`Cox-PH`, `RSF`, `XGBoost`, `LR/RF/SVM`) and deep survival model consumes the exact same leak-free, zero-NaN, schema-verified input release.

**Governing section references:** [OS §4.4–§4.6](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-04); [OS §13](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-13); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-019` pipeline tested; `STEP-020` `SPLIT0001` (`G07` PASS); `G06` current PASS.

**Estimated difficulty and time (provisional):** Moderate to hard; 3–5 hours.

**Parallelizable:** Deterministic transforms of `Val` and `Test` can execute separately after `Train` fit state freezes.

**Inputs:** `FEATREL0001`, `SPLIT0001`, `PP0001` config, `src/relapse_net/preprocessing/`.

**Expected outputs:** Restricted `05_Preprocessing/processed/REL0001/` (`train`, `val`, sealed `test` arrays/parquets + serialized `pp_fit_state.pkl` SHA-256), `PP0001` validation report (`T11`), updated `preprocessing_registry.csv` & `03_Datasets/releases.csv`, and signed `G08` assessment.

**Repository/file changes:** Populate restricted `05_Preprocessing/processed/REL0001/`; write `05_Preprocessing/reports/PP0001.md`; update `preprocessing_registry.csv`, `releases.csv`, and `01_Project_Management/reviews/G08_assessment_<date>.md`.

**Execution procedure:**

1. Fit missingness indicators, numerical imputers/scalers, categorical embedding vocabularies, and any molecular filter **exclusively** on `SPLIT0001/train`; compute `FitStateHash`.
2. Apply frozen `PP0001` deterministically to `Train`, `Val`, and sealed `Test` (logging automated integrity stats only—**never** inspecting `Test` outcome correlations or feature importance!).
3. Assert zero unexpected `NaN`/`Inf`, exact clinical vs. molecular tensor shapes, intact `(T, E)` target tuple alignment, and zero presence of blacklisted leakage columns (`tests/test_release_integrity.py`).
4. Bind `DS####`, `FEATREL0001`, `SPLIT0001`, `PP0001` hashes into immutable `REL0001` and sign `G08`.

**Planning/review prompt:**

> Audit `REL0001` lineage and verify that zero validation or test rows touched any fitted imputation, scaling, or vocabulary parameter. List schema and anti-leakage assertions required for `G08` PASS.

**Implementation prompt:**

> Execute `PP0001` fit-on-train and transform-all to materialize `REL0001`, compute SHA-256 hashes for fit state and output manifests, run integrity assertions (`tests/test_release_integrity.py`), and write `PP0001.md`. Fail immediately on any NaN or leaked column.

**Human-only actions and decisions:** Data and Model Leads review `PP0001.md` integrity outputs and sign `G08`.

**Version-control/artifact expectations:** Commit `PP0001.md`, config, and manifest hashes/registries; store processed `.parquet`/`.npz` tensors and `pp_fit_state` in restricted tier.

**Documentation updates:** `preprocessing_registry.csv`, `releases.csv`, `PP0001.md`, `gates.csv`, `dashboard.md`.

**Verification checklist:**

- [ ] `FitStateHash` derived 100% from `SPLIT0001/train`.
- [ ] Transformed `Train`, `Val`, and `Test` pass zero-NaN, finite-value, and anti-leakage checks.
- [ ] Sample counts and event counts reconcile cleanly across `DS → FEATREL → SPLIT → REL`.
- [ ] `G08` PASS recorded with immutable parent hashes.

**Common mistakes:** Overwriting `REL0001` when testing a second imputer (`MICE` vs. `KNN`—must create `PP0002` + `REL0002`!); leaking `Test` distributions in `PP0001` summary plots.

**Recovery procedure:** Quarantine defective `REL`, repair `src/relapse_net/preprocessing/`, emit `PP0002` + `REL0002`, and re-assess `G08`.

**Definition of Done:** `G08` PASS with immutable, leakage-free `REL0001` ready for modeling and baseline comparisons. Universal DoD applies.

**Next step:** [STEP-022](#step-022)

---

<a id="step-022"></a>
## STEP-022 — Select software stack, survival losses, and architecture candidate matrix (`UD08`, `UD09`, `UD10`)

**Objective:** Resolve the deep-learning/survival software stack (`UD10`: reconciling `TensorFlow/Keras` vs. `PyTorch + pycox/scikit-survival/lifelines`), lock exact Tier 1–5 comparator candidates (`MC####`), and formalize the mathematical dual-branch cross-attention + gated fusion + survival loss design (`UD08`, `UD09`).

**Why this step exists:** Implementing custom multi-head cross-modal attention, Cox Breslow hazards, DeepHit discrete ranking losses, and SHAP attributions requires precise numerical interfaces (`UD10`). Deciding candidate architectures and classical parity benchmarks before touching training loops prevents ad-hoc model shopping.

**Governing section references:** [OS §5.1–§5.2](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-05); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-021` `REL0001` (`G08` PASS); `G03` current PASS; `RQ1–RQ3` dimensionality known.

**Estimated difficulty and time (provisional):** Moderate to hard; 4–6 hours plus supervisor approval.

**Parallelizable:** Literature implementation inspection and mathematical architecture drafting run concurrently before `MC####` selection.

**Inputs:** `REL0001` predictor dimensions (`D_clin`, `D_mol`), `RF08`, `RF10–RF13`, `UD08–UD10`, `UD13`, `O2–O5`.

**Expected outputs:** Populated `06_Models/candidates.csv` (`MC0001–MC0012+`), detailed `06_Models/architecture_spec.md` (with exact tensor dimensions, cross-attention equations, gating equations, DeepSurv/DeepHit loss equations), `06_Models/baseline_plan.md`, and resolved `DEC`s for `UD08–UD10`.

**Repository/file changes:** Create `06_Models/candidates.csv`, `06_Models/architecture_spec.md`, `06_Models/baseline_plan.md`; update `decisions.csv` (`UD08`, `UD09`, `UD10`).

**Execution procedure:**

1. Reconcile `UD10`: evaluate `PyTorch + pycox / torchtuples + scikit-survival + lifelines + shap` vs. `TensorFlow/Keras` (Proposal Form p. 4) on exact support for `DeepSurv` Breslow estimation, `DeepHit` discrete competing-risk loss, cross-attention weight hooks, and `GradientSHAP`/`DeepSHAP` compatibility; record formal decision.
2. Specify Tier 1–4 comparator architectures cleanly (`Cox-PH`, `RSF`, `XGBoost-Cox/AFT`, `LR/RF/SVM/XGBoost` binary horizon, `Clinical-Only DeepSurv/DeepHit`, `Molecular-Only DeepSurv/DeepHit`, `Early-Concat DNN`, `Late-Fusion DNN`) (`UD13`).
3. Formalize Tier 5 **Dual-Branch Cross-Attention & Gated Fusion Survival Network**: continuous feature tokenizer (`Linear + Periodic/SiLU`), categorical entity embeddings (`Grade`, `Stage`, `PAM50`, `IntClust`, `ER/PR/HER2`), molecular profile encoder, bidirectional cross-attention ($C \to M$ and $M \to C$), gated residual fusion ($g \odot z_{C \to M} + (1-g)\odot z_{M \to C}$), and both `DeepSurv` (Cox + Breslow) and `DeepHit` (single-risk + optional competing-risk) prediction heads (`UD08`, `UD09`).
4. Verify compatibility with `REL0001`; if a selected architecture requires a different numerical representation (e.g., quantile bins vs. z-score), cleanly route back to `STEP-019–021` for `PP0002`/`REL0002` rather than mutating tensors silently!

**Planning/review prompt:**

> Compare `PyTorch` survival ecosystems (`pycox`/`scikit-survival`/`lifelines`/`shap`) vs. `TensorFlow/Keras` (`RF08`) and formalize exact mathematical architectures for Tier 1–5 baselines and our proposed Dual-Branch Cross-Attention Gated Survival Network. Ensure zero missing loss/gating dimensions.

**Implementation prompt:**

> Documentation only: populate `06_Models/candidates.csv`, `architecture_spec.md`, `baseline_plan.md`, and record `UD08–UD10` `DEC` entries with supervisor sign-off. Do not download external weights or run unlogged training scripts yet.

**Human-only actions and decisions:** Supervisors and researcher approve `UD08`, `UD09`, `UD10`, and candidate comparator roster (`MC####`).

**Version-control/artifact expectations:** Commit model specs, candidate table, and decisions.

**Documentation updates:** `06_Models/candidates.csv`, `architecture_spec.md`, `baseline_plan.md`, `decisions.csv`.

**Verification checklist:**

- [ ] Software stack (`UD10`) explicitly reconciled against Proposal Form and Evaluation Report needs.
- [ ] Tier 1–5 ablation ladder cleanly isolates multimodal benefit (`RQ1`) and cross-attention/gating (`RQ2`).
- [ ] DeepSurv Breslow and DeepHit discrete/competing-risk equations fully specified (`UD09`).
- [ ] Any preprocessing incompatibility flagged for clean `PP0002`/`REL0002` iteration.

**Common mistakes:** Leaving out `Early Concat` or `Late Fusion` ablations (making it impossible to prove cross-attention matters in `RQ2`); ignoring `DeepSurv` baseline hazard estimation needed for `IBS`/`Brier(t)`!

**Recovery procedure:** Revise ambiguous tensor equations or incompatible baselines before freezing `environment/model/` in `STEP-023`.

**Definition of Done:** Approved software stack, complete mathematical model/loss specs, and fair Tier 1–5 comparator plan (`UD08–UD10` resolved). Universal DoD applies.

**Next step:** [STEP-023](#step-023)

---

<a id="step-023"></a>
## STEP-023 — Pin and verify Phase-2 DL, survival, and XAI environment (`UD10`, `UD11`)

**Objective:** Build and smoke-test `environment/model/` containing exact pinned versions of DL, survival analysis (`scikit-survival`, `lifelines`, `pycox`), boosting (`xgboost`), and XAI (`shap`) packages, while preserving `environment/data/` hashes untouched.

**Why this step exists:** `C-index`, `Uno's C`, `IBS`, `DeepHit`, and `SHAP` exhibit subtle API breaking changes and numerical drifts across package versions (`numpy`/`scipy`/`scikit-survival`/`shap`/`torch`). Deterministic CUDA/CPU seeding must be tested on the actual compute destination (`Google Colab` or local workstation) before launching experiments.

**Governing section references:** [OS §5.3](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-05); [OS §10.2–§10.3](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-10); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-022` stack decision (`UD10`); target compute destination (`UD11`); preserved `environment/data/` lock.

**Estimated difficulty and time (provisional):** Moderate to hard; 3–6 hours depending on dependency/CUDA compatibility.

**Parallelizable:** Documentation and artifact-storage mount checks can run while packages build; verification is sequential.

**Inputs:** `UD10`, `UD11`, actual GPU/CPU specs, `environment/data/` lock.

**Expected outputs:** Pinned `environment/model/requirements.lock` (or `environment.yml`), hardware/CUDA inventory (`environment/model/versions.md`), deterministic seed verification log, and updated `12_Documentation/installation.md`.

**Repository/file changes:** Create `environment/model/` lockfiles and `versions.md`; update `12_Documentation/installation.md` and `decisions.csv` (`UD11`).

**Execution procedure:**

1. Provision `environment/model/` in a clean virtual environment (preserving `environment/data/` independently); record OS, Python, GPU model, CUDA/cuDNN, and exact `pip`/`conda` versions.
2. Verify imports and compatibility across DL framework, `scikit-survival`, `lifelines`, `xgboost`, `shap`, and `scipy` without accessing held-out `Test` data.
3. Run deterministic reproducibility smoke test (two identical synthetic runs with same seed verifying matching initial weights and single-step gradients) and test persistent Drive/artifact-store write-and-read checksum verification (`§10.3`).
4. Confirm earlier `environment/data/` hashes remain valid; if any shared dependency changed, re-verify `REL0001` parity.

**Planning/review prompt:**

> Specify exact dependency constraints, deterministic CUDA/CPU flags, and persistent artifact-storage checks for `environment/model/` on our chosen compute platform (`UD11`). Do not guess GPU availability or unverified library versions.

**Implementation prompt:**

> Build `environment/model/`, capture exact `pip freeze`/conda lock outputs and hardware inventory in `environment/model/versions.md`, and run a synthetic deterministic forward/backward + persistent-storage smoke check. Report any nondeterminism limitations honestly.

**Human-only actions and decisions:** Researcher approves compute platform, Colab/local backup workflow, and resource limits (`UD11`).

**Version-control/artifact expectations:** Commit lockfiles, `versions.md`, and `installation.md`; never commit virtualenvs or API keys.

**Documentation updates:** `environment/model/versions.md`, `12_Documentation/installation.md`, `decisions.csv` (`UD11`).

**Verification checklist:**

- [ ] Observed OS, GPU/CPU, Python, DL, survival, and SHAP versions locked.
- [ ] Synthetic deterministic forward/backward parity check verified.
- [ ] Persistent storage read/write + SHA-256 verification passed (if using Colab).
- [ ] `environment/data/` lock and `REL0001` hashes preserved unmodified.

**Common mistakes:** Running unpinned `!pip install shap pycox` inside Colab notebooks every morning; failing to save `scikit-survival` + `lifelines` + `torch` exact hashes; ignoring deterministic GPU caveats.

**Recovery procedure:** Resolve version conflicts cleanly in fresh venv, re-lock `environment/model/`, and re-run deterministic smoke check.

**Definition of Done:** Tested, deterministic, persistently backed-up `environment/model/` ready for pipeline and experiment implementation. Universal DoD applies.

**Next step:** [STEP-024](#step-024)

---

<a id="step-024"></a>
## STEP-024 — Approve complete experiment matrix, hyperparameter budgets, and evaluation/XAI protocols (`UD12`–`UD16`)

**Objective:** Lock the controlled ablation/comparison matrix (`experiment_plan.md`), fair hyperparameter search budgets (`UD12`–`UD13`), survival/classification/calibration/statistical protocol (`UD14`), quantitative XAI validation rules (`UD15`), and subgroup/robustness scope (`UD16`) **before** full training.

**Why this step exists:** Deciding hyperparameter budgets, statistical tests, bootstrap resamples, risk-stratification quantile rules, or XAI stability checks *after* viewing model outcomes invalidates Q1 scientific claims via researcher degrees of freedom.

**Governing section references:** [OS §5.4–§5.5](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-05); [OS §6.3](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-06); [OS §7](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-07).

**Prerequisites:** `STEP-022` & `STEP-023` complete; `G03`, `G05`, `G08` current PASS.

**Estimated difficulty and time (provisional):** Hard; 4–7 hours plus supervisor/method review.

**Parallelizable:** Drafting `experiment_plan.md`, `09_Evaluation/protocol.md`, and `09_Evaluation/xai_protocol.md` can proceed concurrently; unified approval is serialized.

**Inputs:** Locked `RQ1–RQ3`, `MC####` roster, `REL0001` sizes/event counts, `T13`, `T14`, `T18`, `T19`, `UD12–UD16`.

**Expected outputs:** Approved `07_Experiments/experiment_plan.md` (exact Tier 1–5 matrix + multi-seed schedule + validation tuning budget), resolved `T14` config schema validator rules, `09_Evaluation/protocol.md`, `09_Evaluation/xai_protocol.md`, and `DEC` records for `UD12–UD16`.

**Repository/file changes:** Create `07_Experiments/experiment_plan.md`, `09_Evaluation/protocol.md`, `09_Evaluation/xai_protocol.md`; finalize `T14` schema rules; update `decisions.csv` (`UD12–UD16`).

**Execution procedure:**

1. Define exact controlled experiment rows answering `RQ1–RQ3`:
   - *Tier 1–2 Baselines:* `Cox-PH`, `RSF`, `XGBoost-Cox`, plus censoring-adjusted `LR`, `RF`, `SVM`, `XGBoost`.
   - *Tier 3–4 Ablations:* `Clinical-Only DeepSurv/DeepHit`, `Molecular-Only DeepSurv/DeepHit`, `Early-Concat`, `Late-Fusion`.
   - *Tier 5 Proposed & Loss/Sensitivity Variants:* `Dual-Branch Cross-Attn + Gated Fusion (DeepSurv)`, `Dual-Branch Cross-Attn + Gated Fusion (DeepHit Single-Risk)`, `DeepHit Competing-Risk` (if triggered in `STEP-017`), plus `No-Treatment Sensitivity` (`UD04`) and `Missingness/Modality-Dropout Stress Test` (`UD16`).
2. Lock validation-only tuning protocol (e.g., identical $N_{\text{trials}}$ Optuna/random budget per model family on `Val` / inner CV, early stopping criterion, fixed multi-seed repeat schedule $K \ge 5$ seeds) (`UD12`, `UD13`).
3. Lock exact evaluation settings (`UD14`): `Harrell's C`, `Uno's IPCW C`, `IBS`, `Brier(t)` & `AUC(t)` at $36, 60, 120$ months, `D-calibration` & slope, KM risk strata (frozen on `Train/Val` quantiles), binary operating-point selection rule on `Val`, $B \ge 1000$ stratified test bootstrap CIs, paired comparison tests + Holm-Bonferroni correction.
4. Lock quantitative XAI QA settings (`UD15`): SHAP variant + background sample size (strictly drawn from `Train`!), cross-seed Spearman $\rho$ & Top-$k$ Jaccard stability, perturbation faithfulness (`Comprehensiveness`, `Sufficiency`), attention entropy check, and curated clinical pathway expectations (`RQ3`).

**Planning/review prompt:**

> Design a preregistered Q1 experiment matrix, validation tuning budget, evaluation protocol, and quantitative XAI validation plan covering `RQ1–RQ3` and `UD12–UD16`. Ensure fair hyperparameter budgets across `Cox-PH`, `RSF`, `XGBoost`, unimodal MLPs, naive fusion, and proposed cross-attention networks.

**Implementation prompt:**

> Documentation & schema lock: save `07_Experiments/experiment_plan.md`, `09_Evaluation/protocol.md`, `xai_protocol.md`, and `DEC` records for `UD12–UD16`. Write config schema rules rejecting null required fields before training launch.

**Human-only actions and decisions:** Supervisors and method/clinical reviewers approve `UD12–UD16` budgets, statistical tests, and XAI faithfulness criteria.

**Version-control/artifact expectations:** Commit timestamped preregistered plans prior to running experiments (`git tag` optional preregistration marker).

**Documentation updates:** `experiment_plan.md`, `protocol.md`, `xai_protocol.md`, `decisions.csv`.

**Verification checklist:**

- [ ] Every matrix row traces explicitly to `RQ1`, `RQ2`, or `RQ3`.
- [ ] Comparable hyperparameter tuning budgets defined across all Tier 1–5 baselines.
- [ ] Survival, calibration, classification, uncertainty, and paired test rules finalized (`UD14`).
- [ ] XAI stability & perturbation faithfulness metrics locked prior to observing SHAP plots (`UD15`).

**Common mistakes:** Over-tuning the proposed cross-attention network while leaving `RSF`/`XGBoost`/`Early-Concat` at untuned defaults; tuning risk cutpoints on the test set; using `Test` data as SHAP background distribution!

**Recovery procedure:** Amend unresolved fields before `G09`; classify any post-start plan edit transparently as a versioned amendment.

**Definition of Done:** Preregistered, fair, Q1-grade experiment, evaluation, and XAI protocols ratified (`UD12–UD16` resolved). Universal DoD applies.

**Next step:** [STEP-025](#step-025)

---

<a id="step-025"></a>
## STEP-025 — Implement modular architecture, survival losses, evaluators, and unit tests

**Objective:** Build the modular `src/relapse_net/` codebase (data loaders, dual-branch tokenizers, cross-attention + gated fusion, DeepSurv/DeepHit losses + Breslow estimator, survival/IPCW/calibration evaluators, SHAP/attention hooks) and prove mathematical correctness on synthetic survival fixtures (`tests/`).

**Why this step exists:** Silent sign inversions in Cox risk scores, buggy censoring weights in Uno's C / IPCW Brier, empty-event minibatches, or subtle batch-norm/dropout mistakes during evaluation ruin research integrity without raising Python exceptions.

**Governing section references:** [OS §2](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-02); [OS §5](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-05); [OS §7](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-07).

**Prerequisites:** `STEP-023` `environment/model/`; `STEP-024` approved specs & protocols; `G08` current PASS.

**Estimated difficulty and time (provisional):** Hard; 2–4 focused development days, modularized across data/models/losses/metrics.

**Parallelizable:** Architecture modules, survival losses, and evaluator/XAI adapters can be developed concurrently against strict typed interfaces before integration.

**Inputs:** `architecture_spec.md`, `protocol.md`, `xai_protocol.md`, `T14` config schema, `REL0001` schema contract.

**Expected outputs:** Clean, config-driven `src/relapse_net/` package (`data/`, `models/`, `losses/`, `eval/`, `xai/`, `cli/`), strict `T14` config validator, and passing `pytest` suite covering synthetic survival and anti-leakage edge cases.

**Repository/file changes:** Implement `src/relapse_net/` submodules and comprehensive `tests/test_models.py`, `tests/test_losses.py`, `tests/test_metrics.py`, `tests/test_xai_hooks.py`; document commands in `12_Documentation/pipeline.md`.

**Execution procedure:**

1. Implement `REL0001` loader verifying `manifest_sha256`, `feature_map_sha256`, zero `Test` partition access during training/tuning, and event-stratified minibatch sampler (`OS §5.2`).
2. Implement Tier 1–5 models cleanly behind a unified trainer/predictor interface (returning log-hazard/PMF, survival curve $\hat{S}(t \mid x)$, attention matrices, and gate activations).
3. Implement exact loss & evaluator adapters (`Harrell's C`, `Uno's IPCW C`, `IBS`, `Brier(t)`, `AUC(t)`, `D-calibration`, `KM/Log-rank`, `IPCW Binary P/R/F1`, bootstrap + paired tests) and `SHAP`/perturbation wrappers.
4. Write strict unit tests on **synthetic known-answer fixtures**: (a) perfect monotonic concordance yields `C = 1.0`, inverted risk yields `C = 0.0`, random yields `~0.5`; (b) calibrated synthetic exponential survival matches analytical Brier & calibration slope; (c) cross-attention exposes valid row-stochastic attention maps ($\sum_j \mathbf{A}_{ij} = 1$); (d) config validator rejects nulls or test-partition references during `fit`; (e) SHAP background strictly rejects `Test` data.

**Planning/review prompt:**

> Review the proposed `src/relapse_net/` module boundaries and design synthetic unit tests proving correctness of Cox partial likelihood, Breslow baseline survival, DeepHit CIF, Uno's IPCW C-index, IBS, attention row-normalization, and test-partition isolation.

**Implementation prompt:**

> Implement `src/relapse_net/` modules and `tests/` unit tests cleanly without hardcoded paths or hidden defaults. Run `pytest` on synthetic fixtures only and verify 100% pass rate before touching `REL0001` training.

**Human-only actions and decisions:** Method reviewer inspects synthetic metric verification logs and confirms survival sign conventions (higher risk score = lower survival time).

**Version-control/artifact expectations:** Commit `src/relapse_net/`, `tests/`, and `12_Documentation/pipeline.md`; zero patient images/tables or weights committed.

**Documentation updates:** `12_Documentation/pipeline.md`, module docstrings, unit-test verification log.

**Verification checklist:**

- [ ] `pytest` passes all unit tests on synthetic survival, calibration, attention, and anti-leakage fixtures.
- [ ] Event-stratified batching verified to prevent zero-event survival batches.
- [ ] Config validator fails loudly on missing fields, mismatched hashes, or unauthorized `Test` reads.
- [ ] Zero real `Test` data touched during code verification.

**Common mistakes:** Inverting survival probability vs. hazard risk score sign when passing predictions to `concordance_index_censored`; forgetting to call `model.eval()` before attention/SHAP extraction; allowing dropout during Breslow baseline hazard estimation!

**Recovery procedure:** Fix failing math/signs against analytical synthetic benchmarks, re-run full `pytest`, and document bug fixes transparently.

**Definition of Done:** Tested, modular, config-driven survival & XAI pipeline passes all synthetic correctness and anti-leakage checks. Universal DoD applies.

**Next step:** [STEP-026](#step-026)

---

<a id="step-026"></a>
## STEP-026 — Run end-to-end smoke test, tiny-overfit check, checkpoint recovery, and pass `G09`

**Objective:** Prove the complete pipeline (`REL0001 Train/Val` → model forward/backward → checkpoint save → simulated Colab interruption → exact restore → validation metrics → SHAP export) works seamlessly and pass `G09`.

**Why this step exists:** Discovering a broken Breslow checkpoint restoration, NaN gradient in DeepHit ranking loss, or Drive sync failure halfway through a 5-seed multi-model experiment matrix wastes days of compute and creates fragmented registries.

**Governing section references:** [OS §5.3–§5.4](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-05); [OS §10.3](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-10); [OS §13](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-13).

**Prerequisites:** `STEP-025` `pytest` passing; `G08` current PASS; `environment/model/` verified.

**Estimated difficulty and time (provisional):** Hard; 3–6 hours including interruption/restore tests.

**Parallelizable:** Checkpoint policy documentation (`checkpoint_policy.md`) can precede smoke execution; recovery validation runs sequentially.

**Inputs:** `REL0001` (`Train` & `Val` only!), `T14` smoke configs, `T16` (`checkpoint.md`).

**Expected outputs:** `08_Checkpoints/checkpoint_policy.md`, diagnostic smoke bundle (`EXP0000_SMOKE` explicitly labeled non-reportable), tiny-subset overfit convergence check, exact-restore checksum/metric verification log, and signed `G09` PASS assessment.

**Repository/file changes:** Create `08_Checkpoints/checkpoint_policy.md`, `07_Experiments/EXP0000_SMOKE/`, and `01_Project_Management/reviews/G09_assessment_<date>.md`.

**Execution procedure:**

1. Finalize `08_Checkpoints/checkpoint_policy.md` defining immutable `CKPT####` naming, saved state dictionary (`model`, `optimizer`, `scheduler`, `breslow_estimator`, `epoch`, `rng_states`), persistent backup sync, and retention rules.
2. Run a short diagnostic smoke run (`EXP0000_SMOKE`) on `REL0001 Train/Val` (explicitly excluded from experimental claims!) checking finite Cox/DeepHit losses, finite gradients, valid survival curves $\hat{S}(t) \in [0, 1]$, and SHAP shape match.
3. Run a tiny-subset (e.g. 64-patient `Train`) memorization sanity check confirming training survival loss drops cleanly (proving gradient connectivity across both clinical and molecular encoders + cross-attention + gate!).
4. Interrupt training mid-run, clear memory, restore `CKPT` from persistent backup, verify SHA-256 checksum, verify restored training continues identically within tolerance, and assess `G09`.

**Planning/review prompt:**

> Audit `G09` readiness criteria: complete config validation, finite DeepSurv/DeepHit gradient flow across clinical/molecular attention branches, tiny-subset overfit sanity, checkpoint backup/restore proof, and strict zero-access to `SPLIT0001/test`.

**Implementation prompt:**

> Execute `EXP0000_SMOKE` (labeled `diagnostic_smoke_only`) on `Train/Val` only, perform mid-run interruption and persistent-backup restore verification, verify SHA-256 checksums and resumed predictions, and log outputs under `07_Experiments/EXP0000_SMOKE/`.

**Human-only actions and decisions:** Method reviewer and researcher audit smoke logs, verify zero `Test` access, and sign `G09`.

**Version-control/artifact expectations:** Commit `checkpoint_policy.md`, smoke config/summary, and `G09` review; store smoke `.pt` checkpoints in artifact tier.

**Documentation updates:** `checkpoint_policy.md`, `07_Experiments/experiment_registry.csv` (`EXP0000_SMOKE`), `gates.csv`, `dashboard.md`.

**Verification checklist:**

- [ ] Tiny-subset overfit confirms non-zero gradients across both modalities, cross-attention, and gate.
- [ ] Survival curves $\hat{S}(t \mid x)$ verified monotonically non-increasing in $[0, 1]$.
- [ ] Interruption → backup fetch → exact reload → identical prediction verified.
- [ ] Zero access to `REL0001/test`; `G09` PASS signed.

**Common mistakes:** Re-labeling a crashed full experiment as a "smoke test"; forgetting to serialize the training-fitted Breslow baseline hazard inside `DeepSurv` checkpoints; testing restore only in RAM without reading back from external storage.

**Recovery procedure:** Fix broken serialization, gradient NaNs, or attention bottlenecks; rerun `EXP0000_SMOKE` under a new `RUN####` until clean before unlocking `S11`.

**Definition of Done:** `G09` PASS proving full pipeline, checkpoint persistence, and recovery readiness. Universal DoD applies.

**Next step:** [STEP-027](#step-027)

---

<a id="step-027"></a>
## STEP-027 — Register and validate an immutable experiment bundle (`EXP####`)

**Objective:** Lock one fully resolved, hash-bound experiment configuration (`EXP####/config.yaml`, `run_manifest.json`) before launching training or validation hyperparameter tuning.

**Why this step exists:** Ad-hoc CLI flags or mutating notebook cells mid-training destroy traceability between reported numbers, seeds, and architectures.

**Governing section references:** [OS §5.3–§5.4](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-05); [OS §10](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-10); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-026` complete (`G09` PASS); `REL0001` & `experiment_plan.md` approved; if iterative matrix loop, `STEP-030` authorization.

**Estimated difficulty and time (provisional):** Moderate; 30–90 minutes per experiment/batch registration.

**Parallelizable:** Preparing distinct `EXP####` config bundles across baselines/seeds can proceed concurrently; `EXP####` ID assignment merges serially.

**Inputs:** Approved row in `experiment_plan.md`, `MC####`, `REL0001` hashes, git commit, `T13`, `T14`.

**Expected outputs:** Immutable `07_Experiments/EXP####/config.yaml`, `README.md` (`T13` hypothesis & changed factor), `run_manifest.json`, and `Registered` row in `experiment_registry.csv`.

**Repository/file changes:** Create `07_Experiments/EXP####/config.yaml`, `README.md`, `run_manifest.json`; update `experiment_registry.csv`.

**Execution procedure:**

1. Allocate next sequential `EXP####` ID and specify exact `RQ`, `ParentComparison`, and isolated `ComparisonFactor`.
2. Populate 100% of `T14` fields (architecture, loss, seed, batch size, optimizer, stopping rule, `REL####`, `FEATREL####`, `SPLIT####`, `PP####`, `protocol_sha256`) with zero nulls.
3. Run `validate_config` CLI verifying clean Git revision (or logged patch), matching data hashes, zero `Test` access flags, and sufficient persistent storage space.
4. Commit pre-launch bundle before compute starts.

**Planning/review prompt:**

> Verify `EXP####` against `experiment_plan.md` and `OS §5.4` fairness invariants. Confirm exact control vs. changed factors and reject any unresolved `null`, mismatched `REL` hash, or test-partition reference.

**Implementation prompt:**

> Generate immutable `07_Experiments/EXP####/config.yaml`, `README.md`, and `run_manifest.json`, run the config/hash validator, and register status `Ready` in `experiment_registry.csv`.

**Human-only actions and decisions:** Experiment owner verifies alignment with `experiment_plan.md`; supervisor approves any prospective matrix departure.

**Version-control/artifact expectations:** Commit `EXP####` launch config before starting execution; never edit a launched `config.yaml` in place.

**Documentation updates:** `experiment_registry.csv`, `EXP####/README.md`, `dashboard.md`.

**Verification checklist:**

- [ ] All foreign keys (`REL`, `MC`, `RQ`, `ParentComparison`) resolve and SHA-256 hashes match.
- [ ] Zero unresolved `null` fields in `config.yaml`.
- [ ] Clean Git revision (or explicitly captured dirty diff) logged.
- [ ] Launch readiness validated without referencing `SPLIT0001/test`.

**Common mistakes:** Overwriting `EXP0001/config.yaml` to try a new learning rate (`LR=1e-4` vs `1e-3`) instead of issuing `EXP0002`; running baselines on different preprocessing versions than the proposed model!

**Recovery procedure:** Fix pre-launch errors before launch; if already executed, preserve original `EXP` permanently and create a new `EXP####`.

**Definition of Done:** Validated immutable experiment bundle ready for execution. Universal DoD applies.

**Next step:** [STEP-028](#step-028)

---

<a id="step-028"></a>
## STEP-028 — Execute registered training/tuning run and preserve every attempt

**Objective:** Execute `EXP####` strictly on `Train`/`Val` (`REL0001`), stream logs and hash-verified checkpoints (`CKPT####`) to persistent storage, and preserve every completed, early-stopped, diverged, or failed attempt (`RUN####`).

**Why this step exists:** Selective reporting of "runs that converged well" while erasing diverged seeds or weak baseline runs introduces severe publication bias.

**Governing section references:** [OS §5.3–§5.5](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-05); [OS §10.3](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-10); [OS §12](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-12).

**Prerequisites:** `STEP-027` validated `EXP####`; `G01–G09` current PASS; persistent storage mounted.

**Estimated difficulty and time (provisional):** Moderate to hard; 30–60 minutes setup/monitoring plus measured runtime (tabular METABRIC typically runs quickly on GPU/CPU; multi-seed + Optuna adds structured compute).

**Parallelizable:** Independent approved `EXP####`s may run in parallel across isolated directories without mixing logs or touching `Test`.

**Inputs:** Frozen `EXP####/config.yaml`, `REL0001/train` & `val`, `environment/model/`, `T15`.

**Expected outputs:** `RUN####` execution logs, epoch-by-epoch `Train`/`Val` loss & concordance curves, immutable `best`/`last` `CKPT####` artifacts in persistent store, validation predictions, and honest termination status (`Completed`, `EarlyStopped`, `OOM`, `Diverged`, `Interrupted`).

**Repository/file changes:** Populate `07_Experiments/EXP####/logs/`, `observations.md`, `run_manifest.json`; register binaries in `08_Checkpoints/checkpoint_registry.csv`; write `failure_report.md` (`T15`) if unsuccessful.

**Execution procedure:**

1. Verify `REL0001` & `environment/model/` checksums at runtime start; log effective runtime settings (`CUDA`, `seed`, `batch_size`, `LR`).
2. Train/fit strictly on `SPLIT0001/train`; compute early-stopping metrics (`val_loss` / `val_c_index`) on `SPLIT0001/val` only (or inner CV folds for nested designs).
3. Persist `CKPT####` (`weights`, `optimizer`, `breslow_estimator`, `epoch`) to persistent storage immediately at save triggers; verify non-NaN validation predictions.
4. On interruption, restore strictly per `checkpoint_policy.md` under a new `RUN####`; on `NaN` or `OOM`, preserve logs and complete `T15` `failure_report.md` without altering `config.yaml`.

**Planning/review prompt:**

> Verify runtime execution safeguards for `EXP####`: effective seed determinism, persistent checkpoint sync outside ephemeral Colab scratch, early stopping strictly on validation, and failure preservation protocol (`T15`).

**Implementation prompt:**

> Execute the registered `EXP####` runner strictly using `EXP####/config.yaml`. Log full epoch metrics, effective hyperparameters, validation predictions, and SHA-256 checkpoint hashes. Preserve all warnings, early stops, or failures honestly.

**Human-only actions and decisions:** Researcher monitors training stability and authorizes any early resource abort; configuration changes require a new `EXP####`.

**Version-control/artifact expectations:** Store binary checkpoints and full validation prediction tables in approved artifact tier; commit safe scalar learning logs and metadata to Git.

**Documentation updates:** `EXP####/run_manifest.json`, `observations.md`, `checkpoint_registry.csv`, `failure_report.md` if triggered.

**Verification checklist:**

- [ ] Runtime effective settings match `EXP####/config.yaml` 100%.
- [ ] `SPLIT0001/test` never read during training, tuning, or early stopping.
- [ ] Checkpoints saved outside ephemeral runtime and hash-verified.
- [ ] Every attempt (`Completed`, `EarlyStopped`, `Failed`) preserved honestly.

**Common mistakes:** Re-running a crashed seed silently without incrementing `RUN####`; forgetting to save training-fitted Breslow cumulative hazard alongside `DeepSurv` weights; peeking at `Test` C-index inside epoch callbacks!

**Recovery procedure:** Log `T15` failure report, verify backup checkpoint or issue a fresh `EXP####` for hyperparameter adjustment, never overwrite failed evidence.

**Definition of Done:** `EXP####` terminates cleanly with preserved logs, durable checkpoints, and honest status ready for `G10` audit. Universal DoD applies.

**Next step:** [STEP-029](#step-029)

---

<a id="step-029"></a>
## STEP-029 — Audit experiment completion, register candidate model (`MODEL####`), and pass `G10`

**Objective:** Verify run completeness, checkpoint reloadability, validation metrics (`C-index`, `Uno's C`, `IBS`, `AUC(t)`), register eligible `MODEL####` + Model Card (`T17`), and assess `G10` per qualifying experiment.

**Why this step exists:** An unverified weight file or an incomplete run missing Breslow baseline calibration cannot enter final validation selection (`STEP-031`).

**Governing section references:** [OS §5.5](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-05); [OS §13](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-13); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-028` terminated run logs & artifacts; `EXP####/config.yaml` and `REL0001` hashes intact.

**Estimated difficulty and time (provisional):** Moderate; 1–3 hours per experiment (automated batch checks across seeds allowed).

**Parallelizable:** Drafting Model Cards (`T17`) and verifying SHA-256 checksums can run concurrently before serial registry merge & `G10` sign-off.

**Inputs:** `EXP####` logs, validation outputs, `CKPT####` manifests, `T16`, `T17`, `T21`.

**Expected outputs:** Audited `EXP####` conclusion, reload-verified `CKPT####`, registered `MODEL####` in `model_registry.csv` + `06_Models/cards/MODEL####.md`, validation evaluation summary (`EVAL####_VAL`), and signed `G10` assessment (`ASSESS####`).

**Repository/file changes:** Update `experiment_registry.csv`, `checkpoint_registry.csv`, `model_registry.csv`; create `06_Models/cards/MODEL####.md` and `01_Project_Management/reviews/G10_EXP####_assessment.md`.

**Execution procedure:**

1. Reconcile logged epochs, stopping trigger, effective config, and all `RUN####` attempts.
2. Reload `best` `CKPT####` in a fresh process, confirm SHA-256 match, and assert deterministic reproduction of saved validation survival curves & risk scores.
3. Register qualifying model as `MODEL####` linking `EXP####`, `CKPT####`, `REL0001`, `PP0001`, `FEATREL0001`, and `Breslow/PMF` state hashes; author bounded Model Card (`T17`).
4. Assess `G10`: valid failed/poor-performing runs remain recorded in `experiment_registry.csv` (not deleted!) while invalid/incomplete runs are marked ineligible for `STEP-031` selection.

**Planning/review prompt:**

> Audit `EXP####` against `G10` criteria. Distinguish valid negative/underperforming experiments (which remain valid evidence) from corrupted, incomplete, or unreloadable checkpoints (which fail eligibility).

**Implementation prompt:**

> Verify `CKPT####` SHA-256 and deterministic reload against saved validation predictions, populate `model_registry.csv` and `MODEL####.md` (`T17`), and generate `G10_EXP####_assessment.md`. Never alter historical run logs.

**Human-only actions and decisions:** Experiment reviewer validates `G10` eligibility per experiment.

**Version-control/artifact expectations:** Commit safe registry updates, `MODEL####.md`, and `G10` reviews; retain checkpoints in artifact tier.

**Documentation updates:** `experiment_registry.csv`, `checkpoint_registry.csv`, `model_registry.csv`, `gates.csv`.

**Verification checklist:**

- [ ] Reloaded `CKPT####` reproduces validation predictions within numerical tolerance.
- [ ] `MODEL####` links cleanly to `EXP`, `CKPT`, `REL`, `PP`, and `FEATREL` hashes.
- [ ] Failed/negative attempts preserved in `experiment_registry.csv`.
- [ ] `G10` PASS recorded solely for complete, verified runs.

**Common mistakes:** Deleting low-scoring runs before `STEP-031`; registering a `DeepSurv` checkpoint without verifying Breslow hazard calibration reload.

**Recovery procedure:** Retrieve intact backup checkpoint or mark run `Ineligible` and launch a clean replacement `EXP####`.

**Definition of Done:** Every attempted run audited; qualifying candidate holds `G10` PASS and traceable `MODEL####`. Universal DoD applies.

**Next step:** [STEP-030](#step-030) (for remaining matrix rows) or [STEP-031](#step-031) (once approved matrix completes)

---

<a id="step-030"></a>
## STEP-030 — Execute controlled baselines, fusion ablations, and multi-seed matrix

**Objective:** Systematically execute every planned experiment row in `experiment_plan.md` across Tier 1–5 models, cross-attention/gating ablations, loss variants (`DeepSurv`, `DeepHit`, competing risks), sensitivity checks (`No-Treatment`, missingness robustness), and $K \ge 5$ random seeds by iterating `STEP-027–029` on `Train/Val` ONLY.

**Why this step exists:** Answering `RQ1` and `RQ2` at Q1 depth requires isolating each scientific factor (clinical vs. molecular modality, early concat vs. late fusion vs. cross-attention + gate, DeepSurv vs. DeepHit) with fair tuning budgets and multi-seed variance—never cherry-picking a single lucky seed or uncalibrated baseline!

**Governing section references:** [OS §5.1–§5.5](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-05); [OS §7.2](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-07); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** Baseline `STEP-029` `G10` PASS; `G09` current; `experiment_plan.md` matrix & compute budget available.

**Estimated difficulty and time (provisional):** Hard; iterative across matrix batches (1–3 hours per batch plus GPU/CPU compute).

**Parallelizable:** Independent matrix rows (`RSF`, `XGBoost`, `Unimodal MLPs`, `Early-Concat`, `Late-Fusion`, `Proposed Cross-Attn`) and seeds may run concurrently on separate compute workers; merge registry IDs serially.

**Inputs:** `experiment_plan.md`, `REL0001/train` & `val`, baseline validation benchmarks, `UD12–UD16`.

**Expected outputs:** Complete `G10`-verified `EXP####` and `MODEL####` coverage across all Tier 1–5 comparators, multi-seed validation summary table (`mean ± SD`), `RQ2` validation modality-balance diagnostics, and explicit disposition of every matrix row.

**Repository/file changes:** Iterate `07_Experiments/EXP####/`, `08_Checkpoints/`, `06_Models/`; write `07_Experiments/validation_matrix_summary.md`.

**Execution procedure:**

1. Execute Tier 1–2 classical survival & Proposal binary baselines (`Cox-PH`, `RSF`, `XGBoost-Cox`, `LR`, `RF`, `SVM`, `XGBoost`) with equal validation tuning budget (`UD13`).
2. Execute Tier 3 unimodal deep survival baselines (`Clinical-Only`, `Molecular-Only`) and Tier 4 naive fusion ablations (`Early-Concat`, `Late-Fusion`) holding encoder capacities controlled.
3. Execute Tier 5 proposed **Dual-Branch Cross-Attention + Gated Fusion** under both `DeepSurv` and `DeepHit` (plus competing-risk `DeepHit` and `No-Treatment` sensitivity if triggered), repeating across all $K \ge 5$ pre-registered seeds (`UD12`).
4. Compile `validation_matrix_summary.md` strictly on `Validation` data—retaining negative results, checking `RQ2` branch gradient norms / gate weights, and banning any `Test` evaluation until `G11`.

**Planning/review prompt:**

> Audit the completed validation matrix against `experiment_plan.md`. Check that every comparator (`Cox-PH`, `RSF`, `XGBoost`, `LR/RF/SVM`, unimodal MLPs, early/late fusion, cross-attention DeepSurv/DeepHit) received comparable validation tuning, all planned seeds ran, and zero `Test` peeking occurred.

**Implementation prompt:**

> Execute remaining approved matrix rows via `STEP-027–029` under sequential `EXP####` IDs, aggregate multi-seed `Validation` `C-index`, `Uno's C`, `IBS`, and `AUC(t)` into `validation_matrix_summary.md`, and keep every negative or failed run intact.

**Human-only actions and decisions:** Supervisors review validation matrix completeness, approve any justified prospective amendment (before looking at `Test`!), and authorize advancement to `STEP-031`.

**Version-control/artifact expectations:** Commit immutable `EXP####` summaries, `validation_matrix_summary.md`, and updated registries; keep checkpoints in artifact tier.

**Documentation updates:** `experiment_registry.csv`, `model_registry.csv`, `validation_matrix_summary.md`, `dashboard.md`.

**Verification checklist:**

- [ ] Every planned row in `experiment_plan.md` completed (`G10` PASS) or documented with prospective disposition.
- [ ] All $K \ge 5$ random seeds reported (no best-seed cherry-picking).
- [ ] Comparable tuning effort verified across Tier 1–5 baselines.
- [ ] Zero `SPLIT0001/test` access throughout the entire matrix.

**Common mistakes:** Tuning attention depth + dropout + preprocessing simultaneously while calling it a single ablation factor; running 5 seeds for proposed model and only 1 seed for `RSF`/`Early-Concat`!

**Recovery procedure:** Reclassify confounded runs as exploratory, run clean isolated single-factor `EXP####` comparisons, and preserve full history before `STEP-031`.

**Definition of Done:** Full controlled ablation & baseline matrix complete with `G10` evidence across all candidates on `Validation`, ready for selection and lockbox freeze. Universal DoD applies.

**Next step:** [STEP-031](#step-031)

---

<a id="step-031"></a>
## STEP-031 — Select models on validation, freeze risk cutpoints & protocol, and pass `G11`

**Objective:** Apply the pre-declared validation selection rule to choose final comparator & proposed `MODEL####`s, freeze risk-stratification cutpoints (`Low / Int / High`), freeze binary operating thresholds, audit test-set custody, and pass `G11` **before opening the held-out final test set**.

**Why this step exists:** Selecting models, hyperparameters, Kaplan-Meier risk cutpoints, or classification probability cutoffs after seeing final-test scores creates severe optimistic bias and violates `TRIPOD+AI` / Q1 peer-review rules.

**Governing section references:** [OS §7.1](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-07); [OS §13](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-13); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-030` matrix complete; `G10` PASS for every candidate selected; `G07–G09` current PASS.

**Estimated difficulty and time (provisional):** Hard; 3–5 hours plus supervisor & evaluation reviewer sign-off.

**Parallelizable:** No for selection & cryptographic freeze; independent thesis background drafting may continue.

**Inputs:** `validation_matrix_summary.md`, `09_Evaluation/protocol.md`, `xai_protocol.md`, `G10` records, test-lockbox custody log.

**Expected outputs:** Signed `09_Evaluation/freeze.md` (naming exact final proposed `MODEL####` + benchmark `MODEL####`s + multi-seed ensemble/individual IDs, validation-derived risk-group cutpoints, validation binary threshold, frozen horizons `[36, 60, 120]`, frozen evaluator commit & checksums), finalized `UD14–UD16`, and signed `G11` PASS assessment.

**Repository/file changes:** Create `09_Evaluation/freeze.md`; update `decisions.csv`, `gates.csv`, and `01_Project_Management/reviews/G11_assessment_<date>.md`.

**Execution procedure:**

1. Apply the pre-declared validation selection criterion (from `protocol.md`, e.g., highest validation `Uno's C-index` subject to calibration/IBS tolerance across seeds) without touching `Test`.
2. Compute and freeze risk-stratification thresholds (e.g., training/validation predicted risk tertiles or log-rank cutpoints) and binary horizon operating-point thresholds strictly from `Train+Val`.
3. Cryptographically lock frozen artifacts (`MODEL####` SHA-256s, `PP0001` fit-state SHA-256, `REL0001` SHA-256, `protocol.md` hash, `xai_protocol.md` hash, `src/relapse_net/` git commit) inside `09_Evaluation/freeze.md`.
4. Audit test-set custody logs verifying zero prior `Test` inference or leakage; obtain supervisor & evaluation reviewer sign-off for `G11` PASS.

**Planning/review prompt:**

> Audit `freeze.md` against `protocol.md` and `G11` criteria. Confirm that every threshold, risk cutpoint, horizon, comparator model, and XAI configuration is frozen strictly from `Validation` and that zero `Test` exposure occurred prior to `G11`.

**Implementation prompt:**

> Generate `09_Evaluation/freeze.md` with exact SHA-256 hashes for selected `MODEL####`s, `REL0001`, `PP0001`, validation-derived cutpoints, and frozen `eval` commit. Configure `eval` scripts to abort automatically on any hash mismatch against `freeze.md`.

**Human-only actions and decisions:** Supervisors (`Dr. Md. Ali Hossain`, `Ms. Nazmun Nessa Moon`) and Evaluation Reviewer verify test custody and sign `G11`.

**Version-control/artifact expectations:** Commit `09_Evaluation/freeze.md` and `G11` record **timestamped strictly before** final-test inference timestamps (`STEP-032`).

**Documentation updates:** `freeze.md`, `decisions.csv` (`UD14–UD16` frozen), `gates.csv`, `dashboard.md`.

**Verification checklist:**

- [ ] All model selections, risk-strata cutpoints, and thresholds derived exclusively from `Train/Val`.
- [ ] Exact SHA-256 hashes locked in `freeze.md` for all benchmarked models (`T1–T5`).
- [ ] Test custody log verifies untouched `SPLIT0001/test` lockbox.
- [ ] `G11` PASS signed and dated prior to `STEP-032` execution.

**Common mistakes:** Computing Kaplan-Meier risk tertiles on the `Test` set (`qcut(test_risk, 3)`) instead of applying frozen `Train/Val` quantile edges! Changing `DeepHit` $\alpha$ or dropout after peeking at test C-index.

**Recovery procedure:** If any setting was left unfrozen or premature test exposure occurred, halt immediately, disclose exposure in writing, and redesign with an untouched external validation cohort (`TCGA-BRCA`/`SCAN-B`) or mark analysis exploratory.

**Definition of Done:** `G11` PASS unlocking authorized single-shot final-test execution under cryptographic freeze. Universal DoD applies.

**Next step:** [STEP-032](#step-032)

---

<a id="step-032"></a>
## STEP-032 — Execute frozen inference on locked final test set (`EVAL####`)

**Objective:** Unseal `SPLIT0001/test` once under `G11` authorization and generate validated, hash-checked survival curves $\hat{S}(t \mid x)$, risk scores, binary probabilities, attention matrices, and gate weights for all frozen models.

**Why this step exists:** Separates prediction generation and coverage verification cleanly from metric calculation (`STEP-033`), ensuring zero silent dropped patients, zero NaNs, and verified alignment across every comparator on identical test patients.

**Governing section references:** [OS §7.1–§7.2](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-07); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-031` `freeze.md` (`G11` PASS); authorized lockbox access.

**Estimated difficulty and time (provisional):** Moderate; 2–4 hours.

**Parallelizable:** Frozen deterministic test inference across independent `MODEL####`s in `freeze.md` may run in parallel under the same frozen evaluator.

**Inputs:** `09_Evaluation/freeze.md`, `REL0001/test`, frozen `MODEL####` checkpoints & Breslow estimators.

**Expected outputs:** `09_Evaluation/EVAL####/` prediction manifests, per-patient survival curves $\hat{S}(t \mid x)$ & risk scores, cross-attention & gate tensors, patient coverage ledger (`100%` test patients accounted for), and prediction integrity log.

**Repository/file changes:** Create `09_Evaluation/EVAL####/` prediction artifacts (restricted tier for patient-level rows, hash manifests in Git) and update `evaluation_registry.csv`.

**Execution procedure:**

1. Verify runtime SHA-256 hashes of `REL0001/test`, `PP0001`, `FEATREL0001`, and each `MODEL####` against `freeze.md`; abort on any mismatch.
2. Execute deterministic `.eval()` inference once across 100% of `SPLIT0001/test` patients for all frozen models (all Tier 1–5 comparators + multi-seed replicates).
3. Assert 100% patient coverage (`N_predicted == N_test`), monotonic survival curves $\hat{S}(t) \in [0, 1]$, zero `NaN`/`Inf` scores, and valid row-stochastic attention weights.
4. Compute and lock `PredictionHash` for every `EVAL####` record before running metric calculations.

**Planning/review prompt:**

> Review final-test execution scripts against `freeze.md`: verify startup SHA-256 hash enforcement, zero parameter adaptation, 100% test patient coverage checks, and monotonic survival probability invariants.

**Implementation prompt:**

> Run frozen inference across all `freeze.md` models on `REL0001/test`, export predictions + coverage ledger + attention/gate tensors under `09_Evaluation/EVAL####/`, and lock `PredictionHash` in `evaluation_registry.csv`. Fail hard on any hash mismatch or NaN prediction.

**Human-only actions and decisions:** Evaluation lead authorizes test-lockbox execution under `G11` and verifies coverage log.

**Version-control/artifact expectations:** Commit `EVAL####` metadata, coverage counts, and `PredictionHash`es; store patient-level prediction tensors in restricted/artifact tier.

**Documentation updates:** `evaluation_registry.csv`, test-access custody log, coverage validation report.

**Verification checklist:**

- [ ] All executed models, data, and code hashes match `freeze.md` verbatim.
- [ ] `N_predicted == N_test` verified across every comparator (`Tier 1–5`).
- [ ] Zero `NaN`, `Inf`, or non-monotonic $\hat{S}(t)$ predictions.
- [ ] Zero model adjustments or threshold tuning triggered during inference.

**Common mistakes:** Running `RSF` vs. `Proposed` on slightly different test row subsets due to missing-value row drops; accidentally leaving `model.train()` dropout active during test inference!

**Recovery procedure:** If a software bug (e.g. missing `.eval()`) is caught before interpretation, preserve failed `EVAL`, fix bug with regression test, issue new `EVAL####` linked to `ParentEvaluation`, and disclose cleanly (`OS §7.4`).

**Definition of Done:** Validated, hash-locked frozen test predictions across all models ready for quantitative metrics and statistical tests. Universal DoD applies.

**Next step:** [STEP-033](#step-033)

---

<a id="step-033"></a>
## STEP-033 — Compute survival, calibration, risk-stratification, and harmonized binary metrics

**Objective:** Compute all mandatory survival discrimination (`Harrell's C`, `Uno's IPCW C`, `AUC(t)`), calibration (`IBS`, `Brier(t)`, `BSS`, calibration slope, `D-calibration`), risk-strata (`KM`, Log-rank, Cox `HR`), and Proposal binary horizon metrics (`Accuracy`, `Precision`, `Recall`, `F1`, `ROC-AUC`, `Confusion Matrix`) with stratified bootstrap 95% CIs and multi-seed variance.

**Why this step exists:** Reporting solely `ROC-AUC` or `C-index` without calibration (`IBS`) and censoring-adjusted concordance (`Uno's C`) is rejected at Q1 clinical ML journals, while omitting `Accuracy/Precision/Recall/F1` fails to reconcile the Proposal Form (`RF07`).

**Governing section references:** [OS §7.2–§7.3, §7.5](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-07); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-032` validated frozen predictions (`PredictionHash` locked); `tests/test_metrics.py` passing; `G11` current PASS.

**Estimated difficulty and time (provisional):** Hard; 3–6 hours plus bootstrap resampling compute.

**Parallelizable:** Yes with `STEP-034` once frozen predictions exist; metric calculation across `EVAL####` runs shares one frozen script.

**Inputs:** `EVAL####` predictions, `REL0001/test` ground truth `(T, E)`, `freeze.md` thresholds & horizons `[36, 60, 120]`.

**Expected outputs:** `09_Evaluation/EVAL####/metrics.csv` (multi-seed `mean ± SD` + `95%` bootstrap CIs), calibration reliability tables, Kaplan-Meier strata HR/log-rank tables, and censoring-honest binary horizon confusion matrices.

**Repository/file changes:** Write `09_Evaluation/EVAL####/metrics.csv`, `calibration_tables.csv`, `strata_survival.csv`, `binary_horizon_metrics.csv`.

**Execution procedure:**

1. Compute `Harrell's C-index` and `Uno's IPCW C-index` (with $\hat{G}(t)$ censoring model cleanly estimated per `protocol.md`) for every Tier 1–5 model and seed.
2. Compute `Brier Score(t)` and `Brier Skill Score` at `36`, `60`, and `120` months, `Integrated Brier Score (IBS)`, `AUC(t)`, calibration slope, and `D-calibration` $p$-value.
3. Apply the validation-frozen risk cutpoints (`freeze.md`) to stratify `Test` patients into `Low / Intermediate / High` relapse risk groups; compute Kaplan-Meier survival curves, log-rank test, and univariate Cox `HR (95% CI)`—examining early vs. late relapse divergence (`RF19`).
4. Compute harmonized binary metrics (`Accuracy`, `Precision`, `Recall`, `F1-Score`, `ROC-AUC`, `PR-AUC`, `Confusion Matrix`) at frozen operating point and fixed horizons using IPCW adjustment and disclosed uncensored-$t^*$ sensitivity cohorts.
5. Run $B \ge 1000$ stratified patient-level test bootstrap resamples to generate 95% confidence intervals across every reported headline metric.

**Planning/review prompt:**

> Audit metric computations against `protocol.md` and `OS §7.2–§7.5`. Verify IPCW censoring estimation, Kaplan-Meier null Brier reference, frozen validation cutpoints for risk strata, and zero silent exclusion of censored cases in binary comparators.

**Implementation prompt:**

> Execute the frozen evaluation metric suite over `09_Evaluation/EVAL####/` predictions, compute multi-seed summaries (`mean ± SD`) and $B \ge 1000$ stratified bootstrap 95% CIs, and serialize full-precision CSV outputs. Never change thresholds or drop weak horizons.

**Human-only actions and decisions:** Evaluation reviewer verifies metric definitions, denominators, and censoring-adjustment disclosures.

**Version-control/artifact expectations:** Commit safe aggregate CSVs (`metrics.csv`, `calibration_tables.csv`, `strata_survival.csv`); keep patient-level residuals in restricted storage.

**Documentation updates:** `09_Evaluation/EVAL####/` CSV outputs, metric dictionary, `evaluation_registry.csv`.

**Verification checklist:**

- [ ] Both `Harrell's C` and `Uno's IPCW C` reported with identical risk-score sign conventions.
- [ ] `IBS`, `BS(t)` vs. Kaplan-Meier null `BSS`, and `AUC(t)` reported across `[36, 60, 120]` months.
- [ ] Risk strata cutpoints match `freeze.md` (derived strictly from `Train/Val`, never `Test`).
- [ ] Binary Proposal metrics disclose exact horizon & censoring-handling rule.
- [ ] Bootstrap 95% CIs and multi-seed variance reported across ALL Tier 1–5 models.

**Common mistakes:** Reporting only `Harrell's C` under heavy censoring; calling binary metrics on unadjusted all-time `Relapse Free Status` unbiased; omitting calibration (`IBS`/slope) when discrimination looks high.

**Recovery procedure:** Flag defective metric calculation, keep old `EVAL` history, patch verified math bug, issue new `EVAL####`, and re-compute.

**Definition of Done:** Full reproducible survival, calibration, risk-strata, and harmonized binary metrics with CIs complete. Universal DoD applies.

**Next step:** [STEP-034](#step-034)

---

<a id="step-034"></a>
## STEP-034 — Execute paired statistical comparisons and computational-efficiency profiling

**Objective:** Quantify statistical significance of performance differences (`ΔC-index`, `ΔIBS`, `ΔAUC(t)`) across models with multiple-comparison correction (`STAT####`) and measure model size, training cost, and single-patient/batch inference latency.

**Why this step exists:** Saying "our model achieved 0.742 vs. RSF 0.729" without paired significance tests and multiple-testing correction is anecdotal, not Q1 inferential evidence. Similarly, computational efficiency benchmarking supports `O3` / `O5` cleanly.

**Governing section references:** [OS §7.3](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-07); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-032` frozen predictions; `STEP-033` metric calculations (or runs concurrently post-`STEP-032`); frozen statistical plan in `protocol.md`.

**Estimated difficulty and time (provisional):** Moderate to hard; 2–4 hours.

**Parallelizable:** Paired statistical resampling and isolated timing benchmarks run independently on clean hardware.

**Inputs:** Per-patient `EVAL####` test predictions across Tier 1–5 models, `protocol.md` paired-test schedule, actual GPU/CPU specs.

**Expected outputs:** `09_Evaluation/EVAL####/STAT0001_comparisons.csv` (paired bootstrap CIs / permutation $p$-values for `ΔC`, `ΔIBS`, DeLong $\Delta\text{AUC}(t)$, Holm-Bonferroni adjusted $p_{\text{adj}}$), plus `timing_profile.csv` (parameter counts, trainable FLOPs/size, warm-up + repeated inference latency & memory).

**Repository/file changes:** Write `09_Evaluation/EVAL####/STAT0001_comparisons.csv`, `STAT0001_report.md`, and `timing_profile.csv`.

**Execution procedure:**

1. Compute paired differences ($\Delta \text{Uno's C}$, $\Delta \text{Harrell's C}$, $\Delta \text{IBS}$, $\Delta \text{AUC}(60\text{m})$) on identical bootstrap patient resamples ($B \ge 1000$) comparing Tier 5 Proposed Cross-Attention vs. `Cox-PH`, `RSF`, `XGBoost-Cox`, `Clinical-Only`, `Molecular-Only`, `Early-Concat`, and `Late-Fusion`.
2. Compute two-sided $p$-values (and DeLong tests on fixed-horizon uncensored subsets) and apply **Holm-Bonferroni** family-wise error correction across the pre-declared comparator suite (`UD14`).
3. Measure isolated inference latency (single-patient `batch=1` and cohort `batch=N_test`, after warm-up, with CUDA synchronization if on GPU), parameter count, and peak memory for every benchmarked architecture.
4. Report non-significant ($p_{\text{adj}} \ge 0.05$) or null comparisons transparently—never downgrade a planned comparison to "exploratory" post hoc!

**Planning/review prompt:**

> Audit `STAT0001` paired comparison definitions and Holm-Bonferroni family-size accounting against `protocol.md`. Verify CUDA synchronization and warm-up hygiene for inference timing benchmarks.

**Implementation prompt:**

> Compute paired bootstrap differences, DeLong horizon tests, and Holm-Bonferroni adjusted $p$-values into `STAT0001_comparisons.csv`, and run synchronized warm-up + repeated latency benchmarks into `timing_profile.csv` with full hardware specs recorded.

**Human-only actions and decisions:** Evaluation reviewer audits statistical validity and multiple-testing family adjustments.

**Version-control/artifact expectations:** Commit aggregate `STAT0001` tables, scripts, and `timing_profile.csv`.

**Documentation updates:** `STAT0001_report.md`, `timing_profile.csv`, `evaluation_registry.csv`.

**Verification checklist:**

- [ ] Paired comparisons evaluated on identical bootstrap patient draws across all comparators.
- [ ] Multiple-comparison correction (Holm-Bonferroni) applied transparently across planned comparisons.
- [ ] Null or non-significant gains reported faithfully alongside significant gains.
- [ ] Inference timing reports hardware, batch size, warm-up, median/IQR latency, and memory.

**Common mistakes:** Comparing two unpaired standard deviations by eye and claiming significance; ignoring multiple-testing inflation across 7+ baseline models and 3 horizons; benchmarking GPU calls without `torch.cuda.synchronize()`.

**Recovery procedure:** Re-run paired statistical test preserving exact bootstrap seed; disclose corrections under new `STAT` version.

**Definition of Done:** Auditable paired statistical inference and hardware-grounded runtime profiles complete. Universal DoD applies.

**Next step:** [STEP-035](#step-035)

---

<a id="step-035"></a>
## STEP-035 — Consolidate final quantitative evaluation report and pass `G12`

**Objective:** Synthesize `STEP-033` and `STEP-034` outputs into one traceable master evaluation report (`EVAL####/report.md`), audit for selective reporting or consistency errors, and pass `G12`.

**Why this step exists:** Consolidating all metrics, horizons, calibrations, paired tests, negative outcomes, and lineage hashes into one signed dossier prevents later drift between thesis tables, journal drafts, and defense slides.

**Governing section references:** [OS §7](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-07); [OS §9](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-09); [OS §13](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-13).

**Prerequisites:** `STEP-033` & `STEP-034` complete; `G11` freeze hashes intact.

**Estimated difficulty and time (provisional):** Hard; 3–5 hours plus reviewer sign-off.

**Parallelizable:** Drafting narrative tables and verifying CSV-to-table cross-checks can split before final gate review.

**Inputs:** `EVAL####/metrics.csv`, `calibration_tables.csv`, `strata_survival.csv`, `binary_horizon_metrics.csv`, `STAT0001_comparisons.csv`, `timing_profile.csv`, `freeze.md`.

**Expected outputs:** Signed `09_Evaluation/EVAL####/report.md` (`T18`), updated `evaluation_registry.csv`, linked `claims.csv` empirical records, and signed `G12` PASS assessment.

**Repository/file changes:** Create `09_Evaluation/EVAL####/report.md` and `01_Project_Management/reviews/G12_assessment_<date>.md`; update `evaluation_registry.csv`, `claims.csv`, `gates.csv`.

**Execution procedure:**

1. Reconcile every reported scalar in `report.md` programmatically against source `.csv` outputs and `freeze.md` `MODEL`/`REL` hashes.
2. Present complete Tier 1–5 comparison tables across survival (`C`, `Uno's C`, `IBS`, `AUC(t)`), calibration (`slope`, `D-cal`), risk strata (`HR`, log-rank), and Proposal binary metrics (`Acc`, `P`, `R`, `F1`, `AUC`, `CM`)—including unfavorable results and competing-risk sensitivity (`DeepHit`).
3. Verify `claims.csv` updates strictly reflect measured empirical findings without causal or clinical overstatement.
4. Complete `G12` review with Evaluation Reviewer (reminding reviewers: `G12` tests methodological validity and completeness, **not** whether a particular target score was achieved).

**Planning/review prompt:**

> Audit `EVAL####/report.md` against `G12` criteria: exact hash match to `freeze.md`, completeness of all mandatory survival/calibration/binary metrics, inclusion of paired Holm-Bonferroni tests, and zero selective omission of unfavorable comparators or horizons.

**Implementation prompt:**

> Assemble `09_Evaluation/EVAL####/report.md` directly via programmatic CSV readers preserving full source precision and documented display rounding, update `evaluation_registry.csv` and `claims.csv`, and prepare `G12_assessment_<date>.md`.

**Human-only actions and decisions:** Evaluation reviewer and supervisors verify completeness and sign `G12`.

**Version-control/artifact expectations:** Commit `EVAL####/report.md`, `claims.csv`, `evaluation_registry.csv`, and `G12` assessment.

**Documentation updates:** `EVAL####/report.md`, `claims.csv`, `gates.csv`, `dashboard.md`.

**Verification checklist:**

- [ ] Every number traces programmatically to `metrics.csv`, `STAT0001`, or `timing_profile.csv`.
- [ ] All frozen comparators, horizons (`36/60/120`), and negative/null findings included.
- [ ] Competing-risk sensitivity and binary horizon censoring rules clearly explained.
- [ ] `G12` PASS signed by Evaluation Reviewer.

**Common mistakes:** Reporting best-seed test score instead of multi-seed mean $\pm$ SD; dropping `Brier`/`calibration` tables when discussing C-index gains.

**Recovery procedure:** Reconcile discrepancies against raw CSV outputs, correct reporting bugs under a new `EVAL` link if needed, and re-assess `G12`.

**Definition of Done:** `G12` PASS with complete, audit-verified quantitative results package. Universal DoD applies.

**Next step:** [STEP-036](#step-036)

---

<a id="step-036"></a>
## STEP-036 — Execute XAI faithfulness/stability QA, modality-dominance audit, subgroup/error analysis, and pass `G13`

**Objective:** Execute quantitative XAI validation (`XAIQA`: SHAP cross-seed stability, perturbation faithfulness, cross-modal attention collapse checks), measure modality balance (`RQ2`), verify clinical-biological alignment (`RQ3`), audit subgroup disparities & missingness stress-tests (`RG5`), conduct `PROBAST+AI` bias review, and pass `G13`.

**Why this step exists:** Visual SHAP beeswarm plots without perturbation faithfulness or seed stability fail Q1 scrutiny (`OS §6.3`), and high overall C-index often hides severe failure on triple-negative (`Basal`), `HER2+`, or heavily missing subgroups.

**Governing section references:** [OS §6.3](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-06); [OS §7.4](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-07); [OS §13](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-13).

**Prerequisites:** `STEP-035` complete (`G12` PASS); frozen `MODEL####`s and `xai_protocol.md`; clinical advisor available.

**Estimated difficulty and time (provisional):** Hard; 5–8 hours plus clinical/supervisor interpretation review.

**Parallelizable:** SHAP computation, perturbation-faithfulness tests, subgroup stratifications, and missingness-dropout simulations can execute concurrently on frozen test models.

**Inputs:** Frozen `MODEL####`s, `REL0001/train` (for SHAP background ONLY!) & `REL0001/test`, `xai_protocol.md`, `biological_reference.md`, `T19`.

**Expected outputs:** `09_Evaluation/EVAL####/XAI0001/` (`global_shap.csv`, `xai_faithfulness.csv`, `xai_seed_stability.csv`, `modality_dominance_rq2.csv`, `biological_alignment_rq3.md`), `subgroup_robustness.csv` (`PAM50`, `ER`, `Stage`, `Age`, missingness stress test), `xai_error_review.md` (`T19`), `probast_audit.md`, and signed `G13` PASS assessment.

**Repository/file changes:** Create `09_Evaluation/EVAL####/XAI0001/`, `xai_error_review.md`, `limitations.md`, `11_Writing/probast_audit.md`, and `01_Project_Management/reviews/G13_assessment_<date>.md`; update `claims.csv`.

**Execution procedure:**

1. **Modality Dominance (`RQ2`):** Extract cross-modal attention weights $\mathbf{A}_{C \to M}, \mathbf{A}_{M \to C}$, gate activation distributions $g$, branch gradient norm ratios, and Shapley modality share across `Early-Concat`, `Late-Fusion`, and `Proposed Cross-Attn + Gated Fusion`; quantify attention entropy to rule out collapse (`§6.3`).
2. **XAI Faithfulness & Stability (`XAIQA`):** Compute test SHAP attributions using strictly `Train` background samples; quantify cross-seed Spearman $\rho$ & Top-$k$ Jaccard overlap across the $K \ge 5$ seeds (`RISK05`), and execute Top-$k$ feature masking/permutation tests (`Comprehensiveness` / `Sufficiency` C-index drop vs. random masking).
3. **Biological & Trajectory Alignment (`RQ3`):** Inspect concordance of top global, subtype-specific, and early- vs. late-relapse risk drivers (`NPI`, `Lymph nodes`, `ER/PR/HER2`, `PAM50`, `IntClust`, `Mutation Count`, key genes if included) with clinical oncology literature (`P####`) and review selected representative patient waterfall/attention vignettes with Clinical Advisor—explicitly separating predictive correlation from causal claims!
4. **Subgroup, Missingness & Failure Audit:** Evaluate stratified `Uno's C` / `IBS` across `PAM50`, `ER+`/`ER-`, `Stage`, and `Age`; run controlled feature/modality dropout simulations (`RG5`); examine high-confidence False Negatives & False Positives; complete `PROBAST+AI` bias audit and sign `G13`.

**Planning/review prompt:**

> Design and audit the `STEP-036` XAI, modality-dominance (`RQ2`), subgroup, missingness-robustness, and error-review suite. Verify `Train`-only SHAP background, quantitative faithfulness/stability metrics, and strict non-causal clinical interpretation bounds.

**Implementation prompt:**

> Run XAI attribution, cross-seed rank stability, perturbation faithfulness, attention-entropy, modality-dominance, and subgroup/missingness-dropout analyses on frozen `MODEL####`s into `09_Evaluation/EVAL####/XAI0001/`, and draft `xai_error_review.md` (`T19`) and `limitations.md`.

**Human-only actions and decisions:** Clinical advisor and supervisors validate biological alignment interpretation (`RQ3`), review `PROBAST+AI` limitations, prohibit causal/treatment overclaims, and sign `G13`.

**Version-control/artifact expectations:** Commit aggregate XAI QA tables, biological alignment review, `limitations.md`, and `G13` assessment; keep patient-level attribution matrices tiered.

**Documentation updates:** `XAI0001/`, `xai_error_review.md`, `limitations.md`, `claims.csv`, `gates.csv`, `dashboard.md`.

**Verification checklist:**

- [ ] SHAP background sampled exclusively from `Train` (zero `Test` distribution leakage).
- [ ] Cross-seed attribution stability ($\rho$, Jaccard) and perturbation faithfulness reported quantitatively.
- [ ] `RQ2` modality balance & attention entropy empirically measured across fusion baselines.
- [ ] Subgroup disparities, missingness stress tests, and FN/FP failure patterns audited without cherry-picking.
- [ ] `PROBAST+AI` completed; `G13` PASS signed with appropriately bounded clinical wording.

**Common mistakes:** Computing SHAP on `Early-Concat` vs. `Proposed` using inconsistent background distributions; claiming SHAP "proves biological causation"; ignoring `RISK05` collinearity swaps between `NPI`, `Tumor Size`, and `Lymph nodes`.

**Recovery procedure:** Fix leaked SHAP backgrounds or broken masking scripts under new `XAI####`, adjust overreaching claims in `claims.csv`, and re-assess `G13`.

**Definition of Done:** `G13` PASS with quantitatively validated XAI, subgroup/robustness evidence, and honest `PROBAST+AI` limitations. Universal DoD applies.

**Next step:** [STEP-037](#step-037)

---

<a id="step-037"></a>
## STEP-037 — Package the prognostic & XAI research prototype and user guide (`UD18`)

**Objective:** Package the frozen `PP0001` + `MODEL####` + `Breslow/PMF` + `SHAP/Attention` pipeline into a clean, hash-verified research inference prototype (`src/relapse_net/predict.py` + thin CLI/API) with complete failure handling and `prototype_guide.md`.

**Why this step exists:** Delivers the concrete software artifact promised in Evaluation Report Abstract & Expected Outcomes (`RF14`, `RF19`)—a reproducible risk-stratification & patient-level explanation tool—while strictly maintaining `OS §8.1` non-clinical guardrails and serving as the single frozen backend for optional `S16` defense demonstration.

**Governing section references:** [OS §2](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-02); [OS §8.1](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-08); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-036` complete (`G12–G13` PASS); frozen `MODEL####` & `PP0001`; `UD18` interface choice approved.

**Estimated difficulty and time (provisional):** Moderate; 4–8 hours.

**Parallelizable:** `12_Documentation/prototype_guide.md` drafting can accompany CLI/schema packaging.

**Inputs:** `freeze.md` best `MODEL####` + `PP0001` fit state + `FEATREL0001` contract + validation risk cutpoints + `Train` SHAP background artifact.

**Expected outputs:** Tested `src/relapse_net/predict.py` + `13_Automation/predict_patient.py` outputting calibrated $\hat{S}(t \mid x)$, risk score/tier (`Low/Int/High`), patient SHAP waterfall + cross-modal attention weights, missingness report, and research-only disclaimer; plus `12_Documentation/prototype_guide.md` and `tests/test_prototype.py`.

**Repository/file changes:** Finalize `src/relapse_net/predict.py`, `13_Automation/predict_patient.py`, `tests/test_prototype.py`, `12_Documentation/prototype_guide.md`; update `decisions.csv` (`UD18`).

**Execution procedure:**

1. Implement schema-validated patient input loader accepting single-patient JSON/CSV aligned strictly to `FEATREL0001` (rejecting leaked outcome fields or corrupted types).
2. Enforce startup SHA-256 verification against `freeze.md` hashes for `MODEL####`, `PP0001`, Breslow/time-grid artifact, and `Train` SHAP background—aborting cleanly on mismatch.
3. Generate structured JSON/plot output: survival curve $\hat{S}(t \mid x)$ at 1–10 years, risk tier using frozen `Train/Val` cutpoints, missingness disclosure, SHAP + cross-attention attribution report, and mandatory non-clinical disclaimer.
4. Test edge cases in `tests/test_prototype.py`: complete synthetic patient, high-missingness patient, corrupted/out-of-range inputs, missing model checksum mismatch, and exact parity against `EVAL####` on permitted synthetic/sample cases.

**Planning/review prompt:**

> Design the `STEP-037` prognostic research prototype contract (`UD18`): startup SHA-256 verification, input schema/missingness flags, survival curve + SHAP/attention outputs, error handling, and persistent non-clinical disclaimer. Ensure zero divergence from frozen `EVAL####` math.

**Implementation prompt:**

> Implement `src/relapse_net/predict.py`, thin CLI caller `13_Automation/predict_patient.py`, synthetic integration tests `tests/test_prototype.py`, and `12_Documentation/prototype_guide.md`. Verify exact output parity with `EVAL####` inference math.

**Human-only actions and decisions:** Clinical advisor and supervisors approve disclaimer wording, output interpretability clarity, and `UD18`.

**Version-control/artifact expectations:** Commit prototype code, tests, and `prototype_guide.md`; keep model weights & SHAP background artifacts in versioned storage (`S16` calls this exact interface if enabled).

**Documentation updates:** `prototype_guide.md`, `decisions.csv` (`UD18`), `dashboard.md`.

**Verification checklist:**

- [ ] Startup aborts on any SHA-256 mismatch for `MODEL`, `PP`, or `FEATREL`.
- [ ] Outputs include $\hat{S}(t \mid x)$, risk tier, imputed missingness list, SHAP + attention weights, and model/code hashes.
- [ ] Numerical parity verified against `EVAL####` inference path.
- [ ] Persistent **"RESEARCH PROTOTYPE ONLY — NOT CLINICALLY VALIDATED"** disclaimer present in every output.

**Common mistakes:** Writing custom preprocessing inside the prototype script instead of loading frozen `PP0001`; outputting raw Cox log-hazard without calibrated survival curves $\hat{S}(t)$; omitting missingness warnings.

**Recovery procedure:** Remove divergent code, call exact `PP0001` + `MODEL####` path, re-verify `test_prototype.py`, and record patch.

**Definition of Done:** Tested, hash-verified prognostic & XAI research prototype reproduces evaluated behavior reliably (`UD18` complete). Universal DoD applies.

**Next step:** [STEP-038](#step-038); optional parallel defense showcase branch starts at [STEP-047](#step-047) if `UD21` confirms.

---

<a id="step-038"></a>
## STEP-038 — Execute clean-environment reproducibility audit & `TRIPOD+AI` checklist (`G14`)

**Objective:** Reproduce headline `EVAL####` metrics, `STAT0001`, `XAI0001`, and representative figures (`FIG####`) from scratch inside a clean fresh environment using only recorded artifacts/commands, complete the `TRIPOD+AI` reporting audit, and pass `G14`.

**Why this step exists:** Top Q1 computational oncology journals require fresh-environment reproducibility verification and full `TRIPOD+AI` (2024) checklist compliance before peer review.

**Governing section references:** [OS §8.3](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-08); [OS §10](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-10); [OS §13](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-13).

**Prerequisites:** `STEP-037` complete; `G12–G13` current PASS; recorded environment locks (`environment/data/` & `environment/model/`).

**Estimated difficulty and time (provisional):** Hard; 4–8 hours active audit plus retraining verification runtime.

**Parallelizable:** Fresh-environment build and `TRIPOD+AI` item mapping can proceed concurrently prior to replay comparison.

**Inputs:** Clean environment locks, git commit hash, `REL0001`, `MODEL####`, `EVAL####` outputs, `T22`.

**Expected outputs:** Clean replay audit (`12_Documentation/reproduce.md`, `reproducibility_audit.md`), Level 1 (exact inference & metric replay) + Level 2 (seed retraining convergence tolerance check) logs, complete `11_Writing/tripod_ai_checklist.md`, and signed `G14` PASS assessment.

**Repository/file changes:** Write `12_Documentation/reproduce.md`, `reproducibility_audit.md`, `11_Writing/tripod_ai_checklist.md`, and `01_Project_Management/reviews/G14_assessment_<date>.md`.

**Execution procedure:**

1. Provision a completely fresh environment strictly following `12_Documentation/installation.md` and `environment/` lockfiles (zero reliance on cached notebook state!).
2. Verify all upstream SHA-256 checksums (`DS`, `FEATREL`, `SPLIT`, `PP`, `REL`, `MODEL`, `freeze.md`).
3. **Level 1 Audit:** Re-run `STEP-032–036` inference, metric, statistical, and XAI commands from frozen artifacts; assert match within $\le 10^{-6}$ tolerance.
4. **Level 2 Audit:** Re-run one representative training config (`EXP####`) from raw `REL0001` & seed; record actual GPU/CPU determinism agreement honestly.
5. Complete every item of the 27-item `TRIPOD+AI` checklist linking each item to exact code/document paths; assess `G14`.

**Planning/review prompt:**

> Audit clean-environment reproducibility (`Level 1` inference/metric replay + `Level 2` retraining tolerance) and inspect every `TRIPOD+AI` item for unverified dependencies, hardcoded local paths, or undocumented manual steps.

**Implementation prompt:**

> Execute the written reproduction commands inside a clean environment, compare regenerated `EVAL`/`STAT`/`XAI` CSVs against archived records, complete `reproducibility_audit.md` and `tripod_ai_checklist.md`, and log exact discrepancies transparently.

**Human-only actions and decisions:** Reproduction reviewer inspects clean-run outputs and signs `G14`.

**Version-control/artifact expectations:** Commit `reproduce.md`, `reproducibility_audit.md`, `tripod_ai_checklist.md`, and `G14` assessment.

**Documentation updates:** `12_Documentation/reproduce.md`, `reproducibility_audit.md`, `tripod_ai_checklist.md`, `gates.csv`, `dashboard.md`.

**Verification checklist:**

- [ ] Clean environment built solely from `installation.md` and lockfiles.
- [ ] Level 1 inference/metric/XAI replay matches archived `EVAL####` within pre-declared tolerance.
- [ ] Level 2 retraining reproducibility tolerance and hardware caveats documented honestly.
- [ ] All 27 `TRIPOD+AI` items mapped to concrete verified files; `G14` PASS signed.

**Common mistakes:** Claiming reproducibility based on re-running cells inside an already-dirty Colab session; ignoring nondeterministic CUDA scatter operations without disclosing exact tolerance.

**Recovery procedure:** Patch missing dependencies or undocumented steps in `installation.md`/`reproduce.md`, re-run clean verification, and reassess `G14`.

**Definition of Done:** `G14` PASS with independently reproducible execution trail and complete `TRIPOD+AI` checklist. Universal DoD applies.

**Next step:** [STEP-039](#step-039)

---

<a id="step-039"></a>
## STEP-039 — Build evidence-to-writing map and align thesis vs. Q1 journal plan (`UD17`)

**Objective:** Map every thesis chapter and Q1 paper section to verified `P####`, `DS####`, `FEATREL`, `EXP####`, `EVAL####`, `STAT`, `XAI`, `FIG`, and `TAB` IDs, finalize DIU CSE thesis vs. Q1 journal target plans (`UD17`), and initialize `writing_registry.csv`.

**Why this step exists:** Separating CSE499 thesis depth from concise Q1 journal framing—while binding every empirical claim to frozen hashes—prevents duplicated conflicting citations or unsupported narrative drift.

**Governing section references:** [OS §3](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-03); [OS §9.1–§9.2](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-09); [OS §14](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-14).

**Prerequisites:** `STEP-038` complete (`G03`, `G12–G14` current PASS); audited `references.bib` and `claims.csv`.

**Estimated difficulty and time (provisional):** Moderate; 3–5 hours plus supervisor consultation.

**Parallelizable:** Institutional DIU thesis format collection and Q1 journal author-guideline extraction can run concurrently.

**Inputs:** `RQ1–RQ3`, `claims.csv`, `EVAL####/report.md`, `XAI0001`, `tripod_ai_checklist.md`, `probast_audit.md`, DIU CSE FYDP thesis template, target journal guidelines (`UD17`).

**Expected outputs:** `11_Writing/writing_plan.md`, populated `writing_registry.csv` (`WR####`), section-by-section claim/evidence matrix, and resolved `DEC` for `UD17` (thesis deadlines, target Q1 journal, authorship order, publication pathway).

**Repository/file changes:** Populate `11_Writing/writing_registry.csv`, `11_Writing/writing_plan.md`, `thesis/requirements.md`, `paper/venue_requirements.md`; update `decisions.csv` (`UD17`).

**Execution procedure:**

1. Collect exact DIU CSE FYDP thesis formatting rules, CO/PO front-matter requirements (`RF03`), and submission deadlines (`UD17`).
2. Select target Q1 journal candidate(s) (e.g., *Briefings in Bioinformatics*, *Computers in Biology and Medicine*, *IEEE JBHI*, *Artificial Intelligence in Medicine*, *npj Precision Oncology*) and extract exact word limits, figure rules, `TRIPOD+AI` / data-availability policies, and authorship order (`Jahidul Islam`, `Dr. Md. Ali Hossain`, `Ms. Nazmun Nessa Moon`).
3. Map every `WR####` section across thesis and Q1 manuscript directly to verified `CLAIM`, `P`, `EVAL`, `STAT`, `XAI`, `FIG`, and `TAB` IDs.
4. Ensure both documents share the single canonical `02_Literature/references.bib`.

**Planning/review prompt:**

> Build a claim-to-evidence writing map (`writing_plan.md`) aligning `O1–O6` and `RQ1–RQ3` across both the DIU CSE thesis and target Q1 manuscript. Flag any remaining missing evidence (`Evidence pending`) without fabricating text.

**Implementation prompt:**

> Populate `11_Writing/writing_registry.csv`, `writing_plan.md`, and requirement records (`UD17`), ensuring every `WR####` row traces cleanly to verified `CLAIM####` and `EVAL####` IDs.

**Human-only actions and decisions:** Supervisors and `Jahidul Islam` approve authorship, target Q1 venue, thesis timeline, and paper obligation (`UD17`).

**Version-control/artifact expectations:** Commit writing plan, requirements, and registry.

**Documentation updates:** `writing_registry.csv`, `writing_plan.md`, `decisions.csv` (`UD17`).

**Verification checklist:**

- [ ] Every planned empirical claim links to verified `EVAL`/`STAT`/`XAI` evidence.
- [ ] Actual DIU CSE format and target Q1 venue requirements documented.
- [ ] Single canonical `.bib` file linked to both thesis and paper pipelines.
- [ ] `UD17` authorship and publication pathway ratified.

**Common mistakes:** Maintaining two out-of-sync BibTeX files for thesis vs. paper; making thesis defense depend on uncertain external journal acceptance!

**Recovery procedure:** Reconcile divergent section outlines and duplicated `.bib` files back to `writing_plan.md` and `references.bib` before drafting.

**Definition of Done:** Approved evidence-linked writing blueprint ready for thesis and manuscript drafting (`UD17` resolved). Universal DoD applies.

**Next step:** [STEP-040](#step-040)

---

<a id="step-040"></a>
## STEP-040 — Draft thesis chapters strictly from verified evidence (`T23`)

**Objective:** Author complete DIU CSE FYDP thesis chapters grounded strictly in realized data counts (`DS`/`FEATREL`/`SPLIT`), executed configs (`EXP`), audited metrics (`EVAL`/`STAT`), validated XAI (`XAI`), and `TRIPOD+AI` / `PROBAST+AI` disclosures.

**Why this step exists:** Copying hopeful proposal wording ("15,054 patients", "superior accuracy") into final chapters contradicts realized scientific findings and introduces fatal internal inconsistencies.

**Governing section references:** [OS §9.1–§9.2](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-09); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-039` `writing_plan.md`; `G12–G14` current PASS.

**Estimated difficulty and time (provisional):** Hard; 3–6 hours per chapter batch until full draft complete.

**Parallelizable:** Independent chapters (Literature/Gaps, Cohort/Anti-Leakage Methods, Architecture/Training, Results, XAI/Discussion) may draft in parallel under one shared glossary and `.bib`.

**Inputs:** `writing_plan.md`, `synthesis.md`, `DS####_provenance_audit.md`, `endpoint_spec.md`, `SPLIT0001/report.md`, `PP0001.md`, `architecture_spec.md`, `EVAL####/report.md`, `XAI0001`, `limitations.md`.

**Expected outputs:** Complete chapter drafts under `11_Writing/thesis/`, evidence-backed Abstract & Conclusion, CO/PO alignment notes (`RF03`), and updated `writing_registry.csv`.

**Repository/file changes:** Create `11_Writing/thesis/` chapters (LaTeX/Word/Markdown source); update `writing_registry.csv`.

**Execution procedure:**

1. Draft Introduction & Literature Review using exclusively verified `P####` citations (never unverified `[1]–[16]` strings!) and empirical `GAP####` boundaries.
2. Draft Cohort Provenance & Anti-Leakage Methodology explicitly detailing the `15,054` vs. canonical METABRIC reconciliation, leakage firewall, competing-risk/censoring rules, connected-component grouped splitting, and train-fitted preprocessing.
3. Draft Architecture & Experimental Design covering dual-branch continuous/categorical/molecular pathways, cross-attention + gated fusion equations, DeepSurv/DeepHit losses, and controlled Tier 1–5 baselines.
4. Draft Results & XAI Discussion reporting all survival, calibration, strata, paired `STAT`, binary horizon, negative/null results, XAI faithfulness/stability, subgroup disparities, `PROBAST+AI`, and non-clinical prototype boundaries.

**Planning/review prompt:**

> Draft `WR####` strictly from linked `CLAIM`, `EVAL`, `STAT`, `XAI`, and `P####` records. Explicitly separate primary results from sensitivity analyses, include all unfavorable/null comparisons, and avoid causal or clinical-deployment overstatements.

**Implementation prompt:**

> Save source-grounded chapter files in `11_Writing/thesis/` with inline traceability tags (or comment annotations linking `CLAIM`/`EVAL` IDs) and update `writing_registry.csv`. Mark any pending asset `Asset pending` until `STEP-041`.

**Human-only actions and decisions:** Author (`Jahidul Islam`) owns scientific phrasing; supervisors review draft logic and clinical framing.

**Version-control/artifact expectations:** Commit chapter drafts sequentially under `writing:` prefixes; retain revision history.

**Documentation updates:** `writing_registry.csv`, chapter review notes, `dashboard.md`.

**Verification checklist:**

- [ ] All required DIU thesis chapters drafted with zero proposal-tense copy-paste artifacts.
- [ ] Every reported sample count, $p$-value, C-index, IBS, and hyperparameter matches frozen registries.
- [ ] Negative/null results and limitations retained transparently.
- [ ] Zero invented citations or speculative clinical utility assertions.

**Common mistakes:** Writing "achieved clinical readiness" instead of "validated retrospective prognostic research prototype"; leaving `15,054 patients` in Abstract if deduplication yielded `~1,980–2,509` unique patients!

**Recovery procedure:** Replace unsupported claims with verified evidence or downgrade claim bounds across `claims.csv` and chapters consistently.

**Definition of Done:** Complete, evidence-grounded thesis manuscript ready for programmatic figure/table generation and full citation audit. Universal DoD applies.

**Next step:** [STEP-041](#step-041)

---

<a id="step-041"></a>
## STEP-041 — Generate programmatic figures/tables and verify 100% of citations & claims

**Objective:** Render publication-quality Q1 figures & tables (`FIG####`, `TAB####`) directly from frozen `EVAL`/`STAT`/`XAI` outputs and audit 100% of citations, numbers, units, and claims across the thesis.

**Why this step exists:** Manual number transcription errors, mismatched rounding across text vs. tables, unreadable Kaplan-Meier confidence bands, or residual unverified references destroy credibility with thesis examiners and Q1 reviewers alike.

**Governing section references:** [OS §3](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-03); [OS §9.3](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-09); [OS §14](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-14).

**Prerequisites:** `STEP-040` full thesis draft; frozen `EVAL`/`STAT`/`XAI` source CSVs; verified `references.bib`.

**Estimated difficulty and time (provisional):** Hard; 4–8 hours.

**Parallelizable:** Programmatic figure scripting, programmatic LaTeX/Markdown table export, and BibTeX/claim cross-auditing run smoothly in parallel before unified consistency checks.

**Inputs:** `11_Writing/thesis/` drafts, `09_Evaluation/EVAL####/`, `02_Literature/references.bib`, `claims.csv`, `T20`.

**Expected outputs:** High-resolution vector/PNG Q1 figures (`FIG####`: CONSORT/TRIPOD cohort flow diagram, Dual-Branch Cross-Attention Architecture diagram, KM risk-strata curves with at-risk tables, Calibration reliability curves, Time-dependent `AUC(t)`/`Brier(t)` trajectories, Ablation/Baseline comparison forest/bar charts, SHAP summary + perturbation faithfulness curves, Cross-Modal Attention heatmaps), programmatic tables (`TAB####`), complete `10_Figures_Tables/assets.csv`, and zero-error citation/number reconciliation report.

**Repository/file changes:** Populate `10_Figures_Tables/` (`specs/`, `data/`, `rendered/`, `assets.csv`), update `11_Writing/thesis/` asset embeds, `claims.csv`, and `writing_registry.csv`.

**Execution procedure:**

1. Write deterministic plotting/table-generation scripts (`10_Figures_Tables/` / `13_Automation/`) reading directly from frozen `EVAL####`, `STAT0001`, and `XAI0001` CSVs—never hand-typed numbers!
2. Inspect every rendered figure visually for legible fonts (300+ DPI / vector PDF/SVG), error bars/95% CIs, Kaplan-Meier "Number at Risk" tables, clear colorblind-safe palettes, axis units (`Months`, `Uno's C`, `Brier Score`), and informative captions (`T20`).
3. Execute automated cross-checks verifying: 100% citation keys resolve to `references.bib` (zero residual unverified `[1]–[16]` errors!), zero undefined figure/table refs, and identical numbers across Abstract, Results prose, and `TAB####`.
4. Confirm zero identifiable patient info in any illustrative patient vignette figure (`OS §1.5`).

**Planning/review prompt:**

> Design the Q1 figure and table suite (`FIG####`/`TAB####`) and run an exhaustive numerical, citation, and claim consistency audit across `11_Writing/thesis/`. Flag every rounding mismatch, missing at-risk table, or unverified reference.

**Implementation prompt:**

> Generate all figures and tables programmatically from frozen CSVs into `10_Figures_Tables/rendered/`, log exact scripts and SHA-256 data hashes in `assets.csv`, and run citation/cross-reference integrity checks across `11_Writing/thesis/`. Never edit rendered plot values manually.

**Human-only actions and decisions:** Clinical advisor checks biological vignette visuals; supervisors verify table/claim accuracy.

**Version-control/artifact expectations:** Commit `assets.csv`, specs, generating scripts, aggregate asset CSVs, and rendered Q1 figures.

**Documentation updates:** `10_Figures_Tables/assets.csv`, `claims.csv`, `writing_registry.csv`.

**Verification checklist:**

- [ ] 100% of figures/tables generated via versioned scripts bound to `EVAL`/`STAT`/`XAI` hashes.
- [ ] Kaplan-Meier figures include 95% bands, log-rank $p$, and at-risk counts.
- [ ] Every citation verified against audited `references.bib`; zero corrupted `[1]–[16]` metadata.
- [ ] Abstract, body text, figures, and tables agree identically on sample sizes and metrics.

**Common mistakes:** Tweaking plot legend numbers manually; omitting "Number at Risk" below Kaplan-Meier curves; citing unverified PDF reference `[1]` (`Curtis` DOI + `DeepSurv` title!).

**Recovery procedure:** Regenerate erroneous figures/tables directly from source CSVs, fix `.bib` mismatches, and re-run consistency verification.

**Definition of Done:** Publication-grade programmatic visuals, consistent tables, and 100% verified citations integrated into the thesis draft. Universal DoD applies.

**Next step:** [STEP-042](#step-042)

---

<a id="step-042"></a>
## STEP-042 — Complete supervisor review, format verification, and pass `G15 / thesis`

**Objective:** Incorporate genuine feedback from `Dr. Md. Ali Hossain` and `Ms. Nazmun Nessa Moon`, verify full DIU CSE formatting & institutional compliance, inspect the compiled thesis PDF end-to-end, and pass `G15 / thesis`.

**Why this step exists:** Ensures the compiled thesis passes institutional formatting, CO/PO declarations (`RF03`), and supervisor scientific sign-off without blocking thesis defense on separate journal timelines (`OS §9.4`).

**Governing section references:** [OS §9.4](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-09); [OS §13](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-13).

**Prerequisites:** `STEP-041` complete; `G03`, `G12–G14` current PASS; DIU CSE formatting rules confirmed.

**Estimated difficulty and time (provisional):** Hard; 3–6 hours per revision round plus supervisor review turnaround.

**Parallelizable:** Formatting polish and appendix checks can run concurrently; final approval is serialized.

**Inputs:** `11_Writing/thesis/`, actual supervisor/co-supervisor review comments, DIU CSE thesis template/guidelines, `T24`.

**Expected outputs:** Revision response ledger (`11_Writing/reviews/thesis_review_response.md`, `T24`), final compiled thesis PDF + SHA-256 hash, completed DIU readiness checklist, and signed `G15 / thesis` PASS assessment (`01_Project_Management/reviews/G15_thesis_assessment_<date>.md`).

**Repository/file changes:** Update `11_Writing/thesis/`, `reviews/thesis_review_response.md`, `writing_registry.csv`, `gates.csv`, and `G15_thesis_assessment_<date>.md`.

**Execution procedure:**

1. Collect actual written/verbal comments from Supervisor and Co-Supervisor; log every item verbatim in `T24` `thesis_review_response.md` (remembering `Title Defense Evaluation Report.pdf` p. 10 was blank—zero invented comments!).
2. Execute requested text revisions or—if a supervisor asks for a substantive new experiment—re-enter `S11` cleanly under new `EXP####` / `EVAL####` IDs without overwriting frozen evidence.
3. Compile final thesis PDF, inspect every single page visually (margins, tables, figure DPI, TOC, page numbers, CO/PO declarations, `TRIPOD+AI` appendix, bibliography).
4. Record final thesis file SHA-256 and obtain supervisor authorization for `G15 / thesis` PASS.

**Planning/review prompt:**

> Audit the compiled thesis PDF and `thesis_review_response.md` against DIU CSE guidelines and `G15 / thesis` criteria. List any lingering `Evidence pending` markers, unresolved supervisor comments, or formatting defects.

**Implementation prompt:**

> Apply supervisor-approved edits, compile final submission PDF, compute its SHA-256 checksum, log all real review responses in `T24`, and draft `G15_thesis_assessment_<date>.md`. Do not mark `G15` PASS before supervisor sign-off.

**Human-only actions and decisions:** `Dr. Md. Ali Hossain` and `Ms. Nazmun Nessa Moon` sign off on thesis readiness (`G15 / thesis`).

**Version-control/artifact expectations:** Commit final thesis sources, `T24` response log, and `G15` assessment; store final compiled PDF with SHA-256 in approved artifact store.

**Documentation updates:** `thesis_review_response.md`, `writing_registry.csv`, `gates.csv`, `dashboard.md`.

**Verification checklist:**

- [ ] Every real supervisor/co-supervisor comment resolved and logged (`T24`).
- [ ] Zero `Evidence pending` / `Asset pending` placeholders remain.
- [ ] Full compiled PDF visually inspected page-by-page.
- [ ] `G15 / thesis` PASS signed independently of external Q1 journal schedule.

**Common mistakes:** Confusing a locally exported draft PDF with supervisor-approved submission readiness; sneaking unverified numbers into late edits after `STEP-041`.

**Recovery procedure:** Reopen affected chapters/experiments for any unresolved critique, recompile, re-inspect, and re-assess `G15 / thesis`.

**Definition of Done:** `G15 / thesis` PASS; supervisor-authorized final thesis PDF ready for institutional submission. Universal DoD applies.

**Next step:** [STEP-043](#step-043)

---

<a id="step-043"></a>
## STEP-043 — Submit the DIU CSE FYDP thesis and archive submission receipt

**Objective:** Complete official DIU CSE thesis submission using the `G15 / thesis`-approved file and preserve immutable submission artifacts and institutional confirmation (`T25`).

**Why this step exists:** Preparing a PDF is not equivalent to verified submission; preserving exact submitted hashes guarantees zero discrepancy during defense or archival (`STEP-045`).

**Governing section references:** [OS §9.4](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-09); [OS §10](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-10); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-042` complete (`G15 / thesis` PASS); DIU CSE portal/hardcopy submission instructions verified.

**Estimated difficulty and time (provisional):** Moderate; 1–3 hours plus institutional processing.

**Parallelizable:** Archive preparation (`STEP-045`) can inspect frozen files while awaiting submission receipt.

**Inputs:** Approved thesis PDF + SHA-256, signed institutional declarations/cover forms, DIU submission portal instructions.

**Expected outputs:** `11_Writing/thesis/submission.md` (`T25`), archived submission receipt/screenshot/confirmation email, and immutable copy of exact submitted PDF.

**Repository/file changes:** Create `11_Writing/thesis/submission.md`; store immutable submitted PDF + receipt in `11_Writing/thesis/submitted/` / artifact store; update `writing_registry.csv`.

**Execution procedure:**

1. Verify SHA-256 of the file queued for upload/printing matches `G15 / thesis` approved hash verbatim.
2. Submit through authorized DIU CSE FYDP channels (`Jahidul Islam`) with required supervisor signatures.
3. Capture and record actual submission timestamp, portal ID / physical receipt, and confirmation evidence in `submission.md`.
4. Lock submitted PDF read-only—any post-defense amendment receives a new minor revision tag without overwriting the defense copy.

**Planning/review prompt:**

> Prepare the final DIU CSE thesis submission checklist (`T25`), verifying SHA-256 identity against `G15 / thesis` and separating `ready` from `confirmed-submitted` status.

**Implementation prompt:**

> Record exact submitted file hashes, destination, timestamp, and institutional receipt evidence in `11_Writing/thesis/submission.md`. Never mark submitted without real receipt verification.

**Human-only actions and decisions:** `Jahidul Islam` executes actual submission and obtains institutional signatures/receipts.

**Version-control/artifact expectations:** Commit `submission.md` and receipt metadata; keep submitted PDF backed up in artifact/archive tier.

**Documentation updates:** `submission.md`, `writing_registry.csv`, `dashboard.md`.

**Verification checklist:**

- [ ] Submitted file SHA-256 matches `G15 / thesis` frozen PDF hash.
- [ ] Real institutional confirmation/receipt archived.
- [ ] Submitted snapshot locked immutable.

**Common mistakes:** Editing typography after uploading without recording a post-submission revision; claiming submission without retaining portal confirmation.

**Recovery procedure:** Resolve any portal formatting rejection, submit authorized corrected revision with new hash & receipt, and retain full audit trail.

**Definition of Done:** Verified DIU CSE FYDP thesis submission with preserved immutable PDF and receipt evidence. Universal DoD applies.

**Next step:** [STEP-044](#step-044)

---

<a id="step-044"></a>
## STEP-044 — Prepare Q1 journal manuscript, pass `G15 / paper`, and manage submission or approved disposition

**Objective:** Distill the frozen thesis evidence into a tightly focused Q1 journal manuscript + `TRIPOD+AI`/`PROBAST+AI` supplement, assess document-scoped `G15 / paper`, and either execute verified journal submission (including peer-review rebuttal governance) or record a formal supervisor-approved deferral disposition.

**Why this step exists:** Ensures true Q1 publication quality without improperly blocking graduation/project closure (`G16`) on external multi-month journal review cycles (`OS §9.4`).

**Governing section references:** [OS §9.2, §9.4](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-09); [OS §13](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-13); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-043` thesis evidence base; `UD17` target Q1 journal decision; `G12–G14` current PASS.

**Estimated difficulty and time (provisional):** Hard; 5–10 hours manuscript condensation/formatting plus external review timeline.

**Parallelizable:** Cover letter, `TRIPOD+AI` supplement, Graphical Abstract, and manuscript condensation can proceed concurrently before co-author sign-off.

**Inputs:** Frozen thesis evidence (`EVAL`, `STAT`, `XAI`, `FIG`, `TAB`), target journal author guidelines (`UD17`), `tripod_ai_checklist.md`, `probast_audit.md`.

**Expected outputs:** Q1 manuscript package under `11_Writing/paper/` (manuscript, cover letter, highlights, `TRIPOD+AI` supplement, Code/Data Availability statement), separate `G15 / paper` assessment (`01_Project_Management/reviews/G15_paper_assessment_<date>.md`), and either verified journal submission receipt (`T25`) + rebuttal tracker (`T24`) **or** signed deferral disposition (`DEC####`).

**Repository/file changes:** Populate `11_Writing/paper/`, update `writing_registry.csv`, `gates.csv` (distinct `AssessmentID` for `G15 / paper`), and `decisions.csv` if deferred.

**Execution procedure:**

1. Condense the thesis into crisp Q1 journal structure matching `UD17` venue limits: clear provenance disclosure of `15,054` vs. canonical METABRIC, rigorous leakage/censoring methodology, complete calibration + `Uno's C` + `IBS` + paired stats, XAI faithfulness/stability validation, and honest limitations.
2. Verify all journal declarations: Ethics waiver/exemption (`UD03`), Competing Interests, Author Contributions (`CRediT` taxonomy across `Jahidul Islam`, `Dr. Md. Ali Hossain`, `Ms. Nazmun Nessa Moon`), Data Availability (`cBioPortal`/`EGA`), and Code Availability (`GitHub`/`Zenodo`).
3. **If submitting now:** Assess `G15 / paper` separately from thesis (`STEP-042`), obtain co-author & supervisor sign-offs, submit via journal portal (e.g., Editorial Manager/ScholarOne), archive receipt (`T25`), and track peer-reviewer responses (`T24`)—routing any requested new ablations back through `S11` with new `EXP####`/`EVAL####` IDs!
4. **If formally deferred post-FYDP:** Record a signed supervisor disposition (`DEC####`) preserving the publication-ready draft package without fabricating a `G15 / paper` PASS.

**Planning/review prompt:**

> Audit `11_Writing/paper/` against target Q1 journal guidelines, `TRIPOD+AI`, `CRediT` authorship, Data/Code availability rules, and `G15 / paper` criteria. Ensure zero inflated novelty or missing negative benchmarks, or document a clean deferral disposition if deferred.

**Implementation prompt:**

> Assemble the Q1 manuscript package and supplements in `11_Writing/paper/`, run citation and asset cross-checks against `references.bib` and `assets.csv`, and log actual `G15 / paper` assessment + submission receipt (`T25`) or deferral decision (`DEC####`).

**Human-only actions and decisions:** `Jahidul Islam`, `Dr. Md. Ali Hossain`, and `Ms. Nazmun Nessa Moon` approve manuscript version, authorship `CRediT`, and submit or sign deferral disposition (`UD17`).

**Version-control/artifact expectations:** Version every submitted/revised manuscript PDF (`v1_submitted`, `R1_revised`) immutably alongside editorial receipts.

**Documentation updates:** `11_Writing/paper/`, `writing_registry.csv`, `gates.csv`, `decisions.csv`.

**Verification checklist:**

- [ ] Manuscript claims match frozen `EVAL`/`STAT`/`XAI` evidence 100% (no inflated novelty).
- [ ] `TRIPOD+AI`, `CRediT`, Ethics, and Code/Data Availability statements complete.
- [ ] Distinct `G15 / paper` PASS precedes any journal upload (or formal deferral recorded without fake PASS).
- [ ] Journal submission distinguished cleanly from acceptance; reviewer rebuttal workflow (`T24`) ready.

**Common mistakes:** Submitting the raw `15,054` row count claim without provenance reconciliation (instant desk reject!); conflating `Submitted` with `Published`; editing numbers inconsistently between thesis and paper.

**Recovery procedure:** Withdraw/correct pre-submission draft on detected inconsistency, align evidence tables, re-verify `G15 / paper`, and track revisions transparently.

**Definition of Done:** Either `G15 / paper` PASS + verified Q1 journal submission receipt, or formally ratified deferral preserving a complete publication-ready package. Universal DoD applies.

**Next step:** [STEP-045](#step-045)

---

<a id="step-045"></a>
## STEP-045 — Build immutable release archive (`ARCH####`) and verify restoration (`UD20`)

**Objective:** Assemble a complete, lawfully tiered, checksum-verified immutable release archive (`ARCH0001`) covering code, environment locks, configs, registries, frozen model weights/Breslow estimators, evaluation/XAI tables, submitted thesis/paper, and optional web deployment records—and **prove restoration in a clean test**.

**Why this step exists:** Projects frequently lose critical trained weights, `PP0001` fit states, or dataset provenance when Colab accounts expire or laptops change after defense.

**Governing section references:** [OS §8.3](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-08); [OS §10](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-10); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-043` thesis submission & `STEP-044` paper/disposition; `STEP-049` (`G17` or `UD21` non-adoption); `UD20`/`UD24` archival permissions resolved.

**Estimated difficulty and time (provisional):** Hard; 4–8 hours including restore verification.

**Parallelizable:** Public-safe bundle prep and restricted-tier manifest hashing can run separately prior to unified restore test.

**Inputs:** Full git repository tag, `environment/` locks, `DS`/`FEATREL`/`SPLIT`/`PP`/`REL` restricted artifacts, `MODEL`/`CKPT`, `EVAL`/`STAT`/`XAI`, `11_Writing/` final files & receipts, optional `DEPLOY####` records, `T26`, `UD20`.

**Expected outputs:** Immutable `15_Archive/archive_manifest.csv` (`ARCH0001`), git release tag (e.g. `v1.0.0-defense`), lawful public open-science bundle (`GitHub`/`Zenodo` excluding restricted patient data per `UD03`/`UD20`), restricted backup inventory, and verified restore-test report.

**Repository/file changes:** Populate `15_Archive/archive_manifest.csv` and `15_Archive/ARCH0001_restore_proof.md`; update `decisions.csv` (`UD20`).

**Execution procedure:**

1. Inventory every final artifact, exact version, SHA-256 hash, byte size, sensitivity tier (`Public` vs. `Restricted`), and license (`MIT`/`Apache-2.0` for original code under `UD20`, separate from METABRIC data terms!).
2. Separate lawful public artifacts (code, configs, `environment/` locks, aggregate metrics, `TRIPOD+AI` checklist, model card—plus weights only if `UD20`/`UD03` permit!) from restricted cohort data (`DS`, `REL`, patient-level predictions).
3. Tag the exact verified Git commit (`v1.0.0-defense`) and push to durable archive/Zenodo if approved.
4. **Restore Proof:** Perform an end-to-end restore from the archive into a fresh directory/container, verify all SHA-256 hashes match, and run a smoke inference check using the restored `MODEL` + `PP0001` on a synthetic fixture.

**Planning/review prompt:**

> Design `ARCH0001` release boundaries respecting dataset licensing (`UD03`), open-science code/weight licensing (`UD20`), and defense artifact retention. Define an exact restore-test protocol proving recoverability without trusting unverified backups.

**Implementation prompt:**

> Build `15_Archive/archive_manifest.csv` with SHA-256 checksums across all public and restricted tiers, tag the verified Git release, execute an actual restore + synthetic smoke test into a clean temporary location, and save `ARCH0001_restore_proof.md`. Never mirror restricted raw patient files to public hosts.

**Human-only actions and decisions:** Supervisors and researcher approve code license (`UD20`), public release boundaries, and retention owner.

**Version-control/artifact expectations:** Commit `archive_manifest.csv`, `ARCH0001_restore_proof.md`, `LICENSE` (if approved), and tag release cleanly.

**Documentation updates:** `15_Archive/archive_manifest.csv`, `ARCH0001_restore_proof.md`, `decisions.csv` (`UD20`).

**Verification checklist:**

- [ ] 100% of final artifacts inventoried with SHA-256 hashes and sensitivity tiers.
- [ ] Zero restricted patient tables leaked into public bundle/Zenodo.
- [ ] Actual restore + hash check + smoke inference verified in clean test directory.
- [ ] Thesis/paper receipts and optional `DEPLOY####` records included.

**Common mistakes:** Archiving only the final `.pdf` while losing `PP0001` scaler/imputer states or `DeepSurv` Breslow baseline hazards; linking expiring Google Drive URLs as permanent records.

**Recovery procedure:** Re-retrieve missing artifacts from verified local/cloud backups, rebuild `ARCH0002` preserving history, and repeat restore proof.

**Definition of Done:** Lawful, checksum-verified immutable archive (`ARCH0001`) with demonstrated clean-restore proof. Universal DoD applies.

**Next step:** [STEP-046](#step-046)

---

<a id="step-046"></a>
## STEP-046 — Perform final project-completion audit and pass `G16`

**Objective:** Verify that every approved research deliverable, quality gate (`G01–G15`, plus `G17` if `UD21` confirmed), submission/disposition record, and archive restore proof is current PASS, and declare formal FYDP project completion (`G16`).

**Why this step exists:** Prevents premature closure when an upstream change left a gate `STALE`, a `UD##` unresolved, or an archive unrestored.

**Governing section references:** [OS §1](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-01); [OS §9](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-09); [OS §13](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-13); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-045` verified `ARCH0001`; `G01–G15` current PASS (and `G17` PASS or `UD21` non-adoption `DEC`); thesis receipt & paper disposition verified.

**Estimated difficulty and time (provisional):** Moderate; 2–4 hours plus supervisor sign-off.

**Parallelizable:** Automated registry foreign-key/gate checks run automatically prior to final supervisor audit.

**Inputs:** `01_Project_Management/gates.csv`, `decisions.csv`, `risk_register.csv`, `15_Archive/archive_manifest.csv`, `submission.md` files, `OS §13.3` deliverables checklist.

**Expected outputs:** Final `01_Project_Management/reviews/project_completion_audit.md`, final `dashboard.md`, handover notes (for ongoing Q1 peer review if `STEP-044` is in review), and signed `G16` PASS assessment.

**Repository/file changes:** Create `01_Project_Management/reviews/project_completion_audit.md` and `G16_assessment_<date>.md`; update `gates.csv`, `dashboard.md`, and `archive_manifest.csv`.

**Execution procedure:**

1. Run automated foreign-key & traceability audit (`13_Automation/validate_registries.py`) across all 23 Appendix B CSVs—zero orphan IDs or `STALE`/`NOT ASSESSED` active gates allowed.
2. Verify every deliverable in `OS §13.3` against exact file paths, SHA-256 hashes, thesis receipt, paper submission/deferral, and `G17` status.
3. Confirm all `UD01–UD24` items are formally resolved (or cleanly handed over if paper peer-review continues post-defense).
4. Record `G16` PASS with supervisor and researcher signatures and freeze final dashboard.

**Planning/review prompt:**

> Audit the entire project against `OS §13.2–§13.3` deliverables and gate lineage (`G01–G17`). Report actual PASS/FAIL evidence per item honestly without hiding open peer-review tasks or missing receipts.

**Implementation prompt:**

> Run full registry foreign-key validation, compile `project_completion_audit.md`, update `dashboard.md` only after actual evidence verification, and generate `G16_assessment_<date>.md`.

**Human-only actions and decisions:** Supervisors (`Dr. Md. Ali Hossain`, `Ms. Nazmun Nessa Moon`) and `Jahidul Islam` sign final completion (`G16`) and handover.

**Version-control/artifact expectations:** Commit final completion audit, clean `gates.csv`, final `dashboard.md`, and bind to `ARCH0001` / maintenance patch tag.

**Documentation updates:** `project_completion_audit.md`, `gates.csv`, `dashboard.md`, `timeline.md`.

**Verification checklist:**

- [ ] Zero broken foreign keys across all Appendix B registries.
- [ ] `G01–G15` current PASS; `G17` PASS or ratified `UD21` non-adoption `DEC`.
- [ ] Thesis submission receipt, paper submission/deferral, and `ARCH0001` restore proof verified.
- [ ] `G16` PASS signed; no fabricated clinical validation or acceptance claims.

**Common mistakes:** Closing the project while `G15 / thesis` or `ARCH0001` restore remains unverified; leaving `G17` `NOT ASSESSED` when `UD21` requested a web demo.

**Recovery procedure:** Keep `G16` `FAIL`, return to the earliest incomplete step, resolve missing artifact/gate, and repeat `STEP-046`.

**Definition of Done:** `G16` PASS certifying complete, honest, Q1-grade scientific execution, documentation, submission, and archival. Universal DoD applies.

**Next step:** Complete for main research chain (verify [STEP-047](#step-047)–[STEP-049](#step-049) first if `UD21` confirmed an optional defense showcase).

---

<a id="step-047"></a>
## STEP-047 — [Optional `S16`] Scope optional interactive defense showcase, platform, and data policy (`UD21`–`UD24`)

**Objective:** Confirm whether an interactive web demonstration (`Streamlit`/`Gradio`/`FastAPI`) is required at the CSE499 defense (`UD21`); if confirmed, select hosting platform (`UD22`), lock zero-persistence privacy & synthetic/de-identified sample rules (`UD23`), and set post-defense lifetime (`UD24`). (If declined under `UD21`, record non-adoption `DEC` and skip `STEP-048–049`.)

**Why this step exists:** Separating optional presentation software (`S16`) from core scientific evaluation (`S11–S13`) guarantees examiners see the true `G11`-frozen best model—never a cherry-picked or uncalibrated demo variant.

**Governing section references:** [OS §8.2](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-08); [OS §10–§11](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-10); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-037` frozen `predict.py` entry point; `G11–G13` current PASS; `UD21` supervisor clarification.

**Estimated difficulty and time (provisional):** Moderate; 2–4 hours (or 30 minutes to record formal non-adoption `DEC`).

**Parallelizable:** Runs cleanly in parallel with thesis drafting (`STEP-039–041`).

**Inputs:** `freeze.md` best `MODEL####` + `EVAL####` headline metrics, `prototype_guide.md`, defense schedule, privacy constraints (`UD03`).

**Expected outputs:** Either ratified non-adoption `DEC` (`UD21 = Not Required`) **or** `16_Web_Demo/platform_decision.md`, `web_policy.md` (zero uploaded patient retention, curated sample manifest, research-only disclaimer), `hosted_model.md` (locked to `freeze.md` `MODEL####`), and resolved `UD21–UD24` `DEC`s.

**Repository/file changes:** Update `decisions.csv` (`UD21–UD24`); if adopted, create `16_Web_Demo/` with `README.md`, header-only `deployment_registry.csv`, `platform_decision.md`, `web_policy.md`, `hosted_model.md`, and `samples_manifest.csv`.

**Execution procedure:**

1. Confirm `UD21` with supervisors (`Dr. Md. Ali Hossain`, `Ms. Nazmun Nessa Moon`). If local CLI/notebook demonstration (`STEP-037`) suffices for defense, record formal non-adoption `DEC` and bypass `STEP-048–049`.
2. If hosted/interactive web showcase is adopted: bind `hosted_model.md` strictly to the `G11`-frozen `MODEL####`, `PP0001`, and `EVAL####` locked-test metrics (`C-index`, `Uno's C`, `IBS`, `AUC(t)`).
3. Compare hosting tiers (`Hugging Face Spaces`, `Streamlit Cloud`, `Render`, `DIU local showcase`, Docker container) for RAM, startup time, zero-sleep stability, HTTPS, and team credentials (`UD22`).
4. Lock `web_policy.md` (`UD23`): curated synthetic or anonymized sample vignettes only; if interactive sliders/CSV allowed, process strictly in ephemeral memory with zero server disk/log persistence and prominent **"RESEARCH PROTOTYPE ONLY — NOT FOR CLINICAL USE"** banner; record post-defense takedown/freeze plan (`UD24`).

**Planning/review prompt:**

> Confirm `UD21` defense showcase status; if adopted, specify `hosted_model.md` (strictly locked to `G11` `MODEL####`), hosting tradeoffs (`UD22`), zero-retention patient privacy policy (`UD23`), and post-defense lifetime (`UD24`).

**Implementation prompt:**

> Record `UD21` decision (`DEC####`). If non-adopted, stop `S16` cleanly; if adopted, initialize `16_Web_Demo/` records (`platform_decision.md`, `web_policy.md`, `hosted_model.md`, empty `deployment_registry.csv`). Never upload real METABRIC raw files onto public demo repos.

**Human-only actions and decisions:** Supervisors confirm `UD21` and approve privacy/sample policy (`UD23`) and post-defense plan (`UD24`).

**Version-control/artifact expectations:** Commit policy & manifest metadata; keep weights and secrets off public Git.

**Documentation updates:** `decisions.csv` (`UD21–UD24`), `16_Web_Demo/` files, `dashboard.md`.

**Verification checklist:**

- [ ] `UD21` explicitly confirmed (`Adopted` or `Not Required` `DEC` recorded).
- [ ] (If adopted) `hosted_model.md` traces directly to `G11` `freeze.md` and `G12` `EVAL####`.
- [ ] (If adopted) Zero raw patient retention and approved synthetic/curated sample disclosures verified.

**Common mistakes:** Hosting an unverified model tweaked for visual appeal; letting an interactive app accept and log sensitive clinical CSVs without `UD23` clearance.

**Recovery procedure:** Replace unauthorized sample inputs or divergent model weights immediately before `STEP-048`.

**Definition of Done:** Clear `UD21` path locked (`Not Required` disposition or approved `16_Web_Demo/` scope/platform/policy ready to build). Universal DoD applies.

**Next step:** [STEP-048](#step-048) (if `UD21` adopted) or [STEP-045](#step-045) (if declined)

---

<a id="step-048"></a>
## STEP-048 — [Optional `S16`] Build thin web showcase over `STEP-037` and verify numerical parity

**Objective:** Implement a thin interactive front end (`web/`) calling `src/relapse_net/predict.py` (`STEP-037`) unchanged, enforce startup SHA-256 weight verification, display survival curves + SHAP waterfall + cross-modal attention maps + `EVAL####` metrics, and verify exact numerical parity.

**Why this step exists:** Re-implementing scaling, categorical encoding, or Breslow curves inside UI code subtly drifts predictions away from the evaluated thesis model.

**Governing section references:** [OS §8.1–§8.2](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-08); [OS §2](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-02); [Appendix A](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#appendix-a).

**Prerequisites:** `STEP-047` `UD21–UD24` approved; `STEP-037` `predict.py` tested.

**Estimated difficulty and time (provisional):** Moderate; 6–12 hours across UI, Dockerfile/run script, and parity tests.

**Parallelizable:** UI styling and "About This Model / Methodology" panels can develop alongside containerization before parity testing.

**Inputs:** `STEP-037` inference API, `hosted_model.md`, `web_policy.md`, `EVAL####` headline metrics, approved synthetic/curated sample profiles.

**Expected outputs:** Minimal `web/` application + container definition (`Dockerfile`), startup hash check, interactive survival trajectory + SHAP/attention plots + disclaimer + "About this Model" metrics page, `16_Web_Demo/parity_checks/PARITY_<date>.md`, and `12_Documentation/web_demo_guide.md`.

**Repository/file changes:** Create `web/` (`app.py`, `Dockerfile`, `tests/test_web_parity.py`), `16_Web_Demo/parity_checks/PARITY_<date>.md`, and `12_Documentation/web_demo_guide.md`.

**Execution procedure:**

1. Build thin `web/` interface (`Streamlit`/`Gradio`/`FastAPI`) calling `src/relapse_net/predict.py` directly—zero duplicated preprocessing, thresholds, or Breslow code.
2. Verify `MODEL`, `PP0001`, `FEATREL`, and SHAP background SHA-256 checksums on app boot; abort cleanly on mismatch.
3. Render patient predicted survival curve $\hat{S}(t \mid x)$, risk tier, imputed missingness list, SHAP waterfall + cross-modal attention weights, persistent non-clinical disclaimer, and an "About This Model" tab reproducing exact `EVAL####` `C-index`, `Uno's C`, `IBS`, `AUC(t)`, and limitations.
4. Execute `tests/test_web_parity.py` inside the container verifying $\le 10^{-6}$ parity between `web/` API outputs and `STEP-037` CLI outputs across curated samples, plus error/edge-case tests (invalid input, extreme missingness, scrubbed logs).

**Planning/review prompt:**

> Design `web/` as a strictly thin presentation layer over `STEP-037`, specifying startup hash checks, survival + SHAP/attention views, "About this Model" metrics sourcing, memory-only input rules, and parity testing tolerance.

**Implementation prompt:**

> Implement `web/` app, `Dockerfile`, and `tests/test_web_parity.py` invoking `src/relapse_net/predict.py` unchanged. Run parity and local container tests on curated synthetic/sample cases only and record `PARITY_<date>.md`.

**Human-only actions and decisions:** Supervisors and clinical advisor inspect UI labels, disclaimer visibility, and "About this Model" wording.

**Version-control/artifact expectations:** Commit `web/` source, `Dockerfile`, parity test, and `PARITY_<date>.md`; keep weights & tokens outside Git.

**Documentation updates:** `web_demo_guide.md`, `PARITY_<date>.md`, `risk_register.csv`.

**Verification checklist:**

- [ ] App fails startup if `MODEL`/`PP0001` checksum mismatches `freeze.md`.
- [ ] Numerical parity ($\le 10^{-6}$) verified between `web/` UI outputs and `STEP-037` CLI.
- [ ] Zero disk retention of uploaded inputs; logs scrubbed of patient values.
- [ ] Persistent research-only disclaimer and `EVAL####` metrics clearly displayed.

**Common mistakes:** Hardcoding rounded fake C-index numbers on the About page; copying `StandardScaler` numbers manually into `app.py`; allowing users to upload unvalidated raw files that persist in temp directories.

**Recovery procedure:** Strip any duplicated inference math from `web/`, route 100% through `STEP-037`, re-run parity tests, and update `PARITY_<date>.md`.

**Definition of Done:** Containerized web showcase matches `STEP-037` identically, passes parity/privacy checks, and runs cleanly locally as future offline fallback. Universal DoD applies.

**Next step:** [STEP-049](#step-049)

---

<a id="step-049"></a>
## STEP-049 — [Optional `S16`] Deploy defense showcase, verify live parity, rehearse fallback, and pass `G17`

**Objective:** Deploy the containerized web showcase (`DEPLOY0001`), verify external HTTPS parity & smoke tests, test offline fallback + runbook (`T30`), rehearse defense presentation with supervisors, and pass `G17`.

**Why this step exists:** Defense rooms often suffer venue Wi-Fi dropouts, cold-start timeouts, or host memory limits; rehearsed parity checks and an instant offline fallback ensure zero disruption during FYDP defense.

**Governing section references:** [OS §8.2](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-08); [OS §10](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-10); [OS §13](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md#os-13).

**Prerequisites:** `STEP-048` parity verified; `G14` PASS for hosted model lineage; `UD22–UD24` approved.

**Estimated difficulty and time (provisional):** Moderate; 4–6 hours deployment + rehearsal.

**Parallelizable:** Preparing `demo_runbook.md` (`T30`) and fallback recording can run alongside live host verification.

**Inputs:** Tested `web/` container, `DEPLOY` target host (`UD22`), `web_policy.md`, curated sample IDs, defense date/room details.

**Expected outputs:** Live HTTPS showcase (or authorized local defense host), `16_Web_Demo/DEPLOY0001.md` + `deployment_registry.csv` row, live parity & HTTPS smoke check logs, tested offline local fallback + backup screen recording, `demo_runbook.md` (`T30`), and signed `G17` PASS assessment.

**Repository/file changes:** Create `16_Web_Demo/DEPLOY0001.md`, `smoke_checks/`, `demo_runbook.md`, and `01_Project_Management/reviews/G17_assessment_<date>.md`; update `deployment_registry.csv` and `gates.csv`.

**Execution procedure:**

1. Deploy `web/` container (`DEPLOY0001`) using platform secrets store; confirm startup SHA-256 verification succeeds on live host.
2. Run live external-network HTTPS smoke & parity checks (curated sample cases, extreme missingness, malformed input rejection, cold-start memory check).
3. Test full offline fallback (running identical Docker container / `STEP-037` locally with Wi-Fi disabled!) plus save short defense-backup screen recording and screenshots (`FIG` IDs if embedded in thesis).
4. Write `T30` `demo_runbook.md` and rehearse live demo + talking points (`G11` validation selection, `Uno's C`/`IBS` results, XAI biological alignment, research-only limitations) with supervisors; sign `G17`, execute post-defense `UD24` lifetime decision, and pass `DEPLOY0001` to `STEP-045`.

**Planning/review prompt:**

> Plan live deployment checks (`DEPLOY0001`), external HTTPS smoke tests, zero-internet offline fallback testing, `T30` defense runbook, and `G17` gate criteria. Identify venue network risks and cold-start mitigations.

**Implementation prompt:**

> Record `16_Web_Demo/DEPLOY0001.md`, `deployment_registry.csv`, live smoke/parity check logs, and `demo_runbook.md` (`T30`). Never modify model thresholds or weights on the host, and leave `G17` unpassed until supervisor rehearsal sign-off.

**Human-only actions and decisions:** Deployment owner deploys via team-owned credentials; presenter verifies offline fallback on defense laptop; supervisors attend rehearsal, sign `G17`, and enforce post-defense `UD24` action.

**Version-control/artifact expectations:** Commit `DEPLOY0001.md`, `deployment_registry.csv`, smoke logs, and `demo_runbook.md`; never commit tokens/passwords.

**Documentation updates:** `deployment_registry.csv`, `demo_runbook.md`, `dashboard.md`, `gates.csv`.

**Verification checklist:**

- [ ] Live host serves exact SHA-256-verified `G11` `MODEL####` (`MODEL ID` matches `freeze.md`).
- [ ] Live parity & external HTTPS smoke tests pass under `UD23` zero-retention privacy rules.
- [ ] Offline fallback container tested with Wi-Fi off; backup recording/screenshots stored.
- [ ] `T30` runbook rehearsed with supervisor; `G17` PASS signed.

**Common mistakes:** Updating weights on the server the night before defense without parity checks; relying on a sleeping free tier during examiner Q&A; presenting demo response time as scientific model speed.

**Recovery procedure:** Switch smoothly to tested offline fallback during defense if venue network drops; log incident, deploy any post-defense fix under `DEPLOY0002`, and re-verify `G17`.

**Definition of Done:** `G17` PASS with hash-verified live showcase, parity evidence, rehearsed `T30` script, and tested offline fallback. Universal DoD applies.

**Next step:** Present at CSE499 defense; then complete [STEP-045](#step-045) (archive `DEPLOY0001`) and [STEP-046](#step-046) (`G16`).

---

<a id="roadmap-self-review"></a>
# Final review — roadmap validation record

## Coverage, source fidelity, and Q1 scientific integrity

This execution blueprint operationalizes the approved CSE499 research title (*"A Multi Modal Deep Learning Approach for Predicting Cancer Relapse: Integrating Heterogenous Clinical and Molecular features"*) across all 16 stages and 49 steps while maintaining full transparency across both supplied Title Phase PDFs:

- **Inter-PDF Reconciliations Preserved:** Documents and sequences resolution of the `15,054` vs. canonical METABRIC (`~1,980–2,509`) sample-count discrepancy (`RF05`, `UD02`), the Proposal binary (`Relapse Free Status`) vs. Report survival (`DeepSurv`/`DeepHit`, right-censoring) reconciliation (`RF07`, `RF12`, `UD05`), the `TensorFlow/Keras` vs. `PyTorch` survival/XAI stack choice (`RF08`, `UD10`), the `[1]–[16]` bibliographic mismatches (`RF21`, `UD19`), and the blank p. 10 Supervisor Feedback sheet (`RF22`, `UD01`).
- **Q1 Anti-Leakage Architecture:** Separates pre-split deterministic schema cleaning (`STEP-016`) from connected-component patient/duplicate grouped splitting (`STEP-020` / `G07`), followed strictly by training-only imputation, scaling, vocabularies, and baseline hazard estimation (`STEP-021` / `G08`), with an automated `Target & Outcome Leakage Firewall` (`STEP-014` / `G05`) blocking survival times and outcome proxies from predictors.
- **Fair Ablations & Competing Risks:** Evaluates Tier 1–5 baselines (`Cox-PH`, `RSF`, `XGBoost-Cox`, censoring-honest `LR/RF/SVM/XGBoost`, unimodal DL, `Early-Concat`, `Late-Fusion`, and proposed `Dual-Branch Cross-Attention + Gated Fusion`) under matched validation tuning budgets and $K \ge 5$ random seeds (`STEP-030`), reporting `Harrell's C`, `Uno's IPCW C`, `IBS`, `Brier(t)`, `AUC(t)`, calibration slope/`D-cal`, KM strata `HR`, paired Holm-Bonferroni tests, and competing-risks sensitivity (`DeepHit`).
- **Quantitative XAI & Clinical Reporting:** Goes far beyond decorative SHAP summary plots by enforcing `Train`-only SHAP backgrounds, cross-seed rank stability ($\rho$, Top-$k$ Jaccard), perturbation faithfulness masking tests, attention-entropy collapse checks, modality-dominance measurements (`RQ2`), clinical-biological pathway alignment (`RQ3`), `PROBAST+AI` bias review (`STEP-036` / `G13`), and full `TRIPOD+AI` compliance (`STEP-038` / `G14`).
- **Thesis-Paper Separation & Optional Showcase:** Protects CSE499 graduation (`G15 / thesis` at `STEP-042`) from external Q1 journal review delays (`G15 / paper` at `STEP-044`), while isolating optional interactive defense UI work cleanly into `S16` (`STEP-047–049` / `G17` if confirmed under `UD21`).

## Canonical cross-reference checklist

| Validation item | Verification result for planning documents |
|---|---|
| Exact approved titles & identities | Preserved verbatim from both PDFs (`Jahidul Islam`, `232-15-258`, `Dr. Md. Ali Hossain`, `Ms. Nazmun Nessa Moon`, `16.08.2026`) |
| Stages, steps, and 20-field completeness | `S01–S16` aligned to `STEP-001–049`; every step contains all 20 labeled operational fields |
| Gates (`G01–G17`) & Decisions (`UD01–UD24`) | Canonical definitions aligned identically across OS and Blueprint; zero premature `PASS` flags |
| Registries (`Appendix B`) & Templates (`T01–T30`) | 23 unique CSV schemas and 30 templates linked deterministically without competing ledgers |
| Zero topic contamination | Zero leftover unrelated imaging/object-detection concepts; 100% tailored to tabular breast cancer relapse survival & XAI |
| Initial execution state | **All steps `NOT STARTED`; all gates `G01–G17` `NOT ASSESSED`; zero fabricated data counts, citations, or metrics** |

**Start execution:** [STEP-001](#step-001). **Policy authority:** [CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md](./CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md).

*End of Cancer Relapse Project Execution Blueprint — v1.0.0; 49 focused step types across 16 research stages.*
