"""Conservación seleccionable y regresión de las referencias de HPV y CC."""
from copy import deepcopy
from dataclasses import replace
import importlib
import importlib.util
import hashlib
import json
from pathlib import Path
import unittest
from unittest.mock import patch
import numpy as np
from numpy.testing import assert_array_equal, assert_allclose
from hpv.data import original_dataset, recalculate
from hpv.models.demography import effective_demography
from hpv.utils import vaccination_schedule
from tr6_tr8_scientific_support import demographic_reference

ROOT = Path(__file__).resolve().parents[1]


class DemographyModesTests(unittest.TestCase):
    # Construye los escenarios de referencia sin cambiar sus entradas.
    @classmethod
    # Comparte la parametrización central para todas las comprobaciones.
    def setUpClass(cls):
        cls.general = recalculate(original_dataset())

    # Verifica el linaje nuevo y conserva intacto el libro histórico de integridad.
    def test_revision_record(self):
        record=json.loads((ROOT/'tests/fixtures/constant_population/source_lineage.json').read_text(encoding='utf-8'))
        self.assertEqual(set(record['python']),{f'src/hpv/models/tr{n}/equations.py' for n in (4,6,8)})
        # Comprueba la revisión autorizada nueva sin sobrescribir el registro anterior.
        extension=json.loads((ROOT/'tests/fixtures/constant_population_differentiated/source_lineage.json').read_text(encoding='utf-8'))
        for name,revision in record['python'].items():
            current=extension['python'][name]
            self.assertEqual(current['before_sha256'],revision['after_sha256'])
            self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),current['after_sha256'])
        historical=ROOT/'tests/fixtures/initial_conditions_reorganization/source_lineage.json'
        self.assertEqual(hashlib.sha256(historical.read_bytes()).hexdigest(),
                         '9bd25ec9cd63f55dff7b560403fcd7a5e2c9ab11f81bd46557258839ce6bfe2a')

    # Recupera un modelo con vacunación masculina activa cuando corresponde.
    def scenario(self, n, *, explicit=False):
        module = importlib.import_module(f'hpv.models.tr{n}')
        equations = importlib.import_module(f'hpv.models.tr{n}.equations')
        simulation = importlib.import_module(f'hpv.models.tr{n}.simulation')
        initial = module.initial_conditions(self.general)
        options = dict(beta_mode=f'tr{n}_calculated',vaccination_schedule=
                       vaccination_schedule(scenario='historical_then_fixed',case=4 if n==8 else 0))
        if explicit:
            options.update(beta_mode='explicit',beta_f=.5,beta_m=.8,
                           beta_source='Synthetic nonunit conservation test; not calibration')
        if n!=4:
            options['omega_selection'] = module.OmegaSelection('A16',.01,'central','group')
        if n==8:
            options['reference_male_policy'] = initial.male_policy
        return equations, simulation, module.adapt_parameters(self.general,**options), initial

    # Verifica conservación algebraica con estados no unitarios y demografía sin mutaciones.
    def test_derivative_balance_and_only_demographic_changes(self):
        for n in (4,6,8):
            with self.subTest(model=n):
                eq,sim,series,initial = self.scenario(n)
                p=series.at_time(9.3); saved=deepcopy(vars(p))
                x=initial.state.copy(); x[:6]*=1.7; x[6:]*=.8
                if n==8:
                    x[7]=.12
                original=eq.derivatives(x,p)
                constant=eq.derivatives(x,p,demography_mode='constant_population')
                expected=np.zeros(len(x))
                expected[0]=p.J_df*sum(x[:6])-p.A_f
                expected[5]=(p.J_d-p.J_df)*x[5]
                expected[6]=p.J_dm*sum(x[6:])-p.A_m
                assert_allclose(constant-original,expected,rtol=0,atol=2e-15)
                self.assertLess(abs(sum(constant[:6])),2e-15)
                self.assertLess(abs(sum(constant[6:])),2e-15)
                self.assertEqual(vars(p),saved)
                assert_array_equal(original,eq.derivatives(x,p,demography_mode='original'))

    # Aísla transferencias de vacunación, infección, recuperación, progresión y omega.
    def test_internal_transfers_cancel_in_both_modes(self):
        for n in (4,6,8):
            eq,sim,series,initial=self.scenario(n)
            x=initial.state.copy()
            if n==8:x[7]=.15
            p=series.at_time(9.)
            for mode in ('original','constant_population'):
                for names in (('k_f',),('beta_f','beta_m'),('gamma_f','gamma_m'),
                              ('PL','PH','PrC','r_I','r_L'),('omega',),('k_m',)):
                    fields={key:0. for key in names if hasattr(p,key)}
                    if not fields:continue
                    delta=eq.derivatives(x,p,demography_mode=mode)-eq.derivatives(x,replace(p,**fields),demography_mode=mode)
                    self.assertLess(abs(sum(delta[:6])),2e-15)
                    self.assertLess(abs(sum(delta[6:])),2e-15)

    # Confirma que RK4 conserva totales distintos de uno y reevalúa cada subpaso.
    def test_nonunit_initial_totals_and_rk4_stages(self):
        for n in (4,6,8):
            # Usa betas sintéticas explícitas para respetar la referencia fija del modo calculado.
            eq,sim,series,initial=self.scenario(n,explicit=True)
            x=initial.state.copy(); x[:6]*=1.3; x[6:]*=.7
            custom=replace(initial,values=tuple(x),N0F=1.3,N0M=.7)
            saved=deepcopy(series.values)
            with patch.object(eq,'effective_demography',wraps=effective_demography) as helper:
                result=sim.simulate(series,custom,method='rk4',step=.1,duration=.2,demography_mode='constant_population')
                self.assertGreaterEqual(helper.call_count,9)
                for call in helper.call_args_list:
                    self.assertEqual(call.kwargs['demography_mode'],'constant_population')
                    self.assertAlmostEqual(call.args[1],1.3,places=14)
                    self.assertAlmostEqual(call.args[2],.7,places=14)
            assert_allclose(result.states[:,:6].sum(1),1.3,rtol=0,atol=3e-15)
            assert_allclose(result.states[:,6:].sum(1),.7,rtol=0,atol=3e-15)
            assert_array_equal(result.states[0],x)
            for key,value in saved.items():assert_array_equal(series.values[key],value)
            self.assertEqual(result.demography_mode,'constant_population')
            self.assertEqual(sim.validate_result(result)['demography_mode'],'constant_population')

    # Verifica selección CLI, modo predeterminado y rechazo de destinos ocupados.
    def test_examples_cli_and_no_overwrite(self):
        import tempfile
        args=['--omega-group','A16','--omega-alpha','0.01',
              '--omega-variant','central','--omega-source','group']
        for n in (4,6,8):
            spec=importlib.util.spec_from_file_location(f'mode_example_{n}',ROOT/f'examples/tr{n}_deterministic.py')
            example=importlib.util.module_from_spec(spec);spec.loader.exec_module(example)
            if n!=4:
                for suffix,mode in (([],'original'),(['--demography-mode','constant_population'],'constant_population')):
                    with patch.object(example,'run') as run:
                        example.main(args+suffix)
                        self.assertEqual(run.call_args.kwargs['demography_mode'],mode)
            with tempfile.TemporaryDirectory() as directory:
                (Path(directory)/'existing.txt').write_text('preserve',encoding='utf-8')
                options={'demography_mode':'constant_population'}
                if n!=4:options['omega_selection']=example.OmegaSelection('A16',.01,'central','group')
                with self.assertRaises(FileExistsError):example.run(directory,**options)
                self.assertEqual((Path(directory)/'existing.txt').read_text(encoding='utf-8'),'preserve')

    # Rechaza modos inválidos en cada interfaz pública sin caer al modo original.
    def test_invalid_mode(self):
        for n in (4,6,8):
            eq,sim,series,initial=self.scenario(n)
            for mode in ('unknown',None,'CONSTANT_POPULATION'):
                with self.assertRaises(ValueError):eq.derivatives(initial.state,series.at_time(0),demography_mode=mode)
                with self.assertRaises(ValueError):eq.rhs(0,initial.state,series,demography_mode=mode)
                with self.assertRaises(ValueError):sim.simulate(series,initial,method='rk4',demography_mode=mode)

    # Compara los tres pasos originales contra los resultados previos guardados.
    def test_original_regression_and_constant_horizon(self):
        for n in (4,6,8):
            eq,sim,series,initial=self.scenario(n)
            case=4 if n==8 else 0
            for step in (.1,.05,.025):
                with self.subTest(model=n,step=step):
                    result=sim.simulate(series,initial,method='rk4',step=step)
                    reference=demographic_reference(n,case,'original',step)
                    assert_array_equal(result.states,reference)
                    fixed=sim.simulate(series,initial,method='rk4',step=step,demography_mode='constant_population')
                    self.assertTrue(np.isfinite(fixed.states).all())
                    self.assertTrue((fixed.states>=0).all())
                    # Cota de redondeo basada en epsilon y el número de pasos, no en porcentaje poblacional.
                    bound=32*np.finfo(float).eps*len(fixed.t)
                    assert_allclose(fixed.states[:,:6].sum(1),sum(initial.state[:6]),rtol=0,atol=bound)
                    assert_allclose(fixed.states[:,6:].sum(1),sum(initial.state[6:]),rtol=0,atol=bound)
