# Observations — `EXP0017` Endpoint Boundary Sensitivity (`Val` Only)

- **Stage IV Exclusions (`STAGE_RAW == '4'`):** `Train = 5`, `Val = 3` (`Val n = 295 -> 292`)
- **`T=0` (`eps=0.01`) Audit:** `3` recurred rows omitted from primary `n=1,975` (`-> 1978`).

| Model | Val All Uno C | Val Stage 0-3 Uno C | Delta Uno | Val Stage 0-3 IBS |
|---|---:|---:|---:|---:|
| `MC0001_ClinCox` | `0.6214` | `0.6160` | `-0.0054` | `0.1848` |
| `MC0003_RSF` | `0.6854` | `0.6825` | `-0.0030` | `0.1736` |
| `MC0011_EarlyConcat` | `0.6878` | `0.6876` | `-0.0002` | `0.1743` |
| `MC0012_LateFusion` | `0.6841` | `0.6833` | `-0.0008` | `0.1728` |
| `MC0013_CrossAttnGate` | `0.6943` | `0.6937` | `-0.0006` | `0.1713` |
| `MC0014_LogisticHazard` | `0.6872` | `0.6851` | `-0.0021` | `0.1724` |
