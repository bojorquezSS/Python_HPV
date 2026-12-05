"""Etapa 2B.3: perfiles y restricciones sobre la calibración conjunta existente."""
from hpv.utils.result_paths import resolve_result_path
from pathlib import Path
from hpv.utils.result_paths import resolve_result_reference
import hashlib
import json
import platform
import time
import numpy as np
import scipy
from scipy.optimize import least_squares
from hpv.models.tr4 import stage2_joint_least_squares as joint

PROFILE = (0., .00001, .0001, .001, .003, .006, .01, .015, .021, .024, .028)
LOWER_IF = (.001, .01, .021, .024, .028)
BUDGET = {"scenario_count":25,"starts_per_scenario":2,"max_nfev_per_start":70,
          "max_simulations_per_start":520,"max_seconds_per_start":90.,"max_main_seconds":900.,
          "tight_max_nfev":20,"tight_max_simulations":150,"tight_max_seconds":60.}


# Define escenarios antes del ajuste, distinguiendo perfiles fijos de límites inferiores.
def scenario_definitions(anchor_m):
    specs=[]
    for i,value in enumerate(PROFILE):
        specs.append({"name":f"A_fixed_{i:02d}","family":"A_fixed_profile","fixed_If0":value,"lower_If0":0.,"beta_m_cap":1000.,"beta_m_multiplier":None})
    for i,value in enumerate(LOWER_IF):
        specs.append({"name":f"A_lower_{i:02d}","family":"A_lower_bound","fixed_If0":None,"lower_If0":value,"beta_m_cap":1000.,"beta_m_multiplier":None})
    for multiplier in (1,10,100):
        specs.append({"name":f"B_cap_{multiplier}","family":"B_beta_cap","fixed_If0":None,"lower_If0":0.,"beta_m_cap":anchor_m*multiplier,"beta_m_multiplier":multiplier})
    for value in (.001,.021):
        for multiplier in (1,10,100):
            specs.append({"name":f"C_lower_{str(value).replace('.','p')}_cap_{multiplier}","family":"C_combined","fixed_If0":None,"lower_If0":value,"beta_m_cap":anchor_m*multiplier,"beta_m_multiplier":multiplier})
    return specs


class RestrictedProblem:
    # Restringe coordenadas de 2B.2 y elimina If0 del vector libre cuando se fija exactamente.
    def __init__(self,evaluator,spec):
        self.evaluator,self.spec=evaluator,spec
        remaining=1-evaluator.reference[0]-evaluator.reference[4]
        self.lower,self.upper=joint.LOWER.copy(),joint.UPPER.copy()
        self.lower[0]=spec["lower_If0"]/remaining
        self.upper[4]=np.log1p(spec["beta_m_cap"]/joint.RATE_SCALES[1])
        self.fixed_coordinates=np.zeros(6)
        self.indices=np.arange(6) if spec["fixed_If0"] is None else np.arange(1,6)
        if spec["fixed_If0"] is not None:
            if not 0<=spec["fixed_If0"]<remaining:
                raise ValueError("Invalid fixed initial infection")
            self.fixed_coordinates[0]=spec["fixed_If0"]/remaining
        self.bounds=(self.lower[self.indices],self.upper[self.indices])
        self.scales=joint.COORDINATE_SCALES[self.indices]

    # Construye un inicio admisible ajustando solo la semilla, nunca la trayectoria simulada.
    def initial(self,seed):
        theta=np.array(seed,copy=True)
        theta[0]=self.spec["fixed_If0"] if self.spec["fixed_If0"] is not None else max(theta[0],self.spec["lower_If0"])
        theta[4]=min(theta[4],.95*self.spec["beta_m_cap"])
        return joint.encode(theta,self.evaluator.reference)[self.indices]

    # Recupera los seis parámetros y verifica que se respeten las restricciones declaradas.
    def theta(self,free):
        free=np.asarray(free,float)
        if free.shape!=self.scales.shape or np.any(free<self.bounds[0]) or np.any(free>self.bounds[1]):
            raise ValueError("Candidate outside restricted coordinates")
        z=self.fixed_coordinates.copy()
        z[self.indices]=free
        return joint.decode(z,self.evaluator.reference)

    # Reutiliza exactamente los 31 residuos de 2B.2 sin penalizaciones adicionales.
    def residual(self,free):
        return self.evaluator.physical(self.theta(free))["residual"]

    # Diferencia solo parámetros libres con pasos admisibles y escalas ya declaradas.
    def jacobian(self,free):
        original=self.residual(free)
        matrix=np.empty((31,len(free)))
        for j in range(len(free)):
            h=max(abs(free[j]),self.scales[j])*2e-5
            sign=1. if free[j]+h<=self.bounds[1][j] else -1.
            shifted=np.array(free,copy=True)
            shifted[j]+=sign*h
            matrix[:,j]=(self.residual(shifted)-original)/(sign*h)
        return matrix


