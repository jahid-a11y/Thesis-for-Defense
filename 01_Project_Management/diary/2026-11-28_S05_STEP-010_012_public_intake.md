# Session Diary — `STEP-010`–`STEP-012` Public Cohort Selection & Acquisition (`2026-11-28`)

- **TemplateID:** `T03` (`v1.0.0`)
- **Date:** `2026-11-28`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Stage / Gate:** `S05` (`STEP-010–012` Complete -> Next: `S06 / STEP-013` Forensic Provenance & Dedup Audit -> `G04`)
- **Governing Artifacts:** [candidates.csv](../../03_Datasets/candidates.csv) | [datasets.csv](../../03_Datasets/datasets.csv) | [candidate_comparison.md](../../03_Datasets/reports/candidate_comparison.md) | [public_cohort_terms.md](../../03_Datasets/licenses/public_cohort_terms.md) | [access_decision.md](../../03_Datasets/reports/access_decision.md) | [DEC0002.md](../decision_log/DEC0002.md) | [acquire_datasets.py](../../13_Automation/acquire_datasets.py)

---

## Summary of Work Executed (`STEP-010–012`)

1. **`STEP-010` (`UD02` Source Discovery & User Directive):** Excluded Proposal `15,054`-row CSV (`CAND0001`) per user instruction (`2026-11-28`); shortlisted & compared canonical cohorts directly audited in `P0001–P0034` (`CAND0002–CAND0004`) confirming `Regime A (D_mol >> D_clin)` tabular multi-omics scope (`RF20`).
2. **`STEP-011` (`UD03` License & Access Audit):** Documented `ODbL v1.0` (`brca_metabric`), `Broad GDAC TCGA` (`brca_tcga_pan_can_atlas_2018`), and `NCBI GEO` (`GSE96058`) terms; preserved `UD03` DIU secondary-analysis waiver confirmation as honestly pending human sign-off prior to `G04`.
3. **`STEP-012` (Read-Only Checksum-Locked Acquisition):** Executed `13_Automation/acquire_datasets.py` (with HTTP `Range` resume) storing raw files read-only inside gitignored `03_Datasets/raw/`:
   - **`DS0001` (`brca_metabric`, `390.90 MB`):** `2,509` patient/sample rows, `20,603 × 1,982` mRNA z-scores, `22,544 × 2,175` CNA (`DS0001_files.csv` SHA-256 `C609D17EE865...`).
   - **`DS0002` (`brca_tcga_pan_can_atlas_2018`, `218.16 MB`):** `1,084` patient/sample rows, `20,471 × 1,084` RSEM z-scores, `25,128 × 1,072` CNA (`DS0002_files.csv` SHA-256 `AF70F95FF0A3...`).
   - **`DS0003` (`SCAN-B GSE96058`, `564.48 MB`):** `3,069` series-matrix cols + `30,865 × 3,410` transformed RNA-seq cols (`incl. 136 replicates`) (`DS0003_files.csv` SHA-256 `E3974BBFE0AC...`).

## Next Step (`STEP-013` -> Gate `G04`)
- Audit patient/sample intersections, `GSE96058` technical replicates (`3,409 vs 3,273 vs 3,069`), follow-up/RFS completeness, missingness profiles, publish `T08` Dataset Cards, and close `UD02`/`UD03` for `G04 PASS`.
