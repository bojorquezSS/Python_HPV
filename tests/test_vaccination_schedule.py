"""Seleccion compartida de coberturas y calendarios de vacunacion HPV."""
import json
import subprocess
import sys
import unittest
import numpy as np
from numpy.testing import assert_allclose, assert_array_equal
from hpv.utils import (COVERAGES, select_coverages, build_annual_coverages,
                       vaccination_schedule, coverage_to_rate)


class VaccinationScheduleTests(unittest.TestCase):
    # Comprueba el orden de los siete casos originales de vacunacion HPV.
    def test_seven_predefined_cases(self):
        expected=((0.,0.),(.48,0.),(.70,0.),(.90,0.),(.48,.20),(.70,.40),(.90,.90))
        self.assertEqual(COVERAGES,expected)
        for case,pair in enumerate(expected):
            self.assertEqual(select_coverages(case),pair)
            schedule=vaccination_schedule(case=case,scenario="fixed")
            assert_array_equal(schedule.coverage_f,np.full(25,pair[0]))
            assert_array_equal(schedule.coverage_m,np.full(25,pair[1]))

    # Acepta los extremos personalizados de 0 y 99 por ciento para HPV.
    def test_custom_endpoints(self):
        self.assertEqual(select_coverages(female=0,male=.99),(0.,.99))
        schedule=vaccination_schedule(female=.99,male=0,scenario="fixed")
        assert_allclose(schedule.k_f,-np.log(.01),rtol=2e-15)
        assert_array_equal(schedule.k_m,np.zeros(25))

    # Rechaza coberturas personalizadas invalidas sin limitar la historia de HPV.
    def test_invalid_custom_coverages(self):
        for value in (-.01,.99001,1,np.nan,np.inf,True,'0.5',[.5],1j):
            for kwargs in ({"female":value,"male":0},{"female":0,"male":value}):
                with self.subTest(kwargs=kwargs):
                    with self.assertRaises(ValueError):select_coverages(**kwargs)

    # Rechaza selecciones ambiguas e indices de caso invalidos para HPV.
    def test_invalid_or_ambiguous_selection(self):
        for kwargs in ({},{"female":.5},{"male":.5},{"case":0,"female":0,"male":0},
                       {"case":-1},{"case":7},{"case":True},{"case":1.0},{"case":"1"}):
            with self.assertRaises(ValueError):select_coverages(**kwargs)
        self.assertEqual(select_coverages(np.int64(4)),(.48,.20))

    # Conserva las ocho coberturas historicas exactas de HPV y la serie masculina nula.
    def test_exact_historical_coverages(self):
        a=vaccination_schedule(case=6,scenario="historical_then_fixed")
        expected=np.array([.9836,.9921,.9884,.97,.1122,.0045,.4801,.5775])
        assert_array_equal(a.coverage_f[:8],expected)
        assert_array_equal(a.coverage_m[:8],np.zeros(8))
        self.assertEqual(a.coverage_f[1],.9921)
        self.assertGreater(a.coverage_f[1],.99)
        self.assertEqual(a.years,tuple(range(2016,2041)))

    # Verifica el cambio de historia a cobertura fija en 2024 para ambos sexos.
    def test_historical_to_fixed_boundary(self):
        a=vaccination_schedule(case=4,scenario="historical_then_fixed")
        self.assertEqual(a.coverage_f[7],.5775)
        assert_array_equal(a.coverage_f[8:],np.full(17,.48))
        assert_array_equal(a.coverage_m[8:],np.full(17,.20))

    # Excluye toda historia al solicitar cobertura fija desde 2016 para HPV.
    def test_fixed_from_start(self):
        a=vaccination_schedule(female=.3,male=.1,scenario="fixed")
        assert_array_equal(a.coverage_f,np.full(25,.3))
        assert_array_equal(a.coverage_m,np.full(25,.1))
        self.assertIsNone(a.metadata["historical_source"])
        self.assertEqual(a.metadata["historical_years_used"],())

    # Comprueba tasas anuales de HPV y el escalamiento por el periodo de aplicacion.
    def test_conversion_and_target_period(self):
        a=vaccination_schedule(case=6,scenario="historical_then_fixed",target_years=2)
        assert_allclose(a.k_f,-np.log(1-a.coverage_f)/2,rtol=0,atol=0)
        assert_allclose(a.k_m,coverage_to_rate(a.coverage_m,2),rtol=0,atol=0)
        self.assertGreater(a.k_f[1],1)
        self.assertEqual(a.target_years,2)
        self.assertEqual(a.metadata["rate_units"],"year^-1")

    # Rechaza periodos de conversion invalidos para la vacunacion HPV.
    def test_invalid_target_period(self):
        for value in (0,-1,np.nan,np.inf,True,'1',[1],1j):
            with self.assertRaises(ValueError):
                vaccination_schedule(case=0,scenario="fixed",target_years=value)

    # Admite subconjuntos anuales crecientes sin extrapolar la vacunacion HPV.
    def test_requested_year_subsets(self):
        a=vaccination_schedule(case=5,scenario="historical_then_fixed",years=[2017,2023,2024,2040])
        self.assertEqual(a.years,(2017,2023,2024,2040))
        assert_array_equal(a.coverage_f,[.9921,.5775,.7,.7])
        assert_array_equal(a.coverage_m,[0,0,.4,.4])
        b=vaccination_schedule(case=0,scenario="fixed",years=(y for y in [2020,2022]))
        self.assertEqual(b.years,(2020,2022))

    # Rechaza calendarios fuera de 2016-2040, repetidos o no enteros para HPV.
    def test_invalid_years(self):
        for years in ([],[2015],[2041],[2016,2016],[2020,2019],[2016.0],[True],2016,['2016']):
            with self.assertRaises(ValueError):
                vaccination_schedule(case=0,scenario="fixed",years=years)

    # Rechaza modalidades temporales y parejas de coberturas invalidas para HPV.
    def test_invalid_scenario_and_pair(self):
        with self.assertRaises(ValueError):vaccination_schedule(case=0,scenario="other")
        for pair in (None,[.1],[.1,.2,.3],[.9921,0]):
            with self.assertRaises(ValueError):build_annual_coverages(pair,scenario="fixed")

    # Verifica la seleccion OFFICIAL de 2018 frente a ADMIN en la vacunacion HPV.
    def test_historical_provenance_and_independent_results(self):
        a=vaccination_schedule(case=0,scenario="historical_then_fixed")
        self.assertEqual(a.coverage_f[a.years.index(2018)],.9884)
        self.assertIn("OFFICIAL=0.9884",a.metadata["historical_discrepancy"])
        self.assertIn("ADMIN=0.98 no seleccionado",a.metadata["historical_discrepancy"])
        self.assertIn("investigadora",a.metadata["historical_discrepancy"])
        self.assertIn("OFFICIAL",a.metadata["historical_source"])
        a.coverage_f[0]=0; a.k_f[0]=0
        b=vaccination_schedule(case=0,scenario="historical_then_fixed")
        self.assertEqual(b.coverage_f[0],.9836)
        self.assertGreater(b.k_f[0],0)

    # Comprueba en un proceso limpio que la utilidad HPV no importa modelos ni hpv.data.
    def test_no_model_dependency(self):
        code="import sys,json; from hpv.utils import vaccination_schedule; vaccination_schedule(case=0,scenario='fixed'); print(json.dumps([n for n in sys.modules if n.startswith(('hpv.models','hpv.data','hpv.parameters'))]))"
        result=subprocess.run([sys.executable,"-B","-c",code],capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(result.stdout),[])

    # Verifica compatibilidad de la conversion compartida con los escenarios existentes de Tr0.
    def test_tr0_compatibility(self):
        from hpv.models.tr0.vaccination import vaccination_scenario
        for case in range(7):
            old=vaccination_scenario(case)
            new=vaccination_schedule(case=case,scenario="fixed")
            self.assertEqual(old.coverage_f,new.coverage_f[0])
            self.assertEqual(old.coverage_m,new.coverage_m[0])
            self.assertEqual(old.kF,new.k_f[0])
            self.assertEqual(old.kM,new.k_m[0])
