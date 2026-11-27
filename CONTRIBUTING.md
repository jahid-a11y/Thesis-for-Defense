# Contributing & Research Hygiene Guidelines

This repository enforces strict anti-leakage, provenance, and reproducibility standards aligned with `CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md`.

## Non-Negotiable Rules

1. **Zero Restricted Data or Personal Signatures on Git:**
   - Never commit `00_Source_Documents/` (signed PDFs), `03_Datasets/raw/`, patient linkage maps, split manifests containing `PatientID`, or binary model weights (`.pt`, `.pth`, `.ckpt`, `.pkl`).
2. **Never Edit Launched Experiments or Historical Evidence in Place:**
   - Config changes require a new `EXP####`; preprocessing changes require a new `PP####`/`REL####`; failed runs remain logged via `T15`.
3. **Zero Unverified Citations or Fabricated Metrics:**
   - All literature citations must pass primary-source DOI/metadata verification (`02_Literature/citation_audit.csv`, `UD19`). Never invent test scores or pass a gate (`G01–G17`) without dated evidence.
4. **Commit Message Prefixes:**
   - Use structured prefixes linked to step/entity IDs: `docs:`, `data:`, `feature:`, `split:`, `model:`, `exp:`, `eval:`, `xai:`, `writing:`, `fix:`, `chore:`.
5. **Pre-Commit Verification:**
   - Always run before committing:
     ```bash
     python 13_Automation/validate_registries.py
     python -m unittest discover -s tests -v
     ```
