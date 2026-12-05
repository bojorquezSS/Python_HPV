"""Exercise the actual CLI/export/figures with saved fits, without optimization."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

from hpv.calibrations.tr4.selected import weighted_coverage_calibration as experiment
from hpv.calibrations.tr4.selected import weighted_coverage_figures as plots


class WeightedCoverageWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = plots.ROOT
        cls.candidates = experiment.load_candidates()
        cls.numeric_rates = experiment.original_numeric_rates()
        cls.saved, cls.baselines = {}, {}
        for label in ("F1", "G"):
            folder = cls.root / "results/Tr4/calibracion" / label / "run_20261113_181039"
            cfg = json.loads((folder/"configuracion.json").read_text(encoding="utf-8"))
            annual = plots.read_csv(folder/"incidencias_anuales.csv")
            rows = plots.read_csv(folder/"trayectorias.csv")
            theta = np.asarray([cfg["parameters"][name] for name in cls.candidates[label]["module"].NAMES])
            result = dict(counts=np.asarray([float(r["predicted"]) for r in annual]).reshape(8, 4),
                          times=np.asarray([float(r["t"]) for r in rows]),
                          states=np.asarray([[float(r[name]) for name in plots.STATES] for r in rows]),
                          checks=cfg["fit"]["numerical_checks"])
            cls.saved[label] = (theta, result, cfg["fit"], cfg)
            cls.baselines[label] = dict(counts=np.asarray([float(r["predicted_before_recalibration"])
                                                          for r in annual]).reshape(8, 4))

    def test_main_exports_current_runs_and_only_recovered_figures(self):
        runner = self.root / "examples/calibration/Tr4_F1_G_weighted_coverage/run.py"
        def replay_fit(candidate, starts):
            self.assertEqual(len(starts), 6)
            return self.saved[candidate["calibration"]][:3]
        with TemporaryDirectory(prefix="tr4_graphics_workflow_") as temporary:
            temp_root = Path(temporary)
            with (patch.object(experiment.science, "ROOT", temp_root),
                  patch.object(experiment, "load_candidates", return_value=self.candidates),
                  patch.object(experiment, "preflight", return_value=self.baselines),
                  patch.object(experiment, "original_numeric_rates", return_value=self.numeric_rates),
                  patch.object(experiment, "calibrate", side_effect=replay_fit) as fitting,
                  patch.object(experiment, "simulate", side_effect=AssertionError("No simulation allowed")) as simulation,
                  patch("hpv.calibrations.tr4.shared.search.f.least_squares", side_effect=AssertionError("No optimizer allowed")) as optimizer,
                  patch.object(plots, "load_saved", wraps=plots.load_saved) as loading,
                  patch.object(plots, "build_figures", wraps=plots.build_figures) as drawing,
                  patch.object(sys, "argv", [str(runner)]), redirect_stdout(StringIO())):
                runpy.run_path(str(runner), run_name="__main__")
            self.assertEqual(fitting.call_count, 2)
            self.assertEqual([c.args[0]["calibration"] for c in fitting.call_args_list], ["F1", "G"])
            simulation.assert_not_called()
            optimizer.assert_not_called()
            self.assertEqual(drawing.call_count, 2)
            self.assertEqual(loading.call_count, 2)
            folders = {}
            for label in ("F1", "G"):
                parent = temp_root / "results/Tr4/calibracion" / label
                children = list(parent.iterdir())
                self.assertEqual(len(children), 1)
                folder = children[0]
                self.assertRegex(folder.name, r"^run_\d{8}_\d{6}$")
                self.assertEqual(folder.parent, parent)
                folders[label] = folder
                cfg = json.loads((folder/"configuracion.json").read_text(encoding="utf-8"))
                expected_cfg = self.saved[label][3]
                for key in ("parameters", "conditioning", "initial_state", "fit", "optimizer",
                            "calendar", "provider_segments", "observations"):
                    self.assertEqual(cfg[key], expected_cfg[key])
                annual = plots.read_csv(folder/"incidencias_anuales.csv")
                np.testing.assert_array_equal([float(r["predicted"]) for r in annual], self.saved[label][1]["counts"].ravel())
                self.assertEqual(sum(r["observed"] != "" for r in annual), 31)
                self.assertEqual(len(list(folder.rglob("*.*"))), 11)
                self.assertEqual({p.name for p in (folder/"figuras").iterdir()}, set(plots.NAMES))
                for name in plots.NAMES:
                    with Image.open(folder/"figuras"/name) as image:
                        self.assertAlmostEqual(image.info["dpi"][0], 170., delta=.01)
                        image.verify()
                if label == "F1":
                    with Image.open(folder/"figuras/compartimentos.png") as image:
                        self.assertGreater(image.width, 3000)
            self.assertEqual({(c.args[0], Path(c.args[1])) for c in loading.call_args_list}, set(folders.items()))
            # Both use limits computed together from the just-exported results.
            self.assertIs(drawing.call_args_list[0].args[1], drawing.call_args_list[1].args[1])
            for call in drawing.call_args_list:
                item = call.args[0]
                np.testing.assert_array_equal(item["predicted"], self.saved[item["label"]][1]["counts"])
            before = {p:p.read_bytes() for folder in folders.values() for p in folder.rglob("*") if p.is_file()}
            with self.assertRaises(FileExistsError):
                plots.write_saved_figures(folders)
            self.assertTrue(all(path.read_bytes() == content for path, content in before.items()))

    def test_run_directories_are_direct_unique_children(self):
        with TemporaryDirectory(prefix="tr4_graphics_paths_") as temporary:
            with patch.object(experiment.science, "ROOT", Path(temporary)):
                first = experiment.create_run_directory("F1", "20261113_181039")
                second = experiment.create_run_directory("F1", "20261113_181039")
            self.assertEqual(first.parent, Path(temporary)/"results/Tr4/calibracion/F1")
            self.assertEqual(first.name, "run_20261113_181039")
            self.assertEqual(second.name, "run_20261113_181039_01")


if __name__ == "__main__":
    unittest.main()
