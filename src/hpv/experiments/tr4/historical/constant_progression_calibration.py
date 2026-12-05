"""Variante independiente: seis CI libres y cinco tasas constantes, sin factores."""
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
from hpv.models.tr4.parameters import Tr4Parameters
from hpv.models.tr4 import stage2_diagnostics as base
from hpv.models.tr4 import stage2_discrepancy_diagnostics as observation
from hpv.models.tr4 import stage2_joint_least_squares as joint
from hpv.models.tr4 import stage2_constrained_calibration as previous

NAMES=("Vf0","If0","L0","H0","Cf0","Im0","beta_f","beta_m","PL","PH","PrC")
LOWER=np.zeros(11)
UPPER=np.r_[np.ones(6),np.full(5,np.inf)]
SCALES=np.array([.2,.01,.003,.001,.1,.1,.1,10.,.5,.3,.5])
PHYSICAL_SCALES=np.array([.03,.01,.003,.001,.001,.05,.1,10.,.5,.3,.5])
BUDGET={"starts":8,"max_nfev":100,"max_simulations":1300,"seconds_per_start":180.,"main_seconds":1200.,
        "strict_refinements":3,"strict_max_nfev":30,"strict_max_simulations":400,"strict_seconds":120.}


# Verifica solo admisibilidad matemática; no impone techos epidemiológicos a las tasas.
def validate_theta(theta):
    theta=np.asarray(theta,float)
    if theta.shape!=(11,) or not np.all(np.isfinite(theta)) or np.any(theta<0) or sum(theta[:5])>1. or theta[5]>1.:
        raise ValueError("Eleven finite nonnegative parameters and normalized initial balances required")
    return theta


# Distribuye las cinco CI femeninas sobre el remanente y conserva Im0 como sexta CI libre.
def decode(z):
    z=np.asarray(z,float)
    if z.shape!=(11,) or not np.all(np.isfinite(z)) or np.any(z<LOWER) or np.any(z>UPPER):
        raise ValueError("Coordinates outside the mathematical domain")
    female=[]
    for value in z[:5]:
        female.append(value*(1.-sum(female)))
    return validate_theta(np.r_[female,z[5:]])


# Invierte las proporciones sucesivas sin reservar ninguna CI en su referencia anterior.
def encode(theta):
    theta=validate_theta(theta)
    z=theta.copy()
    for j in range(5):
        remaining=1.-sum(theta[:j])
        z[j]=theta[j]/remaining if remaining>0 else 0.
    return z


class ConstantProgressionProvider:
    # Copia las entradas y sustituye directamente las cinco tasas constantes del candidato.
    def __init__(self,series,theta):
        theta=validate_theta(theta)
        self.values={**series.values,**dict(zip(("beta_f","beta_m","PL","PH","PrC"),theta[6:]))}
        self.names=tuple(Tr4Parameters.__dataclass_fields__)
        self.nodes=np.column_stack([np.broadcast_to(self.values[name],(8,)) for name in self.names])
        self.k_index=self.names.index("k_f")

    # Mantiene progresiones constantes y selecciona únicamente las otras tasas históricas y vacunación.
    def at_time(self,t):
        if not np.isfinite(t) or t<0:
            raise ValueError("Nonnegative finite elapsed time required")
        t=min(float(t),7.)
        index=min(int(t),6)
        values=self.nodes[index]+(t-index)*(self.nodes[index+1]-self.nodes[index])
        values[self.k_index]=self.values["k_f"][min(int(t),7)]
        return Tr4Parameters(*values)


