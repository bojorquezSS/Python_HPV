"""Vaccination parameter and dispatch contracts; no integration or fitting."""
from dataclasses import asdict
from pathlib import Path
import ast
import json
import unittest
import zipfile
from unittest.mock import patch
import numpy as np
from hpv.models.tr4.parameters import annual_vaccination_nodes, adapt_parameters
from hpv.models.tr4.central_inputs import central_inputs
from hpv.calibrations.tr4.selected import selected_simulation as science
from hpv.calibrations.tr4.selected import weighted_coverage_calibration as calibration
from hpv.calibrations.tr4.selected.vaccination_formulations import annual_nodes, with_vaccination_formulation
from hpv.utils.vaccination import vaccination_schedule

class CentralVaccinationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.general = central_inputs()

    def test_default_conversion_all_years_and_both_scenarios(self):
        for scenario in ('fixed', 'historical_then_fixed'):
            for case in range(7):
                schedule = vaccination_schedule(scenario=scenario, case=case)
                p = adapt_parameters(self.general, vaccination_schedule=schedule)
                nodes = annual_vaccination_nodes(np.arange(2016,2041), schedule=schedule)
                np.testing.assert_array_equal(p.values['k_f'], nodes['k_f'])
                np.testing.assert_array_equal(nodes['k_f'], -np.log(1-nodes['weights']*schedule.coverage_f))
                self.assertEqual(p.vaccination_formulation, 'weighted_coverage')
                self.assertEqual(nodes['target_years'], 1.)
                for t in range(25): self.assertEqual(p.at_time(t).k_f,nodes['k_f'][t])

    def test_explicit_legacy_and_nonvaccinal_parameters(self):
        schedule = vaccination_schedule(scenario='historical_then_fixed', case=0)
        old = adapt_parameters(self.general, vaccination_schedule=schedule, vaccination_formulation='weighted_rate')
        new = adapt_parameters(self.general, vaccination_schedule=schedule)
        w = annual_vaccination_nodes(np.arange(2016,2041))['weights']
        np.testing.assert_array_equal(old.values['k_f'], schedule.k_f*w)
        for key in old.values:
            if key != 'k_f': np.testing.assert_array_equal(old.values[key],new.values[key])

    def test_active_consumers_share_parameter_nodes(self):
        nodes = annual_vaccination_nodes(np.arange(2016,2024))
        for c in calibration.load_candidates().values():
            np.testing.assert_array_equal(np.concatenate([s.k_f for s in c['inputs'].segments]), nodes['k_f'])
            self.assertEqual(c['inputs'].conditioning.vf0,0.)
            self.assertEqual(c['inputs'].conditioning.eV,.93)
        np.testing.assert_array_equal(annual_nodes(np.arange(2016,2024))['k_f'], nodes['k_f'])

    def test_dispatch_preserves_candidate_and_explicit_overrides(self):
        for label in ('F1','G'):
            for mode in ('weighted_coverage','weighted_rate'):
                c = science.load_candidate(label,vaccination_formulation=mode)
                with patch.object(c['module'],'simulate',return_value='intercepted') as run:
                    self.assertEqual(science.simulate_candidate(c),'intercepted')
                    for a,b in zip(run.call_args.args[1].segments,c['inputs'].segments): np.testing.assert_array_equal(a.k_f,b.k_f)
                    override = 'weighted_rate' if mode=='weighted_coverage' else 'weighted_coverage'
                    science.simulate_candidate(c,vaccination_formulation=override)
                    expected = annual_vaccination_nodes(np.arange(2016,2024),vaccination_formulation=override)
                    np.testing.assert_array_equal(np.concatenate([s.k_f for s in run.call_args.args[1].segments]),expected['k_f'])

    def test_zero_vaccination_stays_zero(self):
        for mode in ('weighted_coverage','weighted_rate'):
            p = adapt_parameters(self.general,k_f=0.,vaccination_source='deliberate zero',vaccination_formulation=mode)
            np.testing.assert_array_equal(np.broadcast_to(p.values['k_f'],(25,)),np.zeros(25))
            schedule=vaccination_schedule(scenario='fixed',case=0)
            p=adapt_parameters(self.general,vaccination_schedule=schedule,vaccination_formulation=mode)
            np.testing.assert_array_equal(p.values['k_f'],np.zeros(25))

    def test_configuration_and_selected_parameters_unchanged(self):
        for label in ('F1','G'):
            c = science.load_candidate(label)
            raw=c['scientific_configuration']['inputs']
            self.assertEqual(asdict(c['inputs'].conditioning),raw['conditioning'])
            np.testing.assert_array_equal(c['theta'],[c['scientific_configuration']['candidates'][label]['parameters'][n] for n in c['module'].NAMES])
            for actual,original in zip(c['inputs'].segments,raw['segments']):
                np.testing.assert_array_equal(actual.demographic,original['demographic'])
            legacy=science.load_candidate(label,vaccination_formulation='weighted_rate')
            for actual,original in zip(legacy['inputs'].segments,raw['segments']):
                self.assertEqual(actual.metadata,original['metadata'])
            np.testing.assert_array_equal(np.concatenate([s.k_f for s in legacy['inputs'].segments]),np.concatenate([s['k_f'] for s in raw['segments']]))
            self.assertEqual(c['tolerances'],dict(rtol=1e-11,atol=1e-14))

    def test_invalid_inputs_and_idempotence(self):
        for years in ([2017,2016],[2015],[2016.5]):
            with self.assertRaises(ValueError): annual_vaccination_nodes(years)
        schedule=vaccination_schedule(scenario='fixed',case=0,target_years=2.)
        with self.assertRaises(ValueError): annual_vaccination_nodes(np.arange(2016,2041),schedule=schedule)
        with self.assertRaises(ValueError): science.load_candidate('F1',vaccination_formulation='invalid')
        c=science.load_candidate('G');again=with_vaccination_formulation(c)
        for a,b in zip(c['inputs'].segments,again['inputs'].segments):np.testing.assert_array_equal(a.k_f,b.k_f)

    def test_equations_and_historical_modules_unchanged(self):
        root=Path(__file__).resolve().parents[1]
        with zipfile.ZipFile(root/'Archivo_docs/code_reorganization_stage6_20261111/active_sources.zip') as z:
            names=[n for n in z.namelist() if n.startswith('src/hpv/experiments/tr4/') or n.startswith('src/hpv/retrospective_reconstruction/') or n in ('src/hpv/models/tr4/equations.py','src/hpv/models/demography.py','src/hpv/calibrations/tr4/shared/_inputs_m0.py','src/hpv/calibrations/tr4/shared/integration/m3.py')]
            for name in names:
                self.assertEqual(ast.dump(ast.parse(z.read(name).decode('utf-8-sig'))),ast.dump(ast.parse((root/name).read_text(encoding='utf-8-sig'))),name)

    def test_cli_formula_and_historical_reproduction_dispatch(self):
        with patch.object(science,'run',return_value=science.ROOT/'fake_output') as run:
            science.main(['--calibration','G','--vaccination-formulation','weighted_rate'])
            self.assertEqual(run.call_args.kwargs['vaccination_formulation'],'weighted_rate')
        # Reject an incompatible historical replay before any simulation.
        with patch.object(science,'load_candidate',side_effect=AssertionError('Must not load')):
            with self.assertRaisesRegex(ValueError,'Historical reproduction'):
                science.run('F1','unused_validation_path',operation='reproduce',vaccination_formulation='weighted_coverage')
