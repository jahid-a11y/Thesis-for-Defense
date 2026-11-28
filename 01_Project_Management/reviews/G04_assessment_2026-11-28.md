# G04 Assessment — Public Dataset Provenance, Deduplication & Licensing (`STEP-013`)

- **TemplateID:** `T21` (`v1.0.0`)
- **AssessmentID:** `ASSESS0004`
- **GateID:** `G04`
- **Entity Versions Assessed:** `DS0001-v1.0.0`, `DS0002-v1.0.0`, `DS0003-v1.0.0`, `datasets-v1.0.0`, `DEC0002` (`UD02`), `DEC0003` (`UD03`)
- **Outcome:** **`PASS`**
- **Assessor / Approval Date:** Jahidul Islam (`232-15-258`) / `2026-11-28`
- **Human Approvers:** Jahidul Islam (`232-15-258`); Supervisor (`Dr. Md. Ali Hossain`), Co-Supervisor (`Ms. Nazmun Nessa Moon`) & DIU secondary-analysis waiver approval reported (`2026-11-28`)
- **Prerequisite Gates:** `G01` (`PASS`, `ASSESS0001`), `G02` (`PASS`, `ASSESS0002`), `G03` (`PASS`, `ASSESS0003`)

---

## 1. Authoritative Evidence Paths & Exact SHA-256 Checksums (`2026-11-28`)

| Artifact | Scope / Contents | Exact SHA-256 Checksum |
|---|---|---|
| `03_Datasets/candidates.csv` | `CAND0001–CAND0006` candidate triage (`CAND0001` excluded, `CAND0002–0004` `Approved_G04_PASS`) | `014D641F40CD0B78E5387316E908D7FAA8E04BA18EA68465C544D4DBC52A4375` |
| `03_Datasets/reports/candidate_comparison.md` | Literature dataset trade-off analysis (`P0001–P0034`) | `3CBE47F478FADCAB6719D9EE67CFFB265ECF8FE2DFB4B9F0999FF21C9EDDEA7D` |
| `03_Datasets/licenses/public_cohort_terms.md` | `ODbL v1.0`, `Broad GDAC TCGA`, `NCBI GEO` open-access terms | `2F1F1917A5C9080F85A006F90ADD6D373F719DD31F695014E2B64BA3AC5BB3CC` |
| `03_Datasets/reports/access_decision.md` | Compute boundary (`Colab` private only, `.gitignore`) & approved `UD03` DIU waiver | `11A6128F883E1FA4BE7BDE477BD995CFA1DA98048FD831EE4309605C7A4926BA` |
| `03_Datasets/datasets.csv` | Registered `DS0001–DS0003` hashes, patient counts & card paths (`Verified_G04_PASS`) | `C1B85697A432F8BCEC647F2A51C0527E316B9239A105E9CAE997513816DBE974` |
| `03_Datasets/manifests/DS0001_files.csv` | `DS0001` read-only raw file lock (`409,888,378 B`, `6` files) | `C609D17EE8655394765D82F209C090653A988F9ED88D76A9FCC5A137383E1E4C` |
| `03_Datasets/manifests/DS0002_files.csv` | `DS0002` read-only raw file lock (`228,762,474 B`, `6` files) | `AF70F95FF0A3E1FC6A2E11B7E51EBF6F5CCE72326E1BB215DCC90A5C91C78272` |
| `03_Datasets/manifests/DS0003_files.csv` | `DS0003` read-only raw file lock (`591,937,237 B`, `3` files incl. `GPL18573`) | `7EBFF94AD7850BF7AFBF06322A30F9C374273F79D29C0E485B056AA564545C2B` |
| `03_Datasets/reports/DS0001_card.md` | `T08` card (`METABRIC`: `2,509` raw / `1,975` `RFS>0∩mRNA∩CNA`, `432` competing deaths) | `67CDCC83A34C6EC2382E9F6E31EDC4BD66420825723A103EDFE65D033DC493B3` |
| `03_Datasets/reports/DS0002_card.md` | `T08` card (`TCGA-BRCA`: `1,084` raw / `1,053` `PFS>0∩mRNA∩CNA`, clinical schema gaps) | `69E127AF14C81E32DD4228C43F4218B13FC037876A92F06676A6FC1DE87D3465` |
| `03_Datasets/reports/DS0003_card.md` | `T08` card (`SCAN-B`: `3,409` raw -> `3,273` unique + `136 *repl`, `OS`+`RNA-seq` only) | `94A6DAEC7F26128FC8604AB5106CE8E3E89F01F74C57CD5EFA13799EC69697C4` |
| `03_Datasets/reports/cohort_fit_and_eda_summary.md` | Thesis-plan alignment, clinical/gene overlaps & `STEP-014–020` hand-off | `BD694F8CF2803A9B1EECF7F9A15FFACEEE9E9060B39E00BA910EADFD7BB909AD` |
| `03_Datasets/reports/step013_eda_metrics.json` | Machine-readable unsupervised EDA audit JSON (`1,400` lines) | `7539AD2E75A6170016A2FF64FC362F29898986F79D3F6B342229FB681A840C47` |
| `01_Project_Management/decision_log/DEC0002.md` | `UD02` approved (`Proposal 15,054/34` -> canonical `DS0001–DS0003` + `Regime A`) | `13C9FC1739BE88DF5FCC7AF57948A1B4292ED95E5CF7C4ABB04FD48026E39866` |
| `01_Project_Management/decision_log/DEC0003.md` | `UD03` approved (public licenses + privacy boundary + DIU secondary waiver) | `49153CF8D6441DD9383DB3F0FA1FDCD122B468AD62E9C9E58C11FB132EC9C5B7` |
| `01_Project_Management/decisions.csv` | `UD01–UD24` registry (`DEC0002` & `DEC0003` `Approved` `2026-11-28`) | `ED64F9532A40FD31BFD27070DF64432A9E124A09B677FA074581279E67C7FA01` |

