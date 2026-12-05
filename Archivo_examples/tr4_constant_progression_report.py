"""Informe y gráficos de once parámetros con tasas de progresión constantes."""
from pathlib import Path
import json
import os
import numpy as np
from hpv.models.tr4.stage2_discrepancy_diagnostics import read_csv,write_json
from hpv.models.tr4.stage2_diagnostics import write_csv
from hpv.models.tr4.constant_progression_calibration import NAMES,PHYSICAL_SCALES


# Presenta cifras legibles sin alterar la precisión de los artefactos originales.
def number(value):
    return "—" if value is None else f"{float(value):.8g}"


# Forma tablas de parámetros, errores e identificación para el informe técnico.
def table(header,rows):
    return "| "+" | ".join(header)+" |\n|"+"|".join(["---"]*len(header))+"|\n"+"\n".join("| "+" | ".join(map(str,row))+" |" for row in rows)


# Compara incidencias y stocks por separado e ilustra las envolventes descriptivas y sensibilidades.
def figures(results,settings,selected,annual,parameters,trajectories,envelopes,sensitivity):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    names=("annual_incidence.png","prevalence_trajectories.png","identifiability.png","annual_relative_errors.png")
    if any((results/name).exists() for name in names):
        raise FileExistsError("A figure already exists")
    best=selected["selected_label"]
    near=[r["candidate"] for r in parameters if float(r["J"])<=selected["J"]*1.05]
    fig,axes=plt.subplots(2,2,figsize=(12,8),constrained_layout=True)
    for ax,indicator in zip(axes.flat,("HPV_f","LSIL","HSIL","CC")):
        years=list(range(2017 if indicator=="CC" else 2016,2024))
        ax.plot(years,[float(annual[(best,str(y),indicator)]["observed_or_reference_cases"]) for y in years],"ks-",label="SICAM registrado")
        if indicator=="CC":
            ax.plot(2016,float(annual[(best,"2016",indicator)]["observed_or_reference_cases"]),"D",markerfacecolor="none",color="gray",label="CC 2016 reconstruido, excluido")
        for candidate in near:
            if candidate!=best:
                ax.plot(range(2016,2024),[float(annual[(candidate,str(y),indicator)]["simulated_cases"]) for y in range(2016,2024)],color="tab:blue",alpha=.2,linewidth=1.)
        ax.plot(range(2016,2024),[float(annual[("reference_2B2",str(y),indicator)]["simulated_cases"]) for y in range(2016,2024)],"o--",color="tab:orange",label="2B.2, progresiones variables")
        ax.plot(range(2016,2024),[float(annual[(best,str(y),indicator)]["simulated_cases"]) for y in range(2016,2024)],"o-",color="tab:blue",label="Tasas constantes"+(" [no convergió]" if not selected["converged"] else ""))
        ax.set(title=indicator,ylabel="Casos nuevos anuales equivalentes",yscale="symlog")
        ax.legend(fontsize=7)
        ax.grid(alpha=.2)
    fig.savefig(results/names[0],dpi=180)
    plt.close(fig)
    prior_rows=[r for r in read_csv(Path(settings["reference_2B2"])/"trajectories.csv") if r["scenario"]=="C_joint"]
    fig,axes=plt.subplots(2,2,figsize=(12,8),constrained_layout=True)
    for ax,state in zip(axes.flat,("If","L","H","Cf")):
        records=[r for r in trajectories if r["candidate"]==best]
        t=[2016+float(r["elapsed_t"]) for r in records]
        band=[r for r in envelopes if r["relative_J_margin"]=="0.05" and r["group"]=="all_admissible" and r["state"]==state]
        if band:
            ax.fill_between([2016+float(r["elapsed_t"]) for r in band],[float(r["minimum"]) for r in band],[float(r["maximum"]) for r in band],alpha=.2,color="tab:blue",label="Rango candidatas ΔJ≤5%; no es IC")
        band_converged=[r for r in envelopes if r["relative_J_margin"]=="0.05" and r["group"]=="converged_only" and r["state"]==state]
        if band_converged:
            ax.fill_between([2016+float(r["elapsed_t"]) for r in band_converged],[float(r["minimum"]) for r in band_converged],[float(r["maximum"]) for r in band_converged],alpha=.25,color="tab:green",label="Rango convergidas ΔJ≤5%")
        ax.plot([2016+float(r["elapsed_t"]) for r in prior_rows],[float(r[state]) for r in prior_rows],"--",color="tab:orange",label="Stock de 2B.2")
        ax.plot(t,[float(r[state]) for r in records],color="tab:blue",label="Stock de candidata seleccionada")
        ax.set(title=state,xlabel="Año",ylabel="Stock normalizado")
        ax.legend(fontsize=7)
        ax.grid(alpha=.2)
    fig.savefig(results/names[1],dpi=180)
    plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(15,6),constrained_layout=True)
    positive=[(i+1,value) for i,value in enumerate(sensitivity["singular_values"]) if value>0]
    if positive:
        axes[0].semilogy(*zip(*positive),"o-")
    axes[0].set(xlabel="Índice singular",ylabel="Valor singular escalado",title="Jacobiano físico 31 × 11")
    axes[0].grid(alpha=.2)
    cos=np.array(sensitivity["column_cosines"])
    undefined=sensitivity["zero_columns_cosine_undefined"]
    mask=np.zeros_like(cos,dtype=bool)
    for index in undefined:
        mask[index,:]=True
        mask[:,index]=True
    shown=axes[1].imshow(np.ma.array(cos,mask=mask),cmap="coolwarm",vmin=-1,vmax=1)
    axes[1].set_xticks(range(11),NAMES,rotation=45,ha="right")
    axes[1].set_yticks(range(11),NAMES)
    axes[1].set_title("Cosenos de columnas; no correlaciones de estimadores")
    fig.colorbar(shown,ax=axes[1])
    fig.savefig(results/names[2],dpi=180)
    plt.close(fig)
    errors=np.full((4,8),np.nan)
    for j,indicator in enumerate(("HPV_f","LSIL","HSIL","CC")):
        for k,year in enumerate(range(2016,2024)):
            if indicator!="CC" or year!=2016:
                errors[j,k]=float(annual[(best,str(year),indicator)]["relative_error_percent"])
    bound=float(np.nanmax(abs(errors)))
    fig,ax=plt.subplots(figsize=(11,3.8),constrained_layout=True)
    shown=ax.imshow(np.ma.masked_invalid(errors),cmap="coolwarm",vmin=-bound,vmax=bound,aspect="auto")
    ax.set_xticks(range(8),range(2016,2024))
    ax.set_yticks(range(4),("HPV_f","LSIL","HSIL","CC"))
    ax.set_title("Errores relativos anuales de la candidata (%)")
    for j in range(4):
        for k in range(8):
            ax.text(k,j,"excluido" if np.isnan(errors[j,k]) else f"{errors[j,k]:.1f}",ha="center",va="center",fontsize=9)
    fig.colorbar(shown,ax=ax,label="(Simulado − registrado) / registrado (%)")
    fig.savefig(results/names[3],dpi=180)
    plt.close(fig)


