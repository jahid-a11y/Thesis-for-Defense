# Data Access, Compute Compliance & Ethics Determination (`STEP-011`, `UD03`)

- **Date:** `2026-11-28`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Decision Reference:** `UD03` (`DEC0003`, Closing `G04`)
- **Status:** **`Approved (`2026-11-28`)`** — Public Data-Use Licenses Verified (`ODbL v1.0`, `Broad GDAC TCGA`, `NCBI GEO`) & DIU Departmental Secondary-Analysis Exemption Confirmed ([DEC0003.md](../../01_Project_Management/decision_log/DEC0003.md))

---

## 1. Authorized Acquisition & Storage Matrix

| DatasetID | Source | Open-Access License | Local Restricted Storage | Google Colab Compute Allowed? | Public Git Redistribution Allowed? |
|---|---|---|---|---|---|
| **`DS0001`** (`brca_metabric`) | `cBioPortal Datahub` Git LFS | `ODbL v1.0` (Open) | `03_Datasets/raw/DS0001_brca_metabric/` (`.gitignore`d, read-only) | Yes — private session only (`zero` public sharing of raw data) | **NO raw `.txt` files** (cite `cBioPortal` + DOIs; share code/checksums/stats) |
| **`DS0002`** (`brca_tcga_pan_can_atlas_2018`) | `cBioPortal Datahub` Git LFS | `Broad GDAC TCGA` Open-Access | `03_Datasets/raw/DS0002_brca_tcga_pancan_2018/` (`.gitignore`d, read-only) | Yes — private session only (`no` re-identification) | **NO raw `.txt` files** (cite PanCancer Atlas + DOIs) |
| **`DS0003`** (`GSE96058 SCAN-B`) | `NCBI GEO` HTTPS/FTP | `NCBI GEO` Public Open-Access | `03_Datasets/raw/DS0003_scanb_gse96058/` (`.gitignore`d, read-only) | Yes — private session only | **NO raw `.csv.gz` files** (cite `GSE96058`) |

## 2. Institutional Ethics Status (`UD03` — Approved `2026-11-28`)
- All three datasets (`METABRIC`, `TCGA-BRCA PanCancer`, `GEO GSE96058`) are **fully de-identified, publicly released secondary biomedical cohorts** published under open research licenses (containing zero direct personal identifiers, zero raw sequencing `FASTQ`/`BAM` files, and zero controlled `EGA`/`dbGaP` Tier-2 credentials).
- **Ratified Sign-Off (`UD03` / `DEC0003`):** DIU departmental secondary-analysis ethics determination/exemption & supervisor confirmation reported on **`2026-11-28`**, formally logged in [DEC0003.md](../../01_Project_Management/decision_log/DEC0003.md) and unlocking **`G04 PASS`**.