class Evaluator:
    # Congela datos y presupuesto, dejando libres las seis CI y las cinco tasas autorizadas.
    def __init__(self,config,series,counts,den,max_simulations=100000,deadline=float("inf"),label="analysis"):
        self.config,self.series,self.counts,self.den=config,series,counts,den
        self.mask=joint.observation_mask()
        self.cache,self.log={},[]
        self.best=None
        self.max_simulations,self.deadline,self.label=max_simulations,deadline,label

    # Reintegra ocho estados y los cinco acumuladores existentes para cada candidato admisible.
    def physical(self,theta):
        theta=validate_theta(theta)
        key=tuple(theta)
        if key not in self.cache:
            if len(self.log)>=self.max_simulations or time.perf_counter()>=self.deadline:
                raise joint.BudgetExhausted("Declared simulation or wall-clock budget exhausted")
            prediction,checks=base.simulate(theta[:6],ConstantProgressionProvider(self.series,theta),theta[6:8],
                                            rtol=self.config["rtol"],atol=self.config["atol"])
            residual=((prediction*self.den-self.counts)/self.counts)[self.mask]
            item={"theta":theta.copy(),"prediction":prediction,"residual":residual,"J":float(residual@residual),"checks":checks}
            self.cache[key]=item
            self.log.append([len(self.log)+1,*theta,item["J"],checks["max_balance_error"],checks["min_state"],checks["min_accumulator"]])
            if self.best is None or item["J"]<self.best["J"]:
                self.best=item
            if len(self.log)%100==0:
                print(json.dumps({"start":self.label,"simulations":len(self.log),"best_J":self.best["J"]}),flush=True)
        return self.cache[key]

    # Conserva exactamente los 31 residuos relativos originales, sin penalizaciones.
    def residual(self,z):
        return self.physical(decode(z))["residual"]

    # Diferencia las once coordenadas con pasos declarados y sentido admisible cerca de cotas.
    def jacobian(self,z):
        original=self.residual(z)
        matrix=np.empty((31,11))
        for j in range(11):
            h=max(abs(z[j]),SCALES[j])*2e-5
            sign=1. if z[j]+h<=UPPER[j] else -1.
            shifted=np.array(z,copy=True)
            shifted[j]+=sign*h
            matrix[:,j]=(self.residual(shifted)-original)/(sign*h)
        return matrix


# Declara ocho semillas exploratorias que varían también Vf0, Cf0 e Im0.
def initializations(reference,series,old,anchor):
    first=np.array([series.values[k][0] for k in ("PL","PH","PrC")])
    median=np.array([np.median(series.values[k]) for k in ("PL","PH","PrC")])
    old_ci=reference.copy()
    old_ci[1:4]=[old["theta"][k] for k in ("If0","L0","H0")]
    seeds=[("previous_central",np.r_[reference,anchor,first]),
           ("previous_joint",np.r_[old_ci,old["theta"]["beta_f"],old["theta"]["beta_m"],median]),
           ("small_reservoir",np.array([.01,.001,.0005,.0001,.00005,.005,.1,1.,.2,.2,.3])),
           ("vaccinated_seed",np.array([.4,.003,.001,.0002,.005,.02,.5,10.,.1,.1,.5])),
           ("cancer_stock_seed",np.array([.05,.001,.0005,.0001,.4,.1,.1,5.,.5,.2,1.])),
           ("male_reservoir_seed",np.array([.1,.01,.002,.0002,.01,.5,.1,.5,.05,.2,.5])),
           ("fast_progression_seed",np.array([.02,.0005,.0003,.00005,.0001,.02,.2,50.,1.,.3,.8]))]
    rng=np.random.default_rng(20261105)
    female=rng.dirichlet([12.,1.,.1,.1,.1,.5])
    seeds.append(("simplex_seed_20261105",np.r_[female[1:],rng.uniform(.01,.3),10**rng.uniform(-1.5,.5,5)]))
    for label,theta in seeds:
        validate_theta(theta)
    return seeds


# Ajusta una semilla y distingue convergencia, agotamiento y fallo numérico sin alterar el objetivo.
def optimize(label,theta,evaluator,max_nfev):
    started=time.perf_counter()
    result=None
    try:
        result=least_squares(evaluator.residual,encode(theta),jac=evaluator.jacobian,bounds=(LOWER,UPPER),
                             method="trf",x_scale=SCALES,loss="linear",ftol=1e-7,xtol=1e-7,gtol=1e-6,max_nfev=max_nfev)
        item=evaluator.physical(decode(result.x))
        record={"label":label,"theta_initial":theta.tolist(),"theta":item["theta"].tolist(),"J":item["J"],
                "success":bool(result.success),"status":int(result.status),"message":str(result.message),
                "nfev":int(result.nfev),"njev":int(result.njev),"active_coordinate_mask":result.active_mask.tolist(),
                "optimality":float(result.optimality),"budget_exhausted":bool(result.status==0),"numerical_failure":False}
    except (RuntimeError,FloatingPointError,OverflowError) as error:
        item=evaluator.best
        exhausted=isinstance(error,joint.BudgetExhausted)
        record={"label":label,"theta_initial":theta.tolist(),"theta":item["theta"].tolist() if item else None,
                "J":item["J"] if item else None,"success":False,"status":0 if exhausted else -2,"message":str(error),
                "nfev":None,"njev":None,"active_coordinate_mask":None,"optimality":None,
                "budget_exhausted":exhausted,"numerical_failure":not exhausted}
    record.update(actual_simulations=len(evaluator.log),elapsed_seconds=time.perf_counter()-started,
                  final_is_checkpoint=bool(result is None and item is not None))
    return record,item