# Genera comparación con 2B.2, familias de parámetros y diagnóstico de las trayectorias no observadas.
def build(results,report):
    results,report=Path(results),Path(report)
    if report.exists():
        raise FileExistsError(report)
    settings=json.loads((results/"configuration.json").read_text(encoding="utf-8"))
    selected=json.loads((results/"selected_solution.json").read_text(encoding="utf-8"))
    records=json.loads((results/"multistart.json").read_text(encoding="utf-8"))
    metrics=json.loads((results/"metrics.json").read_text(encoding="utf-8"))
    sensitivity=json.loads((results/"identifiability.json").read_text(encoding="utf-8"))
    tangent=json.loads((results/"tangent_identifiability.json").read_text(encoding="utf-8"))
    recovery=json.loads((results/"postprocessing_recovery.json").read_text(encoding="utf-8")) if (results/"postprocessing_recovery.json").exists() else None
    checks=json.loads((results/"numerical_checks.json").read_text(encoding="utf-8"))
    annual={(r["scenario"],r["year"],r["indicator"]):r for r in read_csv(results/"annual_incidence.csv")}
    trends=read_csv(results/"temporal_changes.csv")
    parameters=read_csv(results/"candidate_parameters.csv")
    trajectories=read_csv(results/"trajectories.csv")
    envelopes=read_csv(results/"trajectory_envelopes.csv")
    effective=read_csv(results/"effective_parameters.csv")
    figures(results,settings,selected,annual,parameters,trajectories,envelopes,sensitivity)
    best=selected["selected_label"]
    theta=np.array([selected["theta"][name] for name in NAMES])
    comparison=[]
    for indicator in ("HPV_f","LSIL","HSIL","CC"):
        old=metrics["reference_2B2"]["indicators"][indicator]
        new=metrics[best]["indicators"][indicator]
        comparison.append([indicator,old["RMSE_cases"],new["RMSE_cases"],old["MAE_cases"],new["MAE_cases"],old["SSE_relative"],new["SSE_relative"],new["SSE_relative"]-old["SSE_relative"]])
    write_csv(results/"comparison_2B2.csv",["indicator","RMSE_2B2","RMSE_constant","MAE_2B2","MAE_constant","SSE_relative_2B2","SSE_relative_constant","SSE_difference"],comparison)
    trend_summary=[]
    metric_rows=[]
    for label,value in metrics.items():
        for indicator,error in value["indicators"].items():
            metric_rows.append([label,indicator,error["RMSE_cases"],error["MAE_cases"],error["SSE_relative"],100*error["max_absolute_relative_error"]])
            rows=[r for r in trends if r["scenario"]==label and r["indicator"]==indicator]
            trend_summary.append([label,indicator,sum(r["same_direction"]=="True" for r in rows),len(rows),
                                  float(np.mean([abs(float(r["observed_change_percent"])-float(r["simulated_change_percent"])) for r in rows]))])
    write_csv(results/"indicator_metrics.csv",["candidate","indicator","RMSE_cases","MAE_cases","SSE_relative","max_absolute_relative_error_percent"],metric_rows)
    write_csv(results/"trend_summary.csv",["candidate","indicator","correct_directions","total_directions","mean_absolute_variation_error_percentage_points"],trend_summary)
    variability=[]
    for label in [r["candidate"] for r in parameters]:
        rows=[r for r in effective if r["candidate"]==label]
        variability.append([label,*[max(float(r[k]) for r in rows)-min(float(r[k]) for r in rows) for k in ("PL","PH","PrC","beta_f","beta_m")]])
    if any(max(row[1:])>1e-14 for row in variability):
        raise AssertionError("An estimated rate was not constant")
    write_csv(results/"constant_rate_verification.csv",["candidate","PL_range","PH_range","PrC_range","beta_f_range","beta_m_range"],variability)
    families=[]
    for margin in (.01,.05):
        group=[r for r in parameters if float(r["J"])<=selected["J"]*(1+margin)]
        for j,name in enumerate(NAMES):
            values=[float(r[name]) for r in group]
            families.append([margin,len(group),name,min(values),max(values),max(values)-min(values)])
    write_csv(results/"parameter_family_ranges.csv",["relative_J_margin","candidates","parameter","minimum","maximum","range"],families)
    trajectory_ranges=[]
    for margin in ("0.01","0.05"):
        for group in ("all_admissible","converged_only","budget_or_failure_only"):
            for state in ("If","L","H","Cf"):
                rows=[r for r in envelopes if r["relative_J_margin"]==margin and r["group"]==group and r["state"]==state]
                if rows:
                    widest=max(rows,key=lambda r:float(r["range"]))
                    trajectory_ranges.append([margin,group,state,widest["candidates"],float(widest["range"]),float(widest["elapsed_t"]),float(widest["minimum"]),float(widest["maximum"])])
    write_csv(results/"trajectory_uncertainty_summary.csv",["relative_J_margin","group","state","candidates","maximum_range","elapsed_t_at_max","minimum_at_max","maximum_at_max"],trajectory_ranges)
    states=("Sf","Vf","If","L","H","Cf","Sm","Im")
    grids={r["candidate"]:np.array([[float(row[s]) for s in states] for row in trajectories if row["candidate"]==r["candidate"]]) for r in parameters}
    pairs=[]
    for i,left in enumerate(parameters):
        for right in parameters[i+1:]:
            first,second=left["candidate"],right["candidate"]
            gap=abs(float(left["J"])-float(right["J"]))/min(float(left["J"]),float(right["J"]))
            differences=np.max(abs(grids[first]-grids[second]),axis=0)
            pairs.append([first,second,left["converged"]=="True" and right["converged"]=="True",float(left["J"]),float(right["J"]),100*gap,*differences])
    write_csv(results/"pairwise_solution_comparison.csv",["candidate_1","candidate_2","both_converged","J_1","J_2","relative_J_difference_percent",*["max_abs_difference_"+s for s in states]],pairs)
    close_pairs=sorted([r for r in pairs if r[2] and r[5]<=1.],key=lambda r:max(r[6:]),reverse=True)
    oldJ=metrics["reference_2B2"]["J"]
    improvement=100*(1-selected["J"]/oldJ)
    main=records[:8]
    strict=records[8:]
    main_converged=sum(r["success"] for r in main)
    strict_converged=sum(r["success"] for r in strict)
    candidate_status={r["label"]:r for r in records}
    near5=[r for r in parameters if float(r["J"])<=selected["J"]*1.05]
    near1=[r for r in parameters if float(r["J"])<=selected["J"]*1.01]
    observed_changes=sum(r["same_direction"]=="True" for r in trends if r["scenario"]==best)
    old_changes=sum(r["same_direction"]=="True" for r in trends if r["scenario"]=="reference_2B2")
    summary={"selected":best,"selected_converged":selected["converged"],"J":selected["J"],"reference_J":oldJ,"J_reduction_percent":improvement,
             "main_converged":main_converged,"strict_converged":strict_converged,"near_1percent_candidates":[r["candidate"] for r in near1],
             "near_5percent_candidates":[r["candidate"] for r in near5],"correct_annual_directions":observed_changes,"reference_correct_annual_directions":old_changes,
             "improved_indicator_SSE":[r[0] for r in comparison if r[7]<0],"worsened_indicator_SSE":[r[0] for r in comparison if r[7]>0],
             "interpretation":"Finite multi-start ensemble is descriptive. No epidemiological validation or confidence interval is implied."}
    write_json(results/"interpretation_summary.json",summary)
    annual_sections=[]
    for indicator in ("HPV_f","LSIL","HSIL","CC"):
        rows=[]
        for y in range(2016,2024):
            old,new=annual[("reference_2B2",str(y),indicator)],annual[(best,str(y),indicator)]
            rows.append([y,number(new["observed_or_reference_cases"]),number(old["simulated_cases"]),number(new["simulated_cases"]),number(new["signed_error_cases"]),number(new["absolute_error_cases"]),number(new["relative_error_percent"])])
        annual_sections.append("### "+indicator+"\n\n"+table(["Año","SICAM/referencia","2B.2","Tasas constantes","Δ casos","|Δ| casos","Error %"],rows))
    all_checks=[row for candidate in checks["candidate_trajectory_checks"] for row in candidate["checks"]]
    zero_names=[name for name,value,scale in zip(NAMES,theta,PHYSICAL_SCALES) if value<=scale*1e-6]
    selected_state=next(r for r in parameters if r["candidate"]==best)
    tangent_text="## Diagnóstico local admisible en el borde\n\nPara evitar diferencias individuales bloqueadas por Sf0≈0 se calcula además un Jacobiano 31×11 en una carta local del simplex. El compartimento dependiente es "+tangent["dependent_stock"]+"; se deriva por balance y no se fija a su estimación. Las coordenadas son "+str(tangent["names"])+". Este cambio permite perturbar If0 intercambiando masa con el compartimento dependiente.\n\nDiagnóstico completo y estabilidad h/2 y 2h: [tangent_identifiability.json](RESULTS/tangent_identifiability.json).\n\n"
    recovery_text="## Recuperación del análisis posterior\n\nLa optimización de ocho inicios y tres refinamientos se completó antes de un fallo en la comprobación instrumentada adicional de trayectorias. Las once candidatas pasan los umbrales originales al integrar esta comprobación con rtol=1e-11 y atol=1e-14. No se relajaron umbrales ni se repitió la optimización. Las incidencias y J de comparación conservan la tolerancia de referencia. El diagnóstico está en `postprocessing_integration_diagnosis.json`.\n\nLa recuperación conserva los once puntos finales, sus estados de convergencia y contadores. No se recuperaron las trazas internas de las tres optimizaciones estrictas; sí se conservaron sus parámetros finales, J, nfev/njev y simulaciones totales. Esta limitación de trazabilidad queda registrada en `postprocessing_recovery.json`." if recovery else ""
    sections=[
        "# Tr4 — Calibración con tasas de progresión constantes\n\nFecha: 5 de noviembre de 2026. Contrato técnico: [auditoría previa](tr4_constant_progression_calibration_audit.md). Se implementó una variante independiente con seis CI libres, dos betas y tres progresiones constantes. No se introdujeron factores multiplicativos ni se modificaron las ocho ecuaciones, datos o etapas anteriores.",
        "## 1. Resultado y alcance de la interpretación\n\nCandidata seleccionada: **"+best+"**, J="+number(selected["J"])+" frente a "+number(oldJ)+" de 2B.2; cambio porcentual del objetivo="+number(improvement)+"% de reducción. Convergencia de la seleccionada: **"+str(selected["converged"])+"**. Se selecciona el menor J entre candidatas admisibles, reevaluadas con las tolerancias de referencia; no se afirma mínimo global ni unicidad.\n\n"+table(["Parámetro","Estimación seleccionada"],[[name,number(value)] for name,value in zip(NAMES,theta)])+"\n\nSf0="+number(selected_state["Sf0"])+" y Sm0="+number(selected_state["Sm0"])+", derivados por balance. Las seis CI fueron estimadas: ninguna se fijó por referencias provisionales. Los valores iniciales anteriores se utilizaron solo como parte de las semillas.\n\nIndicadores con menor Σr² que 2B.2: "+str(summary["improved_indicator_SSE"])+"; con mayor Σr²: "+str(summary["worsened_indicator_SSE"])+". La comparación por RMSE/MAE y las variaciones temporales se presenta más abajo, porque diferentes escalas de error pueden dar conclusiones distintas. Cambios anuales con sentido correcto: "+str(observed_changes)+"/27 frente a "+str(old_changes)+"/27 en 2B.2. No se han agregado objetivos de tendencia.\n\nHay "+str(len(near1))+" candidatas dentro del 1% de J y "+str(len(near5))+" dentro del 5%. Sus valores y stocks se conservan, separando convergidas y puntos de presupuesto. Los refinamientos son descendientes de semillas previas, no réplicas independientes ni una muestra probabilística. Una solución de bajo error no se interpreta como validada epidemiológicamente.",
        "## 2. Modelo, entradas y objetivo\n\nTheta=`(Vf0,If0,L0,H0,Cf0,Im0,beta_f,beta_m,PL,PH,PrC)`. Las cinco tasas son constantes durante todo 2016–2023. PL/PH/PrC se suministran directamente al mismo objeto `p` utilizado por derivadas y flujos. Las series históricas de progresión solo aparecen en el archivo de trazabilidad y en algunas semillas numéricas: no intervienen en la simulación de un candidato.\n\nSe reutilizan Tr4 completo, LSODA y cinco acumuladores de incidencia, con demografía `constant_population_differentiated` explícita. t=0..8 incluye 2023 completo; rtol=1e-9, atol=1e-12, paso máximo 0.05 años. El calendario vacunal es el histórico, eV=0.93. gamma_f=0.72, gamma_m=1.36, r_I=0.32, r_L=0.22 año⁻¹ permanecen fijas, junto con los egresos históricos y su cierre en valores de 2023 durante [7,8]. k_f se fija por segmento anual, incluido su extremo de evaluación; no se introduce vacunación o proyección 2024.\n\nLos ingresos demográficos efectivos conservan `Af=df*(Nf−Cf)+d*Cf`, `Am=dm*Nm`; no son números fijos cuando cambia Cf. A_f/A_m centrales son referencias archivadas, no tasas libres ni sustitutos de estos balances.\n\nEventos: `q_f=beta_f*(Im/Nm)*(Sf+(1−eV)*Vf)`, `q_m=beta_m*((If+L+H)/Nf)*Sm`, `q_L=PL*If`, `q_H=PH*L`, `q_C=PrC*H`. Se acumulan sobre la misma trayectoria. Los casos femeninos equivalentes usan el denominador SICAM de cada año.\n\nEl objetivo conserva exactamente los 31 residuos `r=(simulado−registrado)/registrado`: HPV femenino/LSIL/HSIL de 2016–2023 y CC de 2017–2023. `J=Σr²`; SciPy informa cost=J/2, pero aquí se reporta J. CC 2016 es referencia reconstruida fuera del objetivo y las métricas principales; la incidencia masculina derivada no es observación independiente y se excluye. No se agregan penalizaciones, datos de prevalencia, pérdidas robustas o pesos modificados durante la optimización.",
        "## 3. Parametrización, cotas y semillas\n\nCinco proporciones sucesivas en [0,1] distribuyen Vf0/If0/L0/H0/Cf0 sobre el remanente de una población femenina unitaria; Sf0 es el residuo. Im0∈[0,1] determina Sm0=1−Im0. Las cinco tasas se optimizan directamente con límite inferior cero y **sin cotas superiores finitas**. No se heredan los techos 1000/10000 ni intervalos de CI de etapas anteriores. Tasas en año⁻¹ pueden ser mayores que uno: no son probabilidades anuales.\n\nEscalas de coordenadas: "+str(settings["coordinate_scales"])+". El escalamiento no modifica los pesos del objetivo. Se calculan derivadas progresivas con h=2e-5*max(|z|,escala), hacia atrás cerca de un límite superior de CI. La transformación puede degenerar en vértices del simplex; la sensibilidad física se contrasta separadamente. No se recortan ni renormalizan las trayectorias.\n\n"+table(["Semilla",*NAMES],[[r["label"],*[number(v) for v in r["theta"]]] for r in settings["seeds"]])+"\n\nLas tasas iniciales de nodos históricos o medianas son solo semillas. Los otros inicios contrastan stocks vacunales, masculinos y de CC; la semilla aleatoria usa estado 20261105. Ningún valor de esa tabla es dato adicional o restricción de plausibilidad impuesta al resultado.",
        "## 4. Presupuesto y candidatas obtenidas\n\nSe respetó el presupuesto de la auditoría: ocho inicios; máximo 100 evaluaciones residuales, 1300 simulaciones reales y 180 segundos por inicio; 1200 segundos globales de búsqueda principal. Los pasos del Jacobiano cuentan como simulaciones aunque no se incluyan todos en nfev. Luego hasta tres refinamientos: 30 evaluaciones residuales, 400 simulaciones y 120 segundos cada uno, con rtol=1e-11/atol=1e-14. Los límites de tiempo pueden producir puntos finales diferentes en otro equipo.\n\nLa búsqueda principal tomó "+number(checks["main_elapsed_seconds"])+" segundos y "+str(checks["main_actual_simulations"])+" simulaciones. Convergieron "+str(main_converged)+"/8 inicios principales y "+str(strict_converged)+"/"+str(len(strict))+" refinamientos. Un agotamiento conserva el punto final o mejor punto admisible, marcado como no convergido; un fallo numérico también se registra y no se convierte en penalización. Un criterio xtol/ftol satisfecho no acredita precisión clínica ni necesariamente gradiente pequeño.\n\n"+table(["Candidata","J con tolerancia de referencia","Convergió","Estado","nfev/njev","Simulaciones","Presupuesto agotado","Fallo numérico","Optimalidad"],
            [[r["label"],number(metrics[r["label"]]["J"]) if r["label"] in metrics else "—",r["success"],r["status"],str(r["nfev"])+"/"+str(r["njev"]),r["actual_simulations"],r["budget_exhausted"],r["numerical_failure"],number(r["optimality"])] for r in records])+"\n\nLos refinamientos se reevaluaron con rtol=1e-9/atol=1e-12 para seleccionar entre candidatas con la misma precisión numérica y objetivo. Sus J de optimización estricta se conservan en `multistart.json`. La mejor candidata convergida es "+str(selected["best_converged_label"])+"; se distingue de la seleccionada si el menor J pertenece a un punto no convergido.\n\nParámetros finales de todas las candidatas admisibles:\n\n"+table(["Candidata","Convergió",*NAMES,"J"],[[r["candidate"],r["converged"],*[number(r[k]) for k in NAMES],number(r["J"])] for r in parameters]),
        "## 5. Comparación descriptiva con 2B.2\n\nLa comparación usa exactamente los mismos 31 registros y sus denominadores. Se recuperan las predicciones archivadas de 2B.2; no se exige que las tasas constantes reproduzcan un modelo anterior con progresiones variables. Los modelos no están necesariamente anidados: más parámetros no garantizan un menor J. No hay validación fuera de muestra por comparar dos ajustes a la misma serie.\n\n"+table(["Indicador","RMSE 2B.2","RMSE constantes","MAE 2B.2","MAE constantes","Σr² 2B.2","Σr² constantes","ΔΣr²"],[[r[0],*[number(v) for v in r[1:]]] for r in comparison])+"\n\nLos signos de ΔΣr² identifican mejoras o deterioros dentro del objetivo; RMSE y MAE se interpretan por separado en casos. `indicator_metrics.csv` incluye cada candidata y cada indicador.\n\n"+"\n\n".join(annual_sections)+"\n\n![Incidencias y comparación con SICAM](RESULTS/annual_incidence.png)\n\n![Errores relativos anuales](RESULTS/annual_relative_errors.png)",
        "## 6. Tendencias temporales\n\nSe comparan signos, diferencias de casos y porcentajes entre años consecutivos registrados. CC comienza en 2017→2018. La coincidencia de signos no implica reproducir amplitudes.\n\n"+table(["Candidata","Indicador","Sentidos correctos","Comparaciones","Media |diferencia de variación| (puntos porcentuales)"],[[r[0],r[1],r[2],r[3],number(r[4])] for r in trend_summary if r[0] in ("reference_2B2",best)])+"\n\n"+table(["Indicador","Intervalo","Δ SICAM casos","Δ simulado casos","SICAM %","Simulado %","Sentido correcto"],[[r["indicator"],r["from_year"]+"→"+r["to_year"],number(r["observed_case_change"]),number(r["simulated_case_change"]),number(r["observed_change_percent"]),number(r["simulated_change_percent"]),r["same_direction"]] for r in trends if r["scenario"]==best])+"\n\nLas diferencias temporales se evalúan sin cambiar el objetivo. La hipótesis de progresiones y betas constantes puede limitar las fluctuaciones reproducibles; los residuos por año permiten identificarlo sin atribuir automáticamente una causa clínica o cambiar ecuaciones.",
        "## 7. Familias de parámetros y trayectorias reconstruidas\n\nSe predeclararon márgenes de J de 1% y 5% para describir candidatas próximas. No son intervalos de confianza ni una muestra probabilística. Se separan `all_admissible`, `converged_only` y `budget_or_failure_only`; los puntos de presupuesto no se presentan como óptimos. La dispersión observada es solo la encontrada con estas semillas y límites computacionales.\n\n"+table(["Margen de J","Candidatas","Parámetro","Mínimo","Máximo","Rango"],[[r[0],r[1],r[2],number(r[3]),number(r[4]),number(r[5])] for r in families])+"\n\nRangos temporales máximos de stocks entre candidatas próximas:\n\n"+table(["Margen","Grupo","Stock","Candidatas","Máximo rango","t del máximo","Mínimo allí","Máximo allí"],[[*r[:4],*[number(v) for v in r[4:]]] for r in trajectory_ranges])+"\n\nIf/L/H/Cf y Bf=If+L+H son stocks normalizados, no casos nuevos anuales; no se comparan directamente con SICAM. Una buena reproducción de incidencias puede coexistir con trayectorias de prevalencia distintas. Si una envolvente solo tiene una candidata, su ancho cero no demuestra certeza; si no hay candidatas convergidas en un margen, se informa como ausencia de esa envolvente. Los refinamientos comparten linaje con sus semillas y no proporcionan independencia estadística.\n\n![Stocks y envolventes descriptivas](RESULTS/prevalence_trajectories.png)",
        "## 8. Sensibilidad e identificabilidad práctica\n\nSe calcula el Jacobiano físico 31×11 por diferencias centradas o unilaterales admisibles, contrastando h/2 y 2h. Si una dirección individual queda bloqueada por una cara del simplex se marca como tal; una columna cero en ese caso no significa que el parámetro carezca de efecto en todas las direcciones tangentes. Los pasos por debajo de 1e-12 se señalan como limitados por resolución.\n\nEscalas físicas de SVD: "+str(sensitivity["parameter_scales"])+". Se usa `D=J_físico*diag(escalas)` con escalas=max(|theta|,0.001*escala de referencia); también se guarda el análisis con escalas físicas fijas "+str(sensitivity["fixed_reference_scales"])+". No son errores estándar ni nuevos pesos.\n\n"+table(["Índice","Valor singular escalado"],[[i+1,number(v)] for i,v in enumerate(sensitivity["singular_values"])])+"\n\nRango de máquina="+str(sensitivity["rank_machine"])+"; condición="+number(sensitivity["condition"])+"; rangos por umbrales relativos="+str(sensitivity["ranks_relative"])+". Condición con escalas físicas fijas="+number(sensitivity["fixed_scale_diagnostics"]["condition"])+"; en coordenadas escaladas del optimizador="+number(sensitivity["coordinate_scaled_diagnostics"]["condition"])+". Las diferencias entre representaciones y los pisos cerca de cero deben considerarse antes de atribuir una dirección débil a la información epidemiológica.\n\n"+table(["Parámetro","Esquema","Paso real","Cambio columna h/2","Cambio columna 2h"],[[NAMES[j],sensitivity["difference_schemes"][j],number(sensitivity["actual_steps"][j]),number(sensitivity["half_step_column_relative_changes"][j]),number(sensitivity["double_step_column_relative_changes"][j])] for j in range(11)])+"\n\nDependencias de columnas seleccionadas:\n\n"+table(["Parámetro 1","Parámetro 2","Coseno"],[[NAMES[i],NAMES[j],number(sensitivity["column_cosines"][i][j])] for i,j in ((1,8),(2,9),(3,10),(5,6),(6,7),(0,4))])+"\n\nLos cosenos no son correlaciones de estimadores bajo un modelo de ruido validado. La dirección singular más débil es "+str(sensitivity["weakest_direction"])+" en el orden de theta. Parámetros próximos a cero respecto a 1e-6 de sus escalas de referencia: "+str(zero_names)+". La máscara de coordenadas activas de la seleccionada es "+str(selected["selected_record"].get("active_coordinate_mask"))+"; no hay cotas superiores de tasas.\n\nEn el instante inicial se observan productos PL*If0, PH*L0, PrC*H0 y beta_f*Im0 multiplicado por susceptibilidad efectiva; los datos disponibles son integrales anuales, no esas cantidades instantáneas. La dinámica puede separar parte de sus efectos, pero no se deduce identificabilidad de que 31 sea mayor que 11. Cf0 no aparece directamente en el flujo CC, y Vf0/Cf0 pueden compensar balance, demografía y transmisión. No se fija ninguna CI para mejorar el rango.\n\nRango numérico completo, convergencia o bajo J no demuestran identificabilidad estructural, unicidad global ni precisión práctica de los once parámetros. Las familias multiinicio, singularidades y trayectorias alternativas deben acompañar cualquier interpretación epidemiológica; no se construyen intervalos de confianza sin un modelo de error defendible.\n\n![Espectro y dependencias](RESULTS/identifiability.png)",
        "## 9. Validación numérica y preservación\n\nLa implementación pasó las pruebas focalizadas de transformación de todas las CI, dominio no negativo sin techos heredados, constancia de progresiones en fronteras, envenenamiento de las tasas históricas, mismo objeto p para derivadas/acumuladores, 31 residuos, transferencias y presupuesto. `constant_rate_verification.csv` confirma rango temporal cero para las cinco tasas de cada candidata.\n\nRepetición de la candidata: máxima diferencia normalizada="+number(checks["repeat_max_prediction_difference"])+". Con tolerancias estrictas a theta fijo, J="+number(checks["strict_fixed_J"])+"; cambio J="+number(checks["strict_fixed_J_difference"])+" y máximo cambio relativo de predicción="+number(checks["strict_fixed_max_relative_prediction_change"])+". Cada trayectoria de candidata se integró además con el procedimiento instrumentado original: máximo error de población="+number(max(r["max_balance_error"] for r in all_checks))+" y máximo error de balance de flujos="+number(max(r["max_flow_budget_error"] for r in all_checks))+".\n\nSe verifican finitud, no negatividad hasta 20*atol y conservación hasta 1e-9 en pasos internos y mallas; los pequeños redondeos se conservan, sin recorte o renormalización. Las verificaciones muestreadas no son una prueba continua de positividad. Se distingue fallo numérico de falta de convergencia y de incompatibilidad entre objetivos/hipótesis. Se mantuvieron "+str(checks["protected_files"])+" huellas de archivos anteriores iguales. No se modificaron MATLAB, Tr6, Tr8 ni otras formulaciones.",
        "## 10. Interpretación científica y límites\n\nEl resultado evalúa si liberar todas las CI y reemplazar las progresiones históricas por constantes mejora la explicación de los eventos SICAM bajo los demás supuestos conservados. Las CI estimadas son reconstrucciones condicionales, no observaciones. Una CI de frontera o una tasa grande debe reportarse, no eliminarse mediante una cota epidemiológica no justificada.\n\nLa vacunación sobre todo Sf, eficacia fija y equivalencia de genotipo/población/evento continúan siendo supuestos; permitir Vf0 libre no valida la traducción de cobertura por cohorte a una tasa poblacional. Liberar progresiones evita imponer los cocientes históricos de casos como riesgos desde stocks prevalentes, pero otras entradas mantienen su construcción original y no aparece validación independiente. La mortalidad de Cf y su tratamiento etario permanecen sin cambios.\n\nSi varios conjuntos de parámetros tienen J próximo y reconstrucciones diferentes, la información disponible no autoriza elegir uno como explicación única. Si faltara convergencia dentro del presupuesto, esa incertidumbre computacional debe distinguirse de no identificabilidad del modelo. La candidata puede conservarse como referencia exploratoria, con todas sus alternativas y condiciones de validez; no se continúa automáticamente con otras calibraciones ni se altera una estructura epidemiológica para reducir errores.",
        "## 11. Reproducción\n\nDesde la raíz, con el entorno activo y rutas nuevas:\n\n```powershell\npython -m hpv.models.tr4.constant_progression_calibration --source results/tr4_stage2_initial_conditions/diagnostic_20261105 --prior results/tr4_stage2_joint_least_squares/calibration_20261105 --output results/tr4_constant_progression_calibration/otra_ejecucion\npython examples/tr4_constant_progression_report.py --results results/tr4_constant_progression_calibration/otra_ejecucion --report docs/otro_informe_constantes.md\npython -m unittest discover -s tests -p test_tr4_constant_progression.py\npython -m unittest discover -s tests -p 'test_tr4*.py'\n```\n\n`configuration.json` guarda contrato, semillas y presupuesto; `candidate_*.json` y `multistart.json` distinguen convergencia y puntos de presupuesto; los CSV de evaluaciones conservan parámetros y chequeos; `annual_incidence.csv`, `metrics.json` y `temporal_changes.csv` contienen todas las candidatas; `physical_jacobian.csv`, `coordinate_jacobian.csv` e `identifiability.json` conservan el diagnóstico; `trajectories.csv`, `trajectory_envelopes.csv` y `parameter_family_ranges.csv` describen dispersión; `effective_parameters.csv` verifica tasas constantes. Se rechazan sobrescrituras.\n\n[Configuración](RESULTS/configuration.json). [Candidata y familias](RESULTS/selected_solution.json). [Comparación 2B.2](RESULTS/comparison_2B2.csv). [Módulo](../src/hpv/models/tr4/constant_progression_calibration.py). [Pruebas](../tests/test_tr4_constant_progression.py)."
    ]
    sections.insert(-4,"## Comparación por pares de soluciones convergidas\n\nAdemás de las bandas alrededor del mejor J, se comparan pares convergidos cuya diferencia relativa de J sea ≤1% entre sí. No necesariamente pertenecen al margen del 1% de la mejor candidata global explorada. Es otro contraste descriptivo, no una prueba estadística. `pairwise_solution_comparison.csv` conserva todos los pares y las diferencias de los ocho stocks en una malla común.\n\n"+table(["Candidata 1","Candidata 2","J 1","J 2","Diferencia J %","Máx |ΔVf|","Máx |ΔIf|","Máx |ΔL|","Máx |ΔH|","Máx |ΔCf|","Máx |ΔIm|"],[[r[0],r[1],number(r[3]),number(r[4]),number(r[5]),number(r[7]),number(r[8]),number(r[9]),number(r[10]),number(r[11]),number(r[13])] for r in close_pairs[:6]])+"\n\nUna gran diferencia de Vf o Im puede coexistir con diferencias menores de If/L/H; no se afirma que todas las trayectorias estén igualmente indeterminadas. Las diferencias de Cf también deben distinguirse de la precisión del flujo de entrada a CC. La ausencia de pares en esta tabla no demuestra identificabilidad: puede reflejar falta de convergencia o el presupuesto finito.")
    tangent_text+="Rango de máquina="+str(tangent["rank_machine"])+"; condición escalada="+number(tangent["condition"])+"; rangos con umbrales relativos="+str(tangent["ranks_relative"])+". Un rango numérico completo con condición elevada no demuestra identificabilidad práctica. El paso nominal es 0.001*max(|coordenada|, escala física de referencia); se contrasta con la mitad y el doble.\n\n"+table(["Coordenada","Esquema","Cambio h/2","Cambio 2h"],[[name,tangent["schemes"][j],number(tangent["half_step_column_relative_changes"][j]),number(tangent["double_step_column_relative_changes"][j])] for j,name in enumerate(tangent["names"])])
    sections.insert(8,tangent_text)
    if recovery_text:
        sections.append(recovery_text)
    sections.append("## Lectura de los resultados\n\nLa mejora debe evaluarse por indicador: ΔΣr²="+str({r[0]:r[7] for r in comparison})+". RMSE y MAE pueden empeorar aunque disminuya el error relativo cuadrático. Los sentidos interanuales coinciden en "+str(observed_changes)+"/27 frente a "+str(old_changes)+"/27. La selección de menor J tiene convergencia="+str(selected["converged"])+"; no se afirma un óptimo definitivo. Las diferencias entre candidatas convergidas y las direcciones débiles del Jacobiano no sustentan una estimación única y epidemiológicamente validada de los once parámetros. Las CI reconstruidas y la cobertura vacunal requieren contraste independiente antes de esa interpretación. No se ejecutan calibraciones adicionales.")
    validation=results/"validation_result.json"
    if validation.exists():
        data=json.loads(validation.read_text(encoding="utf-8"))
        sections.append("## Pruebas ejecutadas\n\nCódigo de salida unittest="+str(data["unittest_returncode"])+". [Registro completo](RESULTS/validation_tr4.txt). La generación de este informe no vuelve a ejecutar pruebas.")
    report.parent.mkdir(parents=True,exist_ok=True)
    prefix=os.path.relpath(results.resolve(),report.parent.resolve()).replace("\\","/")
    with report.open("x",encoding="utf-8") as stream:
        stream.write("\n\n".join(sections).replace("RESULTS/",prefix+"/")+"\n")
    print(f"Informe generado: {report}")


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results",required=True)
    parser.add_argument("--report",required=True)
    args=parser.parse_args()
    build(args.results,args.report)