# Ejecuta una inicialización restringida y conserva los puntos admisibles si agota presupuesto.
def optimize(problem,seed,label,max_nfev,preserve_seed=False):
    started=time.perf_counter()
    evaluator=problem.evaluator
    initial=joint.encode(seed,evaluator.reference)[problem.indices] if preserve_seed else problem.initial(seed)
    result=None
    try:
        result=least_squares(problem.residual,initial,jac=problem.jacobian,bounds=problem.bounds,
                             method="trf",x_scale=problem.scales,loss="linear",ftol=1e-7,xtol=1e-7,gtol=1e-6,max_nfev=max_nfev)
        item=evaluator.physical(problem.theta(result.x))
        record={"label":label,"theta_initial":problem.theta(initial).tolist(),"theta":item["theta"].tolist(),"J":item["J"],
                "success":bool(result.success),"status":int(result.status),"message":str(result.message),
                "nfev":int(result.nfev),"njev":int(result.njev),"active_free_coordinate_mask":result.active_mask.tolist(),
                "optimality":float(result.optimality),"budget_exhausted":bool(result.status==0)}
    except joint.BudgetExhausted as error:
        item=evaluator.best
        record={"label":label,"theta_initial":problem.theta(initial).tolist(),"theta":item["theta"].tolist() if item else None,
                "J":item["J"] if item else None,"success":False,"status":0,"message":str(error),"nfev":None,"njev":None,
                "active_free_coordinate_mask":None,"optimality":None,"budget_exhausted":True}
    record.update(actual_simulations=len(evaluator.log),elapsed_seconds=time.perf_counter()-started,
                  final_is_budget_checkpoint=bool(record["budget_exhausted"] and result is None))
    return record,item


# Registra restricciones activas usando tolerancias diagnósticas explícitas, no intervalos clínicos.
def active_constraints(theta,spec,reference):
    state=joint.base.balanced_state(joint.initial_vector(theta,reference))
    return {"If0_fixed":spec["fixed_If0"] is not None,
            "If0_lower_active":bool(spec["fixed_If0"] is None and abs(theta[0]-spec["lower_If0"])<=max(1e-8,spec["lower_If0"]*1e-4)),
            "beta_m_cap_active":bool(abs(theta[4]-spec["beta_m_cap"])<=max(1e-8,spec["beta_m_cap"]*1e-4)),
            "beta_f_numerical_upper_active":bool(theta[3]>=joint.RATE_CAPS[0]*(1-1e-4)),
            "a_L_numerical_upper_active":bool(theta[5]>=joint.RATE_CAPS[2]*(1-1e-4)),
            "Sf0":float(state[0]),"Sf0_near_zero":bool(state[0]<1e-8),
            "other_near_zero_parameters":[joint.NAMES[j] for j in (1,2,3,4,5) if theta[j]<1e-9]}


