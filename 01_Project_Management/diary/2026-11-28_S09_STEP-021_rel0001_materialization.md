# Research Diary — S09 / STEP-021: Train-Fitted `PP0001` & Prepared Release `REL0001` (`G08` Ready)

- **Date:** `2026-11-28`
- **Stage / Step:** `S09` / `STEP-021`
- **Owner:** Jahidul Islam (`232-15-258`)
- **Prerequisite Commit:** `b6bd284` (`G07 PASS`, `SPLIT0001` locked)

## Summary of Execution

1. **Strict Train-Only Fit & Transform Engine:**
   - Implemented [materialize_release.py](../../src/relapse_net/preprocessing/materialize_release.py) and [test_release_integrity.py](../../tests/test_release_integrity.py).
   - Loaded `PP0001.yaml` (`ConfigHash = 74C8716C...EE61`), `.gitignore`d `SPLIT0001/manifest.csv` (`SHA256 = B64193DC...ED08A`), and `FEATREL0001` (`n = 1,975`).
   - Fitted `FitIsolatedClinicalPreprocessor` (`6` numeric w/ `log1p` + `median`/`standard` + `6` missing flags + `15` categoricals `min_cat_freq = 5`) and `FitIsolatedOmicsPreprocessor` (`mRNA` `20,384 -> 4,096` unsupervised train `MAD`; `CNA` `22,542 -> 4,096` unsupervised train `MAD`) **exclusively** on `SPLIT0001/train` (`n = 1,385`).
2. **Prepared Release `REL0001` & Non-Outcome Verification:**
   - Saved `.gitignore`d fit state (`FitStateHash = 28BB7E60E7E8E482CE345A2B0576B20AFF7E4AE8A0A1E6BA9A1DC7D84A93A6F3`) and transformed `.npz` arrays into `.gitignore`d `05_Preprocessing/processed/REL0001/` (`ManifestHash = 69B57A95994EB9BE78DAC3F8032632A83CCAD2BAB0E3BC15167B86219F6D1524`).
   - Verified `0` NaN / `0` non-finite entries, exact split IDs (`Train=1,385`, `Val=295`, `Test=295`), exact event reconciliation (`563/118/119 = 800` relapses; `302/64/65 = 431` competing deaths), `100%` `mRNA`/`CNA` block presence (`block_present_mask = 1.0`), and zero `Test` outcome/feature distribution peeking.
   - Executed `python -m unittest discover -s tests -v`: all `30` unit + integrity tests passed (`OK`).
3. **Next Step (`G08` Review):**
   - Documented [PP0001.md](../../05_Preprocessing/reports/PP0001.md), updated [preprocessing_registry.csv](../../05_Preprocessing/preprocessing_registry.csv) and [releases.csv](../../03_Datasets/releases.csv), and prepared [G08_assessment_2026-11-28.md](../reviews/G08_assessment_2026-11-28.md) (`Outcome: NOT ASSESSED` awaiting Data + Model Leads & Supervisor sign-off on `UD06` & `G08` before advancing to `S10 / STEP-022`).