# Diagnostica matrices con columnas nulas sin fabricar correlaciones o condiciones finitas.
def matrix_diagnostics(matrix):
    u,s,vh=np.linalg.svd(matrix,full_matrices=False)
    norms=np.linalg.norm(matrix,axis=0)
    outer=np.outer(norms,norms)
    cos=np.divide(matrix.T@matrix,outer,out=np.zeros_like(outer),where=outer>0)
    tolerance=s[0]*max(matrix.shape)*np.finfo(float).eps if s[0]>0 else 0.
    return {"singular_values":s.tolist(),"rank_machine":int(sum(s>tolerance)),
            "ranks_relative":{str(t):int(sum(s>s[0]*t)) for t in (1e-3,1e-6,1e-9)},
            "condition":float(s[0]/s[-1]) if s[-1]>0 else None,"column_norms":norms.tolist(),
            "column_cosines":cos.tolist(),"zero_columns_cosine_undefined":np.flatnonzero(norms==0).tolist(),
            "weakest_direction":vh[-1].tolist()}


# Contrasta derivadas físicas en el dominio admisible, registrando direcciones bloqueadas por el simplex.
def physical_sensitivity(evaluator,theta):
    base_residual=evaluator.physical(theta)["residual"]
    matrices,schemes,steps=[],[],[]
    for multiplier in (.5,1.,2.):
        matrix=np.zeros((31,11))
        labels,actual_steps=[],[]
        for j in range(11):
            h=max(abs(theta[j]),PHYSICAL_SCALES[j])*.001*multiplier
            up=max(1.-sum(theta[:5]),0.) if j<5 else max(1.-theta[5],0.) if j==5 else np.inf
            down=theta[j]
            if up>=h and down>=h:
                plus,minus=theta.copy(),theta.copy()
                plus[j]+=h
                minus[j]-=h
                matrix[:,j]=(evaluator.physical(plus)["residual"]-evaluator.physical(minus)["residual"])/(2*h)
                scheme="central"
            else:
                direction=1. if up>=down else -1.
                room=up if direction>0 else down
                if room<=0:
                    labels.append("blocked_single_axis_at_simplex_boundary")
                    actual_steps.append(0.)
                    continue
                h=min(h,.5*room)
                if h<max(1e-12,20*evaluator.config["atol"]):
                    labels.append("unresolved_single_axis_at_simplex_boundary")
                    actual_steps.append(h)
                    continue
                shifted=theta.copy()
                shifted[j]+=direction*h
                matrix[:,j]=(evaluator.physical(shifted)["residual"]-base_residual)/(direction*h)
                scheme="forward_boundary" if direction>0 else "backward_boundary"
                if h<1e-12:
                    scheme+="_resolution_limited"
            labels.append(scheme)
            actual_steps.append(h)
        matrices.append(matrix)
        schemes.append(labels)
        steps.append(actual_steps)
    reference=matrices[1]
    scales=np.maximum(abs(theta),PHYSICAL_SCALES*1e-3)
    norm=np.maximum(np.linalg.norm(reference,axis=0),1e-30)
    diagnostics=matrix_diagnostics(reference*scales)
    diagnostics.update(parameter_scales=scales.tolist(),fixed_reference_scales=PHYSICAL_SCALES.tolist(),
                       fixed_scale_diagnostics=matrix_diagnostics(reference*PHYSICAL_SCALES),
                       difference_schemes=schemes[1],actual_steps=steps[1],
                       half_step_column_relative_changes=(np.linalg.norm(matrices[0]-reference,axis=0)/norm).tolist(),
                       double_step_column_relative_changes=(np.linalg.norm(matrices[2]-reference,axis=0)/norm).tolist())
    return reference,diagnostics


