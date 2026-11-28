"""Synthetic unit tests proving zero Val/Test fit contamination (STEP-019)."""

from __future__ import annotations

import ast
import inspect
import unittest

import numpy as np
import pandas as pd

from src.relapse_net.features.leakage_firewall import LeakageViolationError
from src.relapse_net.preprocessing import omics, tabular
from src.relapse_net.preprocessing.omics import FitIsolatedOmicsPreprocessor
from src.relapse_net.preprocessing.tabular import (
    MISSING_TOKEN_ID,
    UNK_TOKEN_ID,
    FitIsolatedClinicalPreprocessor,
)


def _make_synthetic_clinical(n: int = 24, seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    df = pd.DataFrame({
        "AGE_AT_DIAGNOSIS": rng.uniform(35.0, 80.0, size=n),
        "TUMOR_SIZE": rng.uniform(8.0, 60.0, size=n),
        "LYMPH_NODES_EXAMINED_POSITIVE": rng.integers(0, 12, size=n).astype(float),
        "CLAUDIN_SUBTYPE": rng.choice(["LumA", "LumB", "Basal", "Her2"], size=n),
        "ER_STATUS": rng.choice(["Positive", "Negative"], size=n),
    })
    df.loc[0:2, "TUMOR_SIZE"] = np.nan
    df.loc[3:4, "CLAUDIN_SUBTYPE"] = np.nan
    return df


def _make_synthetic_omics(n_samples: int = 20, n_genes: int = 12, seed: int = 11) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    data = rng.normal(0.0, 1.0, size=(n_samples, n_genes))
    # Inject strong unsupervised spread on gene G00..G03 so MAD selection is deterministic
    data[:, 0] *= 5.0
    data[:, 1] *= 4.0
    cols = [f"G{i:02d}" for i in range(n_genes)]
    df = pd.DataFrame(data, columns=cols)
    df.loc[0, "G02"] = np.nan
    return df


class TestFitIsolatedPreprocessing(unittest.TestCase):
    def test_transform_before_fit_raises(self) -> None:
        df = _make_synthetic_clinical()
        prep = FitIsolatedClinicalPreprocessor(
            numeric_cols=["AGE_AT_DIAGNOSIS", "TUMOR_SIZE", "LYMPH_NODES_EXAMINED_POSITIVE"],
            categorical_cols=["CLAUDIN_SUBTYPE", "ER_STATUS"],
        )
        with self.assertRaises(RuntimeError):
            prep.transform(df)

        om = FitIsolatedOmicsPreprocessor()
        with self.assertRaises(RuntimeError):
            om.transform(_make_synthetic_omics())

    def test_leakage_firewall_blocks_target_or_treatment_columns(self) -> None:
        df = _make_synthetic_clinical()
        df["RFS_MONTHS"] = 50.0
        bad_prep = FitIsolatedClinicalPreprocessor(
            numeric_cols=["AGE_AT_DIAGNOSIS", "RFS_MONTHS"],
            categorical_cols=["CLAUDIN_SUBTYPE"],
            dataset_id="DS0001",
            clinical_branch_cols=["AGE_AT_DIAGNOSIS", "RFS_MONTHS"],
            molecular_struct_cols=["CLAUDIN_SUBTYPE"],
        )
        with self.assertRaises(LeakageViolationError):
            bad_prep.fit(df)

        df["CHEMOTHERAPY"] = "YES"
        tx_prep = FitIsolatedClinicalPreprocessor(
            numeric_cols=["AGE_AT_DIAGNOSIS"],
            categorical_cols=["CHEMOTHERAPY"],
            dataset_id="DS0001",
            clinical_branch_cols=["AGE_AT_DIAGNOSIS", "CHEMOTHERAPY"],
            molecular_struct_cols=[],
        )
        with self.assertRaises(LeakageViolationError):
            tx_prep.fit(df)

    def test_clinical_fit_state_completely_isolated_from_test_rows(self) -> None:
        train_df = _make_synthetic_clinical(n=30, seed=1)
        val_a = _make_synthetic_clinical(n=10, seed=2)
        val_b = val_a.copy()
        val_b["AGE_AT_DIAGNOSIS"] = 9999.0  # Extreme distribution perturbation
        val_b["CLAUDIN_SUBTYPE"] = "BRAND_NEW_UNSEEN_CAT"

        for imp in ("median", "knn", "iterative_ridge"):
            for sc in ("standard", "robust", "quantile"):
                with self.subTest(imputer=imp, scaler=sc):
                    p1 = FitIsolatedClinicalPreprocessor(
                        numeric_cols=["AGE_AT_DIAGNOSIS", "TUMOR_SIZE", "LYMPH_NODES_EXAMINED_POSITIVE"],
                        categorical_cols=["CLAUDIN_SUBTYPE", "ER_STATUS"],
                        clinical_branch_cols=["AGE_AT_DIAGNOSIS", "TUMOR_SIZE", "LYMPH_NODES_EXAMINED_POSITIVE"],
                        molecular_struct_cols=["CLAUDIN_SUBTYPE", "ER_STATUS"],
                        log1p_cols=["TUMOR_SIZE", "LYMPH_NODES_EXAMINED_POSITIVE"],
                        imputer_strategy=imp,
                        scaler_strategy=sc,
                        min_cat_freq=2,
                    ).fit(train_df)
                    p2 = FitIsolatedClinicalPreprocessor(
                        numeric_cols=["AGE_AT_DIAGNOSIS", "TUMOR_SIZE", "LYMPH_NODES_EXAMINED_POSITIVE"],
                        categorical_cols=["CLAUDIN_SUBTYPE", "ER_STATUS"],
                        clinical_branch_cols=["AGE_AT_DIAGNOSIS", "TUMOR_SIZE", "LYMPH_NODES_EXAMINED_POSITIVE"],
                        molecular_struct_cols=["CLAUDIN_SUBTYPE", "ER_STATUS"],
                        log1p_cols=["TUMOR_SIZE", "LYMPH_NODES_EXAMINED_POSITIVE"],
                        imputer_strategy=imp,
                        scaler_strategy=sc,
                        min_cat_freq=2,
                    ).fit(train_df)

                    assert p1.state_ is not None and p2.state_ is not None
                    self.assertEqual(p1.state_.fit_state_hash(), p2.state_.fit_state_hash())

                    res_a = p1.transform(val_a)
                    res_b = p2.transform(val_b)
                    # State remains identical even after transforming radically shifted val_b
                    self.assertEqual(p1.state_.fit_state_hash(), p2.state_.fit_state_hash())
                    self.assertFalse(np.isnan(res_a.numeric_matrix).any())
                    self.assertFalse(np.isnan(res_b.numeric_matrix).any())
                    # Unseen test category deterministically maps to UNK_TOKEN_ID
                    self.assertTrue(np.all(res_b.categorical_ids[:, 0] == UNK_TOKEN_ID))
                    # Missing values map to MISSING_TOKEN_ID and flag=1
                    self.assertEqual(res_a.missing_flags[0, 1], 1.0)
                    self.assertEqual(int(res_a.categorical_ids[3, 0]), MISSING_TOKEN_ID)

    def test_omics_unsupervised_fit_isolation_winsorization_and_block_mask(self) -> None:
        train_om = _make_synthetic_omics(n_samples=30, n_genes=10, seed=5)
        # Inject one high-NaN gene (50% NaN > 20%) and one whole-block-missing training patient
        train_om.loc[0:14, "G09"] = np.nan
        train_om.loc[29, :] = np.nan

        test_om = _make_synthetic_omics(n_samples=5, n_genes=10, seed=9)
        test_om.loc[0, "G00"] = 38010.11  # Extreme TCGA-like outlier -> winsorized to train bound!
        test_om.loc[4, :] = np.nan        # Whole missing modality block -> mask=0 & matrix zero!

        om_fit = FitIsolatedOmicsPreprocessor(
            max_nan_rate_train=0.20,
            winsor_quantiles=(0.01, 0.99),
            filter_method="mad",
            top_k_genes=6,
            scale_mode="zscore",
        ).fit(train_om)

        assert om_fit.state_ is not None
        self.assertEqual(len(om_fit.state_.selected_genes), 6)
        self.assertNotIn("G09", om_fit.state_.selected_genes)  # High-NaN dropped via train only
        self.assertIn("G00", om_fit.state_.selected_genes)     # High-MAD retained

        hash_before = om_fit.state_.fit_state_hash()
        res_test = om_fit.transform(test_om)
        self.assertEqual(om_fit.state_.fit_state_hash(), hash_before)
        self.assertEqual(res_test.matrix.shape, (5, 6))
        self.assertFalse(np.isnan(res_test.matrix).any())
        # Outlier clipped below raw z-score magnitude (<10 rather than >1000)
        self.assertLess(float(np.max(np.abs(res_test.matrix[0]))), 10.0)
        # Whole-block missing patient gets mask=0 and exact zeros
        self.assertEqual(float(res_test.block_present_mask[4]), 0.0)
        self.assertTrue(np.all(res_test.matrix[4] == 0.0))
        self.assertEqual(float(res_test.block_present_mask[0]), 1.0)

    def test_zero_survival_outcome_import_or_peeking_in_preprocessing(self) -> None:
        for mod in (tabular, omics):
            tree = ast.parse(inspect.getsource(mod))
            lits = [
                n.value
                for n in ast.walk(tree)
                if isinstance(n, ast.Constant) and isinstance(n.value, str)
            ]
            joined = "\n".join(lits)
            for forbidden in ("RFS_MONTHS", "RFS_STATUS", "PFS_MONTHS", "DFS_MONTHS", "OS_MONTHS", "endpoint_builder"):
                self.assertNotIn(forbidden, joined)


if __name__ == "__main__":
    unittest.main()
