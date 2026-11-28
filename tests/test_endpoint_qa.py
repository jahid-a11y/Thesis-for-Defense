"""Unit tests for STEP-017 Reverse-KM, Aalen-Johansen CIF & STEP-018 FEATREL integrity."""

from __future__ import annotations

import csv
import unittest
from pathlib import Path

from src.relapse_net.features.endpoint_builder import build_metabric_endpoints
from src.relapse_net.features.endpoint_qa import (
    aalen_johansen_cif,
    km_cumulative_incidence,
    reverse_km_quantiles,
)

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "03_Datasets" / "raw"


class TestEndpointQA(unittest.TestCase):
    def test_synthetic_reverse_km_and_aalen_johansen_math(self) -> None:
        # 4 patients: t=10(event1), t=20(comp2), t=30(cens0), t=40(cens0)
        durations = [10.0, 20.0, 30.0, 40.0]
        events = [1, 0, 0, 0]
        comp = [1, 2, 0, 0]

        q25, med, q75 = reverse_km_quantiles(durations, events)
        # Censoring events happen at 20 (at_risk=3 -> s=2/3=0.667), 30 (at_risk=2 -> s=1/3=0.333), 40 (s=0)
        self.assertEqual((q25, med, q75), (20.0, 30.0, 40.0))

        # Naive KM cumulative incidence at t=15: 1/4 = 0.25
        self.assertEqual(km_cumulative_incidence(durations, events, (15.0, 35.0)), {15: 0.25, 35: 0.25})
        # Aalen-Johansen CIF: at t=10 e1=1/4=0.25, S=0.75; at t=20 e2=1/3 -> cif2=0.75*(1/3)=0.25
        cif = aalen_johansen_cif(durations, comp, (15.0, 35.0))
        self.assertEqual(cif[15], (0.25, 0.0))
        self.assertEqual(cif[35], (0.25, 0.25))

    def test_live_ds0001_reverse_km_and_cif_bias(self) -> None:
        ds1 = RAW_DIR / "DS0001_brca_metabric"
        if not (ds1 / "data_clinical_patient.txt").is_file():
            self.skipTest("Local gitignored DS0001 files unavailable")

        with (ds1 / "data_mrna_illumina_microarray_zscores_ref_diploid_samples.txt").open(encoding="utf-8") as f:
            mrna = set(f.readline().rstrip("\n").split("\t")[2:])
        with (ds1 / "data_cna.txt").open(encoding="utf-8") as f:
            cna = set(f.readline().rstrip("\n").split("\t")[2:])
        res = build_metabric_endpoints(
            ds1 / "data_clinical_patient.txt",
            eligible_ids=mrna & cna,
            clinical_sample_path=ds1 / "data_clinical_sample.txt",
        )
        d = [r.duration_months for r in res.records]
        e = [r.event for r in res.records]
        k = [r.competing_event for r in res.records]

        q25, med, q75 = reverse_km_quantiles(d, e)
        self.assertAlmostEqual(med or 0.0, 155.4, places=1)
        km = km_cumulative_incidence(d, e)
        cif = aalen_johansen_cif(d, k)
        # Competing non-relapse mortality makes naive KM > CIF relapse at every horizon
        self.assertGreater(km[120], cif[120][0])
        self.assertAlmostEqual(cif[120][0], 0.3554, places=4)
        self.assertAlmostEqual(cif[120][1], 0.1163, places=4)

    def test_feature_releases_registry_hashes_if_populated(self) -> None:
        fr_csv = ROOT / "04_Features_Endpoints" / "feature_releases.csv"
        with fr_csv.open("r", encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        if not rows:
            self.skipTest("feature_releases.csv not yet populated")
        from src.relapse_net.features.endpoint_qa import sha256_file

        expected_bl = sha256_file(ROOT / "04_Features_Endpoints" / "leakage_firewall.csv")
        expected_fm = sha256_file(ROOT / "04_Features_Endpoints" / "features.csv")
        for row in rows:
            self.assertEqual(row["LeakageBlacklistHash"], expected_bl)
            self.assertEqual(row["FeatureMapHash"], expected_fm)


if __name__ == "__main__":
    unittest.main()
