from source_lineage import assert_source_hash, assert_current_matlab_reference
"""Tr0 plots: source data/organization, no recomputation, and explicit export."""
from copy import deepcopy
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import sys
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
from numpy.testing import assert_array_equal,assert_allclose
from scipy.io import loadmat

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from hpv.data import original_dataset,recalculate
from hpv.models.tr0.initial_conditions import COMPARTMENTS,initial_conditions
from hpv.models.tr0.parameters import BetaMode,parameters_2022
from hpv.models.tr0.simulation import SimulationResult,simulate
from hpv.models.tr0.diagnostics import ensemble_statistics_matlab,cancer_incidence_matlab
from hpv.models.tr0 import plotting as plots
from hpv.utils.plotting import FigureStyle,save_figure
from hpv.utils.colors import hex_to_rgb

FIXTURE=ROOT/"tests/fixtures/tr0"

class Tr0PlottingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cache=tempfile.TemporaryDirectory()
        cls.env=patch.dict(os.environ,{"MPLBACKEND":"Agg","MPLCONFIGDIR":cls.cache.name})
        cls.env.start()
        cls.addClassCleanup(cls.cache.cleanup);cls.addClassCleanup(cls.env.stop)
        cls.general=recalculate(original_dataset());cls.initial=initial_conditions(cls.general)
        cls.p=parameters_2022(cls.general,cls.initial)
        cls.saved=loadmat(FIXTURE/"BD_param.mat",simplify_cells=True)
        cls.saved_result=SimulationResult(cls.saved["nM"]["t"],
            np.column_stack([cls.saved["M"][n] for n in COMPARTMENTS]),np.array([]),cls.p,cls.initial)
        cls.cases={case:simulate(parameters_2022(cls.general,cls.initial,case=case,sigma=0),
                                cls.initial,brownian_increments=np.zeros(250)) for case in range(7)}
        cls.adjusted=simulate(parameters_2022(cls.general,cls.initial,beta_mode=BetaMode.TR0_CALCULATED,sigma=0),
                              cls.initial,brownian_increments=np.zeros(250))
        p=parameters_2022(cls.general,cls.initial,sigma=.1)
        cls.paths=[simulate(p,cls.initial,brownian_increments=np.full(250,value)) for value in (-.01,0,.01)]
        cls.statistics=ensemble_statistics_matlab(cls.paths)
        cls.incidence=cancer_incidence_matlab(cls.cases[0])

    def test_all_previous_python_and_matlab_sources_unchanged(self):
        manifest=json.loads((ROOT/"tests/fixtures/tr0_plotting/manifest.json").read_text())
        for name,digest in manifest["unchanged_python"].items():
            assert_source_hash(self,ROOT/name,digest)
        for name,digest in manifest["new_python"].items():
            assert_source_hash(self,ROOT/name,digest)
        original=json.loads((ROOT/manifest["matlab_manifest"]).read_text())
        for name,record in original["files"].items():
            self.assertEqual(hashlib.sha256((FIXTURE/name).read_bytes()).hexdigest(),record["sha256"])
            self.assertEqual(hashlib.sha256(Path(record["source"]).read_bytes()).hexdigest(),record["sha256"])

    def test_main_three_figures_and_matlab_lines(self):
        figures=plots.plot_main_matlab(self.saved_result)
        self.assertEqual(set(figures),{"both_populations","female_population","infected_100k"})
        both=figures["both_populations"]
        assert_array_equal(both.get_size_inches(),[12,5])
        self.assertEqual(len(both.axes),2)
        for ax,names in zip(both.axes,(("Nf","Sf","Vf","If","Rf","Cf"),("Nm","Sm","Vm","Im","Rm"))):
            self.assertEqual(len(ax.lines),len(names))
            for line,name in zip(ax.lines,names):
                assert_array_equal(line.get_xdata(),self.saved["nM"]["t"][:-1])
                assert_array_equal(line.get_ydata(),self.saved["M"][name][:-1])
        self.assertEqual(both.axes[0].get_title(),"(A) Female population")
        self.assertEqual(both.axes[1].get_title(),"(B) Male population")
        self.assertEqual(both.axes[0].get_ylabel(),"Population")
        self.assertAlmostEqual(both.axes[0].get_xlim()[1],24.9)
        self.assertEqual(both.axes[0].get_ylim()[0],0)
        female=figures["female_population"]
        assert_array_equal(female.get_size_inches(),[7,5])
        self.assertEqual(female.axes[0].get_title(),"Female population")
        self.assertEqual(len(female.axes[0].lines[0].get_xdata()),251)

    def test_compartment_colors_match_matlab_source_literals(self):
        import re
        source=(FIXTURE/"F_Paso5_Graficar.m.txt").read_text(encoding="utf-8-sig")
        expected=dict(re.findall(r"e.Color_(\w)\s*=\s*F_hex2rgb\('(#[0-9A-Fa-f]+)'\)",source))
        fig=plots.plot_female_population_matlab(self.saved_result)
        for line,key in zip(fig.axes[0].lines,("N","S","V","I","R","C")):
            self.assertEqual(line.get_color(),hex_to_rgb("#000000" if key=="N" else expected[key]))

    def test_main_infected_are_levels_per_100k_not_incidence(self):
        fig=plots.plot_infected_matlab(self.saved_result)
        ax=fig.axes[0]
        for line,name in zip(ax.lines,("If","Im")):
            assert_array_equal(line.get_ydata(),self.saved["M"][name]*1e5)
            self.assertEqual(len(line.get_ydata()),251)
        self.assertEqual(ax.lines[0].get_linestyle(),"-")
        self.assertEqual(ax.lines[1].get_linestyle(),"--")
        self.assertEqual(ax.get_xlabel(),"Años")
        self.assertEqual([t.get_text() for t in ax.get_legend().get_texts()],["Mujeres","Hombres"])

    def test_main_case_titles_and_configurable_scaling(self):
        fig=plots.plot_both_populations_matlab(self.cases[2],scale="per_100k")
        self.assertIn("70 %",fig._suptitle.get_text())
        assert_array_equal(fig.axes[0].lines[1].get_ydata(),self.cases[2].states[:-1,0]*1e5)
        self.assertIn("100,000",fig.axes[0].get_ylabel())
        custom=plots.plot_female_population_matlab(self.cases[0],
            style=FigureStyle(figsize=(6,4),label_size=17),colors={"C":"#FF00FF"})
        assert_array_equal(custom.get_size_inches(),[6,4])
        self.assertEqual(custom.axes[0].lines[-1].get_color(),hex_to_rgb("#FF00FF"))

    def test_optional_scenario_grid_preserves_legacy_presentation(self):
        fig=plots.plot_scenarios_matlab([self.cases[i] for i in (0,1,4)])
        self.assertEqual(len(fig.axes),6)
        self.assertEqual([len(ax.lines) for ax in fig.axes],[6,6,6,5,5,5])
        for ax in fig.axes:
            self.assertEqual(len(ax.lines[0].get_ydata()),250)
            assert_array_equal(ax.get_yticks(),[0])
        self.assertIn("65%",fig.axes[1].get_title())  # k=.6539, NOT coverage48%.
        self.assertIn("not a coverage",fig.texts[0].get_text())
        self.assertEqual([x.get_text() for x in fig.axes[3].get_xticklabels()],
                         [str(y) for y in range(2022,2048,5)])

    def test_optional_impact_displays_precomputed_contributions(self):
        values=np.array([[2,0,0],[2,1,0],[2,1,3],[2,1,4]],float)
        before=values.copy()
        fig=plots.plot_death_impact_matlab(values,["48/0","48/20","70/40","90/90"])
        ax=fig.axes[0]
        assert_array_equal([bar.get_height() for bar in ax.patches],values.T.ravel())
        self.assertEqual(ax.get_ylim(),(0,40000))
        assert_array_equal(values,before)
        scaled=plots.plot_death_impact_matlab(values,["a","b","c","d"],scale="per_100k",legacy_limits=False)
        assert_array_equal([bar.get_height() for bar in scaled.axes[0].patches],(values*1e5).T.ravel())
        self.assertNotEqual(scaled.axes[0].get_ylim(),(0,40000))

    def test_individual_and_additional_scenario_comparisons_full_data(self):
        fig=plots.plot_compartments(self.saved_result,("If","Im","Cf"),scale="per_100k")
        for line,name in zip(fig.axes[0].lines,("If","Im","Cf")):
            assert_array_equal(line.get_ydata(),self.saved["M"][name]*1e5)
        fig=plots.plot_scenario_comparison(self.cases,"Cf")
        self.assertEqual(len(fig.axes[0].lines),7)
        for case,line in enumerate(fig.axes[0].lines):
            assert_array_equal(line.get_ydata(),self.cases[case].states[:,4])
            self.assertEqual(len(line.get_xdata()),251)
        self.assertIn("coverage 48/20%",fig.axes[0].lines[4].get_label())

    def test_beta_panels_use_both_explicit_configurations(self):
        fig=plots.plot_beta_comparison(self.cases[0],self.adjusted,scale="per_100k")
        self.assertEqual(len(fig.axes),3)
        for ax,index in zip(fig.axes,(2,7,4)):
            assert_array_equal(ax.lines[0].get_ydata(),self.cases[0].states[:,index]*1e5)
            assert_array_equal(ax.lines[1].get_ydata(),self.adjusted.states[:,index]*1e5)
        labels=[t.get_text() for t in fig.legends[0].get_texts()]
        self.assertIn("incidence as beta",labels[0]);self.assertIn("calculated beta",labels[1])

    def test_beta_comparison_rejects_confounding_inputs(self):
        with self.assertRaises(ValueError):plots.plot_beta_comparison(self.adjusted,self.cases[0])
        with self.assertRaises(ValueError):plots.plot_beta_comparison(self.cases[1],self.adjusted)
        p=parameters_2022(self.general,self.initial,beta_mode=BetaMode.TR0_CALCULATED,sigma=.1)
        changed=replace(self.paths[0],parameters=p,brownian_increments=np.ones(250))
        with self.assertRaises(ValueError):plots.plot_beta_comparison(self.paths[0],changed)
        unknown=replace(self.paths[0],brownian_increments=np.array([]))
        with self.assertRaises(ValueError):
            plots.plot_beta_comparison(unknown,replace(changed,brownian_increments=np.array([])))

    def test_stochastic_mean_band_and_optional_paths_use_precalculated_data(self):
        fig=plots.plot_stochastic_matlab(self.statistics,self.cases[0],
                stochastic_parameters=self.paths[0].parameters,trajectories=self.paths[:2],scale="per_100k")
        ax=fig.axes[0]
        assert_array_equal(ax.lines[0].get_ydata(),self.paths[0].states[:,4]*1e5)
        assert_array_equal(ax.lines[1].get_ydata(),self.paths[1].states[:,4]*1e5)
        assert_array_equal(ax.lines[2].get_ydata(),self.statistics.mean*1e5)
        assert_array_equal(ax.lines[3].get_ydata(),self.cases[0].states[:,4]*1e5)
        vertices=ax.collections[0].get_paths()[0].vertices
        for t,low,high in zip(self.statistics.t,self.statistics.p025*1e5,self.statistics.p975*1e5):
            observed=vertices[vertices[:,0]==t,1]
            self.assertTrue(np.any(observed==low));self.assertTrue(np.any(observed==high))
        self.assertIn("0.100",ax.get_title())
        self.assertEqual(len(ax.get_legend().get_texts()),4)

    def test_incidence_units_and_precomputed_annual_values(self):
        fig=plots.plot_cancer_incidence(self.incidence)
        self.assertEqual(len(fig.axes),2)
        assert_array_equal(fig.axes[0].lines[0].get_ydata(),self.incidence.flow_100k)
        assert_array_equal([bar.get_height() for bar in fig.axes[1].patches],self.incidence.annual_cases_100k)
        self.assertIn("/ year",fig.axes[0].get_ylabel())
        self.assertNotIn("/ year",fig.axes[1].get_ylabel())
        self.assertEqual(len(fig.axes[1].patches),25)

    def test_plotting_no_recomputation_mutation_io_rng_or_global_style_changes(self):
        from hpv.models.tr0 import simulation,diagnostics,equations
        import matplotlib
        result=deepcopy(self.saved_result)
        stats=deepcopy(self.statistics)
        before_rng=np.random.get_state()
        before_style=matplotlib.rcParams["axes.labelsize"]
        from matplotlib._pylab_helpers import Gcf
        managers=list(Gcf.get_all_fig_managers())
        from matplotlib.figure import Figure
        with patch.object(Figure,"savefig",side_effect=AssertionError("Implicit export")), \
             patch.object(Figure,"show",side_effect=AssertionError("Implicit show")), \
             patch.object(simulation,"simulate",side_effect=AssertionError("Simulation")), \
             patch.object(simulation,"euler_maruyama_step",side_effect=AssertionError("Integration")), \
             patch.object(equations,"drift",side_effect=AssertionError("Equations")), \
             patch.object(diagnostics,"diagnose_matlab",side_effect=AssertionError("Indicators")), \
             patch.object(diagnostics,"cancer_incidence_matlab",side_effect=AssertionError("Incidence")), \
             patch.object(diagnostics,"ensemble_statistics_matlab",side_effect=AssertionError("Statistics")), \
             patch("numpy.random.default_rng",side_effect=AssertionError("RNG")):
            figures=plots.plot_main_matlab(self.saved_result)
            figures["stats"]=plots.plot_stochastic_matlab(self.statistics,self.cases[0],
                                      stochastic_parameters=self.paths[0].parameters)
            figures["incidence"]=plots.plot_cancer_incidence(self.incidence)
            with tempfile.TemporaryDirectory() as d:
                self.assertEqual(list(Path(d).iterdir()),[])  # Plot functions have no export paths.
        assert_array_equal(self.saved_result.states,result.states)
        assert_array_equal(self.saved_result.t,result.t)
        self.assertEqual(self.saved_result.parameters,result.parameters)
        assert_array_equal(self.statistics.mean,stats.mean)
        assert_array_equal(self.statistics.p025,stats.p025)
        after=np.random.get_state()
        assert_array_equal(before_rng[1],after[1]);self.assertEqual(before_rng[2:],after[2:])
        self.assertEqual(matplotlib.rcParams["axes.labelsize"],before_style)
        self.assertEqual(list(Gcf.get_all_fig_managers()),managers)

    def test_all_figure_types_export_png_pdf_svg(self):
        figures=list(plots.plot_main_matlab(self.saved_result).values())
        figures += [
            plots.plot_scenarios_matlab([self.cases[0],self.cases[1]]),
            plots.plot_death_impact_matlab(np.zeros((4,3)),["a","b","c","d"]),
            plots.plot_compartments(self.cases[0]),
            plots.plot_scenario_comparison(self.cases,"Cf"),
            plots.plot_beta_comparison(self.cases[0],self.adjusted),
            plots.plot_stochastic_matlab(self.statistics,self.cases[0],stochastic_parameters=self.paths[0].parameters),
            plots.plot_cancer_incidence(self.incidence)]
        with tempfile.TemporaryDirectory() as directory:
            for i,fig in enumerate(figures):
                for extension in ("png","pdf","svg"):
                    target=save_figure(fig,Path(directory)/f"figure_{i}.{extension}",dpi=50)
                    self.assertGreater(target.stat().st_size,100)

    def test_invalid_shapes_scales_and_mixed_scenarios(self):
        for call in (
            lambda:plots.plot_compartments(self.cases[0],("L",)),
            lambda:plots.plot_compartments(self.cases[0],scale="incidence"),
            lambda:plots.plot_scenario_comparison([]),
            lambda:plots.plot_scenario_comparison([self.cases[0],self.adjusted]),
            lambda:plots.plot_death_impact_matlab(np.ones((3,3)),["a","b","c"]),
            lambda:plots.plot_stochastic_matlab(self.statistics,self.paths[0],stochastic_parameters=self.paths[0].parameters),
        ):
            with self.assertRaises(ValueError):call()

    def test_default_labels_fit_inside_rendered_figures(self):
        from matplotlib.backends.backend_agg import FigureCanvasAgg
        figures=[
            plots.plot_infected_matlab(self.saved_result),
            plots.plot_scenarios_matlab([self.cases[i] for i in (0,1,4)]),
            plots.plot_beta_comparison(self.cases[0],self.adjusted,scale="per_100k"),
            plots.plot_beta_comparison(self.cases[0],self.adjusted,compartments=("Cf",),scale="per_100k"),
            plots.plot_stochastic_matlab(self.statistics,self.cases[0],
                stochastic_parameters=self.paths[0].parameters,scale="per_100k"),
        ]
        for fig in figures:
            canvas=FigureCanvasAgg(fig);canvas.draw()
            renderer=canvas.get_renderer()
            for ax in fig.axes:
                for text in (ax.xaxis.label,ax.yaxis.label):
                    if not text.get_text():continue
                    box=text.get_window_extent(renderer)
                    self.assertGreaterEqual(box.x0,-1)
                    self.assertGreaterEqual(box.y0,-1)
                    self.assertLessEqual(box.x1,fig.bbox.width+1)
                    self.assertLessEqual(box.y1,fig.bbox.height+1)

    def test_fresh_module_import_has_no_graphics_or_rng_side_effects(self):
        code="""
import importlib.abc,sys
from pathlib import Path
from unittest.mock import patch
import numpy as np
sys.path.insert(0,sys.argv[1])
class Block(importlib.abc.MetaPathFinder):
    def find_spec(self,fullname,path=None,target=None):
        if fullname.split('.')[0] in ('matplotlib','cycler','PIL'):
            raise AssertionError(fullname)
sys.meta_path.insert(0,Block())
before=np.random.get_state()
with patch('builtins.open',side_effect=AssertionError('File I/O')):
    import hpv.models.tr0.plotting
assert 'matplotlib' not in sys.modules
after=np.random.get_state()
assert np.array_equal(before[1],after[1]) and before[2:]==after[2:]
"""
        result=subprocess.run([sys.executable,"-B","-c",code,str(ROOT/"src")],
                              capture_output=True,text=True,timeout=60)
        self.assertEqual(result.returncode,0,result.stderr)
