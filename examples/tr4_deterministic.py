"""Primera simulacion determinista Tr4: HPV y CC, caso historico mas fijo cero."""
from hpv.utils.result_paths import resolve_result_path
import argparse
import json
from pathlib import Path
import numpy as np
from hpv.models.tr4.central_inputs import central_inputs
from hpv.models.demography import DEMOGRAPHY_MODES, validate_demography_mode, effective_demography
from hpv.utils import vaccination_schedule
from hpv.utils.plotting import FigureStyle,plotting_style,create_figure,configure_axes,save_figure
from hpv.models.tr4 import adapt_parameters,initial_conditions,VACCINATION_POPULATIONS
from hpv.models.tr4.simulation import simulate,validate_result


# Ejecuta solo el caso solicitado, valida y exporta las curvas de HPV y CC.
def run(output=None, *, demography_mode="original", vaccination_population="quinquenio_15_19", vaccination_formulation="weighted_coverage"):
    validate_demography_mode(demography_mode)
    output=Path(output) if output is not None else resolve_result_path(Path("docs/tr4_figures")/demography_mode/vaccination_population, prefer_existing=True)
    if output.exists() and any(output.iterdir()):
        raise FileExistsError("Output folder must be empty; previous results will not be overwritten.")
    general=central_inputs()
    initial=initial_conditions(general)
    schedule=vaccination_schedule(scenario="historical_then_fixed",case=0)
    parameters=adapt_parameters(general,beta_mode="tr4_calculated",vaccination_schedule=schedule,
                                vaccination_population=vaccination_population, vaccination_formulation=vaccination_formulation)
    coarse=simulate(parameters,initial,step=.1,demography_mode=demography_mode)
    fine=simulate(parameters,initial,step=.05,demography_mode=demography_mode)
    finer=simulate(parameters,initial,step=.025,demography_mode=demography_mode)
    difference=np.abs(coarse.states-fine.states[::2])
    index=np.unravel_index(np.argmax(difference),difference.shape)
    report={"configuration":{"demography_mode":demography_mode,"model":"Tr4","years":[2016,2040],"duration_years":24,
            "method":"LSODA","steps":[.1,.05,.025],"diagnostic_step":.025,
            "vaccination_population":vaccination_population, "vaccination_formulation":vaccination_formulation,
            "beta_mode":"tr4_calculated","vaccination_scenario":"historical_then_fixed",
            "case":0,"negative_tolerance":1e-12,
            "annual_boundary_policy":"split at integer years; left-limit rates before each change"},
            "dt_0.1":validate_result(coarse),"dt_0.05":validate_result(fine),"dt_0.025":validate_result(finer),
            "max_absolute_step_difference":float(difference.max()),
            "step_difference_by_compartment":dict(zip(coarse.compartments,map(float,difference.max(axis=0)))),
            "max_difference_at":{"year":float(2016+coarse.t[index[0]]),"compartment":coarse.compartments[index[1]]},
            "diagnostic_difference_0.05_0.025":float(np.max(np.abs(fine.states-finer.states[::2]))),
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
                   [p.beta_m for p in temporal],[p.k_f for p in temporal])),delimiter=",",
                   header="year,beta_f,beta_m,k_f",comments="")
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
           ("vaccination_kf",np.array([[p.k_f] for p in temporal]),("k_f",),"Tasa (1/ano)",True)]
    files=[]
    with plotting_style(style):
        for name,values,labels,unit,stepped in specs:
            fig=create_figure(style,constrained_layout=True);ax=fig.subplots()
            for i,label in enumerate(labels):
                if stepped:ax.step(years,values[:,i],where="post",label=label)
                else:ax.plot(years,values[:,i],label=label)
            ax.set(xlabel="Ano",ylabel=unit,title="Tr4 - HPV y CC: "+vaccination_population+" - "+demography_mode,xlim=(2016,2040))
            ax.legend();configure_axes(ax,style,scientific=False)
            for extension in ("png","svg"):
                path=save_figure(fig,output/(name+"."+extension),dpi=180)
                files.append(str(path))
            fig.clear()
    report["figures"]=files
    (output/"validation.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps(report,indent=2,ensure_ascii=True))
    return report


if __name__=="__main__":
    parser=argparse.ArgumentParser(description="Simulacion determinista Tr4 de HPV y CC")
    parser.add_argument("--demography-mode",choices=DEMOGRAPHY_MODES,default="original")
    parser.add_argument("--output",type=Path,default=None)
    parser.add_argument("--vaccination-population",choices=VACCINATION_POPULATIONS,default="quinquenio_15_19")
    parser.add_argument("--vaccination-formulation",choices=("weighted_coverage","weighted_rate"),default="weighted_coverage")
    args=parser.parse_args()
    run(args.output,demography_mode=args.demography_mode,vaccination_population=args.vaccination_population,vaccination_formulation=args.vaccination_formulation)
