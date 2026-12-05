"""Shared annual vaccination contracts; these tests never integrate or fit."""
from dataclasses import asdict, replace
from types import SimpleNamespace
from collections import defaultdict
from pathlib import Path
from unittest.mock import patch
import ast
import inspect
import unittest
import zipfile
import numpy as np
from hpv.utils.vaccination import (annual_vaccination_nodes, vaccination_schedule,
    female_coverage_and_rate, demographic_inputs_from_general)
from hpv.models.tr4.central_inputs import central_inputs
from hpv.models.tr0.parameters import parameters_2022, annual_vaccination_parameters
from hpv.models.tr0.initial_conditions import initial_conditions as initial0
from hpv.models.tr0.vaccination import vaccination_scenario
from hpv.models.tr4 import parameters as p4
from hpv.models.tr6 import parameters as p6
from hpv.models.tr8 import parameters as p8
from hpv.calibrations.tr4.selected import selected_simulation as selected

class SharedVaccinationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.general = central_inputs()
        cls.years = np.arange(2016,2041)
        cls.schedule = vaccination_schedule(scenario='historical_then_fixed',case=0)

    def test_four_parameter_modules_consume_identical_annual_rates(self):
        expected=annual_vaccination_nodes(self.years,schedule=self.schedule)
        actual=[annual_vaccination_parameters(self.general,self.years,schedule=self.schedule)['k_f']]
        actual += [m.adapt_parameters(self.general,vaccination_schedule=self.schedule).values['k_f'] for m in (p4,p6,p8)]
        for values in actual:np.testing.assert_array_equal(values,expected['k_f'])
        np.testing.assert_array_equal(expected['k_f'],-np.log(1-expected['weights']*self.schedule.coverage_f))
        np.testing.assert_array_equal(expected['k_m'],np.zeros(25))
        self.assertFalse(np.allclose(expected['k_f'],expected['k_f']*expected['weights']))

    def test_year_alignment_custom_demography_and_annual_selection(self):
        demo=demographic_inputs_from_general(self.general)
        nodes=annual_vaccination_nodes(self.years,schedule=self.schedule,demographic_inputs=demo)
        np.testing.assert_array_equal(nodes['weights'],demo.pob['P15_19_f']/demo.pob['Nf_datos'])
        changed=SimpleNamespace(years=demo.years,pob=dict(demo.pob,P15_19_f=np.asarray(demo.pob['P15_19_f'])*.5))
        custom=annual_vaccination_nodes(self.years,schedule=self.schedule,demographic_inputs=changed)
        np.testing.assert_array_equal(custom['weights'],nodes['weights']*.5)
        for m in (p4,p6,p8):
            params=m.adapt_parameters(self.general,vaccination_schedule=self.schedule)
            for t in range(25):self.assertEqual(params.at_time(t).k_f,nodes['k_f'][t])

    def test_explicit_legacy_preserves_each_models_historical_convention(self):
        nodes=annual_vaccination_nodes(self.years,schedule=self.schedule,vaccination_formulation='weighted_rate')
        np.testing.assert_array_equal(nodes['k_f'],self.schedule.k_f*nodes['weights'])
        for m in (p6,p8):
            old=m.adapt_parameters(self.general,vaccination_schedule=self.schedule,vaccination_formulation='weighted_rate')
            np.testing.assert_array_equal(old.values['k_f'],self.schedule.k_f)
        old=p4.adapt_parameters(self.general,vaccination_schedule=self.schedule,vaccination_formulation='weighted_rate')
        np.testing.assert_array_equal(old.values['k_f'],nodes['k_f'])

    def test_nonvaccinal_parameters_and_initial_states_stay_fixed(self):
        for m in (p4,p6,p8):
            new=m.adapt_parameters(self.general,vaccination_schedule=self.schedule)
            old=m.adapt_parameters(self.general,vaccination_schedule=self.schedule,vaccination_formulation='weighted_rate')
            for key in new.values:
                if key!='k_f':np.testing.assert_array_equal(new.values[key],old.values[key])
        for label in ('F1','G'):
            new=selected.load_candidate(label);old=selected.load_candidate(label,vaccination_formulation='weighted_rate')
            np.testing.assert_array_equal(new['theta'],old['theta'])
            np.testing.assert_array_equal(new['module'].initial_state(new['theta'],new['inputs'].conditioning),old['module'].initial_state(old['theta'],old['inputs'].conditioning))
            self.assertEqual(asdict(new['inputs'].conditioning),asdict(old['inputs'].conditioning))

    def test_null_scenarios_and_male_schedule_are_preserved(self):
        zero=vaccination_schedule(scenario='fixed',case=0)
        for mode in ('weighted_coverage','weighted_rate'):
            for m in (p4,p6,p8):
                a=m.adapt_parameters(self.general,vaccination_schedule=zero,vaccination_formulation=mode)
                np.testing.assert_array_equal(a.values['k_f'],np.zeros(25))
            self.assertEqual(vaccination_scenario(0,general=self.general,vaccination_formulation=mode).kF,0.)
        male=vaccination_schedule(scenario='historical_then_fixed',case=4)
        a=p8.adapt_parameters(self.general,vaccination_schedule=male)
        np.testing.assert_array_equal(a.values['k_m'],male.k_m)
        np.testing.assert_array_equal(a.values['k_m'][:8],np.zeros(8))

    def test_tr0_static_2022_reference_and_shared_conversion(self):
        # The static 2022 model keeps its calendar; temporal experiments use annual nodes.
        general=self.general
        view=SimpleNamespace(**vars(general))
        def at_year(year):
            y=general.at_year(year)
            return replace(y,metadata=defaultdict(lambda:None,y.metadata))
        view.at_year=at_year
        ci=initial0(view)
        for case in range(7):
            p=parameters_2022(view,ci,case=case)
            sc=vaccination_schedule(scenario='fixed',case=case,years=(2022,))
            expected=annual_vaccination_nodes(np.array([2022]),schedule=sc)
            self.assertEqual(p.kF,expected['k_f'][0]);self.assertEqual(p.kM,sc.k_m[0])
            self.assertEqual(p.scenario.vaccination_formulation,'weighted_coverage')

    def test_one_conversion_implementation_and_active_defaults(self):
        from hpv.models.tr0.vaccination import female_coverage_and_rate as tr0
        from hpv.models.tr4.vaccination import female_coverage_and_rate as tr4
        self.assertIs(tr0,female_coverage_and_rate);self.assertIs(tr4,female_coverage_and_rate)
        self.assertIs(p4.annual_vaccination_nodes,annual_vaccination_nodes)
        self.assertIs(p6.annual_vaccination_nodes,annual_vaccination_nodes)
        self.assertIs(p8.annual_vaccination_nodes,annual_vaccination_nodes)
        for f in (parameters_2022,p4.adapt_parameters,p6.adapt_parameters,p8.adapt_parameters):
            self.assertEqual(inspect.signature(f).parameters['vaccination_formulation'].default,'weighted_coverage')
        from hpv.calibrations.Tr0.Tr0_eA.experiment import Config
        self.assertEqual(Config().vaccination_formulation,'weighted_coverage')
        for mod in ('hpv.calibrations.tr6.selected_waning','hpv.calibrations.tr6.calibrate_selected_waning','hpv.calibrations.tr8.selected_waning'):
            import importlib
            self.assertEqual(inspect.signature(importlib.import_module(mod).run).parameters['vaccination_formulation'].default,'weighted_coverage')

    def test_multiple_groups_require_explicit_coverage_and_population(self):
        with self.assertRaisesRegex(ValueError,'Explicit annual coverage'):
            annual_vaccination_nodes(self.years,quinquennia=['15_19','20_24'])
        cov={'15_19':self.schedule.coverage_f,'20_24':np.zeros(25)}
        with self.assertRaisesRegex(ValueError,'Missing annual CONAPO'):
            annual_vaccination_nodes(self.years,quinquennia=['15_19','20_24'],coverage_by_group=cov)
        for groups in ([],['15_19','15_19']):
            with self.assertRaises(ValueError):annual_vaccination_nodes(self.years,quinquennia=groups)

    def test_multiple_group_arithmetic_with_explicit_synthetic_data(self):
        demo=demographic_inputs_from_general(self.general)
        cov={'15_19':self.schedule.coverage_f,'45_49':np.full(25,.1)}
        n=annual_vaccination_nodes(self.years,quinquennia=list(cov),coverage_by_group=cov)
        expected=sum(np.asarray(demo.pob['P'+g+'_f'])/demo.pob['Nf_datos']*c for g,c in cov.items())
        np.testing.assert_array_equal(n['effective_coverage_f'],expected)
        np.testing.assert_array_equal(n['k_f'],-np.log(1-expected))

    def test_invalid_calendar_and_period(self):
        for years in ([2016,2016],[2020,2019],[2015],[2016.5]):
            with self.assertRaises(ValueError):annual_vaccination_nodes(years)
        s=vaccination_schedule(scenario='fixed',case=0,target_years=2.)
        with self.assertRaises(ValueError):annual_vaccination_nodes(self.years,schedule=s)

    def test_equations_initial_conditions_integrators_and_histories_unchanged(self):
        root=Path(__file__).resolve().parents[1]
        with zipfile.ZipFile(root/'Archivo_docs/code_reorganization_stage6_20261111/active_sources.zip') as z:
            names=[n for n in z.namelist() if n.startswith('src/hpv/experiments/tr4/') or n.startswith('src/hpv/retrospective_reconstruction/') or any(n=='src/hpv/models/'+m+'/'+f for m in ('tr0','tr4','tr6','tr8') for f in ('equations.py','initial_conditions.py')) or n=='src/hpv/models/demography.py']
            for name in names:
                if name=='src/hpv/models/tr0/equations.py':
                    # Tr0's demographic/ensemble refactor predates this change.
                    # Compare the archived nine original equations directly.
                    from hpv.models.tr0 import equations as eq
                    old=ast.parse(z.read(name).decode('utf-8-sig'))
                    fn=next(n for n in old.body if isinstance(n,ast.FunctionDef) and n.name=='drift')
                    ns=dict(np=np,Tr0Parameters=object,Tr0InitialConditions=object,_state=eq._state)
                    exec(compile(ast.Module(body=[fn],type_ignores=[]),'<archived-Tr0-drift>','exec'),ns)
                    p=SimpleNamespace(bF=.03,bM=.04,kF=.02,kM=0.,beta_f=.3,beta_m=.4,dF=.01,dM=.015,eV=.93,prC=.02,gamma_f=.72,gamma_m=1.36,dc=.1)
                    ci=SimpleNamespace(N0F=1.,N0M=1.)
                    for x in [np.array([.7,.1,.1,.08,.02,.8,0.,.1,.1]),np.array([.9,0.,.08,.01,.01,.9,0.,.05,.05])]:
                        np.testing.assert_array_equal(ns['drift'](x,p,ci),eq.drift(x,p,ci))
                else:
                    self.assertEqual(ast.dump(ast.parse(z.read(name).decode('utf-8-sig'))),ast.dump(ast.parse((root/name).read_text(encoding='utf-8-sig'))),name)

    def test_original_vaccination_flows_without_second_population_weight(self):
        from hpv.models.tr4.equations import derivatives as d4
        from hpv.models.tr6.equations import derivatives as d6
        from hpv.models.tr8.equations import derivatives as d8
        x=np.array([.7,.1,.1,.05,.03,.02,.9,.1])
        for module,derivative,state in [(p4,d4,x),(p6,d6,x),(p8,d8,np.insert(x,7,0.))]:
            series=module.adapt_parameters(self.general,vaccination_schedule=self.schedule,beta_f=.3,beta_m=.4,beta_source='focused check')
            p=series.at_time(0.)
            if hasattr(p,'omega'):p=replace(p,omega=.02)
            expected=np.zeros(len(state));expected[:2]=[-p.k_f*state[0],p.k_f*state[0]]
            for mode in ('original','constant_population','constant_population_differentiated'):
                delta=derivative(state,p,demography_mode=mode)-derivative(state,replace(p,k_f=0.),demography_mode=mode)
                np.testing.assert_allclose(delta,expected,rtol=1e-13,atol=1e-16)
