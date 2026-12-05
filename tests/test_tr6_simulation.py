"""Pruebas sinteticas de RK4 para HPV y CC, sin elegir omega del estudio."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
from numpy.testing import assert_allclose,assert_array_equal
from hpv.models.tr6.initial_conditions import Tr6InitialConditions
from hpv.models.tr6.parameters import Tr6ParameterSeries
from hpv.models.tr6.simulation import simulate as _simulate,validate_result
from functools import partial
# Conserva las pruebas de convergencia y etapas del integrador historico.
simulate = partial(_simulate, method="rk4")


class Tr6SimulationTests(unittest.TestCase):
    # Construye un sistema sintetico con solucion conocida, sin seleccion central de omega.
    @classmethod
    def setUpClass(cls):
        x=(.5,.3,.05,.04,.02,.01,.9,.1)
        cls.initial=Tr6InitialConditions(2016,sum(x[:6]),sum(x[6:]),x)
        names=("A_f","A_m","J_d","J_df","J_dm","PL","PH","PrC","gamma_f","gamma_m","r_I","r_L","eV","beta_f","beta_m","k_f","omega")
        values={name:0. for name in names};values["eV"]=.93
        values["omega"]=.2  # Dato sintetico exclusivo de prueba; no es una eleccion epidemiologica.
        cls.parameters=Tr6ParameterSeries(np.arange(2016,2041),values,np.zeros(25),np.zeros(25),{})

    # Verifica dimensiones, orden, finitud y el traslado analitico de vacunadas a susceptibles.
    def test_analytic_protection_transfer_and_balances(self):
        for step in (.1,.05):
            result=simulate(self.parameters,self.initial,step=step)
            self.assertEqual(result.states.shape,(int(24/step)+1,8))
            expected_v=.3*np.exp(-.2*result.t)
            assert_allclose(result.states[:,1],expected_v,rtol=8e-9,atol=1e-12)
            assert_allclose(result.states[:,0],.5+.3-expected_v,rtol=8e-9,atol=1e-12)
            report=validate_result(result)
            self.assertTrue(report["finite"])
            self.assertTrue(report["nonnegative_within_tolerance"])
            self.assertLess(report["max_balance_residual_f"],1e-14)
            self.assertLess(report["max_balance_residual_m"],1e-14)
            self.assertLess(report["max_protection_transfer_residual"],1e-14)
            self.assertAlmostEqual(report["final_Nf"],self.initial.N0F)
            self.assertNotEqual(report["final_Nf"],1.)

    # Comprueba reproducibilidad y convergencia sobre un sistema sintetico de HPV y CC.
    def test_deterministic_reproducibility_and_convergence(self):
        a=simulate(self.parameters,self.initial,step=.1)
        b=simulate(self.parameters,self.initial,step=.05)
        assert_array_equal(a.states,simulate(self.parameters,self.initial,step=.1).states)
        assert_allclose(a.t,b.t[::2],rtol=0,atol=1e-13)
        coarse=np.max(abs(a.states[:,1]-.3*np.exp(-.2*a.t)))
        fine=np.max(abs(b.states[:,1]-.3*np.exp(-.2*b.t)))
        self.assertLess(fine,coarse/10)

    # Comprueba la evaluacion temporal RK4 con series sinteticas, sin el escenario del estudio.
    def test_stage_parameters_and_annual_boundaries(self):
        times=[];p=self.parameters
        values=dict(p.values)
        values["beta_f"]=np.arange(25)*.01;values["beta_m"]=np.arange(25)*.02
        values["k_f"]=np.arange(25)*.1
        p=Tr6ParameterSeries(p.years,values,p.incidence_f,p.incidence_m,{})
        # Registra los parametros temporales usados en cada etapa para HPV y CC.
        def audit_rhs(t,state,parameters):
            q=parameters.at_time(t);times.append((t,q.beta_f,q.beta_m,q.k_f))
            return np.zeros(8)
        with patch("hpv.models.tr6.simulation.rhs",side_effect=audit_rhs):
            simulate(p,self.initial,step=.3,duration=3.)
        for t,bf,bm,kf in times:
            self.assertAlmostEqual(bf,.01*t)
            self.assertAlmostEqual(bm,.02*t)
            self.assertEqual(kf,float(np.floor(2016+t)-2016)*.1)
        self.assertTrue(any(t<1 and 1-t<1e-10 and k==0 for t,_,_,k in times))
        self.assertTrue(any(t==1 and k==.1 for t,_,_,k in times))

    # Rechaza omega pendiente y configuraciones invalidas antes de integrar HPV y CC.
    def test_pending_omega_and_invalid_configuration(self):
        p=self.parameters;values=dict(p.values);values["omega"]=None
        missing=Tr6ParameterSeries(p.years,values,p.incidence_f,p.incidence_m,{})
        with self.assertRaisesRegex(ValueError,"omega"):simulate(missing,self.initial)
        for kwargs in ({"step":0},{"step":np.nan},{"duration":25},{"duration":0},{"step":.7}):
            with self.assertRaises(ValueError):simulate(p,self.initial,**kwargs)

    # Impide ejecutar o crear resultados del ejemplo sin seleccion de omega para HPV y CC.
    def test_example_requires_explicit_omega_before_output(self):
        path=Path(__file__).resolve().parents[1]/"examples/tr6_deterministic.py"
        spec=importlib.util.spec_from_file_location("tr6_example",path)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as folder:
            output=Path(folder)/"not_created"
            with patch.object(module,"simulate",side_effect=AssertionError("unauthorized example")):
                with self.assertRaisesRegex(ValueError,"explicit OmegaSelection"):module.run(output)
            self.assertFalse(output.exists())
