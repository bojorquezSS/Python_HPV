"""Two fixed-parameter runs only; scientific runtime and history stay separate."""
from contextlib import ExitStack
import copy
import csv
from dataclasses import asdict, fields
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

from hpv.calibrations.tr4.selected import selected_simulation as science
from hpv.models.tr4 import selected_simulation as legacy
from hpv.calibrations.tr4.shared._contracts_m0 import Conditioning, ObservationSet, PhaseInputs
from hpv.calibrations.tr4.shared.contracts import Inputs


# Installed before importing hpv: cold imports must not probe historical paths.
GUARDED_CLI = r'''
from pathlib import Path
import importlib
import json
import os
import sys
from unittest.mock import patch

root=os.path.abspath('.')
module,label,output,cache=sys.argv[1:]
blocked=[os.path.normcase(os.path.join(root,name)) for name in ('docs','docs_Anterior','audits','results')]
authorized=os.path.normcase(os.path.dirname(os.path.join(root,output)))
def normalized(path):
    return os.path.normcase(os.path.abspath(os.fsdecode(path)))
def forbidden(path):
    if isinstance(path,int):return False
    value=normalized(path)
    return any(value==base or value.startswith(base+os.sep) for base in blocked)
def guard_path(path):
    if forbidden(path):raise AssertionError('Forbidden historical path: '+os.fsdecode(path))
def hook(event,args):
    if event=='open':
        if isinstance(args[0],(str,bytes,os.PathLike)):
            guard_path(args[0])
            value=normalized(args[0])
            if value.endswith(('_identity.py','_identity.pyc','_active_revision.py','_active_revision.pyc')):
                raise AssertionError('Historical identity module must not be imported')
            mode,flags=args[1],args[2]
            writing=(isinstance(mode,str) and any(c in mode for c in 'wax+')) or bool(flags & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC))
            if writing and not (value==authorized or value.startswith(authorized+os.sep)):
                raise AssertionError('Write outside isolated output/cache: '+value)
    if event in ('os.mkdir','os.remove','os.rmdir'):
        guard_path(args[0])
        value=normalized(args[0])
        if not (value==authorized or value.startswith(authorized+os.sep)):
            raise AssertionError('Mutation outside isolated output/cache')
sys.addaudithook(hook)
stat,lstat=os.stat,os.lstat
def guarded_stat(path,*a,**kw):guard_path(path);return stat(path,*a,**kw)
def guarded_lstat(path,*a,**kw):guard_path(path);return lstat(path,*a,**kw)
os.stat,os.lstat=guarded_stat,guarded_lstat
def profile(frame,event,arg):
    if event=='call':
        name=frame.f_code.co_name
        file=frame.f_code.co_filename.replace('\\','/')
        if name in ('least_squares','minimize_scalar','initializations','seeds','optimize_block','prepare_inputs','verify_archived_sources','verify_active_sources'):
            raise AssertionError('Forbidden calibration/history operation: '+name+' '+file)
sys.setprofile(profile)
entry=importlib.import_module(module)
from hpv.calibrations.tr4.selected import selected_simulation as implementation
import matplotlib
import numpy as np
import scipy.optimize
with patch.object(implementation,'compare_candidate',side_effect=AssertionError('Normal run must not compare archives')), \
     patch.object(implementation,'audit_candidate',side_effect=AssertionError('Normal run must not audit')), \
     patch.object(implementation,'verify_hashes',side_effect=AssertionError('Normal run must not check historical hashes')), \
     patch.object(np.random,'default_rng',side_effect=AssertionError('No random seeds')), \
     patch.object(np.random,'seed',side_effect=AssertionError('No random seeds')), \
     patch.object(scipy.optimize,'least_squares',side_effect=AssertionError('No optimizer')), \
     patch.object(scipy.optimize,'minimize_scalar',side_effect=AssertionError('No optimizer')):
    entry.main(['--calibration',label,'--output',output])
sys.setprofile(None)
assert 'hpv.calibrations.tr4.shared._identity' not in sys.modules
assert 'hpv.calibrations.tr4.shared._active_revision' not in sys.modules
print('SCIENCE_GUARD_OK')
'''


def outcomes(folder):
    def rows(name):
        with (folder/name).open(encoding='utf-8') as stream:return list(csv.DictReader(stream))
    trajectory=rows('trajectories.csv')
    annual=rows('annual_predictions_2016_2023.csv')
    accumulations=rows('annual_accumulation_curves.csv')
    return dict(times=np.array([float(r['t']) for r in trajectory]),
                states=np.array([[float(r[n]) for n in science.f.COMPARTMENTS] for r in trajectory]),
                counts=np.array([float(r['predicted']) for r in annual]).reshape(8,4),
                annual_curves=[[float(r[n]) for n in ('year','month',*science.f.INDICATORS)] for r in accumulations],
                boundary_states=np.array(science.read_json(folder/'boundary_states.json')['states']),
                checks=science.read_json(folder/'numerical_checks.json'))


class ScientificSelectedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary=tempfile.TemporaryDirectory(dir=science.ROOT,prefix='scientific_selected_test_')
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.base=Path(cls.temporary.name).resolve()
        assert cls.base.is_relative_to(science.ROOT)
        cls.results={};cls.outputs={};cls.comparisons={}
        for label,module in [('F1','hpv.models.tr4.selected_simulation'),('G','hpv.calibrations.tr4.selected.selected_simulation')]:
            output=cls.base/label
            env=dict(os.environ,PYTHONUTF8='1',MPLCONFIGDIR=str(cls.base/('mpl_'+label)))
            command=[sys.executable,'-B','-X','utf8','-',module,label,str(output.relative_to(science.ROOT)),env['MPLCONFIGDIR']]
            process=subprocess.run(command,input=GUARDED_CLI,cwd=science.ROOT,env=env,capture_output=True,text=True,encoding='utf-8',timeout=240)
            if process.returncode:
                raise AssertionError('Guarded '+label+' failed: '+process.stderr[-6000:]+process.stdout[-1000:])
            assert 'SCIENCE_GUARD_OK' in process.stdout
            cls.outputs[label]=output;cls.results[label]=outcomes(output)
            candidate=science.load_candidate(label)
            cls.comparisons[label]=science.compare_candidate(candidate,cls.results[label])

    def test_exact_selected_reproduction(self):
        for label,comparison in self.comparisons.items():
            with self.subTest(candidate=label):
                self.assertTrue(comparison['passed'])
                self.assertEqual(comparison['trajectory_shape'],[801,8])
                self.assertEqual(comparison['comparable_observations'],31)
                for name,value in comparison.items():
                    if name.startswith('max_'):self.assertEqual(value,0.0,(label,name,value))

    def test_scientific_types_and_original_parameters_initial_states(self):
        for label in ('F1','G'):
            candidate=science.load_candidate(label);inputs=candidate['inputs']
            self.assertIs(type(inputs),Inputs);self.assertIs(type(inputs.conditioning),Conditioning)
            self.assertIs(type(inputs.observations),ObservationSet)
            self.assertTrue(all(type(s) is PhaseInputs for s in inputs.segments))
            old=science.read_json(candidate['folder']/'selected_solution.json')
            np.testing.assert_array_equal(candidate['theta'],[old['theta'][n] for n in science.f.NAMES])
            self.assertEqual(asdict(inputs.conditioning),science.read_json(candidate['folder']/'configuration.json')['conditioning'])
            self.assertEqual([s.metadata['closure_year'] for s in inputs.segments],[2021,2023])
            self.assertEqual(candidate['tolerances'],dict(rtol=1e-11,atol=1e-14))

    def test_export_names_figures_and_no_implicit_comparison(self):
        for label,folder in self.outputs.items():
            verification=science.read_json(folder/'verification.json')
            self.assertFalse(verification['comparison_performed'])
            self.assertEqual(verification['operation'],'simulate')
            self.assertNotIn('max_state_difference',verification)
            manifest=science.read_json(folder/'manifest.json')
            self.assertEqual(len(manifest['figures']),6)
            for name,h in manifest['files_sha256'].items():self.assertEqual(science.sha(folder/name),h)
            for name in manifest['figures']:
                self.assertEqual(Path(name).parts[0],'figures')
                self.assertEqual((folder/name).read_bytes()[:8],b'\x89PNG\r\n\x1a\n')
            config=science.read_json(folder/'configuration.json')
            self.assertFalse(config['optimizer_called']);self.assertFalse(config['seeds_generated'])
            self.assertEqual(config['temporal_dependencies'],[])
            self.assertIsNone(config['reference'])

    def test_prepare_inputs_history_not_used(self):
        with patch.object(science.f,'prepare_inputs',side_effect=AssertionError('No historical constructor')),patch.object(science.g,'prepare_inputs',side_effect=AssertionError('No historical constructor')):
            self.assertEqual(science.load_candidate('F1')['inputs'].conditioning.vf0,0.)
            self.assertEqual(science.load_candidate('G')['inputs'].conditioning.vf0,0.)

    def test_reproduction_uses_same_runtime_without_audit(self):
        from hpv.calibrations.tr4.shared import _identity
        for label in ('F1','G'):
            with patch.object(science,'simulate_candidate',return_value=self.results[label]) as simulate, \
                 patch.object(science,'audit_candidate',side_effect=AssertionError('No audit')), \
                 patch.object(_identity,'verify_archived_sources',side_effect=AssertionError('No historical identities')), \
                 patch.object(_identity,'verify_active_sources',side_effect=AssertionError('No active identity')):
                folder=science.reproduce(label,(self.base/('reproduce_'+label)).relative_to(science.ROOT))
                simulate.assert_called_once()
                self.assertTrue(science.read_json(folder/'verification.json')['comparison_performed'])
                self.assertTrue(science.read_json(folder/'verification.json')['passed'])

    def test_audit_is_explicit_and_does_not_integrate_or_require_old_active_identity(self):
        from hpv.calibrations.tr4.shared import _identity
        with patch.object(science,'simulate_candidate',side_effect=AssertionError('No simulation')), \
             patch.object(_identity,'verify_active_sources',side_effect=AssertionError('Old active revision is not current code')):
            for label in ('F1','G'):
                audit=science.audit_candidate(label)
                self.assertTrue(audit['historical_sources_verified'])
                self.assertFalse(audit['active_revision_identity_checked'])
                self.assertFalse(audit['simulation_executed'])

    def test_api_aliases(self):
        for name in ('load_candidate','run','compare_candidate','simulate_candidate','audit_candidate','reproduce'):
            self.assertIs(getattr(legacy,name),getattr(science,name))

    def test_cli_dispatch_and_audit_output_rejection(self):
        with patch.object(science,'run',return_value=self.outputs['F1']) as run:
            science.main(['--calibration','F1','--output','some_new_output','--operation','reproduce'])
            run.assert_called_once_with('F1',Path('some_new_output'),operation='reproduce')
        with patch.object(science,'audit_candidate',return_value={'passed':True}) as audit:
            science.main(['--calibration','G','--operation','audit'])
            audit.assert_called_once_with('G')
        with self.assertRaises(SystemExit):science.main(['--calibration','G','--operation','audit','--output','forbidden'])

    def test_overwrite_rejected_before_simulation(self):
        before={p:science.sha(p) for p in self.outputs['F1'].rglob('*') if p.is_file()}
        with patch.object(science,'simulate_candidate',side_effect=AssertionError('Must not simulate')),self.assertRaises(FileExistsError):
            science.run('F1',self.outputs['F1'].relative_to(science.ROOT))
        self.assertTrue(all(science.sha(p)==h for p,h in before.items()))

    def test_invalid_calibration_paths_and_operations(self):
        for label in ('F2','bad'):
            with self.assertRaises(ValueError):science.load_candidate(label)
        for path in ('../escape','.',science.ROOT):
            with self.assertRaises(ValueError):science.project_path(path)
        with self.assertRaises(ValueError):science.run('F1',operation='audit')

    def test_missing_scientific_resource(self):
        with patch.object(science,'SCIENTIFIC_CONFIGURATION',self.base/'missing_scientific.json'),self.assertRaises(FileNotFoundError):
            science.load_candidate('F1')

    def test_bad_scientific_settings_rejected_without_simulation(self):
        original=science.read_json(science.SCIENTIFIC_CONFIGURATION)
        changes=[lambda c:c['integration'].update(rtol=1e-9),
                 lambda c:c['calendar'].update(provider_closures=[2023,2023]),
                 lambda c:c['inputs']['conditioning'].update(vf0=.02),
                 lambda c:c['candidates']['G']['parameters'].update(beta_f1=-1),
                 lambda c:c['inputs']['segments'][0]['metadata'].update(closure_year=2023),
                 lambda c:c['candidates']['G']['initial_state'].__setitem__(0,.5)]
        for change in changes:
            value=copy.deepcopy(original);change(value)
            with patch.object(science,'read_json',return_value=value),self.assertRaises(ValueError):science.load_candidate('G')

    def test_G_domains_not_imposed_on_F1(self):
        a,b=science.load_candidate('F1'),science.load_candidate('G')
        with self.assertRaises(ValueError):science.g.validate_theta(a['theta'],a['inputs'].conditioning)
        science.g.validate_theta(b['theta'],b['inputs'].conditioning)

    def test_modified_trajectories_counts_and_accumulators_detected(self):
        candidate=science.load_candidate('F1')
        for field in ('states','counts','annual_curves'):
            result=copy.deepcopy(self.results['F1'])
            if field=='annual_curves':result[field][50][2]+=1.
            else:result[field][1,0]+=.01
            self.assertFalse(science.compare_candidate(candidate,result)['passed'])

    def test_false_comparison_does_not_emit_complete_output(self):
        output=self.base/'failed'
        with patch.object(science,'simulate_candidate',return_value=self.results['G']), \
             patch.object(science,'compare_candidate',return_value={'passed':False}),self.assertRaises(ValueError):
            science.reproduce('G',output.relative_to(science.ROOT))
        self.assertTrue((output/'failure.json').is_file())
        self.assertFalse((output/'manifest.json').exists())


if __name__=='__main__':unittest.main()
