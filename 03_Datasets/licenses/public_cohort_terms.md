# Public Dataset License & Data Use Terms (`STEP-011`)

- **Date:** `2026-11-28`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Stage / Gate:** `S05` (`STEP-011` -> `UD03`)

---

## 1. Source License Verification Summary (`Direct From Official Repository Headers`)

1. **`DS0001` — `cBioPortal METABRIC` (`brca_metabric`):**
   - **License (`LICENSE` retrieved `2026-11-28`):** **ODC Open Database License (`ODbL v1.0`)** (`http://opendatacommons.org/licenses/odbl/1.0/`).
   - **Required Citations:** Curtis et al. (2012) *Nature* `486:346–352` (`10.1038/nature10983`); Pereira et al. (2016) *Nature Communications* `7:11479` (`10.1038/ncomms11479`); Cerami et al. (2012) / Gao et al. (2013) *cBioPortal*.
   - **Permitted Use & Constraints:** Open secondary research analysis permitted; raw datasets stay gitignored locally (`OS §10`), zero clinical re-identification attempts permitted, derived publications must attribute ODbL + primary publications.
2. **`DS0002` — `cBioPortal TCGA-BRCA PanCancer Atlas 2018` (`brca_tcga_pan_can_atlas_2018`):**
   - **License (`LICENSE` retrieved `2026-11-28`):** **Broad Institute GDAC TCGA Analysis Pipeline License** / NIH TCGA Open-Access Clinical & Level-3 Processed Tables.
   - **Required Citations:** Cancer Genome Atlas Research Network / Hoadley et al. (2018) *Cell* & Liu et al. (2018) *Cell* (`PanCancer Clinical Data Resource`).
   - **Permitted Use & Constraints:** Unrestricted open-access secondary bioinformatics analysis on de-identified processed tables (`Tier 1 open cBioPortal`); raw matrices excluded from public Git (`03_Datasets/raw/`); model weights / aggregate metrics safe if zero sample rows leak.
3. **`DS0003` — `SCAN-B` (`NCBI GEO GSE96058`):**
   - **Access & Policy:** Public open-access NCBI Gene Expression Omnibus (`GEO` FTP); de-identified summary RNA-seq + clinical metadata (`no controlled dbGaP/EGA login required`).
   - **Required Citations:** Brueffer et al. (2018) *JCO Precis. Oncol.* & Saal et al. / Vallon-Christersson et al. (`SCAN-B Consortium`).
   - **Permitted Use & Constraints:** Secondary prognostic & calibration research permitted with attribution; raw compressed series/expression files stored locally in gitignored `03_Datasets/raw/`.
