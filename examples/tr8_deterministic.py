"""Primera simulacion determinista Tr8: HPV y CC, caso historico mas fijo cero."""
from dataclasses import asdict
import argparse
import json
from pathlib import Path
import numpy as np
from hpv.data import original_dataset,recalculate
from hpv.models.demography import DEMOGRAPHY_MODES, validate_demography_mode, effective_demography
from hpv.utils import vaccination_schedule
from hpv.utils.plotting import FigureStyle,plotting_style,create_figure,configure_axes,save_figure
from hpv.models.tr8 import adapt_parameters,initial_conditions,OmegaSelection,select_omega
from hpv.models.tr6 import adapt_parameters as adapt6,initial_conditions as initial6,OmegaSelection as Omega6
from hpv.models.tr6.simulation import simulate as simulate6
from hpv.models.tr8.simulation import simulate,validate_result


# Ejecuta solo el caso solicitado, valida y exporta las curvas de HPV y CC.
def run(output=None, *, omega_selection=None, case=0, demography_mode="original", vaccination_formulation="weighted_coverage"):
    if not isinstance(omega_selection,OmegaSelection):
        raise ValueError("An explicit OmegaSelection is required; no default is selected.")
    validate_demography_mode(demography_mode)
    output=Path(output) if output is not None else Path("results/Tr8/simulaciones")/demography_mode
    if output.exists() and any(output.iterdir()):
        raise FileExistsError("Output folder must be empty; previous results will not be overwritten.")
    general=recalculate(original_dataset())
    initial=initial_conditions(general)
    schedule=vaccination_schedule(scenario="historical_then_fixed",case=case)
    parameters=adapt_parameters(general,beta_mode="tr8_calculated",vaccination_schedule=schedule,vaccination_formulation=vaccination_formulation,omega_selection=omega_selection,reference_male_policy=initial.male_policy)
    coarse=simulate(parameters,initial,step=.1,demography_mode=demography_mode)
    fine=simulate(parameters,initial,step=.05,demography_mode=demography_mode)
    finer=simulate(parameters,initial,step=.025,demography_mode=demography_mode)
    reduced_differences={}
    # La reduccion a Tr6 solo es aplicable sin vacunados ni vacunacion masculina.
    if initial.state[7]==0 and np.all(parameters.values["k_m"]==0):
        reduced_parameters=adapt6(general,beta_mode="tr6_calculated",vaccination_schedule=schedule,vaccination_formulation=vaccination_formulation,
                                  omega_selection=Omega6(**asdict(omega_selection)))
        shared=(0,1,2,3,4,5,6,8)
        assert np.array_equal(initial.state[list(shared)],initial6(general).state)
        for name,value in reduced_parameters.values.items():
            if not np.array_equal(value,parameters.values[name]):
                raise ValueError("Tr8 and Tr6 effective parameters differ: "+name)
        for result in (coarse,fine,finer):
            reduced=simulate6(reduced_parameters,initial6(general),step=result.step,demography_mode=demography_mode)
            assert np.array_equal(reduced.t,result.t)
            reduced_differences[str(result.step)]=float(np.max(np.abs(result.states[:,shared]-reduced.states)))
            if reduced_differences[str(result.step)]>1e-12:
                raise ValueError("Tr8-Tr6 trajectory difference requires investigation; no equation changed.")
    difference=np.abs(coarse.states-fine.states[::2])
    index=np.unravel_index(np.argmax(difference),difference.shape)
    report={"configuration":{"demography_mode":demography_mode,"model":"Tr8","years":[2016,2040],"duration_years":24,
            "method":"RK4","steps":[.1,.05,.025],
            "vaccination_formulation":vaccination_formulation,"beta_mode":"tr8_calculated","vaccination_scenario":"historical_then_fixed",
            "case":case,"negative_tolerance":1e-12,
            "annual_boundary_policy":"split at integer years; left-limit k4 before each change"},
            "dt_0.1":validate_result(coarse),"dt_0.05":validate_result(fine),"dt_0.025":validate_result(finer),
            "initial_state":dict(zip(coarse.compartments,map(float,initial.state))),
            "male_initial_policy":initial.male_policy.value,
            "beta_reference_male_policy":parameters.metadata["beta_calculation"]["reference_male_policy"],
            "max_difference_0.05_0.025":float(np.max(np.abs(fine.states-finer.states[::2]))),
            "tr8_tr6_max_difference_by_step":reduced_differences,
            "max_absolute_step_difference":float(difference.max()),
            "step_difference_by_compartment":dict(zip(coarse.compartments,map(float,difference.max(axis=0)))),
            "max_difference_at":{"year":float(2016+coarse.t[index[0]]),"compartment":coarse.compartments[index[1]]},
            "omega_selection":asdict(omega_selection),
            "omega":parameters.at_time(0).omega,
            "omega_provenance":asdict(parameters.metadata["omega"]),
            "vaccination_2018_OFFICIAL":float(schedule.coverage_f[2]),
            "k_f_2023":float(parameters.at_time(7).k_f),"k_f_2024":float(parameters.at_time(8).k_f),
            "balance_residual_scope":"algebraic derivative identities at stored states; not finite-difference trajectory errors"}
    if any(not report[key]["finite"] or not report[key]["nonnegative_within_tolerance"] for key in ("dt_0.1","dt_0.05","dt_0.025")):
        raise ValueError("Nonfinite or negative simulation states; no correction applied.")
    output.mkdir(parents=True,exist_ok=True)
    for name,result in (("states_dt_0.1",coarse),("states_dt_0.05",fine),("states_dt_0.025",finer)):
        np.savetxt(output/(name+".csv"),np.column_stack((result.t,2016+result.t,result.states)),
                   delimiter=",",header="t,year,"+",".join(result.compartments),comments="")
    years=2016+fine.t
    temporal=[parameters.at_time(float(t)) for t in fine.t]
    np.savetxt(output/"parameters.csv",np.column_stack((years,[p.beta_f for p in temporal],
                   [p.beta_m for p in temporal],[p.k_f for p in temporal],[p.k_m for p in temporal],[p.omega for p in temporal],
                   [p.omega*x[1] for p,x in zip(temporal,fine.states)],[p.omega*x[7] for p,x in zip(temporal,fine.states)])),delimiter=",",
                   header="year,beta_f,beta_m,k_f,k_m,omega,omega_times_Vf,omega_times_Vm",comments="")
    effective=[effective_demography(p,sum(x[:6]),sum(x[6:]),Cf=x[5],demography_mode=demography_mode)
               for p,x in zip(temporal,fine.states)]
    np.savetxt(output/"effective_demography.csv",np.column_stack((years,
        [p.A_f for p in temporal],[p.A_m for p in temporal],[p.J_d for p in temporal],
        [p.J_df for p in temporal],[p.J_dm for p in temporal],
        [p.A_f for p in effective],[p.A_m for p in effective],[p.d for p in effective])),
        delimiter=",",header="year,Af_original,Am_original,d_original,df,dm,Af_effective,Am_effective,d_effective",comments="")
    style=FigureStyle(figsize=(11,6),label_size=15,tick_size=11,legend_size=11)
    specs=[("female_compartments",fine.states[:,:6],fine.compartments[:6],"Cantidad normalizada",False),
           ("male_compartments",fine.states[:,6:],fine.compartments[6:],"Cantidad normalizada",False),
           ("population_totals",np.column_stack((fine.states[:,:6].sum(axis=1),fine.states[:,6:].sum(axis=1))),
            ("Nf","Nm"),"Poblacion normalizada",False),
           ("transmission_beta",np.array([[p.beta_f,p.beta_m] for p in temporal]),
            ("beta_f","beta_m"),"Tasa (1/ano)",False),
           ("vaccination_rates",np.array([[p.k_f,p.k_m] for p in temporal]),("k_f","k_m"),"Tasa (1/ano)",True),
           ("protection_loss",np.array([[p.omega*x[1],p.omega*x[7]] for p,x in zip(temporal,fine.states)]),
            ("omega*Vf: Vf -> Sf","omega*Vm: Vm -> Sm"),"Flujo normalizado/ano",False)]
    files=[]
    with plotting_style(style):
        for name,values,labels,unit,stepped in specs:
            fig=create_figure(style,constrained_layout=True);ax=fig.subplots()
            for i,label in enumerate(labels):
                if stepped:ax.step(years,values[:,i],where="post",label=label)
                else:ax.plot(years,values[:,i],label=label)
            ax.set(xlabel="Ano",ylabel=unit,title=f"Tr8 - HPV y CC: historico + caso {case} desde 2024 - {demography_mode}",xlim=(2016,2040))
            ax.legend();configure_axes(ax,style,scientific=False)
            for extension in ("png","svg"):
                path=save_figure(fig,output/(name+"."+extension),dpi=180)
                files.append(str(path))
            fig.clear()
    report["figures"]=files
    (output/"validation.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
    convergence={"demography_mode":demography_mode,"max_difference_0.1_0.05":report["max_absolute_step_difference"],
                 "max_difference_0.05_0.025":report["max_difference_0.05_0.025"],
                 "tr8_tr6_max_difference_by_step":reduced_differences,
                 "omega_selection":asdict(omega_selection),"omega":report["omega"]}
    (output/"convergence_check.json").write_text(json.dumps(convergence,indent=2),encoding="utf-8")
    print(json.dumps(report,indent=2,ensure_ascii=True))
    return report


# Consulta todas las opciones centrales de omega sin ejecutar trayectorias de HPV y CC.
def available_omega_options():
    general=recalculate(original_dataset())
    result=[]
    for group in general.waning.omega_annual:
        for alpha in general.waning.alpha:
            for variant in ("low","central","high"):
                for source in ("group","matlab_matrix"):
                    selection=OmegaSelection(group,float(alpha),variant,source)
                    value,metadata=select_omega(general,selection)
                    result.append({**asdict(selection),"omega":value,"units":metadata.units})
    return result


# Exige los cuatro criterios de omega antes de ejecutar el ejemplo de HPV y CC.
def main(argv=None):
    parser=argparse.ArgumentParser(description="Simulacion determinista Tr8 de HPV y CC")
    parser.add_argument("--demography-mode",choices=DEMOGRAPHY_MODES,default="original")
    parser.add_argument("--output",type=Path,default=None)
    parser.add_argument("--case",type=int,choices=range(7),default=0)
    parser.add_argument("--list-omega",action="store_true")
    parser.add_argument("--omega-group")
    parser.add_argument("--omega-alpha",type=float)
    parser.add_argument("--omega-variant",choices=("low","central","high"))
    parser.add_argument("--omega-source",choices=("group","matlab_matrix"))
    parser.add_argument("--vaccination-formulation",choices=("weighted_coverage","weighted_rate"),default="weighted_coverage")
    args=parser.parse_args(argv)
    if args.list_omega:
        print(json.dumps(available_omega_options(),indent=2))
        return
    criteria=(args.omega_group,args.omega_alpha,args.omega_variant,args.omega_source)
    if any(value is None for value in criteria):
        parser.error("Choose all four omega criteria; --list-omega lists central options. No simulation executed.")
    run(args.output,omega_selection=OmegaSelection(*criteria),case=args.case,demography_mode=args.demography_mode,vaccination_formulation=args.vaccination_formulation)


if __name__=="__main__":
    main()
