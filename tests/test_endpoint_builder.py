"""Unit tests for survival endpoint builder, competing risks, and horizon binary rules (STEP-015)."""

from __future__ import annotations

import unittest
from pathlib import Path

from src.relapse_net.features.endpoint_builder import (
    build_metabric_endpoints,
    build_scanb_os_endpoints,
    build_tcga_endpoints,
    horizon_binary_status,
)

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "03_Datasets" / "raw"


class TestEndpointBuilder(unittest.TestCase):
    def test_horizon_binary_censoring_mask_rules(self) -> None:
        # Relapse at or before 60m -> 1
        self.assertEqual(horizon_binary_status(24.5, 1, 60.0), 1)
        self.assertEqual(horizon_binary_status(60.0, 1, 60.0), 1)
        # Relapse AFTER 60m -> 0 at 60m horizon
        self.assertEqual(horizon_binary_status(72.0, 1, 60.0), 0)
        # Censored alive BEFORE 60m -> None (must not leak as 0!)
        self.assertIsNone(horizon_binary_status(35.0, 0, 60.0))
        # Censored alive AT/AFTER 60m -> 0
        self.assertEqual(horizon_binary_status(60.0, 0, 60.0), 0)
        # Competing death before 60m masked by default, 0 only under zero policy
        self.assertIsNone(horizon_binary_status(40.0, 0, 60.0, competing_event=2, competing_policy="exclude"))
        self.assertEqual(horizon_binary_status(40.0, 0, 60.0, competing_event=2, competing_policy="zero"), 0)
        with self.assertRaises(ValueError):
            horizon_binary_status(0.0, 1, 60.0)

    def test_live_ds0001_metabric_reconciliation_and_competing_risks(self) -> None:
        ds1 = RAW_DIR / "DS0001_brca_metabric"
        if not (ds1 / "data_clinical_patient.txt").is_file():
            self.skipTest("Local gitignored DS0001 files unavailable")

        with (ds1 / "data_mrna_illumina_microarray_zscores_ref_diploid_samples.txt").open(encoding="utf-8") as f:
            mrna_ids = set(f.readline().rstrip("\n").split("\t")[2:])
        with (ds1 / "data_cna.txt").open(encoding="utf-8") as f:
            cna_ids = set(f.readline().rstrip("\n").split("\t")[2:])
        omics_core = mrna_ids & cna_ids
        self.assertEqual(len(omics_core), 1980)

        primary = build_metabric_endpoints(
            ds1 / "data_clinical_patient.txt",
            eligible_ids=omics_core,
            clinical_sample_path=ds1 / "data_clinical_sample.txt",
            zero_time_policy="exclude_primary",
        )
        self.assertEqual(primary.raw_input_count, 1980)
        self.assertEqual(primary.retained_count, 1975)
        self.assertEqual(primary.invariant_t_rel_gt_t_os_count, 0)
        self.assertEqual(primary.excluded_counts["missing_rfs_status"], 1)
        self.assertEqual(primary.excluded_counts["zero_or_neg_rfs_alive"], 1)
        self.assertEqual(primary.excluded_counts["zero_or_neg_rfs_recurred"], 3)

        k0 = sum(1 for r in primary.records if r.competing_event == 0)
        k1 = sum(1 for r in primary.records if r.competing_event == 1)
        k2 = sum(1 for r in primary.records if r.competing_event == 2)
        self.assertEqual((k0, k1, k2), (744, 800, 431))

        # Optional epsilon sensitivity retains the 3 T=0 recurred patients
        eps_sens = build_metabric_endpoints(
            ds1 / "data_clinical_patient.txt",
            eligible_ids=omics_core,
            clinical_sample_path=ds1 / "data_clinical_sample.txt",
            zero_time_policy="epsilon_sensitivity",
        )
        self.assertEqual(eps_sens.retained_count, 1978)

        # Stage 4 sensitivity excludes 10 cases -> 1965
        non_stage4 = build_metabric_endpoints(
            ds1 / "data_clinical_patient.txt",
            eligible_ids=omics_core,
            clinical_sample_path=ds1 / "data_clinical_sample.txt",
            exclude_stage4=True,
        )
        self.assertEqual(non_stage4.retained_count, 1965)

    def test_live_ds0002_tcga_option_a_vs_sensitivity(self) -> None:
        ds2 = RAW_DIR / "DS0002_brca_tcga_pancan_2018"
        if not (ds2 / "data_clinical_patient.txt").is_file():
            self.skipTest("Local gitignored DS0002 files unavailable")

        with (ds2 / "data_mrna_seq_v2_rsem_zscores_ref_diploid_samples.txt").open(encoding="utf-8") as f:
            mrna_ids = set(x[:12] for x in f.readline().rstrip("\n").split("\t")[2:])
        with (ds2 / "data_cna.txt").open(encoding="utf-8") as f:
            cna_ids = set(x[:12] for x in f.readline().rstrip("\n").split("\t")[2:])
        omics_core = mrna_ids & cna_ids
        self.assertEqual(len(omics_core), 1068)

        opt_a = build_tcga_endpoints(ds2 / "data_clinical_patient.txt", eligible_ids=omics_core, endpoint="PFS", cohort_mode="option_a_clean")
        full = build_tcga_endpoints(ds2 / "data_clinical_patient.txt", eligible_ids=omics_core, endpoint="PFS", cohort_mode="full_sensitivity")
        self.assertEqual(opt_a.retained_count, 1016)
        self.assertEqual(sum(r.event for r in opt_a.records), 126)
        self.assertEqual(full.retained_count, 1053)
        self.assertEqual(sum(r.event for r in full.records), 143)
        self.assertEqual(full.invariant_t_rel_gt_t_os_count, 1)

    def test_live_ds0003_scanb_dedup_os(self) -> None:
        ds3 = RAW_DIR / "DS0003_scanb_gse96058"
        g1 = ds3 / "GSE96058-GPL11154_series_matrix.txt.gz"
        g2 = ds3 / "GSE96058-GPL18573_series_matrix.txt.gz"
        if not (g1.is_file() and g2.is_file()):
            self.skipTest("Local gitignored DS0003 files unavailable")

        res = build_scanb_os_endpoints([g1, g2])
        self.assertEqual(res.raw_input_count, 3409)
        self.assertEqual(res.excluded_counts["technical_replicate_repl_suffix"], 136)
        self.assertEqual(res.retained_count, 3273)
        self.assertEqual(sum(r.event for r in res.records), 336)


if __name__ == "__main__":
    unittest.main()
