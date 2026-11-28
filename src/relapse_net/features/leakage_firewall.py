"""Programmatic Target, Duration, Post-Baseline & Modality Leakage Firewall (STEP-014 / G05).

Enforces OS §4.2 & §6.1: hard-fails fast if any blacklisted outcome, duration, vital status,
identifier, post-baseline proxy, derived circular predictor, or unapproved treatment
confounder enters predictor matrix X, or if clinical and molecular branches overlap.
"""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

DEFAULT_FIREWALL_CSV = Path(__file__).resolve().parents[3] / "04_Features_Endpoints" / "leakage_firewall.csv"

TREATMENT_DISPOSITION = "CONDITIONAL_TREATMENT_CONFOUNDER"
SUBGROUP_AUDIT_DISPOSITION = "DEMOGRAPHIC_ELIGIBILITY_AUDIT"


class LeakageViolationError(ValueError):
    """Raised when one or more blacklisted or unapproved columns enter predictor tensor X."""


class ModalityBoundaryError(ValueError):
    """Raised when clinical (Modality A) and molecular (Modality B) branches violate isolation."""


@dataclass(frozen=True)
class FirewallRule:
    firewall_id: str
    dataset_scope: str
    column_name: str
    disposition: str
    leakage_category: str
    rationale: str
    treatment_policy_role: str
    normalized_aliases: tuple[str, ...]


def normalize_feature_name(name: str) -> str:
    """Normalize raw/human feature names to lowercase alphanumeric+underscore tokens."""
    text = name.strip()
    if ":" in text and re.match(r"^DS\d{4}:", text, re.I):
        text = text.split(":", 1)[1].strip()
    text = text.lower().replace("'", "")
    text = re.sub(r"[^a-z0-9]+", "_", text)
    return text.strip("_")


def load_firewall_rules(csv_path: Path = DEFAULT_FIREWALL_CSV) -> list[FirewallRule]:
    """Load canonical firewall rules from 04_Features_Endpoints/leakage_firewall.csv."""
    if not csv_path.is_file():
        raise FileNotFoundError(f"Leakage firewall registry not found: {csv_path}")
    rules: list[FirewallRule] = []
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            aliases = tuple(
                normalize_feature_name(a)
                for a in [row["ColumnName"], *row["NormalizedAliases"].split(";")]
                if a.strip()
            )
            rules.append(
                FirewallRule(
                    firewall_id=row["FirewallID"].strip(),
                    dataset_scope=row["DatasetID"].strip(),
                    column_name=row["ColumnName"].strip(),
                    disposition=row["Disposition"].strip(),
                    leakage_category=row["LeakageCategory"].strip(),
                    rationale=row["Rationale"].strip(),
                    treatment_policy_role=row["TreatmentPolicyRole"].strip(),
                    normalized_aliases=tuple(dict.fromkeys(aliases)),
                )
            )
    return rules


def _match_rule(
    norm_col: str,
    rules: list[FirewallRule],
    dataset_id: str | None = None,
) -> FirewallRule | None:
    """Find best matching firewall rule, preferring exact DatasetID match over ALL."""
    exact_match: FirewallRule | None = None
    generic_match: FirewallRule | None = None
    for rule in rules:
        if norm_col in rule.normalized_aliases:
            scopes = {s.strip().upper() for s in rule.dataset_scope.split(";")}
            if dataset_id and dataset_id.upper() in scopes:
                exact_match = rule
                break
            if "ALL" in scopes:
                generic_match = generic_match or rule
    return exact_match or generic_match


def assert_no_leakage(
    columns: Iterable[str],
    dataset_id: str | None = None,
    *,
    allow_treatment_sensitivity: bool = False,
    allow_subgroup_audit: bool = False,
    firewall_csv: Path = DEFAULT_FIREWALL_CSV,
) -> None:
    """Assert zero blacklisted, post-baseline, ID, circular, or unapproved columns in X."""
    rules = load_firewall_rules(firewall_csv)
    violations: list[str] = []

    for raw_col in columns:
        norm_col = normalize_feature_name(raw_col)
        rule = _match_rule(norm_col, rules, dataset_id=dataset_id)
        if rule is None:
            continue
        if rule.disposition == TREATMENT_DISPOSITION and allow_treatment_sensitivity:
            continue
        if rule.disposition == SUBGROUP_AUDIT_DISPOSITION and allow_subgroup_audit:
            continue
        violations.append(
            f"{raw_col} [{rule.firewall_id}: {rule.disposition} | {rule.leakage_category}] -> {rule.rationale}"
        )

    if violations:
        raise LeakageViolationError(
            "Leakage firewall blocked predictor matrix X containing prohibited columns:\n  - "
            + "\n  - ".join(violations)
        )


def assert_valid_predictor_partition(
    clinical_cols: Iterable[str],
    molecular_cols: Iterable[str],
    dataset_id: str | None = None,
    *,
    allow_treatment_sensitivity: bool = False,
    allow_subgroup_audit: bool = False,
    firewall_csv: Path = DEFAULT_FIREWALL_CSV,
) -> None:
    """Enforce leakage safety AND strict disjointness between Modality A & Modality B."""
    clin_list = list(clinical_cols)
    mol_list = list(molecular_cols)

    assert_no_leakage(
        clin_list + mol_list,
        dataset_id=dataset_id,
        allow_treatment_sensitivity=allow_treatment_sensitivity,
        allow_subgroup_audit=allow_subgroup_audit,
        firewall_csv=firewall_csv,
    )

    clin_norm = {normalize_feature_name(c): c for c in clin_list}
    mol_norm = {normalize_feature_name(m): m for m in mol_list}
    overlap = sorted(set(clin_norm) & set(mol_norm))
    if overlap:
        details = [f"{clin_norm[k]} == {mol_norm[k]}" for k in overlap]
        raise ModalityBoundaryError(
            f"Clinical (Modality A) and Molecular (Modality B) branches overlap: {details}"
        )
