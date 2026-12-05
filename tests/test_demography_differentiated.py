"""Conservación diferenciada, regresión de modos previos y estado de RK4."""
from copy import deepcopy
from dataclasses import replace
import importlib
import importlib.util
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch
import numpy as np
from numpy.testing import assert_array_equal, assert_allclose
from hpv.data import original_dataset,recalculate
from hpv.models.demography import DEMOGRAPHY_MODES,effective_demography
from hpv.utils import vaccination_schedule
from tr6_tr8_scientific_support import demographic_reference

ROOT=Path(__file__).resolve().parents[1]
MODE='constant_population_differentiated'


class DifferentiatedDemographyTests(unittest.TestCase):
    @classmethod
    # Comparte entradas centrales sin modificar los parámetros de referencia.
    def setUpClass(cls):
        cls.general=recalculate(original_dataset())

    # Construye cada escenario con la selección de omega y vacunación documentadas.
    def scenario(self,n,case=0,*,explicit=False):
        module=importlib.import_module(f'hpv.models.tr{n}')
        eq=importlib.import_module(f'hpv.models.tr{n}.equations')
        sim=importlib.import_module(f'hpv.models.tr{n}.simulation')
        initial=module.initial_conditions(self.general)
        options=dict(beta_mode=f'tr{n}_calculated',vaccination_schedule=vaccination_schedule(scenario='historical_then_fixed',case=case))
        if explicit:options.update(beta_mode='explicit',beta_f=.5,beta_m=.8,beta_source='Synthetic test, not calibration')
        if n!=4:options['omega_selection']=module.OmegaSelection('A16',.01,'central','group')
        if n==8:options['reference_male_policy']=initial.male_policy
        return eq,sim,module.adapt_parameters(self.general,**options),initial

    # Verifica tasas intactas, compensación ponderada y cancelación de flujos internos.
    def test_effective_rates_and_balances(self):
        self.assertEqual(DEMOGRAPHY_MODES,('original','constant_population',MODE))
        for n in (4,6,8):
            eq,sim,series,initial=self.scenario(n,4 if n==8 else 0)
            p=series.at_time(9.3);before=deepcopy(vars(p))
            x=initial.state.copy();x[:6]*=1.4;x[6:]*=.7;x[5]=.06
            if n==8:x[7]=.12
            nf,nm=sum(x[:6]),sum(x[6:])
            effective=effective_demography(p,nf,nm,Cf=x[5],demography_mode=MODE)
            self.assertEqual((effective.df,effective.dm,effective.d),(p.J_df,p.J_dm,p.J_d))
            self.assertEqual(effective.A_f,p.J_df*(nf-x[5])+p.J_d*x[5])
            self.assertEqual(effective.A_m,p.J_dm*nm)
            dx=eq.derivatives(x,p,demography_mode=MODE)
            original=eq.derivatives(x,p)
            expected=np.zeros(len(x));expected[0]=effective.A_f-p.A_f;expected[6]=effective.A_m-p.A_m
            assert_allclose(dx-original,expected,rtol=0,atol=2e-15)
            self.assertLess(abs(sum(dx[:6])),2e-15);self.assertLess(abs(sum(dx[6:])),2e-15)
            # La ecuación de Cf mantiene exactamente el egreso original, sin Of adicional.
            self.assertEqual(dx[5],p.PrC*x[4]-p.J_d*x[5])
            for fields in ({'k_f':0.},{'beta_f':0.,'beta_m':0.},{'PL':0.,'PH':0.,'PrC':0.},
                           {'gamma_f':0.,'gamma_m':0.},{'omega':0.},{'k_m':0.}):
                fields={k:v for k,v in fields.items() if hasattr(p,k)}
                delta=dx-eq.derivatives(x,replace(p,**fields),demography_mode=MODE)
                self.assertLess(abs(sum(delta[:6])),2e-15);self.assertLess(abs(sum(delta[6:])),2e-15)
            self.assertEqual(vars(p),before)

    # Exige Cf actual para impedir una compensación diferenciada incompleta.
    def test_missing_current_cancer_state_rejected(self):
        eq,sim,series,initial=self.scenario(4)
        with self.assertRaisesRegex(ValueError,'Cf'):
            effective_demography(series.at_time(0),1.,1.,demography_mode=MODE)

    # Comprueba Cf variable en los subpasos y conserva totales distintos de uno.
    def test_nonunit_totals_and_current_cancer_in_rk4(self):
        for n in (4,6,8):
            eq,sim,series,initial=self.scenario(n,explicit=True)
            x=initial.state.copy();x[:6]*=1.3;x[6:]*=.7
            custom=replace(initial,values=tuple(x),N0F=1.3,N0M=.7)
            saved=deepcopy(series.values)
            with patch.object(eq,'effective_demography',wraps=effective_demography) as helper:
                result=sim.simulate(series,custom,method="rk4",duration=.2,step=.1,demography_mode=MODE)
            self.assertGreaterEqual(helper.call_count,9)
            cancer_values=[]
            for call in helper.call_args_list:
                self.assertEqual(call.kwargs['demography_mode'],MODE)
                cancer_values.append(call.kwargs['Cf'])
                p,nf,nm=call.args
                d=effective_demography(p,nf,nm,**call.kwargs)
                self.assertEqual(d.A_f,p.J_df*(nf-call.kwargs['Cf'])+p.J_d*call.kwargs['Cf'])
            self.assertGreater(len(set(cancer_values)),2)
            assert_allclose(result.states[:,:6].sum(1),sum(x[:6]),rtol=0,atol=3e-15)
            assert_allclose(result.states[:,6:].sum(1),sum(x[6:]),rtol=0,atol=3e-15)
            assert_array_equal(result.states[0],x)
            for key,value in saved.items():assert_array_equal(series.values[key],value)

    # Contrasta ambos modos anteriores y verifica conservación del nuevo en todo el horizonte.
    def test_regression_and_full_horizon(self):
        for n,case in ((4,0),(6,0),(8,0),(8,4)):
            eq,sim,series,initial=self.scenario(n,case)
            for step in (.1,.05,.025):
                for mode in DEMOGRAPHY_MODES:
                    with self.subTest(model=n,case=case,step=step,mode=mode):
                        result=sim.simulate(series,initial,step=step,demography_mode=mode,method="rk4")
                        report=sim.validate_result(result)
                        self.assertEqual(result.demography_mode,mode);self.assertEqual(report['demography_mode'],mode)
                        self.assertTrue(np.isfinite(result.states).all());self.assertTrue((result.states>=0).all())
                        if mode!=MODE:
                            assert_array_equal(result.states,demographic_reference(n,case,mode,step))
                        else:
                            bound=32*np.finfo(float).eps*len(result.t)
                            assert_allclose(result.states[:,:6].sum(1),sum(initial.state[:6]),rtol=0,atol=bound)
                            assert_allclose(result.states[:,6:].sum(1),sum(initial.state[6:]),rtol=0,atol=bound)
                            self.assertLess(report['max_balance_residual_f'],2e-15)
                            self.assertLess(report['max_balance_residual_m'],2e-15)

    # Verifica exposición del modo en CLI y su selección explícita en los ejemplos.
    def test_cli_selection(self):
        args=['--omega-group','A16','--omega-alpha','0.01','--omega-variant','central','--omega-source','group','--demography-mode',MODE]
        for n in (4,6,8):
            help_result=subprocess.run([sys.executable,'-B',str(ROOT/f'examples/tr{n}_deterministic.py'),'--help'],capture_output=True,text=True)
            self.assertEqual(help_result.returncode,0);self.assertIn(MODE,help_result.stdout)
            if n!=4:
                spec=importlib.util.spec_from_file_location(f'differentiated_cli_{n}',ROOT/f'examples/tr{n}_deterministic.py')
                example=importlib.util.module_from_spec(spec);spec.loader.exec_module(example)
                with patch.object(example,'run') as run:
                    example.main(args)
                    self.assertEqual(run.call_args.kwargs['demography_mode'],MODE)

    # Comprueba diferencias relativas cuando la referencia es cero sin introducir divisores ficticios.
    def test_relative_comparison_zero_reference(self):
        spec=importlib.util.spec_from_file_location('mode_comparison',ROOT/'examples/compare_demography_modes.py')
        comparison=importlib.util.module_from_spec(spec);spec.loader.exec_module(comparison)
        delta,absolute,relative,defined=comparison.differences(np.array([0.,0.,2.]),np.array([0.,1.,3.]))
        assert_array_equal(defined,[True,False,True]);self.assertEqual(relative[0],0.)
        self.assertTrue(np.isnan(relative[1]));self.assertEqual(relative[2],.5)
