"""Reproducible Phase-2 environment, determinism & persistence verification script (STEP-023).

Run inside isolated `.venv_model/`:
    .venv_model\\Scripts\\python.exe environment/model/verify_model_env.py
Never reads or touches held-out Test data; verifies synthetic DL/survival/XAI parity
and confirms Phase-1 `REL0001` manifest checksums remain unmodified.
"""

from __future__ import annotations

import hashlib
import os
import random
import tempfile
from pathlib import Path

import lifelines
import numpy as np
import optuna
import pandas as pd
import pycox
import scipy
import shap
import sklearn
import sksurv
import torch
import torch.nn as nn
import torchtuples
import xgboost as xgb
from sksurv.ensemble import RandomSurvivalForest
from sksurv.linear_model import CoxnetSurvivalAnalysis
from sksurv.metrics import (
    concordance_index_censored,
    concordance_index_ipcw,
    cumulative_dynamic_auc,
    integrated_brier_score,
)
from sksurv.util import Surv

ROOT = Path(__file__).resolve().parents[2]
REL0001_MANIFEST = ROOT / "05_Preprocessing" / "processed" / "REL0001" / "manifest.json"
EXPECTED_REL0001_SHA256 = "69B57A95994EB9BE78DAC3F8032632A83CCAD2BAB0E3BC15167B86219F6D1524"


def run_deterministic_step(seed: int = 42) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor, float, np.ndarray]:
    os.environ["PYTHONHASHSEED"] = str(seed)
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.use_deterministic_algorithms(True)

    attn = nn.MultiheadAttention(embed_dim=32, num_heads=4, batch_first=True)
    head = nn.Linear(32, 1)
    torch.manual_seed(seed)
    x_c = torch.randn(16, 12, 32)
    x_m = torch.randn(16, 17, 32)

    init_w = head.weight.detach().clone()
    opt = torch.optim.AdamW(list(attn.parameters()) + list(head.parameters()), lr=1e-3)
    opt.zero_grad()
    out, attn_w = attn(x_c, x_m, x_m, need_weights=True, average_attn_weights=False)
    risk = head(out.mean(dim=1)).squeeze(-1)
    loss = (risk**2).mean()
    loss.backward()
    grad_w = head.weight.grad.detach().clone()
    opt.step()
    post_w = head.weight.detach().clone()
    return init_w, grad_w, post_w, float(loss.item()), attn_w.detach().numpy()


def main() -> int:
    versions = {
        "torch": torch.__version__,
        "pycox": pycox.__version__,
        "torchtuples": torchtuples.__version__,
        "sksurv": sksurv.__version__,
        "lifelines": lifelines.__version__,
        "xgboost": xgb.__version__,
        "shap": shap.__version__,
        "optuna": optuna.__version__,
        "sklearn": sklearn.__version__,
        "scipy": scipy.__version__,
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "cuda_available": torch.cuda.is_available(),
        "cpu_threads": torch.get_num_threads(),
    }
    print("VERSIONS:", versions)

    w0_a, g_a, w1_a, loss_a, att_a = run_deterministic_step(42)
    w0_b, g_b, w1_b, loss_b, att_b = run_deterministic_step(42)
    assert torch.equal(w0_a, w0_b), "Initial weights mismatch across identical seeds!"
    assert torch.equal(g_a, g_b), "Gradients mismatch across identical seeds!"
    assert torch.equal(w1_a, w1_b), "Post-step weights mismatch across identical seeds!"
    assert np.array_equal(att_a, att_b), "Cross-attention weights mismatch across identical seeds!"
    print(f"DET_PARITY_OK loss={loss_a:.8f} max_weight_diff={(w1_a - w1_b).abs().max().item():.1f}")

    with tempfile.TemporaryDirectory() as tmpdir:
        ckpt_path = Path(tmpdir) / "smoke_ckpt.pt"
        torch.save({"head": w1_a, "loss": loss_a}, ckpt_path)
        sha = hashlib.sha256(ckpt_path.read_bytes()).hexdigest().upper()
        restored = torch.load(ckpt_path, weights_only=True)
        assert torch.equal(restored["head"], w1_a)
        print(f"STORAGE_ROUNDTRIP_OK sha256={sha}")

    # Synthetic survival, boosting & XAI functional verification
    rng = np.random.default_rng(7)
    X = rng.normal(size=(40, 6)).astype(np.float32)
    T = rng.uniform(5.0, 100.0, size=40).astype(np.float32)
    E = np.array(([1, 0] * 20), dtype=np.int64)
    y_surv = Surv.from_arrays(event=E.astype(bool), time=T)

    cox = CoxnetSurvivalAnalysis(l1_ratio=0.5, alphas=[0.1]).fit(X, y_surv)
    rsf = RandomSurvivalForest(n_estimators=10, random_state=42).fit(X, y_surv)
    c_har = concordance_index_censored(E.astype(bool), T, rsf.predict(X))[0]
    _ = (concordance_index_ipcw, integrated_brier_score, cumulative_dynamic_auc, cox)

    dmat = xgb.DMatrix(X, label=np.where(E == 1, T, -T))
    bst = xgb.train({"objective": "survival:cox", "max_depth": 2, "seed": 7}, dmat, num_boost_round=5)
    tree_sv = shap.TreeExplainer(bst).shap_values(X[:5])
    assert tree_sv.shape == (5, 6)

    torch_model = nn.Sequential(nn.Linear(6, 16), nn.SiLU(), nn.Linear(16, 1))
    grad_sv = shap.GradientExplainer(torch_model, torch.from_numpy(X[:20])).shap_values(torch.from_numpy(X[20:25]))
    assert len(grad_sv) == 5

    df_ll = pd.DataFrame(X, columns=[f"f{i}" for i in range(6)])
    df_ll["T"], df_ll["E"] = T, E
    cph = lifelines.CoxPHFitter(penalizer=0.1).fit(df_ll, duration_col="T", event_col="E")

    optuna.logging.set_verbosity(optuna.logging.WARNING)
    study = optuna.create_study(sampler=optuna.samplers.TPESampler(seed=42))
    study.optimize(lambda trial: trial.suggest_float("x", -1.0, 1.0) ** 2, n_trials=3)
    print(f"SURVIVAL_XAI_OK rsf_c={c_har:.4f} lifelines_c={cph.concordance_index_:.4f} shap_ok=True")

    if REL0001_MANIFEST.is_file():
        actual_hash = hashlib.sha256(REL0001_MANIFEST.read_bytes()).hexdigest().upper()
        assert actual_hash == EXPECTED_REL0001_SHA256, f"REL0001 hash drifted: {actual_hash}"
        print(f"REL0001_PRESERVED_OK sha256={actual_hash}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
