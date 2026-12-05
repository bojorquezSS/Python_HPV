"""Simulacion LSODA de Tr8 con parametros ya construidos; sin ajuste ni ruido."""
from dataclasses import dataclass, replace
import numpy as np
from hpv.utils.integration import integrate_ode
from hpv.models.demography import effective_demography, validate_demography_mode
from .initial_conditions import COMPARTMENTS, Tr8InitialConditions
from .parameters import Tr8ParameterSeries
from .equations import rhs, derivatives


@dataclass(frozen=True)
class SimulationResult:
    t: np.ndarray
    states: np.ndarray
    step: float
    parameters: Tr8ParameterSeries
    initial: Tr8InitialConditions
    compartments: tuple = COMPARTMENTS
    demography_mode: str = "original"


# Integra nueve estados de HPV y CC respetando los cambios anuales de vacunacion.
def simulate(parameters: Tr8ParameterSeries, initial: Tr8InitialConditions, *, step=.1, duration=24., demography_mode="original", method="lsoda", rtol=1e-8, atol=1e-10, t_eval=None):
    validate_demography_mode(demography_mode)
    if not np.isscalar(step) or not np.isfinite(step) or step<=0:
        raise ValueError("step must be finite and positive.")
    if not np.isscalar(duration) or not np.isfinite(duration) or not 0<duration<=24:
        raise ValueError("duration must be within (0,24] for the 2016-2040 calendar.")
    count=int(round(duration/step))
    if count<1 or not np.isclose(count*step,duration,rtol=0,atol=1e-12):
        raise ValueError("duration must be an integer multiple of step.")
    if initial.year!=2016 or initial.state.shape!=(9,) or not np.all(np.isfinite(initial.state)) or np.any(initial.state<0):
        raise ValueError("Finite nonnegative nine-state initial conditions from 2016 required.")
    if not np.array_equal(parameters.years,np.arange(2016,2041)):
        raise ValueError("Tr8 simulation requires the 2016-2040 parameter calendar.")
    reference=parameters.metadata.get("beta_calculation")
    if reference is not None:
        if reference["reference_male_policy"]!=initial.male_policy.value:
            raise ValueError("Initial and beta-reference male policies must match.")
        if not np.allclose(initial.state,reference["reference_state"],rtol=0,atol=1e-14):
            raise ValueError("Initial states must match the fixed calculated-beta reference.")
    if demography_mode == "original":
        rhs(0,initial.state,parameters)
    else:
        rhs(0,initial.state,parameters,demography_mode=demography_mode)
    t=np.linspace(0,duration,count+1) if t_eval is None else np.asarray(t_eval,dtype=float)
    if t.ndim != 1 or len(t)<2 or t[0]!=0 or t[-1]!=duration:
        raise ValueError("t_eval must include 0 and duration in increasing order.")

    # Reutiliza las ecuaciones y el modo demografico con ambos integradores.
    def model_rhs(time,state):
        if demography_mode == "original":
            return rhs(time,state,parameters)
        return rhs(time,state,parameters,demography_mode=demography_mode)

    states=integrate_ode(model_rhs,initial.state,t,method=method,rtol=rtol,atol=atol,
                         breakpoints=np.arange(1,25))
    return SimulationResult(t,states,float(step),parameters,initial,demography_mode=demography_mode)


# Evalua finitud, no negatividad y residuos algebraicos de los balances de HPV y CC.
def validate_result(result: SimulationResult, *, negative_tolerance=1e-12):
    if not np.isfinite(negative_tolerance) or negative_tolerance<0:
        raise ValueError("negative_tolerance must be finite and nonnegative.")
    residuals=[]
    protection_residuals=[]
    infection_residuals=[]
    for t,x in zip(result.t,result.states):
        p=result.parameters.at_time(float(t)); dx=derivatives(x,p,demography_mode=result.demography_mode)
        demographic=effective_demography(p,sum(x[:6]),sum(x[6:]),Cf=x[5],demography_mode=result.demography_mode)
        expected_f=demographic.A_f-demographic.df*sum(x[:5])-demographic.d*x[5]
        expected_m=demographic.A_m-demographic.dm*sum(x[6:])
        residuals.append((sum(dx[:6])-expected_f,sum(dx[6:])-expected_m))
        without=derivatives(x,replace(p,omega=0.0),demography_mode=result.demography_mode)
        expected=np.zeros(9);expected[0]=p.omega*x[1];expected[1]=-expected[0]
        expected[6]=p.omega*x[7];expected[7]=-expected[6]
        protection_residuals.append(float(np.max(np.abs(dx-without-expected))))
        no_infection=derivatives(x,replace(p,beta_f=0.,beta_m=0.),demography_mode=result.demography_mode)
        lf=p.beta_f*x[8]/max(sum(x[6:]),np.finfo(float).eps)
        lm=p.beta_m*sum(x[2:5])/max(sum(x[:6]),np.finfo(float).eps)
        expected=np.zeros(9)
        expected[0]=-lf*x[0];expected[1]=-lf*(1-p.eV)*x[1]
        expected[2]=lf*(x[0]+(1-p.eV)*x[1])
        expected[6]=-lm*x[6];expected[7]=-lm*(1-p.eV)*x[7]
        expected[8]=lm*(x[6]+(1-p.eV)*x[7])
        infection_residuals.append(float(np.max(np.abs(dx-no_infection-expected))))
    residuals=np.asarray(residuals)
    totals=np.column_stack((result.states[:,:6].sum(axis=1),result.states[:,6:].sum(axis=1)))
    return {"demography_mode":result.demography_mode,
            "max_total_change_f":float(np.max(np.abs(totals[:,0]-totals[0,0]))),
            "max_total_change_m":float(np.max(np.abs(totals[:,1]-totals[0,1]))),
            "finite":bool(np.all(np.isfinite(result.states))),
            "negative_tolerance":float(negative_tolerance),
            "nonnegative_within_tolerance":bool(np.all(result.states>=-negative_tolerance)),
            "minimum_by_compartment":dict(zip(COMPARTMENTS,map(float,result.states.min(axis=0)))),
            "max_balance_residual_f":float(np.max(np.abs(residuals[:,0]))),
            "max_balance_residual_m":float(np.max(np.abs(residuals[:,1]))),
            "max_protection_transfer_residual":float(max(protection_residuals)),
            "max_infection_transfer_residual":float(max(infection_residuals)),
            "max_absolute_Vm":float(np.max(np.abs(result.states[:,7]))),
            "final_state":dict(zip(COMPARTMENTS,map(float,result.states[-1]))),
            "final_Nf":float(sum(result.states[-1,:6])),
            "final_Nm":float(sum(result.states[-1,6:]))}
