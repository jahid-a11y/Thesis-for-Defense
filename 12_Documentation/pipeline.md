# Pipeline Usage & Repository Workflow

## Governing Architecture

All scientific policies live in [CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md](../CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md), and sequential tasks (`STEP-001`–`STEP-049`) live in [CANCER_RELAPSE_PROJECT_EXECUTION_BLUEPRINT.md](../CANCER_RELAPSE_PROJECT_EXECUTION_BLUEPRINT.md).

## Current Operational Commands

```bash
# 1. Validate canonical folder contracts, 23 CSV registries, and markdown links
python 13_Automation/validate_registries.py

# 2. Run repository schema and anti-leakage-initialization checks
python -m unittest discover -s tests -v
```

> Downstream training, splitting, evaluation, and patient prediction entry points under `src/relapse_net/` will be documented here as `STEP-016`–`STEP-037` are executed.
