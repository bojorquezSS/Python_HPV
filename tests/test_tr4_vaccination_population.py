"""Selector vacunal de Tr4: pesos, compatibilidad histÃ³rica y aplicaciÃ³n Ãºnica."""
from copy import deepcopy
from dataclasses import replace
import unittest
from unittest.mock import patch
import numpy as np
from numpy.testing import assert_array_equal,assert_allclose
from hpv.models.tr4 import adapt_parameters,initial_conditions,vaccination_population_weights
from hpv.models.tr4.central_inputs import central_inputs
from hpv.models.tr4.parameters import Tr4ParameterSeries
from hpv.models.tr4.simulation import simulate,validate_result
from hpv.utils import vaccination_schedule


class VaccinationPopulationTests(unittest.TestCase):
    # Prepara entradas centrales sin ajustes y mantiene el calendario original intacto.
    @classmethod
    # Construye Ãºnicamente los bloques centrales que utiliza Tr4.
    def setUpClass(cls):
        cls.g=central_inputs()
        cls.schedule=vaccination_schedule(scenario='historical_then_fixed',case=0)

    # Contrasta los 25 pesos con los cocientes demogrÃ¡ficos del mismo escenario.
    def test_annual_weights_and_default(self):
        pop=self.g.inputs.original_data['demography']
        expected=pop['P15_19_f']/pop['Nf_datos']
        assert_array_equal(vaccination_population_weights(self.g),expected)
        a=adapt_parameters(self.g,vaccination_schedule=self.schedule)
        self.assertEqual(a.vaccination_population,'quinquenio_15_19')
        assert_array_equal(a.values['k_f'],-np.log(1-self.schedule.coverage_f*expected))
        assert_array_equal(a.metadata['vaccination_population']['original_k_f'],self.schedule.k_f)

    # Verifica reproducciÃ³n exacta de las tasas originales y preservaciÃ³n de todas las demÃ¡s tasas.
    def test_total_unchanged_and_other_parameters(self):
        original=self.schedule.k_f.copy()
        total=adapt_parameters(self.g,beta_mode='tr4_calculated',vaccination_schedule=self.schedule,vaccination_population='poblacion_total')
        weighted=adapt_parameters(self.g,beta_mode='tr4_calculated',vaccination_schedule=self.schedule)
        assert_array_equal(total.values['k_f'],original)
        for key in total.values:
            if key!='k_f':
                assert_array_equal(total.values[key],weighted.values[key])
        assert_array_equal(self.schedule.k_f,original)
        assert_array_equal(initial_conditions(self.g).state,initial_conditions(deepcopy(self.g)).state)

    # Comprueba que repetir la adaptaciÃ³n no acumula pesos ni modifica calendario o entradas.
    def test_no_double_weight_or_shared_mutation(self):
        a=adapt_parameters(self.g,vaccination_schedule=self.schedule)
        b=adapt_parameters(self.g,vaccination_schedule=self.schedule)
        w=vaccination_population_weights(self.g)
        assert_array_equal(a.values['k_f'],w*self.schedule.k_f)
        assert_array_equal(a.values['k_f'],b.values['k_f'])
        self.assertNotEqual(a.values['k_f'][0],w[0]**2*self.schedule.k_f[0])
        a.values['k_f'][0]=999
        a.metadata['vaccination_population']['weights'][0]=999
        self.assertNotEqual(b.at_time(0).k_f,999)
        self.assertNotEqual(self.schedule.k_f[0],999)
        self.assertFalse(b.metadata['vaccination_population']['efficacy_factor_applied'])

    # Conserva escalones anuales y los extremos del calendario para ambas poblaciones.
    def test_annual_boundaries(self):
        for selection in ('quinquenio_15_19','poblacion_total'):
            a=adapt_parameters(self.g,vaccination_schedule=self.schedule,vaccination_population=selection)
            for j in range(1,25):
                self.assertEqual(a.at_time(j-1e-6).k_f,a.values['k_f'][j-1])
                self.assertEqual(a.at_time(j).k_f,a.values['k_f'][j])
            self.assertEqual(a.at_time(-1).k_f,a.values['k_f'][0])
            self.assertEqual(a.at_time(30).k_f,a.values['k_f'][-1])

    # Usa la demografÃ­a del escenario recibido y nunca el denominador SICAM.
    def test_scenario_populations_not_SICAM(self):
        g=deepcopy(self.g)
        g.inputs.original_data['demography']['P15_19_f']=self.g.inputs.original_data['demography']['P15_19_f']/2
        g.inputs.original_data['sicam']['Pob_F'][:]=1
        assert_array_equal(vaccination_population_weights(g),vaccination_population_weights(self.g)/2)

    # Rechaza poblaciones invÃ¡lidas o desalineadas sin sustituirlas silenciosamente.
    def test_invalid_population_data(self):
        for key,value in (('Nf_datos',np.zeros(25)),('Nf_datos',np.full(25,np.nan)),
                          ('P15_19_f',np.ones(24)),('P15_19_f',np.full(25,1e12))):
            g=deepcopy(self.g)
            g.inputs.original_data['demography'][key]=value
            with self.assertRaises(ValueError):
                adapt_parameters(g,k_f=.2,vaccination_source='test')
        g=deepcopy(self.g)
        g.inputs.configurations['demography_years']=np.arange(2017,2042)
        with self.assertRaises(ValueError):
            vaccination_population_weights(g)
        g=deepcopy(self.g)
        g.inputs=None
        with self.assertRaises(ValueError):
            vaccination_population_weights(g)
        assert_array_equal(vaccination_population_weights(g,'poblacion_total'),np.ones(25))

    # Valida selector, tasas escalares sin ponderar y parÃ¡metros todavÃ­a pendientes.
    def test_explicit_scalar_pending_and_invalid_selection(self):
        for selection in ('invalid',None,True):
            with self.assertRaises(ValueError):
                adapt_parameters(self.g,vaccination_population=selection)
        a=adapt_parameters(self.g,k_f=.2,vaccination_source='test')
        assert_array_equal(a.values['k_f'],.2*vaccination_population_weights(self.g))
        a=adapt_parameters(self.g,k_f=.2,vaccination_source='test',vaccination_population='poblacion_total')
        self.assertEqual(a.values['k_f'],.2)
        self.assertIsNone(adapt_parameters(self.g).values['k_f'])
        with self.assertRaises(ValueError):
            adapt_parameters(self.g,k_f=-1,vaccination_source='test')

    # Mantiene explÃ­citamente la opciÃ³n total en las series construidas por rutas congeladas.
    def test_direct_historical_series(self):
        a=adapt_parameters(self.g,vaccination_schedule=self.schedule,vaccination_population='poblacion_total')
        frozen=Tr4ParameterSeries(a.years,deepcopy(a.values),a.incidence_f,a.incidence_m,{})
        self.assertEqual(frozen.vaccination_population,'poblacion_total')
        assert_array_equal(frozen.values['k_f'],self.schedule.k_f)

    # Verifica compatibilidad determinista exacta contra una serie histÃ³rica de tasas sin ponderar.
    def test_deterministic_total_and_weighted(self):
        total=adapt_parameters(self.g,beta_mode='tr4_calculated',vaccination_schedule=self.schedule,vaccination_population='poblacion_total')
        legacy=Tr4ParameterSeries(total.years,deepcopy(total.values),total.incidence_f,total.incidence_m,{})
        legacy.values['k_f']=self.schedule.k_f.copy()
        weighted=adapt_parameters(self.g,beta_mode='tr4_calculated',vaccination_schedule=self.schedule)
        ci=initial_conditions(self.g)
        options=dict(duration=2.,step=.1,demography_mode='constant_population_differentiated',rtol=1e-10,atol=1e-13)
        a,b,c=(simulate(p,ci,**options) for p in (total,legacy,weighted))
        assert_array_equal(a.states,b.states)
        self.assertGreater(float(np.max(abs(a.states-c.states))),.01)
        for result in (a,c):
            check=validate_result(result)
            self.assertTrue(check['finite'] and check['nonnegative_within_tolerance'])
            self.assertLess(check['max_total_change_f'],1e-10)
            self.assertLess(check['max_total_change_m'],1e-10)

    # Impide ajustes auxiliares al construir las entradas centrales utilizadas por Tr4.
    def test_no_fitting_required(self):
        with patch('numpy.polyfit',side_effect=AssertionError('No fits allowed')):
            g=central_inputs()
            a=adapt_parameters(g,beta_mode='tr4_calculated',vaccination_schedule=self.schedule)
            self.assertEqual(a.values['eV'],.93)
