"""CSV-only calibrated comparison, global maxima and shared visual styles."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from hpv.calibrations import comparison_calibrated_tr4_tr6_tr8 as comparison


class CalibratedComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.object(comparison.shared, "observations", side_effect=AssertionError("Use CSV observations only")):
            cls.sources, cls.obs, cls.predictions, cls.files, cls.omegas = comparison.load_data()

    def test_correct_calibration_sources_and_original_Tr4_reference(self):
        self.assertEqual(self.sources["Tr6"].name, "run_20261112_184442")
        self.assertEqual(self.sources["Tr8"].name, "run_20261112_191450")
        self.assertEqual(self.obs["mask"].sum(), 31)
        self.assertFalse(self.obs["mask"][0, 3])
        for candidate in comparison.shared.CANDIDATES:
            np.testing.assert_array_equal(self.predictions[candidate + "_A16", "Tr4"], self.predictions[candidate + "_B16", "Tr4"])
            for group in comparison.shared.GROUPS:
                key = candidate + "_" + group
                np.testing.assert_array_equal(self.predictions[key, "Tr6"], self.predictions[key, "Tr8"])
                self.assertEqual(self.files[key, "Tr6"].name, key + "_predictions.csv")

    def test_global_maximum_maps_to_the_actual_year_and_indicator(self):
        first, second = np.zeros((8, 4)), np.zeros((8, 4))
        first[0, 0], first[5, 2] = 1., 9.
        metrics = comparison.difference_metrics(first, second, np.arange(2016, 2024))
        self.assertEqual(metrics["year_max_abs_difference"], 2021)
        self.assertEqual(metrics["indicator_max_abs_difference"], "HSIL")
        self.assertEqual(metrics["max_abs_difference"], 9.)
        self.assertEqual(metrics["MAE"], 10/32)
        self.assertAlmostEqual(metrics["RMSE"], np.sqrt(82/32))
        self.assertEqual(metrics["n_predictions"], 32)
        self.assertEqual(metrics["n_years"], 8)
        zero = comparison.difference_metrics(second, second, np.arange(2016, 2024))
        self.assertEqual(zero["year_max_abs_difference"], "")
        self.assertEqual(zero["indicator_max_abs_difference"], "")

    def test_metric_tables_exclude_absent_observation_but_compare_all_predictions(self):
        for candidate in comparison.shared.CANDIDATES:
            for group in comparison.shared.GROUPS:
                scenario = candidate + "_" + group
                fit, differences = comparison.metric_tables(scenario, self.obs, self.predictions, self.files, self.omegas[group])
                self.assertEqual(len(fit), 15)
                self.assertEqual(len(differences), 15)
                for row in fit:
                    self.assertEqual(row["n_observations"], 31 if row["indicator"] == "ALL" else 7 if row["indicator"] == "CC" else 8)
                for row in differences:
                    self.assertEqual(row["n_predictions"], 32 if row["indicator"] == "ALL" else 8)
                    if row["comparison"] == "Tr8-Tr6":
                        self.assertEqual(row["MAE"], 0.)
                        self.assertEqual(row["RMSE"], 0.)
                        self.assertEqual(row["max_abs_difference"], 0.)

    def test_figures_reuse_exact_model_styles_and_common_vertical_limits(self):
        from matplotlib.figure import Figure
        limits = 1.08 * np.max(np.vstack([np.nan_to_num(self.obs["counts"]), *self.predictions.values()]), axis=0)
        def inspect(figure, stream, **kwargs):
            self.assertEqual(len(figure.axes), 4)
            for j, axis in enumerate(figure.axes):
                self.assertEqual(axis.get_ylim(), (0., limits[j]))
                for line, model in zip(axis.lines, comparison.shared.MODELS):
                    expected = comparison.shared.MODEL_STYLES[model]
                    self.assertEqual(line.get_color(), expected["color"])
                    self.assertEqual(line.get_linestyle(), expected["linestyle"])
                    self.assertEqual(line.get_linewidth(), expected["linewidth"])
                np.testing.assert_array_equal(axis.collections[0].get_facecolors()[0], [0., 0., 0., 1.])
            stream.write(b"test figure")
        with patch.object(Figure, "savefig", inspect):
            for candidate in comparison.shared.CANDIDATES:
                for group in comparison.shared.GROUPS:
                    comparison.make_figure(candidate + "_" + group, self.obs, self.predictions, limits, True)

    def test_missing_calibration_summary_never_falls_back_to_waning_simulations(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(FileNotFoundError):
                comparison.load_data(tr6=Path(directory))


if __name__ == "__main__":
    unittest.main()
