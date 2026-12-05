"""Equivalencias y parametrizacion corregida de Tr8 para HPV y CC."""
from copy import deepcopy
from dataclasses import replace
from unittest.mock import patch
import unittest
import numpy as np
from numpy.testing import assert_allclose,assert_array_equal
from hpv.data import original_dataset,recalculate
from hpv.utils import vaccination_schedule
from hpv.models.tr8 import (adapt_parameters,initial_conditions,derivatives,rhs,
                           calculate_beta_for_tr8,OmegaSelection,Tr8Parameters)
from hpv.models.tr6 import Tr6Parameters,derivatives as f6
from hpv.models.tr4 import Tr4Parameters,derivatives as f4


class Tr8CorrectedTests(unittest.TestCase):
    # Prepara Tr8 desde la fuente central de HPV y CC sin cambiar sus CI.
    @classmethod
    def setUpClass(cls):
        cls.g=recalculate(original_dataset());cls.ci=initial_conditions(cls.g)
        cls.selection=OmegaSelection("A16",.01,"central","group")
        cls.a=adapt_parameters(cls.g,beta_mode="tr8_calculated",k_f=0,k_m=0,
                              vaccination_source="equivalence test",omega_selection=cls.selection)

    # Comprueba egresos directos, unidades y la contribucion unica de muC a CC.
    def test_demographic_rates_and_muC_once(self):
        x=self.ci.state*2
        for t in range(25):
            p=self.a.at_time(t);y=self.g.at_year(2016+t)
            self.assertEqual((p.J_d,p.J_df,p.J_dm),(y.pf["d"],y.pf["df"],y.pm["dm"]))
            delta=derivatives(x,p)-derivatives(x,replace(p,J_d=p.J_d-y.pf["muC"]))
            expected=np.zeros(9);expected[5]=-y.pf["muC"]*x[5]
            assert_allclose(delta,expected,rtol=3e-14,atol=3e-17)
        for name in ("J_d","J_df","J_dm","beta_f","beta_m","k_f","k_m"):
            self.assertEqual(self.a.metadata["units"][name],"year^-1")

    # Verifica igualdad con Tr6 sin vacunacion masculina para poblaciones no unitarias.
    def test_reduction_to_tr6_nonunit_populations(self):
        x=self.ci.state;states=[x*.2,x,x*3,np.array([.8,.1,.02,.01,.005,.003,1.4,0,.08])]
        for t in (0,.5,7.8,8,24):
            p=self.a.at_time(t)
            for state in states:
                state=state.copy();state[7]=0
                for omega in (0,.1,2):
                    p8=replace(p,k_f=.2,k_m=0,omega=omega)
                    args={k:v for k,v in vars(p8).items() if k!="k_m"}
                    actual=derivatives(state,p8)
                    assert_allclose(actual[[0,1,2,3,4,5,6,8]],f6(state[[0,1,2,3,4,5,6,8]],Tr6Parameters(**args)),rtol=2e-14,atol=2e-16)
                    self.assertEqual(actual[7],0)

    # Verifica igualdad reducida con Tr4 sin vacunacion de ninguno de los sexos.
    def test_reduction_to_tr4_nonunit_populations(self):
        x=self.ci.state;x[0]+=x[1];x[1]=0;x[6]+=x[7];x[7]=0
        for scale in (.2,1,3):
            for t in (0,.5,7.8,24):
                p=self.a.at_time(t)
                for omega in (0,.1,2):
                    p8=replace(p,omega=omega)
                    args={k:v for k,v in vars(p8).items() if k not in ("omega","k_m")}
                    actual=derivatives(x*scale,p8)
                    assert_allclose(actual[[0,1,2,3,4,5,6,8]],f4((x*scale)[[0,1,2,3,4,5,6,8]],Tr4Parameters(**args)),rtol=2e-14,atol=2e-16)
                    assert_array_equal(actual[[1,7]],[0,0])

    # Deriva y verifica las betas con vacunados de ambos sexos y referencia fija de 2016.
    def test_beta_reference_with_nonzero_male_vaccination(self):
        g=deepcopy(self.g);g.initial_conditions.pm["CI_Vm"]=.1
        before=g.initial_conditions.pm.copy()
        b=calculate_beta_for_tr8(g,male_policy="population_consistent")
        ci=initial_conditions(g,male_policy="population_consistent");x=ci.state
        ev=g.at_year(2016).pV["eV"]
        df=(x[0]+(1-ev)*x[1])*x[8]/sum(x[6:])
        dm=(x[6]+(1-ev)*x[7])*sum(x[2:5])/sum(x[:6])
        self.assertAlmostEqual(b.metadata["denominator_f"],df)
        self.assertAlmostEqual(b.metadata["denominator_m"],dm)
        self.assertNotAlmostEqual(dm,x[6]*sum(x[2:5])/sum(x[:6]))
        a=adapt_parameters(g,beta_mode="tr8_calculated",reference_male_policy="population_consistent",
                           k_f=0,k_m=0,vaccination_source="test",omega_selection=self.selection)
        for t in range(25):
            p=a.at_time(t);delta=derivatives(x,p)-derivatives(x,replace(p,beta_f=0,beta_m=0))
            assert_allclose(delta[[2,8]],[g.at_year(2016+t).pf["incidence_f"],g.at_year(2016+t).pm["incidence_m"]],rtol=3e-13,atol=3e-17)
        self.assertEqual(g.initial_conditions.pm,before)
        with self.assertRaises(ValueError):calculate_beta_for_tr8(g)
        with patch("hpv.models.tr8.parameters.calculate_beta_for_tr8",side_effect=AssertionError("double transform")):
            rhs(.5,x,a)

    # Comprueba los 25 valores e interpolacion de las betas actuales de HPV.
    def test_default_annual_betas(self):
        b=calculate_beta_for_tr8(self.g)
        self.assertEqual(b.beta_f.shape,(25,));self.assertEqual(b.beta_m.shape,(25,))
        assert_allclose(np.column_stack((b.beta_f,b.beta_m))[[0,6,24]],
                        [[.025636122369,.060144209631],[.012391069141,.028744644923],
                         [.038090438518,.089356292547]],rtol=0,atol=5e-13)
        for name in ("beta_f","beta_m"):
            for i in range(24):
                self.assertAlmostEqual(getattr(self.a.at_time(i+.5),name),(self.a.values[name][i]+self.a.values[name][i+1])/2)

    # Verifica vacunacion femenina y masculina compartida y compatibilidad explicita.
    def test_shared_vaccination_and_explicit_modes(self):
        for scenario in ("historical_then_fixed","fixed"):
            for case in range(7):
                schedule=vaccination_schedule(scenario=scenario,case=case)
                a=adapt_parameters(self.g,vaccination_schedule=schedule)
                assert_array_equal(a.values["k_f"],schedule.k_f)
                assert_array_equal(a.values["k_m"],schedule.k_m)
                for t in (0,7.999,8,24):
                    index=min(int(t),24);p=a.at_time(t)
                    self.assertEqual(p.k_f,schedule.k_f[index]);self.assertEqual(p.k_m,schedule.k_m[index])
        schedule=vaccination_schedule(scenario="fixed",female=.6,male=.3,target_years=2)
        a=adapt_parameters(self.g,vaccination_schedule=schedule)
        self.assertAlmostEqual(a.at_time(0).k_m,-np.log(.7)/2)
        schedule.k_m[0]=999
        self.assertNotEqual(a.values["k_m"][0],999)
        history=vaccination_schedule(scenario="historical_then_fixed",case=0)
        self.assertEqual(history.coverage_f[2],.9884)
        p=adapt_parameters(self.g,beta_f=.3,beta_m=.4,beta_source="test",k_f=.1,k_m=.2,vaccination_source="test").at_time(0)
        self.assertEqual((p.beta_f,p.beta_m,p.k_f,p.k_m),(.3,.4,.1,.2))
        pending=adapt_parameters(self.g).at_time(0)
        self.assertIsNone(pending.beta_f);self.assertIsNone(pending.omega)

    # Conserva ambos traslados omega*V, balances poblacionales y fronteras no negativas.
    def test_omega_balances_and_nonnegative_boundaries(self):
        x=self.ci.state*2;x[6]-=.1;x[7]=.1
        for t in (0,6,24):
            p=replace(self.a.at_time(t),k_f=.1,k_m=.2)
            dx=derivatives(x,p);delta=dx-derivatives(x,replace(p,omega=0))
            expected=np.zeros(9);expected[0]=p.omega*x[1];expected[1]=-expected[0]
            expected[6]=p.omega*x[7];expected[7]=-expected[6]
            assert_allclose(delta,expected,rtol=3e-14,atol=3e-17)
            self.assertAlmostEqual(sum(dx[:6]),p.A_f-p.J_df*sum(x[:5])-p.J_d*x[5])
            self.assertAlmostEqual(sum(dx[6:]),p.A_m-p.J_dm*sum(x[6:]))
            for index in range(9):
                boundary=x.copy();boundary[index]=0;before=boundary.copy()
                self.assertGreaterEqual(derivatives(boundary,p)[index],-1e-14)
                assert_array_equal(boundary,before)

    # Rechaza parametros ambiguos, referencias invalidas y calendarios incompletos de HPV.
    def test_invalid_calculated_inputs(self):
        schedule=vaccination_schedule(scenario="fixed",case=0)
        for kwargs in ({"beta_mode":"other"},{"beta_mode":"tr8_calculated","beta_f":.1},
                       {"beta_mode":"tr8_calculated","beta_m":.1},{"beta_mode":"tr8_calculated","beta_source":"test"},
                       {"vaccination_schedule":schedule,"k_f":0},{"vaccination_schedule":schedule,"k_m":0},
                       {"vaccination_schedule":schedule,"vaccination_source":"test"},
                       {"vaccination_schedule":replace(schedule,k_m=np.full(25,np.nan))},
                       {"vaccination_schedule":replace(schedule,k_m=np.full(25,-1))},
                       {"vaccination_schedule":vaccination_schedule(scenario="fixed",case=0,years=[2016])}):
            with self.assertRaises(ValueError):adapt_parameters(self.g,**kwargs)
        for index,value in ((0,-1),(7,np.inf),(8,0)):
            x=self.ci.state;x[index]=value
            with patch("hpv.models.tr8.parameters.initial_conditions",return_value=replace(self.ci,values=tuple(x))):
                with self.assertRaises(ValueError):calculate_beta_for_tr8(self.g)
        for group,name in (("pf","incidence_f"),("pm","incidence_m")):
            for value in (-1,np.nan,np.inf):
                g=deepcopy(self.g);getattr(g.projections,group)[name][0]=value
                with self.assertRaises(ValueError):calculate_beta_for_tr8(g)
