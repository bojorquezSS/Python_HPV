"""Datos y fórmulas MATLAB independientes, exportación y aislamiento gráfico HPV."""
from copy import deepcopy
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from numpy.testing import assert_array_equal, assert_allclose
from scipy.io import loadmat

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from hpv.parameters import waning as w
from hpv.visualization.antibodies import prepare_data, plot_antibodies, export_run
from hpv.utils.numerics import matlab_round


class AntibodyPlottingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder=ROOT/"tests/fixtures/waning/matlab4"
        cls.reference=loadmat(folder/"BD_params.mat",simplify_cells=True)
        cls.rates=loadmat(folder/"k_8Grupos.mat",simplify_cells=True)["K"]

    def test_all_eight_historical_curves_against_matlab_equations(self):
        data=prepare_data(k_source="historical")
        t=np.arange(7,151,dtype=float)
        assert_array_equal(data.curves.t_months,t)
        for g in w.GROUPS:
            adult=g[0] in ("A","B")
            peak=self.reference["GTM"][g][1 if adult else 0]
            expected=peak*np.exp(-self.rates[g]*(t-7))
            assert_array_equal(data.curves.model[g],expected)
            self.assertEqual(data.curves.K_monthly[g],self.rates[g])
            for kind in ("GTM","ICL","ICH"):
                assert_array_equal(getattr(data.measurements,kind)[g],self.reference[kind][g])

    def test_auto_compat_uses_original_short_time_axis(self):
        data=prepare_data(workflow="auto-compat")
        assert_array_equal(data.curves.t_months,np.arange(7,61,dtype=float))
        fig=plot_antibodies(data)
        ax=fig.axes[0]
        self.assertEqual(ax.get_xlabel(),"Tiempo (meses)")
        self.assertFalse(any(line.get_gid() in ("crossing","relative_1%","relative_5%") for line in ax.lines))
        self.assertEqual([t.get_text() for t in ax.get_legend().texts],["IC 95%","Datos experimentales","Modelo"])

    def test_recalculated_k_uses_actual_log_linear_fit(self):
        data=prepare_data(k_source="recalculated")
        inputs=w.original_fit_inputs()
        for g in w.GROUPS:
            t=inputs.t1_months if g[0] in ("A","C") else inputs.t2_months
            y=np.log(inputs.titers[g])
            slope=np.sum((t-t.mean())*(y-y.mean()))/np.sum((t-t.mean())**2)
            assert_allclose(data.curves.K_monthly[g],-slope,rtol=1e-13)
        self.assertNotEqual(data.curves.K_monthly["A16"],self.rates["A16"])

    def test_recalculated_inputs_propagate_without_overwriting_historical(self):
        data=w.original_fit_inputs()
        historical=prepare_data(k_source="historical")
        before=prepare_data(k_source="recalculated",fit_inputs=data)
        data.titers["A16"][-1]*=.5
        after=prepare_data(k_source="recalculated",fit_inputs=data)
        self.assertNotEqual(before.curves.K_monthly["A16"],after.curves.K_monthly["A16"])
        assert_array_equal(historical.curves.model["A16"],prepare_data(k_source="historical").curves.model["A16"])

    def test_main_artists_and_units_preserve_data(self):
        data=prepare_data(k_source="historical")
        fig=plot_antibodies(data)
        ax=fig.axes[0]
        lines={line.get_gid():line for line in ax.lines}
        assert_array_equal(lines["antibody_curve"].get_xdata(),data.curves.t_months)
        assert_array_equal(lines["antibody_curve"].get_ydata(),data.curves.model["A16"])
        self.assertEqual(lines["natural_threshold"].get_ydata()[0],14.6)
        self.assertEqual(lines["relative_1%"].get_ydata()[0],66.19)
        assert_allclose(lines["relative_5%"].get_ydata()[0],330.95)
        expected_cross=7+np.log(100)/self.rates["A16"]
        assert_allclose(lines["crossing"].get_xdata()[0],expected_cross)
        self.assertEqual(ax.get_yscale(),"log")
        self.assertEqual(ax.get_xlabel(),"Time (years)")
        self.assertEqual(ax.get_ylabel(),"GTM (EU/ml)")
        self.assertEqual(ax.get_title(),"Antibody decline in group A (HPV 16)")
        self.assertEqual(ax.xaxis.get_major_formatter()(150,0),"13")
        self.assertEqual([t.get_text() for t in ax.get_legend().texts],
                         ["Detectable range","95% IC","Experimental data","Model"])

    def test_confidence_band_and_points_are_unmodified(self):
        data=prepare_data()
        ax=plot_antibodies(data).axes[0]
        artists={item.get_gid():item for item in ax.collections}
        assert_array_equal(artists["experimental_data"].get_offsets(),
                           np.column_stack((data.measurements.td["m"],data.measurements.GTM["A16"])))
        vertices=artists["confidence_interval"].get_paths()[0].vertices
        for t,lo,hi in zip(data.measurements.td["m"],data.measurements.ICL["A16"],data.measurements.ICH["A16"]):
            self.assertIn((t,lo),map(tuple,vertices))
            self.assertIn((t,hi),map(tuple,vertices))

    def test_b16_preserves_booster_60_vs_measurement_61(self):
        ax=plot_antibodies(prepare_data(),"B16").axes[0]
        points={item.get_gid():item for item in ax.collections}
        self.assertEqual(points["experimental_data"].get_offsets()[-1,0],61)
        assert_array_equal(points["booster_data"].get_offsets(),[[60,1412]])
        self.assertFalse(any(line.get_gid()=="last_measurement" for line in ax.lines))

    def test_c16_uses_study_calendar_without_fictitious_baseline(self):
        data=prepare_data()
        k=data.curves.K_monthly["C16"]
        self.assertEqual(data.curves.model["C16"][0],17861)
        assert_allclose(data.curves.t_cross_months["C16"],7+np.log(100)/k)
        fig=plot_antibodies(data,"C16")
        self.assertTrue(any(line.get_gid()=="crossing" for line in fig.axes[0].lines))

    # Verifica el marcador HPV18 con el umbral autorizado del 1 %.
    def test_hpv18_uses_confirmed_crossing(self):
        fig=plot_antibodies(prepare_data(),"A18")
        self.assertTrue(any(line.get_gid()=="crossing" for line in fig.axes[0].lines))
        self.assertIn("HPV 18",fig.axes[0].get_title())

    def test_plotting_does_not_mutate_inputs_or_recalculate(self):
        data=prepare_data();before=deepcopy(data)
        with patch("hpv.parameters.waning.fit_exponential_decay",side_effect=AssertionError("Recalculation")), patch("hpv.parameters.waning.legacy_antibody_curves",side_effect=AssertionError("Recalculation")):
            plot_antibodies(data)
        for g in w.GROUPS:
            assert_array_equal(data.curves.model[g],before.curves.model[g])
            assert_array_equal(data.measurements.GTM[g],before.measurements.GTM[g])

    def test_export_png_metadata_csv_and_no_overwrite(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as directory:
            first=export_run(groups=("A16",),k_source="both",output=directory,dpi=100)
            second=export_run(groups=("A16",),output=directory,dpi=100)
            self.assertNotEqual(first,second)
            self.assertEqual(len(list(first.glob("*.png"))),2)
            for source in ("historical","recalculated"):
                with Image.open(first/f"caida_A16_K-{source}.png") as image:
                    self.assertEqual(image.size,(1000,600))
                    self.assertEqual(json.loads(image.info["Description"])["K_source"],source)
            config=json.loads((first/"configuration.json").read_text(encoding="utf-8"))
            self.assertEqual(len(config["datasets"]),2)
            self.assertTrue((first/"curves.csv").is_file())

    def test_import_has_no_graphics_or_file_side_effects(self):
        code="import sys;import hpv.visualization.antibodies;assert 'matplotlib.pyplot' not in sys.modules;assert 'matplotlib.figure' not in sys.modules"
        result=subprocess.run([sys.executable,"-B","-c",code],cwd=ROOT,capture_output=True,text=True,timeout=60)
        self.assertEqual(result.returncode,0,result.stderr)

    def test_cli_module_execution(self):
        with tempfile.TemporaryDirectory() as directory:
            result=subprocess.run([sys.executable,"-B","-m","hpv.visualization.antibodies","--output",directory,"--dpi","80"],cwd=ROOT,capture_output=True,text=True,timeout=60)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual(len(list(Path(directory).glob("run_*/*.png"))),1)

    def test_every_group_and_k_source_renders_in_both_workflows(self):
        for workflow in ("caida","auto-compat"):
            for source in ("historical","recalculated"):
                data=prepare_data(workflow=workflow,k_source=source)
                for g in w.GROUPS:
                    with self.subTest(workflow=workflow,k_source=source,group=g):
                        fig=plot_antibodies(data,g)
                        fig.canvas.draw()
                        self.assertEqual(len(fig.axes),1)
                        curve=next(line for line in fig.axes[0].lines if line.get_gid()=="antibody_curve")
                        assert_array_equal(curve.get_ydata(),data.curves.model[g])
                        fig.clear()

    def test_invalid_options_raise_before_export(self):
        for kwargs in ({"k_source":"unknown"},{"workflow":"unknown"}):
            with self.assertRaises(ValueError):prepare_data(**kwargs)
        with self.assertRaises(ValueError):plot_antibodies(prepare_data(),"X16")
        with self.assertRaises(ValueError):export_run(dpi=0)