# Usa el compartimento femenino mayor como donante para resolver derivadas tangentes en fronteras.
def tangent_sensitivity(evaluator,theta):
    female_names=("Sf0","Vf0","If0","L0","H0","Cf0")
    female=base.balanced_state(theta[:6])[:6]
    donor=int(np.argmax(female))
    independent=[j for j in range(6) if j!=donor]
    names=[female_names[j] for j in independent]+list(NAMES[5:])
    full_scales=np.r_[.3,PHYSICAL_SCALES[:5]]
    scales=np.r_[full_scales[independent],PHYSICAL_SCALES[5:]]
    center=np.r_[female[independent],theta[5:]]
    original=evaluator.physical(theta)["residual"]
    matrices,schemes=[],[]
    for multiplier in (.5,1.,2.):
        matrix=np.empty((31,11))
        labels=[]
        for j in range(11):
            h=max(abs(center[j]),scales[j])*.001*multiplier
            up=female[donor] if j<5 else 1-center[5] if j==5 else np.inf
            down=center[j]
            directions=(1.,-1.) if min(up,down)>=h else (1.,) if up>=h else (-1.,)
            values=[]
            for direction in directions:
                shifted=center.copy()
                shifted[j]+=direction*h
                changed_female=np.empty(6)
                changed_female[independent]=shifted[:5]
                changed_female[donor]=1-sum(shifted[:5])
                candidate=np.r_[changed_female[1:],shifted[5:]]
                values.append(evaluator.physical(candidate)["residual"])
            if len(values)==2:
                matrix[:,j]=(values[0]-values[1])/(2*h)
                labels.append("central_tangent")
            else:
                matrix[:,j]=(values[0]-original)/(directions[0]*h)
                labels.append("forward_tangent" if directions[0]>0 else "backward_tangent")
        matrices.append(matrix)
        schemes.append(labels)
    scaling=np.maximum(abs(center),scales*1e-3)
    result=matrix_diagnostics(matrices[1]*scaling)
    norms=np.maximum(np.linalg.norm(matrices[1],axis=0),1e-30)
    result.update(names=names,dependent_stock=female_names[donor],parameter_scales=scaling.tolist(),schemes=schemes[1],
                  half_step_column_relative_changes=(np.linalg.norm(matrices[0]-matrices[1],axis=0)/norms).tolist(),
                  double_step_column_relative_changes=(np.linalg.norm(matrices[2]-matrices[1],axis=0)/norms).tolist(),
                  interpretation="Local change of simplex coordinates only; the donor stock is derived by balance, not fixed. One-sided derivatives do not imply an unrestricted neighbourhood.")
    return matrices[1],result


# Preserva todos los antecedentes, incluida la auditoría, excluyendo solo archivos de esta variante.
def protected_manifest(root,source):
    root=Path(root)
    result=previous.protected_manifest(root,source)
    for name in ("src/hpv/models/tr4/stage2_constrained_calibration.py","tests/test_tr4_stage2_constrained.py",
                 "examples/tr4_stage2_constrained_report.py","docs/tr4_stage2_constrained_calibration.md",
                 "examples/tr4_constant_progression_consistency_audit.py","docs/tr4_constant_progression_calibration_audit.md"):
        path=root/name
        result[str(path.resolve())]=hashlib.sha256(path.read_bytes()).hexdigest()
    for folder in (resolve_result_path(root/"results/tr4_stage2_constrained_calibration", prefer_existing=True),resolve_result_path(root/"results/tr4_constant_progression_audit", prefer_existing=True)):
        for path in folder.rglob("*"):
            if path.is_file():
                result[str(path.resolve())]=hashlib.sha256(path.read_bytes()).hexdigest()
    for name in ("src/hpv/models/tr4/constant_progression_calibration.py","tests/test_tr4_constant_progression.py","examples/tr4_constant_progression_report.py"):
        result.pop(str((root/name).resolve()),None)
    return result


