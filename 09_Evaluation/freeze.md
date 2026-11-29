# STEP-031 Pre-Test Cryptographic Freeze (`G11` Lock Record)

- **Freeze ID:** `G11_FREEZE_REL0001_v1`
- **Freeze Date:** `2026-11-29` (strictly prior to `STEP-032` `Sealed Test` access)
- **Zero Test Access Verified:** `true` (`REL0001/test_*.npz` inspected strictly via raw SHA-256 byte digest & OS file metadata only)
- **Selected Primary Proposed Winner:** **`MODEL0013`** (`EXP0010:primary` `MC0013 CrossAttnGate_DeepSurv`, `CKPT0041–CKPT0045`, Val 5-Seed Ensemble `Uno C = 0.6943`, `IBS = 0.1729`)
- **Pre-Registered 7 Holm-Bonferroni Comparators:** `MODEL0001`, `MODEL0002`, `MODEL0003`, `MODEL0004`, `MODEL0005`, `MODEL0009`, `MODEL0011` (`+ MODEL0006–0008, 0010, 0012, 0014–0019` & `EXP0005 LR/RF/SVM/XGB`)
- **Machine-Verified Hash Manifest:** [freeze.json](./freeze.json) (`SHA-256: B4DF02DCEB950BD860D58ACA163D18FD7FF03509E2671D54B19519C6FB69CA4E`)

---

## 1. Frozen `Train` Risk-Group Tertiles & `Val` Binary Operating Thresholds (Zero `Test` Tuning)

- **`MODEL0013` Frozen `Train` Risk Tertiles (`n=1,385`):** `q33.33 = -0.941612`, `q66.67 = -0.101057` (`Low <= -0.9416 < Intermediate <= -0.1011 < High`)
- **`MODEL0013` Frozen `Val` IPCW Youden Thresholds (`1 - S_ens(t*)`):** `36m = 0.258969`, `60m = 0.167822`, `120m = 0.241683`

| ModelID | Exp:Arm | Val Ens Uno C | Val Ens IBS | Train Tertile q33.33 / q66.67 | Val Youden τ (36m / 60m / 120m) |
|---|---|---:|---:|---|---|
| `MODEL0001` | `EXP0001:primary` | `0.6214` | `0.1852` | `-0.18400 / 0.12297` | `0.2085 / 0.2951 / 0.4165` |
| `MODEL0002` | `EXP0002:primary` | `0.6618` | `0.1779` | `-0.31145 / 0.18153` | `0.1956 / 0.2812 / 0.3980` |
| `MODEL0003` | `EXP0003:primary` | `0.6858` | `0.1748` | `114.77416 / 174.41645` | `0.2087 / 0.2893 / 0.2913` |
| `MODEL0004` | `EXP0004:primary` | `0.6615` | `0.1797` | `-0.30792 / 0.24367` | `0.1759 / 0.2572 / 0.3002` |
| `MODEL0005` | `EXP0006:primary` | `0.6254` | `0.1844` | `-0.49407 / 0.00562` | `0.1977 / 0.3024 / 0.4331` |
| `MODEL0006` | `EXP0006:logistic_hazard` | `0.6243` | `0.1825` | `-218.87576 / -185.03048` | `0.1680 / 0.2452 / 0.3922` |
| `MODEL0007` | `EXP0007:primary` | `0.6687` | `0.1773` | `-0.50058 / 0.13167` | `0.1531 / 0.2213 / 0.3294` |
| `MODEL0008` | `EXP0007:logistic_hazard` | `0.6758` | `0.1771` | `-225.35410 / -185.03223` | `0.1045 / 0.1587 / 0.2662` |
| `MODEL0009` | `EXP0008:primary` | `0.6878` | `0.1759` | `-0.67759 / 0.06360` | `0.1123 / 0.1664 / 0.2937` |
| `MODEL0010` | `EXP0008:logistic_hazard` | `0.6842` | `0.1752` | `-232.65353 / -187.23263` | `0.0816 / 0.2122 / 0.3092` |
| `MODEL0011` | `EXP0009:primary` | `0.6841` | `0.1741` | `-0.65145 / 0.15479` | `0.1376 / 0.2395 / 0.3211` |
| `MODEL0012` | `EXP0009:logistic_hazard` | `0.6882` | `0.1744` | `-225.57739 / -168.36087` | `0.1298 / 0.1918 / 0.2488` |
| `MODEL0013` | `EXP0010:primary` | `0.6943` | `0.1729` | `-0.94161 / -0.10106` | `0.2590 / 0.1678 / 0.2417` |
| `MODEL0014` | `EXP0011:primary` | `0.6872` | `0.1739` | `-227.16680 / -178.58151` | `0.1060 / 0.2546 / 0.4657` |
| `MODEL0015` | `EXP0012:primary` | `0.6765` | `0.1847` | `92.65900 / 107.41817` | `0.1973 / 0.2767 / 0.3190` |
| `MODEL0016` | `EXP0012:single_risk_k1` | `0.6909` | `0.1748` | `82.02235 / 133.16106` | `0.2535 / 0.3486 / 0.3327` |
| `MODEL0017` | `EXP0013:primary` | `0.6743` | `0.1781` | `-0.73786 / -0.00842` | `0.1800 / 0.2496 / 0.3751` |
| `MODEL0018` | `EXP0014:primary` | `0.6940` | `0.1730` | `-0.94302 / -0.08758` | `0.2612 / 0.1742 / 0.2490` |
| `MODEL0019` | `EXP0014:gated_learnable_token` | `0.6943` | `0.1729` | `-0.94230 / -0.10175` | `0.2590 / 0.1678 / 0.2417` |