*(Restricted `.gitignore`d patient-linkage manifests kept strictly local and never committed: `DS0001_patients.csv` [`2,509` rows], `DS0002_patients.csv` [`1,084`], `DS0003_patients.csv` [`3,409`].)*

---

## 2. Mandatory `G04` Criteria Verification Table (`OS §13.2`, `Blueprint STEP-013`)

| Mandatory Criterion | Evidence & Verification Status | Outcome | Corrective Action |
|---|---|---|---|
| **C1. Immutable Raw Acquisition & Privacy Boundary** | `DS0001–0003` (`1,230,588,089 B`) locked read-only (`0o444`) inside `.gitignore`d `03_Datasets/raw/`; `0` raw files, `0` `*patients*` CSVs, `0` PDFs tracked by Git; `0` WSI/FASTQ/BAM (`RF20`) | **PASS** | None |
| **C2. Forensic Deduplication & Patient Linkage Reconciliation** | `DS0001`: `2,509` unique IDs (`1,975` `RFS>0∩mRNA∩CNA`; `5` sparse non-ID identical rows all lack `RFS` & `mRNA`). `DS0002`: `1,084` unique IDs (`1,053` `PFS>0∩omics`, `0` dups). `DS0003`: `3,409` series rows (`3,069 GPL11154 + 340 GPL18573`) reconciled to **`3,273` unique patients + `136 *repl`** (`136/136` share identical OS & baseline clinical values) | **PASS** | None |
| **C3. Unsupervised Quality, Missingness & Plan-Fit Audit (`T08`)** | `T08` cards + `cohort_fit_and_eda_summary.md` verify zero outcome-driven filtering while flagging: `432` competing non-relapse deaths (`DS0001`), `"Positve"` typo & `529` WES-only block (`DS0001`), `100%` missing `GRADE` / `25.1` mo median `PFS` / `38,010.11` mRNA max / `12` Male & `19` Stage IV (`DS0002`), `OS`-only & `0` CNA (`DS0003`), plus `18,725`/`18,505`/`17,908` `mRNA` & `21,996` `CNA` cross-cohort overlaps | **PASS** | None |
| **C4. Public Licensing & Registry Integrity (`validate_registries.py`)** | `public_cohort_terms.md` verifies `ODbL v1.0`, `Broad GDAC TCGA`, and `NCBI GEO` open terms; `datasets.csv` matches updated manifest hashes; unit tests & registry checks clean | **PASS** | None |
| **C5. Human Sign-Off on `UD02` & `UD03`** | Supervisor confirmation (`Dr. Md. Ali Hossain`, `Ms. Nazmun Nessa Moon`) replacing Proposal `15,054/34` with `DS0001–DS0003` (**`UD02` / `DEC0002`**) AND institutional DIU secondary-analysis waiver confirmation (**`UD03` / `DEC0003`**) reported on `2026-11-28` | **PASS** | None |

---

## 3. Overall Outcome

- **Outcome:** **`PASS`** (`2026-11-28` — Supervisor, Co-Supervisor & DIU `UD02`/`UD03` approval reported by researcher `Jahidul Islam`)
- **Invalidated Downstream Work:** None. **`G04 PASS`** formally closes Stages `S05–S06` (`STEP-010–013`) and unblocks Stage `S07` ([STEP-014](./../../CANCER_RELAPSE_PROJECT_EXECUTION_BLUEPRINT.md#step-014): Define clinical-molecular ontology and enforce Target & Outcome Leakage Firewall under `UD04`).