# Ejecuta el presupuesto auditado y conserva familias de candidatas en vez de forzar unicidad.
def run(source,prior,output,root):
    source,prior,output,root=map(Path,(source,prior,output,root))
    source = resolve_result_reference(source)
    prior = resolve_result_reference(prior)
    if output.exists():
        raise FileExistsError(output)
    config,reference,series,counts,den=observation.load_frozen(source)
    before=protected_manifest(root,source)
    old=json.loads((prior/"selected_solution.json").read_text(encoding="utf-8"))
    seeds=initializations(reference,series,old,config["betas"]["anchor2016"])
    output.mkdir(parents=True)
    settings={"stage":"constant_progression_11_parameters","source":str(source),"reference_2B2":str(prior),"names":NAMES,
              "historical_input_snapshot":config,"fixed_parameters":{k:np.asarray(series.values[k]).tolist() for k in ("gamma_f","gamma_m","r_I","r_L","J_d","J_df","J_dm","k_f","eV")},
              "parameterization":"Five successive female fractions; Im0 direct; five rates direct, nonnegative, no finite upper caps",
              "coordinate_scales":SCALES.tolist(),"physical_reference_scales":PHYSICAL_SCALES.tolist(),
              "coordinate_lower":LOWER.tolist(),"coordinate_upper_CI":np.ones(6).tolist(),"rate_upper":"unbounded",
              "objective":"Exactly 31 squared relative annual female residuals; HPV/LSIL/HSIL 2016-2023, CC 2017-2023; no penalties",
              "no_multiplicative_factors":True,"fixed_initial_conditions":[],"budget":BUDGET,
              "seeds":[{"label":label,"theta":theta.tolist()} for label,theta in seeds],"seed_random_state":20261105,
              "optimizer":{"method":"trf","loss":"linear","ftol":1e-7,"xtol":1e-7,"gtol":1e-6,"Jacobian":"forward h=2e-5*max(abs(z),coordinate_scale)"},
              "trajectory_ensemble_relative_J_margins":[.01,.05],"ensemble_status":"descriptive ranges; not confidence intervals",
              "versions":{"python":platform.python_version(),"numpy":np.__version__,"scipy":scipy.__version__}}
    observation.write_json(output/"configuration.json",settings)
    observation.write_json(output/"preservation_manifest.json",before)
    records,items,logs=[],{},[]
    started=time.perf_counter()
    for label,theta in seeds:
        evaluator=Evaluator(config,series,counts,den,BUDGET["max_simulations"],min(started+BUDGET["main_seconds"],time.perf_counter()+BUDGET["seconds_per_start"]),label)
        print("Inicio: "+label,flush=True)
        record,item=optimize(label,theta,evaluator,BUDGET["max_nfev"])
        records.append(record)
        if item is not None:
            items[label]=item
        logs.extend([[label,*row] for row in evaluator.log])
        observation.write_json(output/("candidate_"+label+".json"),record)
        base.write_csv(output/("evaluations_"+label+".csv"),["simulation",*NAMES,"J","max_balance_error","min_state","min_accumulator"],evaluator.log)
        print(json.dumps(record),flush=True)
    main_elapsed=time.perf_counter()-started
    if not items:
        raise RuntimeError("No feasible candidate before budget or numerical failures")
    # Refina como máximo las tres candidatas principales de menor J con tolerancias estrictas.
    tight_config=dict(config,rtol=1e-11,atol=1e-14)
    analysis=Evaluator(config,series,counts,den)
    strict_records=[]
    for label in sorted(items,key=lambda k:items[k]["J"])[:BUDGET["strict_refinements"]]:
        strict_label="strict_"+label
        evaluator=Evaluator(tight_config,series,counts,den,BUDGET["strict_max_simulations"],time.perf_counter()+BUDGET["strict_seconds"],strict_label)
        record,item=optimize(strict_label,items[label]["theta"],evaluator,BUDGET["strict_max_nfev"])
        record["parent_candidate"]=label
        if item is not None:
            standard=analysis.physical(item["theta"])
            record["J_strict"]=record["J"]
            record["J_reference_tolerances"]=standard["J"]
            items[strict_label]=standard
        strict_records.append(record)
        logs.extend([[strict_label,*row] for row in evaluator.log])
        base.write_csv(output/("evaluations_"+strict_label+".csv"),["simulation",*NAMES,"J","max_balance_error","min_state","min_accumulator"],evaluator.log)
        observation.write_json(output/("candidate_"+strict_label+".json"),record)
        print(json.dumps(record),flush=True)
    observation.write_json(output/"optimization_summary.json",{"main_elapsed_seconds":main_elapsed,"main_simulations":sum(r["actual_simulations"] for r in records)})
    base.write_csv(output/"evaluation_log.csv",["start","simulation",*NAMES,"J","max_balance_error","min_state","min_accumulator"],logs)
    return finalize(source,prior,output,root,config,series,counts,den,old,before,records,strict_records,items,main_elapsed)


