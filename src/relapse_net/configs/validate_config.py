"""Immutable T14 experiment config validator rejecting null/incomplete/test-leaking specs (STEP-024)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Mapping

import yaml

REQUIRED_TOP_LEVEL_KEYS = (
    "experiment_id",
    "research_question_id",
    "comparison_factor",
    "approval_record",
    "source_commit",
    "release_id",
    "manifest_sha256",
    "feature_map_sha256",
)

ALLOWED_LOSS_FAMILIES = frozenset({
    "cox_ph",
    "logistic_hazard",
    "deephit_single",
    "deephit_competing",
    "ipcw_binary",
    "classical_rsf",
    "classical_cox",
    "xgboost_cox",
})

HEX64_RE = re.compile(r"^[0-9A-Fa-f]{64}$")
EXP_ID_RE = re.compile(r"^EXP\d{4}$")
CAND_ID_RE = re.compile(r"^MC\d{4}$")
REL_ID_RE = re.compile(r"^REL\d{4}$")
COMMIT_RE = re.compile(r"^[0-9a-fA-F]{7,40}$")


class ConfigValidationError(ValueError):
    """Raised when a T14 experiment YAML violates schema, lineage, or anti-leakage rules."""


def _is_missing(val: Any) -> bool:
    return val is None or (isinstance(val, str) and not val.strip())


def validate_experiment_config_dict(cfg: Mapping[str, Any], *, strict_official: bool = True) -> list[str]:
    """Return list of human-readable validation errors for an experiment config mapping."""
    errors: list[str] = []
    if not isinstance(cfg, Mapping):
        return ["Configuration root must be a YAML mapping."]

    for key in REQUIRED_TOP_LEVEL_KEYS:
        if key not in cfg or _is_missing(cfg[key]):
            errors.append(f"Missing or null required T14 field: '{key}'")

    exp_id = cfg.get("experiment_id")
    if not _is_missing(exp_id) and not EXP_ID_RE.match(str(exp_id).strip()):
        errors.append(f"Invalid experiment_id format '{exp_id}' (expected EXP####)")

    rel_id = cfg.get("release_id")
    if not _is_missing(rel_id) and not REL_ID_RE.match(str(rel_id).strip()):
        errors.append(f"Invalid release_id format '{rel_id}' (expected REL####)")

    for hkey in ("manifest_sha256", "feature_map_sha256"):
        hval = cfg.get(hkey)
        if not _is_missing(hval) and not HEX64_RE.match(str(hval).strip()):
            errors.append(f"Field '{hkey}' must be a valid 64-char SHA-256 hex digest.")

    commit = cfg.get("source_commit")
    if not _is_missing(commit):
        c_str = str(commit).strip()
        if "dirty" in c_str.lower() or not COMMIT_RE.match(c_str):
            errors.append(f"Invalid or dirty source_commit '{c_str}' (commit hash 7-40 hex chars required)")

    model = cfg.get("model")
    if not isinstance(model, Mapping):
        errors.append("Missing required 'model' configuration block.")
    else:
        cand = model.get("candidate_id")
        if _is_missing(cand) or not CAND_ID_RE.match(str(cand).strip()):
            errors.append(f"Invalid model.candidate_id '{cand}' (expected MC####)")
        loss = model.get("loss_family")
        if _is_missing(loss) or str(loss).strip() not in ALLOWED_LOSS_FAMILIES:
            errors.append(f"Invalid model.loss_family '{loss}' (allowed: {sorted(ALLOWED_LOSS_FAMILIES)})")
        if _is_missing(model.get("fusion_type")):
            errors.append("Missing or null model.fusion_type")

    training = cfg.get("training")
    if not isinstance(training, Mapping):
        errors.append("Missing required 'training' configuration block.")
    else:
        es_part = str(training.get("early_stopping_partition", "")).strip().lower()
        if es_part != "val":
            errors.append(
                f"training.early_stopping_partition must strictly equal 'val' (got {es_part!r}); tuning/stopping on Test is prohibited."
            )
        seeds = training.get("seeds")
        if not isinstance(seeds, list) or not seeds or not all(isinstance(s, int) for s in seeds):
            errors.append("training.seeds must be a non-empty list of integer random seeds.")
        elif strict_official and training.get("mode", "multiseed") == "multiseed" and len(seeds) < 5:
            errors.append(f"UD12 multiseed run requires >= 5 seeds (got {len(seeds)})")
        if "deterministic_mode" not in training or not isinstance(training["deterministic_mode"], bool):
            errors.append("training.deterministic_mode must be explicitly set to boolean true/false.")

    evaluation = cfg.get("evaluation")
    if not isinstance(evaluation, Mapping):
        errors.append("Missing required 'evaluation' configuration block.")
    else:
        horizons = evaluation.get("horizons_months")
        if not isinstance(horizons, list) or not horizons:
            errors.append("evaluation.horizons_months must be a non-empty list (e.g. [36, 60, 120]).")
        boot = evaluation.get("bootstrap_resamples")
        min_boot = 1000 if strict_official else 100
        if not isinstance(boot, int) or boot < min_boot:
            errors.append(f"evaluation.bootstrap_resamples must be int >= {min_boot} (got {boot!r})")

    return errors


def assert_valid_experiment_config(cfg: Mapping[str, Any], *, strict_official: bool = True) -> None:
    """Validate experiment config mapping, raising ConfigValidationError on any violation."""
    errors = validate_experiment_config_dict(cfg, strict_official=strict_official)
    if errors:
        raise ConfigValidationError("T14 experiment config validation failed:\n  - " + "\n  - ".join(errors))


def validate_experiment_config_file(path: Path, *, strict_official: bool = True) -> dict[str, Any]:
    """Load YAML file and assert strict T14 validity before any experiment execution."""
    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert_valid_experiment_config(loaded, strict_official=strict_official)
    return dict(loaded)
