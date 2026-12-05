from source_lineage import assert_source_hash, assert_current_matlab_reference
"""End-to-end Tr0 entry point; installed-package subprocesses, no sys.path hacks."""
from dataclasses import replace
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
from numpy.testing import assert_array_equal
from scipy.io import loadmat

from hpv.models.tr0.main import RunConfig,run,make_figures,export_run
from hpv.models.tr0.simulation import simulate
from hpv.models.tr0.parameters import parameters_2022
from hpv.models.tr0.diagnostics import diagnose_matlab

ROOT=Path(__file__).resolve().parents[1]

class Tr0MainTests(unittest.TestCase):
    def cli(self,arguments,cwd):
        env=os.environ.copy()
        env.pop("PYTHONPATH",None)
        env["MPLBACKEND"]="Agg"
        env["MPLCONFIGDIR"]=str(Path(cwd)/"mpl_cache")
        return subprocess.run([sys.executable,"-B","-m","hpv.models.tr0.main",*arguments],
                              cwd=cwd,env=env,capture_output=True,text=True,timeout=120)

    def test_all_previous_sources_and_packaging_unchanged(self):
        fixture=ROOT/"tests/fixtures/tr0_main/manifest.json"
        manifest=json.loads(fixture.read_text())
        for name,digest in manifest["unchanged_python"].items():
            assert_source_hash(self,ROOT/name,digest)
        self.assertEqual(hashlib.sha256((ROOT/"pyproject.toml").read_bytes()).hexdigest(),
                         manifest["pyproject_sha256"])
        original=json.loads((ROOT/manifest["matlab_manifest"]).read_text())
        for record in original["files"].values():
            self.assertEqual(hashlib.sha256(Path(record["source"]).read_bytes()).hexdigest(),record["sha256"])
        for name,digest in manifest["new_python"].items():
            assert_source_hash(self,ROOT/name,digest)

    def test_controller_matches_existing_pipeline_and_reference_parameters(self):
        result=run(RunConfig(trajectories=2,seed=11,figures=False))
        self.assertEqual(result.selected_general.year,2022)
        self.assertEqual(result.deterministic.states.shape,(251,9))
        self.assertEqual(len(result.stochastic),2)
        self.assertEqual(result.statistics.trajectory_count,2)
        self.assertEqual(result.provenance["time_interval"],[0,25])
        self.assertEqual(result.provenance["updates"],250)
        reference=loadmat(ROOT/"tests/fixtures/tr0/BD_param.mat",simplify_cells=True)
        self.assertEqual(result.deterministic_diagnostics.R0,reference["R0"])
        for name,value in reference["param"].items():
            self.assertEqual(getattr(result.stochastic[0].parameters,name),value)
        # Direct established integrator with the same RNG and call order.
        rng=np.random.default_rng(11)
        det=simulate(result.deterministic.parameters,result.initial,rng=rng,method="lsoda")
        assert_array_equal(det.states,result.deterministic.states)
        assert_array_equal(det.brownian_increments,result.deterministic.brownian_increments)
        for index,actual in enumerate(result.stochastic):
            expected=simulate(actual.parameters,result.initial,rng=rng)
            assert_array_equal(actual.states,expected.states)
            assert_array_equal(actual.brownian_increments,expected.brownian_increments)
            self.assertEqual(diagnose_matlab(expected).accumulated_deaths,
                             result.stochastic_diagnostics[index].accumulated_deaths)

    def test_same_seed_and_archive_replay_are_bitwise_reproducible(self):
        first=run(RunConfig(seed=123,trajectories=2,figures=False))
        second=run(first.config)
        for left,right in zip(first.stochastic,second.stochastic):
            assert_array_equal(left.states,right.states)
        with tempfile.TemporaryDirectory() as directory:
            output=export_run(first,Path(directory)/"original")
            replay=run(replace(first.config,seed=None,brownian_file=output/"brownian_increments.npz"))
            self.assertIsNone(replay.provenance["effective_seed"])
            self.assertIsNone(replay.provenance["generator"])
            assert_array_equal(first.deterministic.states,replay.deterministic.states)
            assert_array_equal(first.deterministic.brownian_increments,replay.deterministic.brownian_increments)
            for left,right in zip(first.stochastic,replay.stochastic):
                assert_array_equal(left.states,right.states)
                assert_array_equal(left.brownian_increments,right.brownian_increments)
            assert_array_equal(first.statistics.mean,replay.statistics.mean)

    def test_numpy_input_shapes_modes_and_seed_conflicts(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"noise.npy"
            increments=np.full((2,250),.01)
            np.save(path,increments)
            result=run(RunConfig(brownian_file=path,trajectories=2,figures=False))
            assert_array_equal(result.deterministic.brownian_increments,np.zeros(250))
            assert_array_equal(result.stochastic[0].brownian_increments,increments[0])
            with self.assertRaises(ValueError):run(replace(result.config,seed=3))
            with self.assertRaises(ValueError):run(replace(result.config,trajectories=1))
            np.save(path,np.zeros(250))
            det=run(RunConfig(mode="deterministic",brownian_file=path,figures=False))
            self.assertEqual(len(det.stochastic),0)
            with self.assertRaises(ValueError):
                run(RunConfig(mode="stochastic",brownian_file=path,trajectories=2,figures=False))

    def test_year_restrictions_and_invalid_configuration(self):
        for year in (2016,2021,2023,2040):
            with self.assertRaisesRegex(ValueError,"only 2022"):
                run(RunConfig(year=year,figures=False))
        for config in (RunConfig(year=2041),RunConfig(year=True),RunConfig(scenario=8),
                       RunConfig(seed=-1),RunConfig(trajectories=0),
                       RunConfig(formats=("png","png")),RunConfig(duration=.15),
                       RunConfig(mode="unknown")):
            with self.assertRaises(ValueError):run(config)

    def test_each_scenario_and_beta_variant(self):
        original=run(RunConfig(mode="deterministic",figures=False))
        for case in range(7):
            result=run(RunConfig(mode="deterministic",scenario=case,figures=False))
            self.assertEqual(result.deterministic.parameters.scenario.case,case)
            self.assertEqual(result.deterministic.parameters.beta_f,
                             result.deterministic.parameters.incidence_f)
        adjusted=run(RunConfig(mode="deterministic",beta_mode="tr0_calculated",figures=False))
        self.assertAlmostEqual(adjusted.deterministic.parameters.beta_f,.011974104524132447,places=16)
        self.assertEqual(original.selected_general.pf["incidence_f"],adjusted.selected_general.pf["incidence_f"])
        self.assertNotEqual(original.deterministic.states[-1,4],adjusted.deterministic.states[-1,4])

    def test_exports_units_hashes_numeric_shapes_and_no_overwrite(self):
        result=run(RunConfig(trajectories=2,figures=False))
        with tempfile.TemporaryDirectory() as directory:
            output=export_run(result,Path(directory)/"run")
            manifest=json.loads((output/"manifest.json").read_text())
            self.assertEqual(manifest["status"],"complete")
            for name,digest in manifest["files_sha256"].items():
                self.assertEqual(hashlib.sha256((output/name).read_bytes()).hexdigest(),digest)
            config=json.loads((output/"configuration.json").read_text())
            self.assertEqual(config["units"]["states"],"normalized persons")
            self.assertEqual(config["provenance"]["effective_seed"],123)
            self.assertEqual(config["requested"]["year"],2022)
            with np.load(output/"trajectories.npz") as data:
                self.assertEqual(data["stochastic_states"].shape,(2,251,9))
                assert_array_equal(data["deterministic_states"],result.deterministic.states)
            with (output/"deterministic/trajectory.csv").open(newline="") as f:
                rows=list(csv.reader(f))
            self.assertEqual(len(rows),252)
            self.assertEqual(rows[0][0],"elapsed_year")
            with (output/"deterministic/annual_cancer_cases.csv").open(newline="") as f:
                self.assertEqual(len(list(csv.reader(f))),26)
            before=(output/"manifest.json").read_bytes()
            with self.assertRaises(FileExistsError):export_run(result,output)
            self.assertEqual((output/"manifest.json").read_bytes(),before)
            empty=Path(directory)/"existing_empty"
            empty.mkdir()
            with self.assertRaises(FileExistsError):export_run(result,empty)

    def test_failed_exports_are_identified_without_a_complete_manifest(self):
        result=run(RunConfig(figures=False))
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/"run"
            with patch("hpv.models.tr0.main._export_path",side_effect=OSError("synthetic failure")):
                with self.assertRaises(OSError):export_run(result,output)
            self.assertFalse((output/"manifest.json").exists())
            self.assertEqual(json.loads((output/"FAILED.json").read_text())["status"],"failed")

    def test_module_default_execution_from_unrelated_directory(self):
        # Exact requested -m command, installed editable package, no PYTHONPATH.
        with tempfile.TemporaryDirectory() as directory:
            completed=self.cli([],directory)
            self.assertEqual(completed.returncode,0,completed.stderr)
            self.assertIn("Tr0 complete",completed.stdout)
            runs=list((Path(directory)/"results/Tr0").iterdir())
            self.assertEqual(len(runs),1)
            output=runs[0]
            self.assertTrue((output/"deterministic/trajectory.csv").is_file())
            self.assertTrue((output/"stochastic/path_0001/trajectory.csv").is_file())
            self.assertEqual(len(list((output/"figures").iterdir())),12)
            self.assertEqual(json.loads((output/"manifest.json").read_text())["status"],"complete")

    def test_cli_ensemble_graphs_replay_and_rejection(self):
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/"ensemble"
            args=["--scenario","4","--beta-mode","tr0_calculated","--trajectories","2",
                  "--seed","17","--formats","png","pdf","svg","--dpi","50","--output-dir",str(output)]
            completed=self.cli(args,directory)
            self.assertEqual(completed.returncode,0,completed.stderr)
            self.assertTrue((output/"ensemble_statistics.csv").is_file())
            self.assertEqual(len(list((output/"figures").iterdir())),15)
            self.assertTrue((output/"figures/stochastic_analysis.svg").is_file())
            original=json.loads((output/"summary.json").read_text())
            replay_dir=Path(directory)/"replay"
            replay=self.cli(["--scenario","4","--beta-mode","tr0_calculated","--trajectories","2",
                             "--brownian-increments",str(output/"brownian_increments.npz"),
                             "--no-figures","--output-dir",str(replay_dir)],directory)
            self.assertEqual(replay.returncode,0,replay.stderr)
            self.assertEqual(original,json.loads((replay_dir/"summary.json").read_text()))
            refusal=self.cli(args,directory)
            self.assertEqual(refusal.returncode,2)
            self.assertIn("already exists",refusal.stderr)
            invalid=self.cli(["--year","2023","--no-figures","--output-dir",str(Path(directory)/"bad")],directory)
            self.assertEqual(invalid.returncode,2)
            self.assertFalse((Path(directory)/"bad").exists())

    def test_calculation_without_plotting_import_or_output_side_effects(self):
        code="""
import importlib.abc,sys
from pathlib import Path
from unittest.mock import patch
import numpy as np
class Block(importlib.abc.MetaPathFinder):
    def find_spec(self,fullname,path=None,target=None):
        if fullname.split('.')[0] in ('matplotlib','cycler','PIL'):
            raise AssertionError(fullname)
sys.meta_path.insert(0,Block())
before=np.random.get_state()
with patch('builtins.open',side_effect=AssertionError('I/O')):
    from hpv.models.tr0.main import run,RunConfig
    result=run(RunConfig(figures=False))
assert result.deterministic.states.shape==(251,9)
assert 'matplotlib' not in sys.modules
after=np.random.get_state()
assert np.array_equal(before[1],after[1]) and before[2:]==after[2:]
"""
        with tempfile.TemporaryDirectory() as directory:
            env=os.environ.copy();env.pop("PYTHONPATH",None)
            completed=subprocess.run([sys.executable,"-B","-c",code],cwd=directory,env=env,
                                     capture_output=True,text=True,timeout=60)
            self.assertEqual(completed.returncode,0,completed.stderr)
            self.assertEqual(list(Path(directory).iterdir()),[])
