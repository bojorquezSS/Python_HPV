"""Saved-data-only checks of restored panel layout, markers and physical units."""
import unittest
import numpy as np
from matplotlib import rc_context

from hpv.calibrations.tr4.selected import weighted_coverage_figures as plots


class ReplotWeightedCoverageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = {label: plots.load_saved(label, plots.ROOT / "results/Tr4/calibracion" / label / "run_20261113_181039")
                    for label in ("F1", "G")}
        cls.limits = plots.common_limits(cls.data)

    def test_saved_current_predictions_and_exact_original_primary_colors(self):
        self.assertAlmostEqual(self.data["F1"]["predicted"][0, 0], 26338.088381718037)
        self.assertAlmostEqual(self.data["G"]["predicted"][0, 0], 26795.54, delta=.01)
        for item in self.data.values():
            self.assertEqual(item["style"]["color"], "#c44048")
            self.assertEqual(item["style"]["titles"], ("HPV femenino", "LSIL", "HSIL", "CC"))
            self.assertEqual(item["mask"].sum(), 31)
            self.assertTrue(np.isnan(item["observed"][0, 3]))
            self.assertEqual(item["calendar"][-1], 2024.)
        np.testing.assert_array_equal(self.data["F1"]["observed"], self.data["G"]["observed"])

    def test_original_layout_no_previous_model_line_and_all_points_visible(self):
        with rc_context({"font.size": 9}):
            for item in self.data.values():
                figures = plots.build_figures(item, self.limits)
                try:
                    self.assertEqual(set(figures), set(plots.NAMES))
                    self.assertEqual(figures["compartimentos.png"].axes[0].get_subplotspec().get_gridspec().get_geometry(), (2, 4))
                    for j, axis in enumerate(figures["incidencias_vs_SICAM.png"].axes):
                        model_lines = [line for line in axis.lines if len(line.get_xdata()) == 8]
                        self.assertEqual(len(model_lines), 1)
                        self.assertEqual(model_lines[0].get_marker(), "o")
                        self.assertEqual(model_lines[0].get_color(), "#c44048")
                        self.assertEqual(axis.get_ylim(), self.limits["incidence"][j])
                    for j, axis in enumerate(figures["Sf_Vf.png"].axes):
                        np.testing.assert_array_equal(axis.lines[0].get_ydata(), item["states"][:, j])
                        self.assertEqual(axis.get_ylabel(), "Fracción femenina")
                finally:
                    for figure in figures.values():
                        figure.clear()


if __name__ == "__main__":
    unittest.main()