## 2. Frozen `EXP0005` Tier-2 IPCW Binary Thresholds (`Val` Youden `J`)

| Family | 36m τ (AUC / F1) | 60m τ (AUC / F1) | 120m τ (AUC / F1) |
|---|---|---|---|
| `lr` | `0.1235` (`0.791`/`0.436`) | `0.2792` (`0.744`/`0.539`) | `0.3536` (`0.672`/`0.567`) |
| `rf` | `0.2100` (`0.767`/`0.468`) | `0.2465` (`0.753`/`0.523`) | `0.3237` (`0.694`/`0.615`) |
| `svm` | `0.1398` (`0.740`/`0.407`) | `0.3212` (`0.726`/`0.519`) | `0.4452` (`0.685`/`0.560`) |
| `xgb` | `0.0871` (`0.771`/`0.442`) | `0.2205` (`0.750`/`0.537`) | `0.2817` (`0.679`/`0.602`) |

## 3. Untouched `Sealed Test` Custody Log & Cryptographic Hashes (`OS §7.1`)

- **`REL0001/manifest.json` SHA-256:** `69B57A95994EB9BE78DAC3F8032632A83CCAD2BAB0E3BC15167B86219F6D1524`
- **`PP0001` Fit-State SHA-256:** `28BB7E60E7E8E482CE345A2B0576B20AFF7E4AE8A0A1E6BA9A1DC7D84A93A6F3`
- **`REL0001/test_clinical.npz` Custody:** `SHA-256 = C4FBB5A236BA9C468F0340DD6F63BB08D8A7A7652EDE4781A55CEA741870644F` | `Bytes = 9599` | `mtime_utc = 2026-11-28T07:07:13Z` (matches `G08` manifest cleanly)
- **`REL0001/test_omics.npz` Custody:** `SHA-256 = 35D572A173304F4E434852D68BCE505AC3EE9EB7F8DB48B5685518DE9B0A7230` | `Bytes = 4906814` | `mtime_utc = 2026-11-28T07:07:13Z` (matches `G08` manifest cleanly)
- **`protocol.md` / `xai_protocol.md` SHA-256:** `764E3B4C4752D7D9...` / `5FDEA8C2AC029123...`
- **Total Verified Immutable Files Locked (`REL0001` + `75` `.pt` + `5` Classical `.pkl` + Core Code/Protocols):** **`97`** files.