# Extiende la preservación a toda la etapa 2B.2 y excluye únicamente archivos nuevos de 2B.3.
def protected_manifest(root,source):
    root=Path(root)
    result=joint.protected_manifest(root,source)
    for name in ("src/hpv/models/tr4/stage2_joint_least_squares.py","tests/test_tr4_stage2_joint.py","examples/tr4_stage2_joint_report.py","docs/tr4_stage2_joint_least_squares.md"):
        path=root/name
        result[str(path.resolve())]=hashlib.sha256(path.read_bytes()).hexdigest()
    for path in (resolve_result_path(root/"results/tr4_stage2_joint_least_squares", prefer_existing=True)).rglob("*"):
        if path.is_file():
            result[str(path.resolve())]=hashlib.sha256(path.read_bytes()).hexdigest()
    for name in ("src/hpv/models/tr4/stage2_constrained_calibration.py","tests/test_tr4_stage2_constrained.py","examples/tr4_stage2_constrained_report.py"):
        result.pop(str((root/name).resolve()),None)
    return result


# Guarda las métricas y variaciones por indicador con la misma selección de observaciones de 2B.2.
def summarize(label,item,counts,den,reference_J):
    rows,trends,metrics=[],[],{}
    mask=joint.observation_mask()
    for j,indicator in enumerate(joint.base.INDICATORS):
        if j==1:
            continue
        simulated=item["prediction"][:,j]*den[:,j]
        included=mask[:,j]
        metrics[indicator]=joint.scalar.error_metrics(simulated[included],counts[included,j])
        for y in range(8):
            difference=simulated[y]-counts[y,j]
            rows.append([label,2016+y,indicator,bool(included[y]),counts[y,j],simulated[y],difference,abs(difference),100*difference/counts[y,j],item["prediction"][y,j],den[y,j]])
        indices=np.flatnonzero(included)
        for left,right in zip(indices[:-1],indices[1:]):
            obs_delta=counts[right,j]-counts[left,j]
            sim_delta=simulated[right]-simulated[left]
            trends.append([label,indicator,2016+left,2016+right,obs_delta,sim_delta,
                           100*obs_delta/counts[left,j],100*sim_delta/simulated[left],bool(np.sign(obs_delta)==np.sign(sim_delta))])
    return {"J":item["J"],"delta_J":item["J"]-reference_J,"ratio_J":item["J"]/reference_J,"indicators":metrics},rows,trends