# Completa diagnósticos y artefactos sin repetir la búsqueda ni cambiar el objetivo de las candidatas.
def finalize(source,prior,output,root,config,series,counts,den,old,before,records,strict_records,items,main_elapsed):
    analysis=Evaluator(config,series,counts,den)
    tight_config=dict(config,rtol=1e-11,atol=1e-14)
    all_records=records+strict_records
    selected_label=min(items,key=lambda k:items[k]["J"])
    best=items[selected_label]
    selected_record=next(r for r in all_records if r["label"]==selected_label)
    repeated=Evaluator(config,series,counts,den).physical(best["theta"])
    tight_fixed=Evaluator(tight_config,series,counts,den).physical(best["theta"])
    jac,sensitivity=physical_sensitivity(analysis,best["theta"])
    coordinate_jac=analysis.jacobian(encode(best["theta"]))
    sensitivity["coordinate_scaled_diagnostics"]=matrix_diagnostics(coordinate_jac*SCALES)
    tangent_jac,tangent_diagnostics=tangent_sensitivity(analysis,best["theta"])
    # Contrasta con las predicciones archivadas de 2B.2 sin transformar sus tasas variables en constantes.
    old_prediction=np.zeros((8,5))
    for row in observation.read_csv(prior/"annual_incidence.csv"):
        if row["scenario"]=="C_joint":
            old_prediction[int(row["year"])-2016,base.INDICATORS.index(row["indicator"])]=float(row["normalized_simulated"])
    old_residual=((old_prediction*den-counts)/counts)[joint.observation_mask()]
    old_item={"prediction":old_prediction,"J":float(old_residual@old_residual)}
    if not np.isclose(old_item["J"],old["J"],rtol=1e-10,atol=1e-10):
        raise RuntimeError("2B.2 comparison does not use the same 31 observations")
    metrics,annual,trends={},[],[]
    for label,item in {"reference_2B2":old_item,**items}.items():
        metric,rows,changes=previous.summarize(label,item,counts,den,old["J"])
        metrics[label]=metric
        annual.extend(rows)
        trends.extend(changes)
    trajectory_rows,trajectories,details,provider_rows=[],{},[],[]
    status={r["label"]:r["success"] for r in all_records}
    for label,item in items.items():
        theta=item["theta"]
        provider=ConstantProgressionProvider(series,theta)
        spec={"CI":theta[:6].tolist(),"betas":theta[6:8].tolist(),"no_new_vaccination":False,"rate_changes":[]}
        prediction,moments,sols,checks=observation.integrate_experiment(theta[:6],provider,spec,tight_config)
        if not np.allclose(prediction,item["prediction"],rtol=1e-8,atol=1e-12):
            raise RuntimeError("Instrumented trajectory mismatch")
        details.append({"label":label,"checks":checks,"max_prediction_difference":float(abs(prediction-item["prediction"]).max()),"trajectory_rtol":tight_config["rtol"],"trajectory_atol":tight_config["atol"]})
        state_grid=[]
        time_grid=[]
        for year,sol in enumerate(sols):
            for t in np.linspace(year,year+1,101):
                state=sol.sol(t)[:8]
                trajectory_rows.append([label,status[label],2016+year,t,*state,sum(state[2:5])])
                state_grid.append(state)
                time_grid.append(t)
            for t in (year,year+.5,year+1):
                p=base.parameters_at(provider,t,year,theta[6:8])
                provider_rows.append([label,2016+year,t,p.PL,p.PH,p.PrC,p.beta_f,p.beta_m,p.k_f,p.eV])
        trajectories[label]=np.array(state_grid)
    envelope_rows,ensemble_description=[],{}
    for margin in (.01,.05):
        for group in ("all_admissible","converged_only","budget_or_failure_only"):
            labels=[label for label,item in items.items() if item["J"]<=best["J"]*(1+margin) and
                    (group=="all_admissible" or (status[label] if group=="converged_only" else not status[label]))]
            ensemble_description[f"{margin}/{group}"]=labels
            if not labels:
                continue
            cube=np.array([trajectories[label] for label in labels])
            lo,hi=cube.min(axis=0),cube.max(axis=0)
            for k,t in enumerate(time_grid):
                for j,state in enumerate(observation.STATES):
                    envelope_rows.append([margin,group,len(labels),t,state,lo[k,j],hi[k,j],hi[k,j]-lo[k,j]])
    if before!=protected_manifest(root,source):
        raise RuntimeError("A protected previous artifact changed")
    final={"selected_label":selected_label,"converged":selected_record["success"],"theta":dict(zip(NAMES,best["theta"].tolist())),
           "J":best["J"],"J_reference_2B2":old["J"],"selected_record":selected_record,
           "best_converged_label":min((k for k in items if status[k]),key=lambda k:items[k]["J"],default=None),
           "not_global_minimum_claim":True,"ensemble_members":ensemble_description}
    checks={"main_elapsed_seconds":main_elapsed,"main_actual_simulations":sum(r["actual_simulations"] for r in records),
            "repeat_max_prediction_difference":float(abs(best["prediction"]-repeated["prediction"]).max()),
            "strict_fixed_J":tight_fixed["J"],"strict_fixed_J_difference":tight_fixed["J"]-best["J"],
            "strict_fixed_max_relative_prediction_change":float(np.max(abs(best["prediction"]-tight_fixed["prediction"])/np.maximum(best["prediction"],1e-15))),
            "protected_files":len(before),"preservation_match":True,"candidate_trajectory_checks":details}
    labels=[(2016+y,indicator) for y in range(8) for j,indicator in enumerate(base.INDICATORS) if joint.observation_mask()[y,j]]
    base.write_csv(output/"physical_jacobian.csv",["year","indicator",*NAMES],[[*label,*row] for label,row in zip(labels,jac)])
    base.write_csv(output/"coordinate_jacobian.csv",["year","indicator",*[f"z{j}" for j in range(11)]],[[*label,*row] for label,row in zip(labels,coordinate_jac)])
    base.write_csv(output/"tangent_jacobian.csv",["year","indicator",*tangent_diagnostics["names"]],[[*label,*row] for label,row in zip(labels,tangent_jac)])
    base.write_csv(output/"annual_incidence.csv",["scenario","year","indicator","included_in_objective","observed_or_reference_cases","simulated_cases","signed_error_cases","absolute_error_cases","relative_error_percent","normalized_simulated","denominator"],annual)
    base.write_csv(output/"temporal_changes.csv",["scenario","indicator","from_year","to_year","observed_case_change","simulated_case_change","observed_change_percent","simulated_change_percent","same_direction"],trends)
    base.write_csv(output/"trajectories.csv",["candidate","converged","segment_year","elapsed_t",*observation.STATES,"Bf"],trajectory_rows)
    base.write_csv(output/"trajectory_envelopes.csv",["relative_J_margin","group","candidates","elapsed_t","state","minimum","maximum","range"],envelope_rows)
    base.write_csv(output/"effective_parameters.csv",["candidate","segment_year","elapsed_t","PL","PH","PrC","beta_f","beta_m","k_f","eV"],provider_rows)
    base.write_csv(output/"candidate_parameters.csv",["candidate","converged",*NAMES,"Sf0","Sm0","J","budget_exhausted","numerical_failure"],
                   [[label,status[label],*item["theta"],base.balanced_state(item["theta"][:6])[0],1-item["theta"][5],item["J"],
                     next(r["budget_exhausted"] for r in all_records if r["label"]==label),next(r["numerical_failure"] for r in all_records if r["label"]==label)] for label,item in items.items()])
    for name,obj in (("selected_solution",final),("multistart",all_records),("metrics",metrics),("identifiability",sensitivity),
                     ("numerical_checks",checks),("tangent_identifiability",tangent_diagnostics)):
        observation.write_json(output/(name+".json"),obj)
    print(json.dumps({"selected":final,"numerical_checks":{k:v for k,v in checks.items() if k!="candidate_trajectory_checks"},"singular_values":sensitivity["singular_values"]},indent=2),flush=True)
    return output


