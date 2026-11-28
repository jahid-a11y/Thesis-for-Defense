"""Generate and strictly validate immutable STEP-027 EXP0001-EXP0014 bundles against REL0001."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Any

import yaml

from src.relapse_net.configs.validate_config import validate_experiment_config_file

MANIFEST_SHA256 = "69B57A95994EB9BE78DAC3F8032632A83CCAD2BAB0E3BC15167B86219F6D1524"
FEATURE_MAP_SHA256 = "3F74BDE28A791BD22892D7348ED75BC1CD73DD4725CEF20062561FE0C849FCAB"
APPROVAL_RECORD = "DEC0008;DEC0009;DEC0010;DEC0011;DEC0012;DEC0013;DEC0014;DEC0015;DEC0016;G09_PASS"
SEEDS_K5 = [42, 101, 202, 303, 404]


def _s11_specs() -> list[dict[str, Any]]:
    return [
        {
            "exp_id": "EXP0001", "rq": "RQ1", "cand": "MC0001", "tier": "T1_Classical",
            "parent": "None_PrimaryClinicalGuard",
            "factor": "Routine 12-variable clinical Cox-PH guard (P0034 benchmark)",
            "model": {"fusion_type": "None_ClinicalOnly", "loss_family": "classical_cox", "classical_backend": "lifelines_cox", "feature_mode": "clinical"},
            "mode": "deterministic", "seeds": [42], "n_trials": 25,
        },
        {
            "exp_id": "EXP0002", "rq": "RQ1", "cand": "MC0002", "tier": "T1_Classical",
            "parent": "EXP0001",
            "factor": "ElasticNet regularized Cox-PH adding Mod B molecular + optional train SVD (P0019 guard)",
            "model": {"fusion_type": "EarlyConcat_Linear", "loss_family": "classical_cox", "classical_backend": "coxnet", "feature_mode": "multimodal"},
            "mode": "deterministic", "seeds": [42], "n_trials": 25,
        },
        {
            "exp_id": "EXP0003", "rq": "RQ1", "cand": "MC0003", "tier": "T1_Classical",
            "parent": "EXP0002",
            "factor": "Non-linear Random Survival Forest + train SVD omics across K=5 seeds (P0018/P0019 guard)",
            "model": {"fusion_type": "EarlyConcat_Trees", "loss_family": "classical_rsf", "classical_backend": "rsf", "feature_mode": "multimodal"},
            "mode": "multiseed", "seeds": SEEDS_K5, "n_trials": 25,
        },
        {
            "exp_id": "EXP0004", "rq": "RQ1", "cand": "MC0004", "tier": "T1_Classical",
            "parent": "EXP0003",
            "factor": "Gradient-boosted XGBoost-Cox survival baseline + train Breslow across K=5 seeds",
            "model": {"fusion_type": "EarlyConcat_BoostedTrees", "loss_family": "xgboost_cox", "classical_backend": "xgboost_cox", "feature_mode": "multimodal"},
            "mode": "multiseed", "seeds": SEEDS_K5, "n_trials": 25,
        },
        {
            "exp_id": "EXP0005", "rq": "RQ1", "cand": "MC0005", "tier": "T2_ProposalBinary",
            "parent": "EXP0001",
            "factor": "Proposal binary suite (LR, RF, SVM-RBF, XGBoost) reconciled via IPCW at 36/60/120m (DEC0001)",
            "model": {"fusion_type": "EarlyConcat_BinaryIPCW", "loss_family": "ipcw_binary", "binary_families": ["lr", "rf", "svm", "xgb"]},
            "mode": "multiseed", "seeds": SEEDS_K5, "n_trials": 25,
        },
        {
            "exp_id": "EXP0006", "rq": "RQ1", "cand": "MC0009", "tier": "T3_UnimodalDeep",
            "parent": "EXP0001",
            "factor": "Unimodal deep clinical encoder (Mod A 12 tokens only) with DeepSurv & LogisticHazard heads",
            "model": {
                "fusion_type": "Unimodal_Clinical_Tokens", "loss_family": "cox_ph",
                "architecture_mode": "clinical_only", "tokenizer_mode": "plr", "n_bins": 20,
                "secondary_arms": [{"name": "logistic_hazard", "loss_family": "logistic_hazard"}],
            },
            "mode": "multiseed", "seeds": SEEDS_K5, "n_trials": 25,
        },
        {
            "exp_id": "EXP0007", "rq": "RQ1", "cand": "MC0010", "tier": "T3_UnimodalDeep",
            "parent": "EXP0006",
            "factor": "Unimodal deep molecular encoder (Mod B 17 tokens only) with DeepSurv & LogisticHazard heads",
            "model": {
                "fusion_type": "Unimodal_Molecular_Tokens", "loss_family": "cox_ph",
                "architecture_mode": "molecular_only", "tokenizer_mode": "plr", "n_bins": 20,
                "secondary_arms": [{"name": "logistic_hazard", "loss_family": "logistic_hazard"}],
            },
            "mode": "multiseed", "seeds": SEEDS_K5, "n_trials": 25,
        },
        {
            "exp_id": "EXP0008", "rq": "RQ2", "cand": "MC0011", "tier": "T4_NaiveFusion",
            "parent": "EXP0006;EXP0007",
            "factor": "Control 1: Early flat token concatenation fusion without cross-attention or gate",
            "model": {
                "fusion_type": "Early_Concat_MLP", "loss_family": "cox_ph",
                "architecture_mode": "early_concat", "tokenizer_mode": "plr", "n_bins": 20,
                "secondary_arms": [{"name": "logistic_hazard", "loss_family": "logistic_hazard"}],
            },
            "mode": "multiseed", "seeds": SEEDS_K5, "n_trials": 25,
        },
        {
            "exp_id": "EXP0009", "rq": "RQ2", "cand": "MC0012", "tier": "T4_NaiveFusion",
            "parent": "EXP0008",
            "factor": "Control 2: Late logit-level weighted fusion isolating cross-modal token interaction gain",
            "model": {
                "fusion_type": "Late_Logit_Residual_Sum", "loss_family": "cox_ph",
                "architecture_mode": "late_fusion", "tokenizer_mode": "plr", "n_bins": 20,
                "secondary_arms": [{"name": "logistic_hazard", "loss_family": "logistic_hazard"}],
            },
            "mode": "multiseed", "seeds": SEEDS_K5, "n_trials": 25,
        },
        {
            "exp_id": "EXP0010", "rq": "RQ1;RQ2;RQ3", "cand": "MC0013", "tier": "T5_Proposed",
            "parent": "EXP0008;EXP0009",
            "factor": "Proposed Primary Cox: Bidirectional Cross-Attention + Sigmoid Modality Gate + Train Breslow",
            "model": {
                "fusion_type": "Bidirectional_CrossAttn_Plus_SigmoidGate", "loss_family": "cox_ph",
                "architecture_mode": "cross_attn_gated", "tokenizer_mode": "plr", "missing_policy": "mask_key",
            },
            "mode": "multiseed", "seeds": SEEDS_K5, "n_trials": 25,
        },
        {
            "exp_id": "EXP0011", "rq": "RQ1;RQ2;RQ3", "cand": "MC0014", "tier": "T5_Proposed",
            "parent": "EXP0010",
            "factor": "Proposed Calibrated Non-PH: Discrete LogisticHazard NLL (M=20, alpha_rank=0)",
            "model": {
                "fusion_type": "Bidirectional_CrossAttn_Plus_SigmoidGate", "loss_family": "logistic_hazard",
                "architecture_mode": "cross_attn_gated", "tokenizer_mode": "plr", "missing_policy": "mask_key", "n_bins": 20,
            },
            "mode": "multiseed", "seeds": SEEDS_K5, "n_trials": 25,
        },
        {
            "exp_id": "EXP0012", "rq": "RQ1", "cand": "MC0015", "tier": "T5_Proposed",
            "parent": "EXP0011",
            "factor": "Proposed Competing-Risk K=2 (Relapse vs 431 Other Deaths) vs Single-Risk K=1 DeepHit (DEC0005)",
            "model": {
                "fusion_type": "Bidirectional_CrossAttn_Plus_SigmoidGate", "loss_family": "deephit_competing",
                "architecture_mode": "cross_attn_gated", "tokenizer_mode": "plr", "missing_policy": "mask_key",
                "n_bins": 20, "num_causes": 2,
                "secondary_arms": [{"name": "single_risk_k1", "loss_family": "deephit_single"}],
            },
            "mode": "multiseed", "seeds": SEEDS_K5, "n_trials": 25,
        },
        {
            "exp_id": "EXP0013", "rq": "RQ2", "cand": "MC0013", "tier": "T5_Proposed",
            "parent": "EXP0010",
            "factor": "Tokenizer ablation: Linear+SiLU continuous tokenizer vs PLR on EXP0010 winning Val config",
            "model": {
                "fusion_type": "Bidirectional_CrossAttn_Plus_SigmoidGate_LinearTok", "loss_family": "cox_ph",
                "architecture_mode": "cross_attn_gated", "tokenizer_mode": "linear", "missing_policy": "mask_key",
                "parent_experiment": "EXP0010",
            },
            "mode": "multiseed", "seeds": SEEDS_K5, "n_trials": 0,
        },
        {
            "exp_id": "EXP0014", "rq": "RQ2", "cand": "MC0013", "tier": "T5_Proposed",
            "parent": "EXP0010",
            "factor": "Fusion & mask ablations: Un-gated mean CrossAttn (nogate) + LearnableMissingToken vs -1e9 mask",
            "model": {
                "fusion_type": "CrossAttn_NoGate_And_MissToken_Ablations", "loss_family": "cox_ph",
                "architecture_mode": "cross_attn_nogate", "tokenizer_mode": "plr", "missing_policy": "mask_key",
                "parent_experiment": "EXP0010",
                "secondary_arms": [
                    {"name": "gated_learnable_token", "architecture_mode": "cross_attn_gated", "missing_policy": "learnable_token"}
                ],
            },
            "mode": "multiseed", "seeds": SEEDS_K5, "n_trials": 0,
        },
    ]


def materialize_s11_bundles(root: Path, *, source_commit: str) -> list[dict[str, str]]:
    """Create immutable EXP0001-EXP0014 directories, validate T14 YAML, and register in CSV."""
    exp_root = root / "07_Experiments"
    reg_path = exp_root / "experiment_registry.csv"
    with reg_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = list(reader.fieldnames or [])
        existing_rows = [r for r in reader if r["ExperimentID"] not in {s["exp_id"] for s in _s11_specs()}]

    new_rows: list[dict[str, str]] = []
    for spec in _s11_specs():
        exp_id = spec["exp_id"]
        exp_dir = exp_root / exp_id
        exp_dir.mkdir(parents=True, exist_ok=True)
        cfg_dict = {
            "experiment_id": exp_id,
            "research_question_id": spec["rq"],
            "comparison_factor": spec["factor"],
            "parent_comparison": spec["parent"],
            "approval_record": APPROVAL_RECORD,
            "source_commit": source_commit,
            "release_id": "REL0001",
            "manifest_sha256": MANIFEST_SHA256,
            "feature_map_sha256": FEATURE_MAP_SHA256,
            "model": {"candidate_id": spec["cand"], "tier": spec["tier"], **spec["model"]},
            "training": {
                "mode": spec["mode"],
                "seeds": spec["seeds"],
                "early_stopping_partition": "val",
                "deterministic_mode": True,
                "compute_target": "kaggle_gpu",
                "n_trials": spec["n_trials"],
                "patience": 20,
                "max_epochs": 120,
            },
            "evaluation": {
                "horizons_months": [36, 60, 120],
                "bootstrap_resamples": 1000,
                "zero_test_access": True,
            },
        }
        cfg_path = exp_dir / "config.yaml"
        cfg_path.write_text(yaml.safe_dump(cfg_dict, sort_keys=False), encoding="utf-8")
        validate_experiment_config_file(cfg_path, strict_official=True)
        cfg_sha = hashlib.sha256(cfg_path.read_bytes()).hexdigest().upper()

        readme_txt = (
            f"# `{exp_id}` — {spec['cand']} ({spec['tier']})\n\n"
            f"- **TemplateID:** `T13`\n"
            f"- **Research Question:** `{spec['rq']}`\n"
            f"- **Parent Comparison:** `{spec['parent']}`\n"
            f"- **Isolated Factor:** {spec['factor']}\n"
            f"- **Validation Budget:** `n_trials={spec['n_trials']}`, `seeds={spec['seeds']}`, `zero_test_access=true`\n"
            f"- **Config SHA-256:** `{cfg_sha}`\n"
        )
        (exp_dir / "README.md").write_text(readme_txt, encoding="utf-8")
        manifest_obj = {
            "experiment_id": exp_id,
            "candidate_id": spec["cand"],
            "release_id": "REL0001",
            "manifest_sha256": MANIFEST_SHA256,
            "config_sha256": cfg_sha,
            "source_commit": source_commit,
            "allowed_partitions": ["train", "val"],
            "zero_test_access": True,
            "status": "Registered_Pending_Kaggle_Execution",
        }
        (exp_dir / "run_manifest.json").write_text(json.dumps(manifest_obj, indent=2) + "\n", encoding="utf-8")

        row = {k: "" for k in fieldnames}
        row.update({
            "ExperimentID": exp_id,
            "RQ": spec["rq"],
            "ComparisonFactor": spec["factor"],
            "ParentComparison": spec["parent"],
            "ReleaseID": "REL0001",
            "ModelCandidate": spec["cand"],
            "ConfigPath": f"07_Experiments/{exp_id}/config.yaml",
            "ConfigHash": cfg_sha,
            "SourceCommit": source_commit,
            "Seed": ";".join(str(s) for s in spec["seeds"]),
            "Owner": "Jahidul Islam",
            "Version": "v1.0.0",
            "Status": "Registered",
            "Created": "2026-11-28",
            "Updated": "2026-11-28",
            "EvidencePath": f"07_Experiments/{exp_id}/README.md",
        })
        new_rows.append(row)

    with reg_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(existing_rows + new_rows)
    return new_rows
