"""Equivalencia reducida y parametrizacion anual corregida de Tr6 para HPV y CC."""
from copy import deepcopy
from dataclasses import replace
from unittest.mock import patch
import unittest
import numpy as np
from numpy.testing import assert_allclose,assert_array_equal
from hpv.data import original_dataset,recalculate
from hpv.utils import vaccination_schedule
from hpv.models.tr6 import (adapt_parameters,initial_conditions,derivatives,rhs,
                           calculate_beta_for_tr6,OmegaSelection)
from hpv.models.tr4 import adapt_parameters as adapt4,derivatives as derivatives4


class Tr6CorrectedTests(unittest.TestCase):
    # Prepara parametros centrales con omega seleccionada para HPV y CC.
    @classmethod
    def setUpClass(cls):
        cls.g=recalculate(original_dataset())
        cls.selection=OmegaSelection("A16",.01,"central","group")
        cls.a=adapt_parameters(cls.g,beta_mode="tr6_calculated",k_f=0,
                              vaccination_source="equivalence test",omega_selection=cls.selection)
        cls.a4=adapt4(cls.g,beta_mode="tr4_calculated",k_f=0,vaccination_source="equivalence test")

    # Verifica tasas centrales sin omision de muC ni doble normalizacion.
    def test_demographic_rates_and_muC_once(self):
        x=initial_conditions(self.g).state*2
        for t in range(25):
            p=self.a.at_time(t);y=self.g.at_year(2016+t)
            self.assertEqual(p.J_d,y.pf["d"])
            self.assertEqual(p.J_df,y.pf["df"])
            self.assertEqual(p.J_dm,y.pm["dm"])
            self.assertAlmostEqual(p.J_d-(y.pf["mfAs"]-y.pf["mCAs"]),y.pf["muC"])
            delta=derivatives(x,p)-derivatives(x,replace(p,J_d=p.J_d-y.pf["muC"]))
            expected=np.zeros(8);expected[5]=-y.pf["muC"]*x[5]
            assert_allclose(delta,expected,rtol=3e-14,atol=3e-17)

    # Comprueba las betas anuales propias de Tr6 y sus flujos de referencia HPV.
    def test_annual_betas_and_reference_flows(self):
        b=calculate_beta_for_tr6(self.g);x=initial_conditions(self.g).state
        assert_allclose([b.metadata["denominator_f"],b.metadata["denominator_m"]],
                        [.04714249479798738,.02945076],rtol=1e-15)
        assert_allclose(np.column_stack((b.beta_f,b.beta_m))[[0,6,24]],
                        [[.025636122369,.060144209631],[.012391069141,.028744644923],
                         [.038090438518,.089356292547]],rtol=0,atol=5e-13)
        for t in range(25):
            p=self.a.at_time(t);q=self.a4.at_time(t);y=self.g.at_year(2016+t)
            self.assertEqual(p.beta_f,q.beta_f);self.assertEqual(p.beta_m,q.beta_m)
            delta=derivatives(x,p)-derivatives(x,replace(p,beta_f=0,beta_m=0))
            assert_allclose(delta[[2,7]],[y.pf["incidence_f"],y.pm["incidence_m"]],rtol=3e-13,atol=3e-17)
        for name in ("beta_f","beta_m"):
            for i in range(24):
                self.assertAlmostEqual(getattr(self.a.at_time(i+.5),name),
                                       (self.a.values[name][i]+self.a.values[name][i+1])/2)
        with patch("hpv.models.tr6.parameters.calculate_beta_for_tr6",side_effect=AssertionError("double transform")):
            rhs(.5,x,self.a)

    # Compara derivadas reducidas con poblaciones arbitrarias y cualquier omega finita.
    def test_reduced_equivalence_nonunit_populations(self):
        base=initial_conditions(self.g).state;base[0]+=base[1];base[1]=0
        states=[base,base*.2,base*3,np.array([.8,0,.02,.01,.005,.003,1.4,.08]),
                np.array([0.,0.,.2,.1,.04,.02,0.,.3])]
        maximum=0.
        for t in (0,.5,7.8,8,24):
            p=self.a.at_time(t);p4=self.a4.at_time(t)
            for x in states:
                for omega in (0,.1,2):
                    actual=derivatives(x,replace(p,omega=omega));expected=derivatives4(x,p4)
                    maximum=max(maximum,float(abs(actual-expected).max()))
                    assert_allclose(actual,expected,rtol=2e-14,atol=2e-16)
                    self.assertEqual(actual[1],0)
        self.assertLessEqual(maximum,2e-16)

    # Conserva el traslado omega*Vf, la masa y la ausencia de perdida de proteccion en varones.
    def test_omega_transfer_and_population_balances(self):
        x=initial_conditions(self.g).state*2;p=self.a.at_time(6)
        delta=derivatives(x,p)-derivatives(x,replace(p,omega=0))
        expected=np.zeros(8);expected[0]=p.omega*x[1];expected[1]=-expected[0]
        assert_allclose(delta,expected,rtol=3e-14,atol=3e-17)
        dx=derivatives(x,p)
        self.assertAlmostEqual(sum(dx[:6]),p.A_f-p.J_df*sum(x[:5])-p.J_d*x[5])
        self.assertAlmostEqual(sum(dx[6:]),p.A_m-p.J_dm*sum(x[6:]))

    # Integra los escenarios compartidos de vacunacion HPV sin usar las tasas masculinas.
    def test_shared_vaccination_modes_and_explicit_compatibility(self):
        for scenario in ("historical_then_fixed","fixed"):
            for case in range(7):
                schedule=vaccination_schedule(scenario=scenario,case=case)
                a=adapt_parameters(self.g,beta_mode="tr6_calculated",vaccination_schedule=schedule,
                                   omega_selection=self.selection)
                assert_array_equal(a.values["k_f"],schedule.k_f)
                self.assertEqual(a.at_time(7.999).k_f,schedule.k_f[7])
                self.assertEqual(a.at_time(8).k_f,schedule.k_f[8])
                self.assertNotIn("k_m",a.values)
        schedule=vaccination_schedule(scenario="fixed",female=.63,male=.2,target_years=2)
        a=adapt_parameters(self.g,vaccination_schedule=schedule)
        self.assertAlmostEqual(a.at_time(0).k_f,-np.log(.37)/2)
        history=vaccination_schedule(scenario="historical_then_fixed",case=0)
        self.assertEqual(history.coverage_f[2],.9884)
        a=adapt_parameters(self.g,vaccination_schedule=history)
        history.k_f[0]=999
        self.assertNotEqual(a.values["k_f"][0],999)
        explicit=adapt_parameters(self.g,beta_f=.3,beta_m=.4,beta_source="test",k_f=.2,vaccination_source="test")
        self.assertEqual(explicit.at_time(0).beta_f,.3)
        self.assertEqual(explicit.at_time(0).k_f,.2)
        self.assertIsNone(adapt_parameters(self.g).at_time(0).beta_f)
        self.assertIsNone(adapt_parameters(self.g,beta_mode="tr6_calculated").at_time(0).omega)

    # Rechaza fuentes ambiguas y calendarios incompletos de vacunacion HPV.
    def test_invalid_modes_and_schedules(self):
        schedule=vaccination_schedule(scenario="fixed",case=0)
        for kwargs in ({"beta_mode":"other"},{"beta_mode":"tr6_calculated","beta_f":1},
                       {"beta_mode":"tr6_calculated","beta_m":1},
                       {"beta_mode":"tr6_calculated","beta_source":"test"},
                       {"vaccination_schedule":schedule,"k_f":0},
                       {"vaccination_schedule":schedule,"vaccination_source":"test"},
                       {"vaccination_schedule":vaccination_schedule(scenario="fixed",case=0,years=[2016])},
                       {"vaccination_schedule":replace(schedule,k_f=np.full(25,-1))}):
            with self.assertRaises(ValueError):adapt_parameters(self.g,**kwargs)

    # Rechaza referencias invalidas y denominadores nulos sin sustituirlos por eps.
    def test_invalid_reference_and_incidence(self):
        ci=initial_conditions(self.g)
        for index,value in ((0,-1),(1,np.nan),(2,np.inf),(7,0)):
            x=ci.state;x[index]=value
            with patch("hpv.models.tr6.parameters.initial_conditions",return_value=replace(ci,values=tuple(x))):
                with self.assertRaises(ValueError):calculate_beta_for_tr6(self.g)
        for invalid in (replace(ci,year=2022),replace(ci,values=tuple(ci.state*2))):
            with patch("hpv.models.tr6.parameters.initial_conditions",return_value=invalid):
                with self.assertRaises(ValueError):calculate_beta_for_tr6(self.g)
        for group,name in (("pf","incidence_f"),("pm","incidence_m")):
            for value in (-1,np.nan,np.inf):
                g=deepcopy(self.g);getattr(g.projections,group)[name][0]=value
                with self.assertRaises(ValueError):calculate_beta_for_tr6(g)

    # Verifica direccion hacia el dominio no negativo en las fronteras de HPV y CC.
    def test_nonnegative_boundary_derivatives_and_no_state_mutation(self):
        for scale in (.2,1,3):
            for i in range(8):
                x=initial_conditions(self.g).state*scale;x[i]=0;before=x.copy()
                for t in (0,6,24):
                    dx=derivatives(x,self.a.at_time(t))
                    self.assertTrue(np.all(np.isfinite(dx)))
                    self.assertGreaterEqual(dx[i],-1e-14)
                assert_array_equal(x,before)