# Recupera finales ya guardados y reanuda solo integración y análisis tras un fallo de posprocesamiento.
def resume_postprocessing(source,prior,output,root):
    source,prior,output,root=map(Path,(source,prior,output,root))
    source = resolve_result_reference(source)
    prior = resolve_result_reference(prior)
    if (output/"selected_solution.json").exists():
        raise FileExistsError("The run has already been finalized")
    settings=json.loads((output/"configuration.json").read_text(encoding="utf-8"))
    config,reference,series,counts,den=observation.load_frozen(source)
    old=json.loads((prior/"selected_solution.json").read_text(encoding="utf-8"))
    manifest_path=output/"preservation_manifest.json"
    if manifest_path.exists():
        before=json.loads(manifest_path.read_text(encoding="utf-8"))
    else:
        audit=json.loads((resolve_result_path(root/"results/tr4_constant_progression_audit/audit_20261105/preservation_manifest.json", prefer_existing=True)).read_text(encoding="utf-8"))
        for path,digest in audit.items():
            if hashlib.sha256(Path(path).read_bytes()).hexdigest()!=digest:
                raise RuntimeError("An audited antecedent changed")
        before=protected_manifest(root,source)
        observation.write_json(manifest_path,before)
    if before!=protected_manifest(root,source):
        raise RuntimeError("A protected antecedent changed before recovery")
    records=[json.loads((output/("candidate_"+seed["label"]+".json")).read_text(encoding="utf-8")) for seed in settings["seeds"]]
    strict_records=[json.loads(path.read_text(encoding="utf-8")) for path in sorted(output.glob("candidate_strict_*.json"))]
    evaluator=Evaluator(config,series,counts,den)
    items={}
    logs=[]
    missing_logs=[]
    columns=["simulation",*NAMES,"J","max_balance_error","min_state","min_accumulator"]
    for record in records+strict_records:
        label=record["label"]
        if record.get("theta") is not None:
            item=evaluator.physical(np.array(record["theta"]))
            target=record.get("J_reference_tolerances",record["J"])
            if not np.isclose(item["J"],target,rtol=1e-8,atol=1e-8):
                raise RuntimeError("A saved candidate did not reproduce")
            items[label]=item
        trace=output/("evaluations_"+label+".csv")
        if trace.exists():
            logs.extend([[label,*[row[key] for key in columns]] for row in observation.read_csv(trace)])
        else:
            missing_logs.append(label)
    if not (output/"evaluation_log.csv").exists():
        base.write_csv(output/"evaluation_log.csv",["start",*columns],logs)
    summary_path=output/"optimization_summary.json"
    main_elapsed=json.loads(summary_path.read_text())["main_elapsed_seconds"] if summary_path.exists() else sum(r["elapsed_seconds"] for r in records)
    observation.write_json(output/"postprocessing_recovery.json",{"no_optimization_repeated":True,"saved_candidates_reproduced":list(items),
        "missing_internal_iteration_logs":missing_logs,"missing_logs_explanation":"Final parameters, nfev/njev and counts were saved; absent internal traces are not fabricated.",
        "main_elapsed_source":"optimization_summary" if summary_path.exists() else "sum of saved start durations, excluding logging overhead",
        "trajectory_verification":"rtol=1e-11, atol=1e-14; original quadrature/budget thresholds unchanged"})
    return finalize(source,prior,output,root,config,series,counts,den,old,before,records,strict_records,items,main_elapsed)



