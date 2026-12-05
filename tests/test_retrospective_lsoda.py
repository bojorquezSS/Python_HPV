"""Pruebas numericas de la ruta retrospectiva de HPV y CC sin calibracion."""
from dataclasses import replace
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import numpy as np
from numpy.testing import assert_allclose, assert_array_equal
from hpv.data import recalculate, original_dataset
from hpv.retrospective_reconstruction import Configuration
from hpv.retrospective_reconstruction.historical_parameters import reference_parameters
from hpv.retrospective_reconstruction.observations import from_dataset
from hpv.retrospective_reconstruction.trajectory import integrate, InvalidTrajectoryError
from hpv.retrospective_reconstruction.fitting import solve
from hpv.retrospective_reconstruction.dynamics import reduced_derivatives, incidence_flows
from hpv.utils.integration import integrate_ode, rk4_step, IntegrationError


class RetrospectiveLSODATests(unittest.TestCase):
    # Construye solo las entradas existentes; no optimiza parametros.
    @classmethod
    def setUpClass(cls):
        dataset=recalculate(original_dataset())
        cls.parameters=reference_parameters(dataset)
        cls.observations=from_dataset(dataset)

    # Rechaza opciones numericas invalidas sin modificar hipotesis cientificas.
    def test_configuration(self):
        self.assertEqual(Configuration().method,"lsoda")
        Configuration(atol=(1e-10,)*12)
        for options in ({"method":"bad"},{"rtol":0},{"rtol":np.nan},
                        {"atol":0},{"atol":(1e-10,)*7},{"atol":np.nan}):
            with self.assertRaises(ValueError): Configuration(**options)

    # Preserva calendario, orden, acumuladores iniciales y conversion de casos de 2016.
    def test_shared_solver_calendar_and_structure(self):
        config=Configuration()
        with patch("hpv.retrospective_reconstruction.trajectory.integrate_ode",wraps=integrate_ode) as shared:
            result=integrate(config,self.parameters,self.observations)
        years=shared.call_args.args[2]
        self.assertEqual(years[0],2006.)
        self.assertEqual(years[-1],2017.)
        self.assertEqual(result.years[result.index_2016],2016.)
        self.assertEqual(result.states.shape,(221,7))
        self.assertEqual(result.cumulative.shape,(221,5))
        assert_array_equal(shared.call_args.args[1],np.r_[config.initial,np.zeros(5)])
        self.assertNotIn("breakpoints",shared.call_args.kwargs)
        assert_array_equal(result.cases,(result.cumulative[-1]-result.cumulative[result.index_2016])*self.observations.scales)
        self.assertTrue(np.isfinite(result.states).all() and np.isfinite(result.cumulative).all())
        self.assertGreaterEqual(result.states.min(),0.)
        self.assertGreaterEqual(np.diff(result.cumulative,axis=0).min(),-1e-10)

    # Reproduce exactamente la secuencia RK4 anterior con los mismos pasos y ecuaciones.
    def test_rk4_reference_unchanged(self):
        config=Configuration(horizon=1,method="rk4")
        result=integrate(config,self.parameters,self.observations)
        expected=np.empty((len(result.years),12));expected[0]=np.r_[config.initial,np.zeros(5)]

        # Reutiliza las ecuaciones existentes y sus cinco flujos originales.
        def rhs(time,z):
            return np.r_[reduced_derivatives(z[:7],self.parameters),incidence_flows(z[:7],self.parameters)]

        for j,time in enumerate(result.years[:-1]):
            expected[j+1]=rk4_step(rhs,time,expected[j],1/round(1/config.step))
        assert_array_equal(np.column_stack((result.states,result.cumulative)),expected)

    # Contrasta estados y acumuladores LSODA con una solucion analitica independiente.
    def test_analytic_accumulators(self):
        p=replace(self.parameters,A_f=0.,A_m=0.,J_d=0.,J_df=0.,J_dm=0.,PL=0.,PH=0.,PrC=0.,
                  gamma_f=0.,gamma_m=0.,r_I=0.,r_L=0.,beta_f=.3,beta_m=0.)
        config=Configuration(horizon=1,initial=(1.,0.,0.,0.,0.,.8,.2),rtol=1e-11,atol=1e-13)
        result=integrate(config,p,self.observations)
        expected=np.exp(-.06*(result.years-2015.))
        assert_allclose(result.states[:,0],expected,rtol=0,atol=2e-12)
        assert_allclose(result.cumulative[:,0],1-expected,rtol=0,atol=2e-12)
        assert_array_equal(result.cumulative[:,1:],0.)

    # Compara ambos metodos, refinamiento de tolerancias y reproducibilidad completa.
    def test_trajectory_convergence(self):
        config=Configuration()
        base=integrate(config,self.parameters,self.observations)
        tight=integrate(replace(config,rtol=1e-10,atol=1e-12),self.parameters,self.observations)
        reference=integrate(replace(config,rtol=1e-12,atol=1e-14),self.parameters,self.observations)
        for field in ("states","cumulative","cases"):
            a,b,c=[getattr(r,field) for r in (base,tight,reference)]
            self.assertLess(np.max(abs(b-c)),np.max(abs(a-c)))
        rk4=integrate(replace(config,method="rk4",step=.025),self.parameters,self.observations)
        assert_allclose(base.states,rk4.states[::2],rtol=2e-6,atol=2e-8)
        assert_allclose(base.cumulative,rk4.cumulative[::2],rtol=2e-6,atol=2e-8)
        repeat=integrate(config,self.parameters,self.observations)
        assert_array_equal(base.states,repeat.states)
        assert_array_equal(base.cumulative,repeat.cumulative)
        assert_array_equal(base.cases,repeat.cases)

    # Propaga el fallo declarado por LSODA con una excepcion numerica especifica.
    def test_declared_solver_failure(self):
        output=SimpleNamespace(success=False,message="numerical test failure")
        with patch("scipy.integrate.solve_ivp",return_value=output):
            with self.assertRaisesRegex(IntegrationError,"numerical test failure"):
                integrate(Configuration(),self.parameters,self.observations)

    # Rechaza estados negativos sin recortarlos ni renormalizarlos.
    def test_negative_output(self):
        config=Configuration(horizon=1)
        values=np.zeros((41,12));values[:,:7]=config.initial;values[1,0]=-1e-12
        with patch("hpv.retrospective_reconstruction.trajectory.integrate_ode",return_value=values):
            with self.assertRaises(InvalidTrajectoryError):integrate(config,self.parameters,self.observations)

    # Ejerce el objetivo con un optimizador simulado, sin ejecutar una calibracion.
    def objective_probe(self,error=None,output=None):
        config=Configuration(horizon=1)
        seen=[]

        # Mantiene validos el inicio y la comprobacion final del optimizador.
        def predict(betas):
            if np.array_equal(betas,[2.,2.]):
                if error is not None:raise error
                return output
            return self.observations.targets.copy()

        # Evalua un solo candidato para inspeccionar su penalizacion o error.
        def optimizer(fun,x0,**options):
            seen.append(fun(np.array([2.,2.])))
            return SimpleNamespace(x=np.array(x0))

        with patch("scipy.optimize.least_squares",side_effect=optimizer):
            _,invalid=solve(predict,self.observations,config)
        return seen,invalid

    # Penaliza solo candidatos con fallos numericos reconocidos y los registra.
    def test_objective_numerical_failure(self):
        for error in (IntegrationError("failed"),InvalidTrajectoryError("negative"),
                      FloatingPointError("nonfinite"),OverflowError("overflow")):
            seen,invalid=self.objective_probe(error=error)
            assert_array_equal(seen[0],np.full(5,1e6))
            self.assertEqual(len(invalid),1)
            self.assertEqual(invalid[0]["reason"],str(error))
        for output in (np.full(5,np.nan),-np.ones(5)):
            _,invalid=self.objective_probe(output=output)
            self.assertEqual(len(invalid),1)

    # Deja visibles errores de programacion y dimensiones; no los convierte en candidatos malos.
    def test_objective_programming_error(self):
        for error in (ValueError("bug"),RuntimeError("bug"),TypeError("bug"),IndexError("bug")):
            with self.assertRaises(type(error)) as caught:self.objective_probe(error=error)
            self.assertIs(caught.exception,error)
        with self.assertRaisesRegex(ValueError,"shape"):
            self.objective_probe(output=np.ones(4))

    # Un fallo de la RHS no se reclasifica como fallo declarado por el solver.
    def test_callback_error_not_wrapped(self):
        error=RuntimeError("RHS bug")
        with patch("scipy.integrate.solve_ivp",side_effect=error):
            with self.assertRaises(RuntimeError) as caught:
                integrate(Configuration(),self.parameters,self.observations)
        self.assertIs(caught.exception,error)
        self.assertNotIsInstance(caught.exception,IntegrationError)

    # Un inicio numericamente invalido detiene el ajuste antes de llamar al optimizador.
    def test_invalid_start_is_not_penalized(self):
        with patch("scipy.optimize.least_squares") as optimizer:
            with self.assertRaises(IntegrationError):
                solve(lambda betas: (_ for _ in ()).throw(IntegrationError("start")),self.observations,Configuration())
        optimizer.assert_not_called()

    # Distingue refinamiento de malla y tolerancias sin optimizar parametros.
    def test_diagnostics_tolerance_refinement(self):
        from hpv.retrospective_reconstruction.diagnostics import diagnose
        config=Configuration(horizon=1)
        result=integrate(config,self.parameters,self.observations)
        optimizer=SimpleNamespace(x=np.array([self.parameters.beta_f,self.parameters.beta_m]),jac=np.ones((5,2)))
        report=diagnose(result,config,self.parameters,self.observations,optimizer)
        self.assertEqual(report["integration_method"],"lsoda")
        self.assertEqual(report["refinement_interpretation"],"output-grid comparison")
        self.assertIn("tolerance_refinement_max_cumulative_difference",report)
        self.assertLess(report["tolerance_refinement_max_state_difference"],1e-7)
