"""Arithmetic and data-alignment checks; never import or execute a simulator."""
import csv
from datetime import datetime
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from hpv.calibrations import comparison_tr4_tr6_tr8 as comparison


class ComparisonTests(unittest.TestCase):
    def test_MAPE_excludes_missing_and_zero_observations_only(self):
        result = comparison.fit_metrics(np.array([12., 3., 50., 16.]),
            np.array([10., 0., np.nan, 20.]), np.array([True, True, False, True]))
        self.assertEqual(result["n_observations"], 3)
        self.assertEqual(result["n_MAPE"], 2)
        self.assertEqual(result["MAE"], 3.)
        self.assertAlmostEqual(result["RMSE"], np.sqrt(29/3))
        self.assertEqual(result["MAPE_percent"], 20.)

    def test_curve_errors_use_all_years_and_report_maximum(self):
        result = comparison.curve_metrics([3., 4., 7.], [1., 5., 3.], [2016, 2017, 2018])
        self.assertEqual(result["n_years"], 3)
        self.assertAlmostEqual(result["MAE"], 7/3)
        self.assertAlmostEqual(result["RMSE"], np.sqrt(7))
        self.assertEqual(result["max_abs_difference"], 4.)
        self.assertEqual(result["year_max_abs_difference"], 2018)
        same = comparison.curve_metrics([1., 2.], [1., 2.], [2016, 2017])
        self.assertEqual(same["year_max_abs_difference"], "")

    def test_loader_aligns_rows_and_rejects_duplicates_and_invented_CC(self):
        obs = comparison.observations()
        counts = np.arange(32, dtype=float).reshape(8, 4)
        rows = [dict(year=int(year), indicator=indicator, denominator=float(obs["denominators"][i]),
                     observed=float(obs["counts"][i,j]) if obs["mask"][i,j] else "",
                     predicted=counts[i,j], included=str(bool(obs["mask"][i,j])))
                for i, year in enumerate(obs["years"]) for j, indicator in enumerate(comparison.INDICATORS)]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "predictions.csv"
            def save(values):
                with path.open("w", encoding="utf-8", newline="") as stream:
                    writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
                    writer.writeheader()
                    writer.writerows(values)
            save(list(reversed(rows)))
            np.testing.assert_array_equal(comparison.load_predictions(path, obs), counts)
            save(rows + [rows[0]])
            with self.assertRaisesRegex(ValueError, "duplicate"):
                comparison.load_predictions(path, obs)
            rows[3]["observed"] = "0"
            save(rows)
            with self.assertRaisesRegex(ValueError, "observations differ"):
                comparison.load_predictions(path, obs)

    def test_run_collision_creates_new_folder_preserving_existing_contents(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(comparison, "ROOT", Path(directory)), patch.object(comparison, "datetime") as clock:
                clock.now.return_value = datetime(2026, 11, 12, 18, 30, 0)
                first = comparison.create_run_directory()
                (first / "previous.png").write_bytes(b"previous")
                second = comparison.create_run_directory()
            self.assertEqual(first.parent, Path(directory) / "results/vs_Tr4_Tr6_Tr8/calibration/F1_G_waning_HPV16_vs_SICAM")
            self.assertEqual(second.name, first.name + "_01")
            self.assertEqual((first / "previous.png").read_bytes(), b"previous")
            self.assertEqual(list(second.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