# Preserve original qualified names for public APIs and historical pickle lookup.
validate_theta.__module__ = 'hpv.models.tr4.constant_progression_calibration'
decode.__module__ = 'hpv.models.tr4.constant_progression_calibration'
encode.__module__ = 'hpv.models.tr4.constant_progression_calibration'
ConstantProgressionProvider.__module__ = 'hpv.models.tr4.constant_progression_calibration'
Evaluator.__module__ = 'hpv.models.tr4.constant_progression_calibration'
initializations.__module__ = 'hpv.models.tr4.constant_progression_calibration'
optimize.__module__ = 'hpv.models.tr4.constant_progression_calibration'
matrix_diagnostics.__module__ = 'hpv.models.tr4.constant_progression_calibration'
physical_sensitivity.__module__ = 'hpv.models.tr4.constant_progression_calibration'
tangent_sensitivity.__module__ = 'hpv.models.tr4.constant_progression_calibration'
protected_manifest.__module__ = 'hpv.models.tr4.constant_progression_calibration'
run.__module__ = 'hpv.models.tr4.constant_progression_calibration'
finalize.__module__ = 'hpv.models.tr4.constant_progression_calibration'
resume_postprocessing.__module__ = 'hpv.models.tr4.constant_progression_calibration'

from hpv.utils.result_paths import PROJECT_ROOT

def _legacy_main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True)
    parser.add_argument('--prior', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--resume-postprocessing', action='store_true')
    args = parser.parse_args()
    action = resume_postprocessing if args.resume_postprocessing else run
    action(args.source, args.prior, args.output, PROJECT_ROOT)

if __name__ == "__main__":
    _legacy_main()
