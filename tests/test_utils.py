from source_lineage import assert_source_hash, assert_current_matlab_reference
"""Shared utilities: extraction fidelity, index conventions and explicit plotting."""
import ast
from dataclasses import replace
from decimal import Decimal, ROUND_HALF_UP
import hashlib
import inspect
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import textwrap
import unittest
from unittest.mock import patch

import numpy as np
from numpy.testing import assert_array_equal, assert_allclose
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from hpv.utils import coverage_to_rate, matlab_round, hex_to_rgb, color_index, select_color
from hpv.utils.plotting import FigureStyle, plotting_style, create_figure, configure_axes, save_figure

ROOT=Path(__file__).resolve().parents[1]
FIXTURE=Path(__file__).parent/"fixtures/utils"

def source_function(path,name):
    source=path.read_text(encoding="utf-8")
    node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name==name)
    return source,node

class UtilitiesTests(unittest.TestCase):
    def test_hash_lineage_sources_and_all_utility_files(self):
        manifest=json.loads((FIXTURE/"manifest.json").read_text())
        for name,record in manifest["python"].items():
            assert_source_hash(self,ROOT/name,record["after_sha256"])
            if record["before_sha256"] is not None:
                self.assertEqual(hashlib.sha256((ROOT/record["before_snapshot"]).read_bytes()).hexdigest(),record["before_sha256"])
        for record in manifest["matlab"].values():
            # El snapshot permanece inalterado incluso si la fuente de trabajo cambió antes.
            self.assertEqual(hashlib.sha256((ROOT/record["snapshot"]).read_bytes()).hexdigest(),record["sha256"])
            with self.subTest(source=record["source"]):
                assert_current_matlab_reference(self,Path(record["source"]),record["sha256"])

    def test_coverage_exact_function_and_import_compatibility(self):
        from hpv.models.tr0.vaccination import coverage_to_rate as old
        self.assertIs(old,coverage_to_rate)
        before=FIXTURE/"python_before/src/hpv/models/tr0/vaccination.py"
        _,original=source_function(before,"coverage_to_rate")
        _,current=source_function(ROOT/"src/hpv/utils/vaccination.py","coverage_to_rate")
        self.assertEqual(ast.dump(original,include_attributes=False),ast.dump(current,include_attributes=False))
        namespace={"np":np}
        exec(compile(ast.Module(body=[original],type_ignores=[]),str(before),"exec"),namespace)
        old_function=namespace["coverage_to_rate"]
        for values in (.48,[0,.48,.7,.9],[[0,.2],[.4,.9]]):
            for duration in (.5,1,2):
                assert_array_equal(coverage_to_rate(values,duration),old_function(values,duration))
                self.assertEqual(type(coverage_to_rate(values,duration)),type(old_function(values,duration)))
        self.assertEqual(inspect.signature(coverage_to_rate),inspect.signature(old_function))

    def test_coverage_error_behavior_unchanged(self):
        for values,T in ((-.1,1),(1,1),(np.nan,1),(.5,0),(.5,-1),(.5,np.inf)):
            with self.assertRaises(ValueError):
                coverage_to_rate(values,T)

    def test_rounding_original_function_and_alias(self):
        from hpv.parameters.progression import _matlab_round
        self.assertIs(_matlab_round,matlab_round)
        before=FIXTURE/"python_before/src/hpv/parameters/progression.py"
        _,original=source_function(before,"_matlab_round")
        _,current=source_function(ROOT/"src/hpv/utils/numerics.py","matlab_round")
        original.name="matlab_round"
        self.assertEqual(ast.dump(original,include_attributes=False),ast.dump(current,include_attributes=False))

    def test_rounding_positive_negative_ties_decimal_reference(self):
        samples=np.array([-3.5,-2.5,-1.5,-.5,0,.5,1.5,2.5,3.5])
        expected=[float(Decimal(str(v)).quantize(Decimal("1"),rounding=ROUND_HALF_UP)) for v in samples]
        assert_array_equal(matlab_round(samples),expected)
        self.assertNotEqual(matlab_round(2.5),float(np.round(2.5)))
        decimal_samples=np.array([-2.375,-1.125,-.125,0,.125,1.125,2.375])
        expected=[float(Decimal(str(v)).quantize(Decimal(".01"),rounding=ROUND_HALF_UP)) for v in decimal_samples]
        assert_array_equal(matlab_round(decimal_samples,2),expected)
        assert_array_equal(matlab_round([-250,-150,150,250],-2),[-300,-200,200,300])
        assert_array_equal(matlab_round([1.24,1.26,-1.24,-1.26],1),[1.2,1.3,-1.2,-1.3])

    def test_rounding_shape_return_type_and_no_mutation(self):
        values=np.array([[-.5,1.5],[2.5,-3.5]])
        before=values.copy()
        result=matlab_round(values)
        self.assertEqual(result.shape,values.shape)
        assert_array_equal(values,before)
        self.assertIsInstance(matlab_round(2.5),float)
        self.assertFalse(np.shares_memory(values,result))

    def test_presentation_values_exact_against_previous_function(self):
        from hpv.parameters.demography import calculate_demography,presentation_values,SCALE_100K
        before=FIXTURE/"python_before/src/hpv/parameters/demography.py"
        _,original=source_function(before,"presentation_values")
        namespace={"np":np,"NDArray":np.ndarray,"DemographyParameters":object,"SCALE_100K":SCALE_100K}
        exec(compile(ast.Module(body=[original],type_ignores=[]),str(before),"exec"),namespace)
        data=calculate_demography()
        previous=namespace["presentation_values"](data)
        current=presentation_values(data)
        self.assertEqual(set(current)-set(previous), {"Af_100mil","Am_100mil","Of_100mil","Om_100mil"})
        for name in previous:
            assert_array_equal(previous[name],current[name])

    def test_hex_conversion_all_channel_values(self):
        for channel in range(256):
            text=f"#{channel:02X}{255-channel:02X}{channel:02X}"
            expected=(channel/255,(255-channel)/255,channel/255)
            self.assertEqual(hex_to_rgb(text),expected)
        self.assertEqual(hex_to_rgb("#bb98de"),(187/255,152/255,222/255))
        self.assertEqual(hex_to_rgb("#000000"),(0,0,0))
        self.assertEqual(hex_to_rgb("#FFFFFF"),(1,1,1))

    def test_color_cycle_matlab_and_python_index_bases(self):
        for size in (1,2,5):
            palette=tuple(f"color{i}" for i in range(size))
            for k in range(-10,20):
                matlab=(k-1)%size+1
                self.assertEqual(color_index(k,size,index_base=1),matlab)
                self.assertEqual(color_index(k-1,size),matlab-1)
                self.assertEqual(select_color(palette,k,index_base=1),palette[matlab-1])
                self.assertEqual(select_color(palette,k-1),palette[matlab-1])

    def test_color_validation(self):
        for value in ("#fff","FFFFFF","red","#GG0000","# 0FFFF",None):
            with self.assertRaises(ValueError):hex_to_rgb(value)
        for args in ((1,0),(1,-1),(1.5,3),(True,3)):
            with self.assertRaises(ValueError):color_index(*args)
        for base in (2,.0,True):
            with self.assertRaises(ValueError):color_index(1,3,index_base=base)
        with self.assertRaises(ValueError):select_color([],0)

    def test_fresh_imports_and_computation_without_matplotlib_or_side_effects(self):
        code=textwrap.dedent("""
            import importlib.abc,sys,os
            from pathlib import Path
            from unittest.mock import patch
            import numpy as np
            sys.path.insert(0,sys.argv[1])
            class BlockPlotting(importlib.abc.MetaPathFinder):
                def find_spec(self,fullname,path=None,target=None):
                    if fullname.split('.')[0] in ('matplotlib','cycler','PIL'):
                        raise AssertionError('Unexpected graphics import: '+fullname)
            sys.meta_path.insert(0,BlockPlotting())
            before=np.random.get_state()
            with patch('builtins.open',side_effect=AssertionError('File open')), \
                 patch.object(Path,'open',side_effect=AssertionError('File open')), \
                 patch.object(Path,'mkdir',side_effect=AssertionError('Directory creation')):
                import hpv.utils
                import hpv.utils.plotting
                from hpv.data import original_dataset,recalculate
                from hpv.models.tr0.initial_conditions import initial_conditions
                from hpv.models.tr0.parameters import parameters_2022
                from hpv.models.tr0.simulation import simulate
                general=recalculate(original_dataset())
                initial=initial_conditions(general)
                p=parameters_2022(general,initial,sigma=0)
                result=simulate(p,initial,brownian_increments=np.zeros(250))
                assert result.states.shape==(251,9)
            assert 'matplotlib' not in sys.modules
            after=np.random.get_state()
            assert before[0]==after[0] and np.array_equal(before[1],after[1])
            assert before[2:]==after[2:]
        """)
        env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1")
        completed=subprocess.run([sys.executable,"-B","-c",code,str(ROOT/"src")],
                                 capture_output=True,text=True,env=env,timeout=60)
        self.assertEqual(completed.returncode,0,completed.stderr)

class PlottingUtilitiesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cache=tempfile.TemporaryDirectory()
        cls.env=patch.dict(os.environ,{"MPLBACKEND":"Agg","MPLCONFIGDIR":cls.cache.name})
        cls.env.start()
        cls.addClassCleanup(cls.cache.cleanup)
        cls.addClassCleanup(cls.env.stop)
        import matplotlib
        cls.matplotlib=matplotlib

    def test_figure_creation_and_style_are_explicit(self):
        from matplotlib._pylab_helpers import Gcf
        before=list(Gcf.get_all_fig_managers())
        style=FigureStyle(figsize=(4,3),facecolor="ivory",colors=("#FF0000","#0000FF"))
        fig=create_figure(style)
        assert_array_equal(fig.get_size_inches(),[4,3])
        self.assertEqual(list(Gcf.get_all_fig_managers()),before)
        with plotting_style(style):
            ax=fig.subplots()
            line=ax.plot([0,1],[2,3])[0]
        self.assertEqual(line.get_color(),"#FF0000")

    def test_rc_context_restores_defaults_and_exceptions(self):
        names=["axes.labelsize","lines.linewidth","figure.figsize","axes.prop_cycle"]
        before={key:self.matplotlib.rcParams[key] for key in names}
        with self.assertRaisesRegex(RuntimeError,"test"):
            with plotting_style(FigureStyle(label_size=19,line_width=4,colors=("#123456",)),rc={"axes.labelsize":21}):
                self.assertEqual(self.matplotlib.rcParams["axes.labelsize"],21)
                raise RuntimeError("test")
        for name,value in before.items():self.assertEqual(self.matplotlib.rcParams[name],value)
        with self.assertRaises(ValueError):
            with plotting_style(rc={"backend":"Agg"}):
                pass


    def test_configure_axes_preserves_data_labels_and_limits(self):
        fig=create_figure()
        ax=fig.subplots()
        line=ax.plot([1,2],[3,5],label="sample")[0]
        ax.set(xlabel="Time",ylabel="Quantity",title="Example",xlim=(.5,2.5),ylim=(2,6))
        ax.legend()
        before=(line.get_xdata().copy(),line.get_ydata().copy(),ax.get_xlim(),ax.get_ylim())
        configure_axes(ax,FigureStyle(label_size=17,tick_size=11,title_size=20,line_width=3),scientific=False)
        assert_array_equal(line.get_xdata(),before[0]);assert_array_equal(line.get_ydata(),before[1])
        self.assertEqual(ax.get_xlim(),before[2]);self.assertEqual(ax.get_ylim(),before[3])
        self.assertEqual(ax.get_xlabel(),"Time");self.assertEqual(ax.get_ylabel(),"Quantity")
        self.assertEqual(ax.get_title(),"Example")
        self.assertEqual(ax.xaxis.label.get_size(),17)
        self.assertEqual(line.get_linewidth(),3)
        ax.set_yscale("log")
        configure_axes(ax,scientific=False)
        self.assertEqual(ax.get_yscale(),"log")

    def test_exports_pdf_png_svg_and_resolution(self):
        from PIL import Image
        fig=create_figure(FigureStyle(figsize=(4,3)))
        fig.subplots().plot([0,1],[0,1])
        with tempfile.TemporaryDirectory() as directory:
            directory=Path(directory)
            png=save_figure(fig,directory/"example.png",dpi=120)
            with Image.open(png) as image:self.assertEqual(image.size,(480,360))
            pdf=save_figure(fig,directory/"example.pdf")
            self.assertTrue(pdf.read_bytes().startswith(b"%PDF"))
            svg=save_figure(fig,directory/"example.svg")
            self.assertIn("<svg",svg.read_text(encoding="utf-8"))
            exact=save_figure(fig,directory/"without_suffix",format="pdf")
            self.assertTrue(exact.is_file())
            self.assertFalse((directory/"without_suffix.pdf").exists())

    def test_save_only_supplied_figure_and_no_implicit_defaults_override(self):
        fig=create_figure()
        with patch.object(fig,"savefig") as save:
            path=save_figure(fig,"explicit.png")
            self.assertEqual(path,Path("explicit.png"))
            self.assertEqual(save.call_args.kwargs["dpi"],600)
            self.assertEqual(save.call_args.kwargs["format"],"png")
            self.assertFalse(save.call_args.kwargs["transparent"])
        for kwargs in ({"path":"no_suffix"},{"path":"x.png","dpi":0}):
            with self.assertRaises(ValueError):save_figure(fig,**kwargs)
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"missing"/"file.png"
            with self.assertRaises(FileNotFoundError):save_figure(fig,path)
            self.assertFalse(path.parent.exists())
