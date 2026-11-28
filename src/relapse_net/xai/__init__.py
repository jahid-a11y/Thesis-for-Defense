"""Train-only SHAP/attribution hooks, attention collapse checks, & perturbation faithfulness QA (UD15)."""

from __future__ import annotations

from .shap_faithfulness import (
    DEFAULT_CLINICAL_CLUSTERS,
    compute_attention_collapse_metrics,
    compute_branch_attribution_share,
    compute_cross_seed_rank_stability,
    evaluate_perturbation_faithfulness,
    extract_branch_gradient_attributions,
    sample_train_background,
)

__all__ = [
    "DEFAULT_CLINICAL_CLUSTERS",
    "compute_attention_collapse_metrics",
    "compute_branch_attribution_share",
    "compute_cross_seed_rank_stability",
    "evaluate_perturbation_faithfulness",
    "extract_branch_gradient_attributions",
    "sample_train_background",
]