# Reproduce 2B.2 y ejecuta únicamente los experimentos restringidos preespecificados.
def run(source,prior,output,root):
    source,prior,output,root=map(Path,(source,prior,output,root))
    source = resolve_result_reference(source)
    prior = resolve_result_reference(prior)
    if output.exists():
        raise FileExistsError(output)
    config,reference,series,counts,den=joint.observation.load_frozen(source)
    before=protected_manifest(root,source)
    old=json.loads((prior/"selected_solution.json").read_text(encoding="utf-8"))
    theta0=np.array([old["theta"][key] for key in joint.NAMES])
    evaluator0=joint.Evaluator(config,reference,series,counts,den)
    original=evaluator0.physical(theta0)
    old_rows=joint.observation.read_csv(prior/"annual_incidence.csv")
    maximum_difference=max(abs(original["prediction"][int(r["year"])-2016,joint.base.INDICATORS.index(r["indicator"])]-float(r["normalized_simulated"])) for r in old_rows if r["scenario"]=="C_joint")
    if not np.isclose(original["J"],old["J"],rtol=1e-10,atol=1e-10) or maximum_difference>1e-12:
        raise RuntimeError("2B.2 reference was not reproduced; restricted fitting is forbidden")
    output.mkdir(parents=True)
    print(json.dumps({"reference_J":original["J"],"maximum_archived_normalized_difference":maximum_difference}),flush=True)
    specs=scenario_definitions(config["betas"]["anchor2016"][1])
    prior_alpha=json.loads((resolve_result_path(root/"results/tr4_stage2_pl_calibration/calibration_20261105/optimum.json", prefer_existing=True)).read_text())["a_L"]
    second_seed=np.r_[reference[1:4],config["betas"]["anchor2016"],prior_alpha]
    results={"reference_2B2":original}
    records,selection,stability,logs=[],[],[],[]
    main_started=time.perf_counter()
    for spec in specs:
        candidates=[]
        for seed_label,seed in (("projected_2B2",theta0),("central_prior_PL",second_seed)):
            deadline=min(main_started+BUDGET["max_main_seconds"],time.perf_counter()+BUDGET["max_seconds_per_start"])
            evaluator=joint.Evaluator(config,reference,series,counts,den,BUDGET["max_simulations_per_start"],deadline)
            problem=RestrictedProblem(evaluator,spec)
            record,item=optimize(problem,seed,seed_label,BUDGET["max_nfev_per_start"])
            record["scenario"]=spec["name"]
            records.append(record)
            logs.extend([[spec["name"],seed_label,*row] for row in evaluator.log])
            if item is not None:
                candidates.append((record,item))
        if not candidates:
            selection.append({"scenario":spec["name"],"available":False,"reason":"No feasible evaluation within budget"})
            print(spec["name"]+": sin candidata por presupuesto",flush=True)
            continue
        selected,item=min(candidates,key=lambda pair:pair[1]["J"])
        results[spec["name"]]=item
        active=active_constraints(item["theta"],spec,reference)
        selection.append({"scenario":spec["name"],"available":True,"selected_start":selected["label"],"theta":item["theta"].tolist(),
                          "J":item["J"],"delta_J":item["J"]-original["J"],"converged":selected["success"],
                          "active_constraints":active,"checks":item["checks"],"between_start_J_gap":max(r[0]["J"] for r in candidates)-min(r[0]["J"] for r in candidates)})
        joint.observation.write_json(output/(spec["name"]+".json"),{"specification":spec,"selection":selection[-1],"starts":[r[0] for r in candidates]})
        print(json.dumps({"scenario":spec["name"],"J":item["J"],"theta":item["theta"].tolist(),"active":active,"converged":selected["success"]}),flush=True)
    main_elapsed=time.perf_counter()-main_started
    # Contrasta cada candidata con tolerancias más estrictas, sin cambiar pesos ni sus restricciones.
    tight_config=dict(config,rtol=1e-11,atol=1e-14)
    for label,item in results.items():
        repeated=joint.Evaluator(config,reference,series,counts,den).physical(item["theta"])
        tight=joint.Evaluator(tight_config,reference,series,counts,den).physical(item["theta"])
        stability.append({"scenario":label,"repeat_max_prediction_difference":float(abs(item["prediction"]-repeated["prediction"]).max()),
                          "tight_J":tight["J"],"tight_delta_J":tight["J"]-item["J"],
                          "tight_max_relative_prediction_change":float(np.max(abs(tight["prediction"]-item["prediction"])/np.maximum(item["prediction"],1e-15))),
                          "tight_checks":tight["checks"]})
    refinement_names=("A_fixed_03","A_lower_02","B_cap_10","C_lower_0p021_cap_10")
    refinements=[]
    for label in refinement_names:
        if label not in results:
            continue
        spec=next(s for s in specs if s["name"]==label)
        evaluator=joint.Evaluator(tight_config,reference,series,counts,den,BUDGET["tight_max_simulations"],time.perf_counter()+BUDGET["tight_max_seconds"])
        record,refined=optimize(RestrictedProblem(evaluator,spec),results[label]["theta"],"tight_refinement",BUDGET["tight_max_nfev"],preserve_seed=True)
        record.update(scenario=label,delta_J_from_main=refined["J"]-results[label]["J"] if refined else None,
                      relative_parameter_change=((refined["theta"]-results[label]["theta"])/np.maximum(abs(results[label]["theta"]),joint.PHYSICAL_SCALES*1e-3)).tolist() if refined else None)
        refinements.append(record)
        logs.extend([[label,"tight_refinement",*row] for row in evaluator.log])
    metrics,annual,temporal={ },[],[]
    for label,item in results.items():
        metric,rows,trends=summarize(label,item,counts,den,original["J"])
        metrics[label]=metric
        annual.extend(rows)
        temporal.extend(trends)
    summary=[]
    for spec in specs:
        chosen=next(r for r in selection if r["scenario"]==spec["name"])
        if not chosen["available"]:
            continue
        active=chosen["active_constraints"]
        summary.append([spec["name"],spec["family"],spec["fixed_If0"],spec["lower_If0"],spec["beta_m_multiplier"],spec["beta_m_cap"],
                        *chosen["theta"],chosen["J"],chosen["delta_J"],chosen["J"]/original["J"],chosen["converged"],
                        active["If0_lower_active"],active["beta_m_cap_active"],active["Sf0"],chosen["between_start_J_gap"]])
    if before!=protected_manifest(root,source):
        raise RuntimeError("A protected previous source, report or result changed")
    settings={"stage":"2B.3","source":str(source),"joint_reference_source":str(prior),"reference_theta":old["theta"],"reference_J":original["J"],
              "frozen_stage2_configuration":config,"objective":"Exactly the original 31 squared relative residuals; CC2016 and male indicators excluded; no penalties",
              "specifications":specs,"profile_If0":PROFILE,"lower_If0":LOWER_IF,"beta_m_anchor":config["betas"]["anchor2016"][1],
              "starts":[{"label":"projected_2B2","theta_before_feasible_seed_projection":theta0.tolist()},
                        {"label":"central_prior_PL","theta_before_feasible_seed_projection":second_seed.tolist()}],
              "seed_projection":"Set If0 to fixed value or at least its lower bound; seed beta_m at min(seed,0.95*cap). No state trajectory is clipped.",
              "restriction_status":"All profiles and multiplicative bounds are exploratory. 0.021-0.028 reuses earlier references; not a validated Mexican 2016 interval.",
              "other_bounds":"Same physical simplex and numerical rate caps as 2B.2; only declared beta_m caps narrow those limits",
              "budget":BUDGET,"strict_refinement_scenarios":refinement_names,
              "main_elapsed_seconds":main_elapsed,"versions":{"python":platform.python_version(),"numpy":np.__version__,"scipy":scipy.__version__}}
    joint.base.write_csv(output/"scenario_summary.csv",["scenario","family","fixed_If0","lower_If0","beta_m_multiplier","beta_m_cap",*joint.NAMES,"J","delta_J","ratio_J","converged","If0_lower_active","beta_m_cap_active","Sf0","between_start_J_gap"],summary)
    joint.base.write_csv(output/"annual_incidence.csv",["scenario","year","indicator","included_in_objective","observed_or_reference_cases","simulated_cases","signed_error_cases","absolute_error_cases","relative_error_percent","normalized_simulated","denominator"],annual)
    joint.base.write_csv(output/"temporal_changes.csv",["scenario","indicator","from_year","to_year","observed_case_change","simulated_case_change","observed_change_percent","simulated_change_percent","same_direction"],temporal)
    joint.base.write_csv(output/"evaluation_log.csv",["scenario","start","simulation",*joint.NAMES,"J","max_balance_error","min_state","min_accumulator"],logs)
    for name,obj in (("configuration",settings),("selected_scenarios",selection),("multistart",records),("metrics",metrics),("numerical_stability",stability),
                     ("tight_refinements",refinements),("preservation_manifest",before),
                     ("reference_reproduction",{"J":original["J"],"archived_J":old["J"],"max_archived_prediction_difference":maximum_difference,"checks":original["checks"]})):
        joint.observation.write_json(output/(name+".json"),obj)
    print(json.dumps({"completed_scenarios":len(results)-1,"main_elapsed_seconds":main_elapsed,"reference_J":original["J"]}),flush=True)
    return output



# Preserve original qualified names for public APIs and historical pickle lookup.
scenario_definitions.__module__ = 'hpv.models.tr4.stage2_constrained_calibration'
RestrictedProblem.__module__ = 'hpv.models.tr4.stage2_constrained_calibration'
optimize.__module__ = 'hpv.models.tr4.stage2_constrained_calibration'
active_constraints.__module__ = 'hpv.models.tr4.stage2_constrained_calibration'
protected_manifest.__module__ = 'hpv.models.tr4.stage2_constrained_calibration'
summarize.__module__ = 'hpv.models.tr4.stage2_constrained_calibration'
run.__module__ = 'hpv.models.tr4.stage2_constrained_calibration'

from hpv.utils.result_paths import PROJECT_ROOT

def _legacy_main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True)
    parser.add_argument('--prior', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    run(args.source, args.prior, args.output, PROJECT_ROOT)

if __name__ == "__main__":
    _legacy_main()
