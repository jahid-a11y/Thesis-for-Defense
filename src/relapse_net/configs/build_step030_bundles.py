"""Materialize EXP0015-EXP0018 immutable STEP-030 configs, summaries, & registry rows."""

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
APPROVAL_RECORD = "DEC0004;DEC0005;DEC0006;DEC0016;G09_PASS;G10_PASS"
SEEDS_K5 = [42, 101, 202, 303, 404]


def materialize_step030_bundles(
    root: Path,
    *,
    source_commit: str,
    step030_json: Path,
) -> list[dict[str, str]]:
    """Build validated EXP0015-EXP0018 files and write consolidated step030_sensitivity_summary.md."""
    s30 = json.loads(step030_json.read_text(encoding="utf-8"))
    exp_root = root / "07_Experiments"
    reg_path = exp_root / "experiment_registry.csv"

    specs: list[dict[str, Any]] = [
        {
            "exp_id": "EXP0015",
            "rq": "RQ1;RQ2",
            "cand": "MC0013",
            "tier": "Sensitivity_PP0002",
            "parent": "EXP0010",
            "factor": "Preprocessing ablation (PP0002: iterative_ridge/knn imputation, quantile/std scaling, top_k in {1024,2048,4096})",
            "model": {"fusion_type": "Bidirectional_CrossAttn_Plus_SigmoidGate", "loss_family": "cox_ph", "architecture_mode": "cross_attn_gated", "tokenizer_mode": "plr", "missing_policy": "mask_key", "parent_experiment": "EXP0010"},
            "mode": "multiseed",
            "seeds": SEEDS_K5,
            "n_trials": 0,
            "status_reg": "Materialized_Tier1Verified_KaggleT5Ready",
            "conclusion": "Tier1 RSF: PP0001(4096)=0.6850 vs IterQuant(4096)=0.6779 vs kNN(2048)=0.6777 vs MedStd(1024)=0.6612; Kaggle zip ready for T5",
        },
        {
            "exp_id": "EXP0016",
            "rq": "UD04",
            "cand": "MC0013",
            "tier": "Sensitivity_TreatmentConfounding",
            "parent": "EXP0010",
            "factor": "Adjuvant/surgical treatment sensitivity (REL0001_TxSens adding CHEMO/HORMONE/RT/SURGERY via allow_treatment_sensitivity=True)",
            "model": {"fusion_type": "Bidirectional_CrossAttn_Plus_SigmoidGate", "loss_family": "cox_ph", "architecture_mode": "cross_attn_gated", "tokenizer_mode": "plr", "missing_policy": "mask_key", "parent_experiment": "EXP0010"},
            "mode": "multiseed",
            "seeds": SEEDS_K5,
            "n_trials": 0,
            "status_reg": "Materialized_Tier1Verified_KaggleT5Ready",
            "conclusion": "Tier1 RSF TxSens Val UnoC=0.6766 vs Primary 0.6850; Kaggle zip ready for T5 MC0013 sensitivity",
        },
        {
            "exp_id": "EXP0017",
            "rq": "UD05",
            "cand": "MC0013",
            "tier": "Sensitivity_EndpointBoundary",
            "parent": "EXP0010;EXP0011;EXP0003",
            "factor": "Endpoint boundary sensitivity: Stage 0-3 exclusion (n_train=5, n_val=3 Stage IV) and T=0 eps=0.01 audit (3 recurred -> 1978)",
            "model": {"fusion_type": "Frozen_Inference_Stage0to3_Boundary", "loss_family": "cox_ph", "architecture_mode": "cross_attn_gated"},
            "mode": "sensitivity_eval",
            "seeds": SEEDS_K5,
            "n_trials": 0,
            "status_reg": "Completed_Val_Sensitivity",
            "conclusion": "Stage 0-3 (Val 292/295): MC0013 Ens UnoC=0.6937 (-0.0006), IBS=0.1713 (-0.0016); ranking unchanged",
        },
        {
            "exp_id": "EXP0018",
            "rq": "RQ2;RQ3",
            "cand": "MC0013",
            "tier": "Stress_Missingness_BlockDrop",
            "parent": "EXP0010;EXP0008;EXP0009;EXP0014;EXP0003",
            "factor": "MCAR/MAR/MNAR clinical corruption (17.5/35.0/52.5%) + MICE/kNN vs native tokens + whole-omics block dropout (mRNA=0, CNA=0)",
            "model": {"fusion_type": "Frozen_Inference_Stress_Suite", "loss_family": "cox_ph", "architecture_mode": "cross_attn_gated"},
            "mode": "sensitivity_eval",
            "seeds": SEEDS_K5,
            "n_trials": 0,
            "status_reg": "Completed_Val_Stress",
            "conclusion": "MNAR 52.5%: MC0013=0.6681 vs RSF_MICE=0.6532; mRNA_Drop: -1e9 mask (0.6536) beats LearnableToken (0.6371)",
        },
    ]

    with reg_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = list(reader.fieldnames or [])
        existing = [r for r in reader if r["ExperimentID"] not in {s["exp_id"] for s in specs}]

    new_rows: list[dict[str, str]] = []
    for sp in specs:
        eid = sp["exp_id"]
        edir = exp_root / eid
        edir.mkdir(parents=True, exist_ok=True)
        cfg = {
            "experiment_id": eid,
            "research_question_id": sp["rq"],
            "comparison_factor": sp["factor"],
            "parent_comparison": sp["parent"],
            "approval_record": APPROVAL_RECORD,
            "source_commit": source_commit,
            "release_id": "REL0001",
            "manifest_sha256": MANIFEST_SHA256,
            "feature_map_sha256": FEATURE_MAP_SHA256,
            "model": {"candidate_id": sp["cand"], "tier": sp["tier"], **sp["model"]},
            "training": {
                "mode": sp["mode"],
                "seeds": sp["seeds"],
                "early_stopping_partition": "val",
                "deterministic_mode": True,
                "compute_target": "kaggle_gpu" if eid in ("EXP0015", "EXP0016") else "frozen_cpu_eval",
                "n_trials": sp["n_trials"],
                "patience": 20,
                "max_epochs": 120,
            },
            "evaluation": {"horizons_months": [36, 60, 120], "bootstrap_resamples": 1000, "zero_test_access": True},
        }
        cpath = edir / "config.yaml"
        cpath.write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")
        validate_experiment_config_file(cpath, strict_official=True)
        csha = hashlib.sha256(cpath.read_bytes()).hexdigest().upper()

        (edir / "README.md").write_text(
            f"# `{eid}` — {sp['tier']} (`STEP-030`)\n\n"
            f"- **TemplateID:** `T13`\n"
            f"- **Parent Comparison:** `{sp['parent']}`\n"
            f"- **Factor:** {sp['factor']}\n"
            f"- **Config SHA-256:** `{csha}` (`zero_test_access: true`)\n",
            encoding="utf-8",
        )
        (edir / "run_manifest.json").write_text(
            json.dumps({"experiment_id": eid, "config_sha256": csha, "source_commit": source_commit, "zero_test_access": True, "status": sp["status_reg"]}, indent=2) + "\n",
            encoding="utf-8",
        )

        # Save specific local observations / summaries
        if eid == "EXP0017":
            (edir / "EXP0017_val_summary.json").write_text(json.dumps(s30["exp0017"], indent=2) + "\n", encoding="utf-8")
            obs = "\n".join([
                "# Observations — `EXP0017` Endpoint Boundary Sensitivity (`Val` Only)",
                "",
                f"- **Stage IV Exclusions (`STAGE_RAW == '4'`):** `Train = {s30['exp0017']['n_train_stage4_excluded']}`, `Val = {s30['exp0017']['n_val_stage4_excluded']}` (`Val n = 295 -> {s30['exp0017']['val_n_stage0_3']}`)",
                f"- **`T=0` (`eps=0.01`) Audit:** `{s30['exp0017']['raw_ds0001_t0_recurred_count']}` recurred rows omitted from primary `n=1,975` (`-> {s30['exp0017']['t0_recurred_eps001_cohort_total']}`).",
                "",
                "| Model | Val All Uno C | Val Stage 0-3 Uno C | Delta Uno | Val Stage 0-3 IBS |",
                "|---|---:|---:|---:|---:|",
                *[
                    f"| `{m['model']}` | `{m['val_all_uno_c']:.4f}` | `{m['val_stage0_3_uno_c']:.4f}` | `{m['delta_uno_c']:+.4f}` | `{m['val_stage0_3_ibs']:.4f}` |"
                    for m in s30["exp0017"]["stage0_3_comparison"]
                ],
            ]) + "\n"
            (edir / "observations.md").write_text(obs, encoding="utf-8")
            ev_path = f"07_Experiments/{eid}/observations.md"
        elif eid == "EXP0018":
            (edir / "EXP0018_val_summary.json").write_text(json.dumps(s30["exp0018"], indent=2) + "\n", encoding="utf-8")
            obs_rows = [
                "# Observations — `EXP0018` Missingness & Omics Block-Dropout Stress (`Val` Only)",
                "",
                "| Model | Scenario | Uno C (Mean) | Delta Uno C | IBS | Delta IBS |",
                "|---|---|---:|---:|---:|---:|",
                *[
                    f"| `{r['model_id']}` | `{r['scenario']}` | `{r['uno_c_mean']:.4f}` | `{r['delta_uno_c']:+.4f}` | `{r['ibs_mean']:.4f}` | `{r['delta_ibs']:+.4f}` |"
                    for r in s30["exp0018"]["records"]
                ],
            ]
            (edir / "observations.md").write_text("\n".join(obs_rows) + "\n", encoding="utf-8")
            ev_path = f"07_Experiments/{eid}/observations.md"
        else:
            rel_keys = [k for k in s30["step030_releases"] if ("PP0002" in k if eid == "EXP0015" else "TxSens" in k)]
            sub_res = {k: s30["step030_releases"][k] for k in rel_keys}
            (edir / f"{eid}_tier1_and_release_summary.json").write_text(json.dumps(sub_res, indent=2) + "\n", encoding="utf-8")
            ev_path = f"07_Experiments/{eid}/{eid}_tier1_and_release_summary.json"

        row = {k: "" for k in fieldnames}
        row.update({
            "ExperimentID": eid, "RQ": sp["rq"], "ComparisonFactor": sp["factor"], "ParentComparison": sp["parent"],
            "ReleaseID": "REL0001", "ModelCandidate": sp["cand"], "ConfigPath": f"07_Experiments/{eid}/config.yaml",
            "ConfigHash": csha, "SourceCommit": source_commit, "Seed": ";".join(str(s) for s in sp["seeds"]),
            "RunIDs": f"RUN{eid.replace('EXP', '')}", "Start": "2026-11-29", "End": "2026-11-29",
            "StoppingReason": sp["status_reg"], "ValEvaluationIDs": f"EVAL_VAL_{eid}", "FailureReport": "None",
            "Conclusion": sp["conclusion"], "Owner": "Jahidul Islam", "Version": "v1.0.0",
            "Status": sp["status_reg"], "Created": "2026-11-29", "Updated": "2026-11-29", "EvidencePath": ev_path,
        })
        new_rows.append(row)

    with reg_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(existing + new_rows)

    # Consolidated STEP-030 summary markdown
    md = [
        "# `STEP-030` Sensitivity & Missingness Stress Summary (`Val`, Zero Test Exposure)",
        "",
        "## 1. `EXP0018` Key Findings (`MCAR / MAR / MNAR` + `Omics Block-Dropout`)",
        "- **MNAR (`52.5%` clinical tail corrupted):** `MODEL0013` (`0.6681`) & `MODEL0011` (`0.6701`) retain `+0.015–0.017` higher `Uno C` over `RSF_MICE` (`0.6532`) and `RSF_KNN` (`0.6540`).",
        "- **Whole-Omics Block Dropout (`-1e9` mask vs `LearnableToken`):** `MODEL0013` (`-1e9` mask) outperforms `MODEL0019` (`learnable_token`) by **`+0.0165`** on `mRNA_Drop` (`0.6536 vs 0.6371`), **`+0.0162`** on `CNA_Drop` (`0.6756 vs 0.6594`), and **`+0.0205`** on `Dual_Omics_Drop` (`0.6294 vs 0.6089`).",
        "",
        "## 2. `EXP0017` Stage 0–3 & `T=0` Boundary Check",
        f"- Removing `Stage IV` (`Train={s30['exp0017']['n_train_stage4_excluded']}`, `Val={s30['exp0017']['n_val_stage4_excluded']}`) changes `MODEL0013` by `-0.0006` `Uno C` (`0.6943 -> 0.6937`) while improving `IBS` (`0.1729 -> 0.1713`).",
        "",
        "## 3. `EXP0015 (PP0002)` & `EXP0016 (REL0001_TxSens)` Releases + Tier 1 RSF (`Train/Val` Only)",
        "| Variant | `n_clin_cat` | `top_k_genes` | Manifest SHA-256 | Tier 1 RSF Val Uno C | Tier 1 RSF Val IBS |",
        "|---|---:|---:|---|---:|---:|",
        *[
            f"| `{k}` | `{v['n_clin_cat']}` | `{v['top_k']}` | `{v['manifest_sha256'][:12]}...` | `{v['tier1_rsf_val_uno_c']:.4f}` | `{v['tier1_rsf_val_ibs']:.4f}` |"
            for k, v in s30["step030_releases"].items()
        ],
    ]
    (exp_root / "step030_sensitivity_summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return new_rows
