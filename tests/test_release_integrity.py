"""Release integrity & train-only fit-isolation tests for REL0001 materialization (STEP-021 / G08)."""

from __future__ import annotations

import json
import pickle
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from src.relapse_net.features.leakage_firewall import assert_valid_predictor_partition
from src.relapse_net.preprocessing.materialize_release import (
    CLINICAL_BRANCH_COLS,
    MOLECULAR_STRUCT_COLS,
    fit_and_transform_partitions,
    load_split_partitions,
    sha256_file,
)

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "05_Preprocessing" / "configs" / "PP0001.yaml"
SPLIT_MANIFEST = ROOT / "03_Datasets" / "splits" / "SPLIT0001" / "manifest.csv"
FIT_STATE_PKL = ROOT / "05_Preprocessing" / "fit_states" / "PP0001_fit_state.pkl"
RELEASE_DIR = ROOT / "05_Preprocessing" / "processed" / "REL0001"
RELEASE_MANIFEST = RELEASE_DIR / "manifest.json"


def _make_synthetic_bundle(seed: int = 19, *, poison_test: bool = False):
    rng = np.random.default_rng(seed)

    def _clin(n: int, base_shift: float = 0.0) -> pd.DataFrame:
        return pd.DataFrame({
            "AGE_AT_DIAGNOSIS": rng.uniform(35.0, 80.0, n) + base_shift,
            "TUMOR_SIZE": rng.uniform(5.0, 50.0, n) + base_shift,
            "LYMPH_NODES_EXAMINED_POSITIVE": rng.integers(0, 10, n).astype(float),
            "NPI": rng.uniform(2.0, 6.0, n),
            "NPI_CANONICAL": rng.uniform(2.0, 6.0, n),
            "TMB_NONSYNONYMOUS": rng.uniform(0.0, 12.0, n),
            "GRADE": rng.choice(["1", "2", "3"], n),
            "TUMOR_STAGE": rng.choice(["1", "2", "3"], n),
            "CELLULARITY": rng.choice(["Low", "Moderate", "High"], n),
            "INFERRED_MENOPAUSAL_STATE": rng.choice(["Pre", "Post"], n),
            "LATERALITY": rng.choice(["Left", "Right"], n),
            "HISTOLOGICAL_SUBTYPE": rng.choice(["Ductal/NST", "Lobular"], n),
            "ONCOTREE_CODE": rng.choice(["IDC", "ILC"], n),
            "ER_STATUS": rng.choice(["Positive", "Negative"], n),
            "ER_IHC": rng.choice(["Positive", "Negative"], n),
            "PR_STATUS": rng.choice(["Positive", "Negative"], n),
            "HER2_STATUS": rng.choice(["Positive", "Negative"], n),
            "HER2_SNP6": rng.choice(["GAIN", "NEUTRAL", "LOSS"], n),
            "THREEGENE": rng.choice(["ER+/HER2- Low Prolif", "ER-/HER2-"], n),
            "CLAUDIN_SUBTYPE": rng.choice(["LumA", "LumB", "Basal"], n),
            "INTCLUST": rng.choice(["1", "3", "4ER+", "10"], n),
        })

    def _omics(n: int, n_genes: int = 12, shift: float = 0.0) -> pd.DataFrame:
        arr = rng.normal(shift, 1.0, size=(n, n_genes))
        arr[:, 0] *= 4.0
        return pd.DataFrame(arr, columns=[f"G{i:02d}" for i in range(n_genes)])

    with CONFIG_PATH.open("r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    cfg["clinical"]["min_cat_freq"] = 1
    cfg["omics"]["mrna"]["top_k_genes"] = 6
    cfg["omics"]["cna"]["top_k_genes"] = 6

    tr_c, va_c, te_c = _clin(30), _clin(10), _clin(10, base_shift=5000.0 if poison_test else 0.0)
    tr_m, va_m, te_m = _omics(30), _omics(10), _omics(10, shift=500.0 if poison_test else 0.0)
    tr_a, va_a, te_a = _omics(30), _omics(10), _omics(10, shift=-500.0 if poison_test else 0.0)
    if poison_test:
        # Even dropping a full modality block in Test must never alter Train fit or Val transform!
        te_m.loc[:, :] = np.nan

    ep = {
        part: (
            np.full(n, 50.0, dtype=np.float32),
            np.zeros(n, dtype=np.int64),
            np.zeros(n, dtype=np.int64),
        )
        for part, n in (("train", 30), ("val", 10), ("test", 10))
    }
    pids = {part: [f"{part}_{i}" for i in range(n)] for part, n in (("train", 30), ("val", 10), ("test", 10))}
    return fit_and_transform_partitions(
        config=cfg,
        train_clin_df=tr_c,
        val_clin_df=va_c,
        test_clin_df=te_c,
        train_mrna_df=tr_m,
        val_mrna_df=va_m,
        test_mrna_df=te_m,
        train_cna_df=tr_a,
        val_cna_df=va_a,
        test_cna_df=te_a,
        endpoints_by_partition=ep,
        pids_by_partition=pids,
    )


class TestMaterializeSyntheticIsolation(unittest.TestCase):
    def test_test_poisoning_zero_effect_on_fit_state_and_val(self) -> None:
        c1, m1, a1, out1 = _make_synthetic_bundle(seed=29, poison_test=False)
        c2, m2, a2, out2 = _make_synthetic_bundle(seed=29, poison_test=True)

        assert c1.state_ is not None and c2.state_ is not None
        assert m1.state_ is not None and m2.state_ is not None
        assert a1.state_ is not None and a2.state_ is not None
        self.assertEqual(c1.state_.fit_state_hash(), c2.state_.fit_state_hash())
        self.assertEqual(m1.state_.fit_state_hash(), m2.state_.fit_state_hash())
        self.assertEqual(a1.state_.fit_state_hash(), a2.state_.fit_state_hash())

        np.testing.assert_array_equal(out1["val"].clinical.numeric_matrix, out2["val"].clinical.numeric_matrix)
        np.testing.assert_array_equal(out1["val"].clinical.categorical_ids, out2["val"].clinical.categorical_ids)
        np.testing.assert_array_equal(out1["val"].mrna.matrix, out2["val"].mrna.matrix)
        np.testing.assert_array_equal(out1["val"].cna.matrix, out2["val"].cna.matrix)

        # Missing mRNA block in poisoned test emits mask == 0.0 and exactly 0.0 features
        self.assertTrue(np.all(out2["test"].mrna.block_present_mask == 0.0))
        self.assertTrue(np.all(out2["test"].mrna.matrix == 0.0))


class TestRealREL0001Integrity(unittest.TestCase):
    @unittest.skipUnless(RELEASE_MANIFEST.is_file() and FIT_STATE_PKL.is_file(), "REL0001 not materialized locally")
    def test_real_rel0001_schema_isolation_and_hashes(self) -> None:
        manifest = json.loads(RELEASE_MANIFEST.read_text(encoding="utf-8"))
        with CONFIG_PATH.open("r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f)

        self.assertEqual(manifest["release_id"], "REL0001")
        self.assertEqual(manifest["preprocessing_id"], "PP0001")
        self.assertEqual(manifest["fit_partition"], "train")
        self.assertEqual(manifest["config_hash"], sha256_file(CONFIG_PATH))
        self.assertEqual(manifest["split_manifest_hash"], sha256_file(SPLIT_MANIFEST))

        with FIT_STATE_PKL.open("rb") as f:
            fit_payload = pickle.load(f)
        self.assertEqual(fit_payload["fit_partition"], "train")
        self.assertEqual(fit_payload["clinical_state"].fit_partition, "train")
        self.assertEqual(fit_payload["clinical_state"].n_fit_rows, 1385)
        self.assertEqual(fit_payload["mrna_state"].fit_partition, "train")
        self.assertEqual(fit_payload["cna_state"].fit_partition, "train")

        assert_valid_predictor_partition(CLINICAL_BRANCH_COLS, MOLECULAR_STRUCT_COLS, dataset_id="DS0001")
        schema = manifest["schema"]
        self.assertEqual(schema["numeric_feature_names"], cfg["clinical"]["numeric_columns"])
        self.assertEqual(schema["categorical_feature_names"], cfg["clinical"]["categorical_columns"])
        self.assertLessEqual(schema["mrna_selected_genes_count"], 4096)
        self.assertLessEqual(schema["cna_selected_genes_count"], 4096)

        split_parts = load_split_partitions(SPLIT_MANIFEST)
        seen_pids: set[str] = set()
        expected_counts = {"train": (1385, 563, 302), "val": (295, 118, 64), "test": (295, 119, 65)}

        for part, (exp_n, exp_rel, exp_comp) in expected_counts.items():
            c_path = RELEASE_DIR / f"{part}_clinical.npz"
            o_path = RELEASE_DIR / f"{part}_omics.npz"
            self.assertEqual(sha256_file(c_path), manifest["files_sha256"][c_path.name])
            self.assertEqual(sha256_file(o_path), manifest["files_sha256"][o_path.name])

            with np.load(c_path, allow_pickle=False) as c_npz, np.load(o_path, allow_pickle=False) as o_npz:
                pids = list(c_npz["patient_ids"])
                self.assertEqual(pids, split_parts[part])
                self.assertEqual(list(o_npz["patient_ids"]), split_parts[part])
                self.assertEqual(len(pids), exp_n)
                self.assertFalse(seen_pids & set(pids))
                seen_pids.update(pids)

                self.assertEqual(int(np.sum(c_npz["e_rfs"] == 1)), exp_rel)
                self.assertEqual(int(np.sum(c_npz["k_competing"] == 2)), exp_comp)
                self.assertTrue(np.all(c_npz["t_rfs_months"] > 0.0))

                for key in ("numeric_matrix", "missing_flags", "t_rfs_months"):
                    arr = c_npz[key]
                    self.assertFalse(np.any(np.isnan(arr)))
                    self.assertTrue(np.all(np.isfinite(arr)))

                for key in ("mrna_matrix", "mrna_block_mask", "cna_matrix", "cna_block_mask"):
                    arr = o_npz[key]
                    self.assertFalse(np.any(np.isnan(arr)))
                    self.assertTrue(np.all(np.isfinite(arr)))

                zero_mrna = o_npz["mrna_block_mask"] == 0.0
                if np.any(zero_mrna):
                    self.assertTrue(np.all(o_npz["mrna_matrix"][zero_mrna] == 0.0))
                zero_cna = o_npz["cna_block_mask"] == 0.0
                if np.any(zero_cna):
                    self.assertTrue(np.all(o_npz["cna_matrix"][zero_cna] == 0.0))

        self.assertEqual(len(seen_pids), 1975)


if __name__ == "__main__":
    unittest.main()
