"""Validacion LSODA independiente de las regresiones historicas de RK4."""
from dataclasses import replace
from types import SimpleNamespace
import importlib
import unittest
from unittest.mock import patch
import numpy as np
from numpy.testing import assert_allclose, assert_array_equal
from hpv.utils.integration import integrate_ode
from hpv.data import recalculate, original_dataset
from hpv.utils import vaccination_schedule


# Construye escenarios existentes sin alterar sus parametros cientificos.
def scenario(name, case=0):
    g=recalculate(original_dataset())
    model=importlib.import_module("hpv.models."+name)
    sim=importlib.import_module("hpv.models."+name+".simulation")
    initial=model.initial_conditions(g)
    options=dict(beta_mode=name+"_calculated", vaccination_schedule=vaccination_for_case(case))
    if name in ("tr6","tr8"):
        options["omega_selection"]=model.OmegaSelection("A16",.01,"central","group")
    if name=="tr8": options["reference_male_policy"]=initial.male_policy
    return sim,model.adapt_parameters(g,**options),initial


# Reutiliza el selector publico de vacunacion anual.
def vaccination_for_case(case):
    return vaccination_schedule(scenario="historical_then_fixed",case=case)


class LSODATests(unittest.TestCase):
    # Contrasta cambios anuales con una solucion analitica y mallas distintas.
    def test_discontinuities_and_output_grids(self):
        # Selecciona una tasa constante por intervalo anual.
        def rhs(t,x):
            return -x*(1 if t<1 else 2)
        for t in (np.array([0.,.3,1.,1.7,2.]),np.linspace(0,2,101)):
            x=integrate_ode(rhs,[1.],t,breakpoints=[1,2])
            expected=np.exp(-np.minimum(t,1)-2*np.maximum(t-1,0))
            assert_allclose(x[:,0],expected,rtol=1e-7,atol=1e-9)

    # Comprueba validaciones y errores informativos del integrador SciPy.
    def test_failures(self):
        for options in ({"method":"bad"},{"rtol":0},{"atol":-1}):
            with self.assertRaises(ValueError): integrate_ode(lambda t,x:-x,[1.],[0,1],**options)
        with patch("scipy.integrate.solve_ivp",return_value=SimpleNamespace(success=False,message="Excess work")):
            with self.assertRaisesRegex(RuntimeError,"LSODA failed.*Excess work"):
                integrate_ode(lambda t,x:-x,[1.],[0,1])

    # Comprueba extremos anuales y continuidad del estado sin solicitar el punto del salto.
    def test_annual_endpoint_convention(self):
        from scipy.integrate import solve_ivp
        calls=[]

        # Usa la misma conversion al calendario que los parametros de HPV y CC.
        def rhs(t,x):
            return np.ones_like(x)*(np.floor(2016.+t)-2015.)

        # Audita cada intervalo y conserva la ejecucion real de LSODA.
        def observed(fun,t_span,y0,**kwargs):
            start,end=t_span
            calls.append((t_span,y0.copy(),fun(start,y0),fun(end,y0)))
            self.assertEqual(kwargs["method"],"LSODA")
            return solve_ivp(fun,t_span,y0,**kwargs)

        with patch("scipy.integrate.solve_ivp",side_effect=observed):
            x=integrate_ode(rhs,[0.],[0.,.3,1.7,2.],breakpoints=[1,2])
        assert_allclose(x[:,0],[0.,.3,2.4,3.],rtol=1e-8,atol=1e-10)
        self.assertEqual([c[0] for c in calls],[(0.,1.),(1.,2.)])
        for i,(_,initial,left,right) in enumerate(calls):
            assert_allclose(left,[i+1.],rtol=0,atol=0)
            assert_array_equal(left,right)
            assert_allclose(initial,[float(i)],rtol=1e-8,atol=1e-10)

    # Rechaza soluciones incompletas o no finitas aunque SciPy indique exito.
    def test_invalid_solver_output(self):
        for output in (SimpleNamespace(success=True,y=np.array([[1.,np.nan]]),t=np.array([0.,1.])),
                       SimpleNamespace(success=True,y=np.array([[1.]]),t=np.array([0.]))):
            with patch("scipy.integrate.solve_ivp",return_value=output):
                with self.assertRaisesRegex(RuntimeError,"incomplete or nonfinite"):
                    integrate_ode(lambda t,x:-x,[1.],[0.,1.])

    # Verifica modelos, balances, reproducibilidad, convergencia y mallas no uniformes.
    def test_models_and_demography(self):
        for name in ("tr4","tr6","tr8"):
            sim,p,initial=scenario(name,4 if name=="tr8" else 0)
            for mode in ("original","constant_population","constant_population_differentiated"):
                with self.subTest(model=name,mode=mode):
                    a=sim.simulate(p,initial,demography_mode=mode)
                    tight=sim.simulate(p,initial,demography_mode=mode,rtol=1e-10,atol=1e-12)
                    tighter=sim.simulate(p,initial,demography_mode=mode,rtol=1e-12,atol=1e-14)
                    report=sim.validate_result(a,negative_tolerance=1e-9)
                    self.assertTrue(report["finite"] and report["nonnegative_within_tolerance"])
                    self.assertLess(report["max_balance_residual_f"],1e-14)
                    self.assertLess(report["max_balance_residual_m"],1e-14)
                    if mode!="original":
                        self.assertLess(report["max_total_change_f"],1e-12)
                        self.assertLess(report["max_total_change_m"],1e-12)
                    self.assertLess(np.max(abs(tight.states-tighter.states)),np.max(abs(a.states-tighter.states)))
                    assert_array_equal(a.states,sim.simulate(p,initial,demography_mode=mode).states)
                    grid=np.array([0.,.33,1.,7.9,8.,8.01,12.8,24.])
                    other=sim.simulate(p,initial,demography_mode=mode,t_eval=grid)
                    assert_allclose(other.states[-1],a.states[-1],rtol=3e-7,atol=3e-9)

    # Conserva la equivalencia estructural de Tr6 y Tr8 sin vacunacion masculina.
    def test_tr6_tr8_equivalence(self):
        s6,p6,i6=scenario("tr6");s8,p8,i8=scenario("tr8")
        for mode in ("original","constant_population","constant_population_differentiated"):
            a=s6.simulate(p6,i6,demography_mode=mode)
            b=s8.simulate(p8,i8,demography_mode=mode)
            assert_allclose(a.states,b.states[:,[0,1,2,3,4,5,6,8]],rtol=2e-7,atol=2e-9)
            assert_array_equal(b.states[:,7],0)

    # Mantiene Tr0 estocastico y exige ausencia explicita de ruido para LSODA.
    def test_tr0_deterministic(self):
        from hpv.models.tr0.initial_conditions import initial_conditions
        from hpv.models.tr0.parameters import parameters_2022
        from hpv.models.tr0.simulation import simulate_deterministic
        g=recalculate(original_dataset());initial=initial_conditions(g)
        p=parameters_2022(g,initial,sigma=0)
        a=simulate_deterministic(p,initial)
        b=simulate_deterministic(p,initial,method="rk4",step=.025)
        assert_allclose(a.states,b.states[::4],rtol=2e-5,atol=2e-8)
        self.assertTrue(np.isfinite(a.states).all())
        self.assertGreaterEqual(a.states.min(),-1e-9)
        with self.assertRaisesRegex(ValueError,"sigma=0"):
            simulate_deterministic(replace(p,sigma=.001),initial)
