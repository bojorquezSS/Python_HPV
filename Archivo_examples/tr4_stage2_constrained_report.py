"""Informe reproducible de perfiles y límites exploratorios de Tr4 (2B.3)."""
from pathlib import Path
import json
import os
import numpy as np
from hpv.models.tr4.stage2_discrepancy_diagnostics import read_csv, write_json
from hpv.models.tr4.stage2_diagnostics import write_csv
from hpv.models.tr4.stage2_joint_least_squares import NAMES


# Da formato compacto a cifras manteniendo precisión completa en los artefactos numéricos.
def number(value):
    return "—" if value is None else f"{float(value):.7g}"


# Construye tablas Markdown de parámetros, convergencia y errores por indicador.
def table(header,rows):
    return "| "+" | ".join(header)+" |\n|"+"|".join(["---"]*len(header))+"|\n"+"\n".join("| "+" | ".join(map(str,row))+" |" for row in rows)


# Detecta candidatas de otro escenario que sean factibles y mejores en un dominio más amplio.
def audit_domains(config,chosen):
    specs={s["name"]:s for s in config["specifications"]}
    findings=[]
    for target in chosen:
        spec=specs[target["scenario"]]
        for candidate in chosen:
            theta=candidate["theta"]
            admissible=(theta[0]>=spec["lower_If0"]-1e-12 and theta[4]<=spec["beta_m_cap"]*(1+1e-12)
                        and (spec["fixed_If0"] is None or abs(theta[0]-spec["fixed_If0"])<=1e-12))
            if admissible and candidate["J"]<target["J"]-1e-4:
                findings.append({"target_domain":target["scenario"],"reported_J":target["J"],"known_feasible_candidate":candidate["scenario"],
                                 "known_feasible_J":candidate["J"],"candidate_converged":candidate["converged"],
                                 "candidate_If0":theta[0],"improvement_without_new_fitting":target["J"]-candidate["J"]})
    return {"material_J_tolerance":1e-4,"findings":findings,
            "interpretation":"Known feasible upper bounds, not reoptimized minima. Local or budget-limited branches can violate the ordering expected for global optima over nested domains."}


# Grafica perfiles y casos anuales, distinguiendo CC reconstruido del objetivo registrado.
def figures(results,config,chosen,metrics,annual):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    specs={s["name"]:s for s in config["specifications"]}
    outputs=["If0_profile.png","beta_caps.png","incidence_A.png","incidence_B.png","incidence_C.png"]
    if any((results/name).exists() for name in outputs):
        raise FileExistsError("Figure already exists")
    fig,axes=plt.subplots(1,2,figsize=(12,4.5),constrained_layout=True)
    for family,style,label in (("A_fixed_profile","o-","If0 fijo, cinco parámetros libres"),("A_lower_bound","s--","Cota inferior, seis parámetros libres")):
        points=[r for r in chosen if specs[r["scenario"]]["family"]==family]
        values=[specs[r["scenario"]]["fixed_If0"] if family=="A_fixed_profile" else specs[r["scenario"]]["lower_If0"] for r in points]
        axes[0].plot(values,[r["J"] for r in points],style,label=label)
        axes[1].plot(values,[r["theta"][4] for r in points],style,label=label)
    axes[0].axhline(config["reference_J"],color="black",linestyle=":",label="Referencia 2B.2")
    axes[0].set(xlabel="If0 fijo o límite inferior",ylabel="J",xscale="symlog",title="Perfil restringido: no es intervalo de confianza")
    axes[0].set_xscale("symlog",linthresh=1e-4)
    axes[1].set(xlabel="If0 fijo o límite inferior",ylabel="beta_m estimada (año⁻¹)",yscale="log",title="Compensación con transmisión masculina")
    axes[1].set_xscale("symlog",linthresh=1e-4)
    for ax in axes:
        ax.set_xlim(left=0)
        ax.grid(alpha=.2)
        ax.legend(fontsize=7)
    fig.savefig(results/outputs[0],dpi=180)
    plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,4.5),constrained_layout=True)
    labels=["reference_2B2","B_cap_1","B_cap_10","B_cap_100"]
    bottom=np.zeros(len(labels))
    for indicator in ("HPV_f","LSIL","HSIL","CC"):
        values=np.array([metrics[label]["indicators"][indicator]["SSE_relative"] if label in metrics else np.nan for label in labels])
        ax.bar(range(len(labels)),values,bottom=bottom,label=indicator)
        bottom+=values
    ax.set_xticks(range(len(labels)),["2B.2 libre","1 × anchor","10 × anchor","100 × anchor"])
    ax.set(ylabel="Contribuciones a J",title="Cotas de beta_m, If0 libre")
    ax.legend()
    ax.grid(alpha=.2,axis="y")
    fig.savefig(results/outputs[1],dpi=180)
    plt.close(fig)
    groups={"A":["A_fixed_03","A_fixed_08","A_fixed_10"],"B":["B_cap_1","B_cap_10","B_cap_100"],
            "C":["C_lower_0p001_cap_100","C_lower_0p021_cap_100","C_lower_0p021_cap_10"]}
    for family,scenarios in groups.items():
        fig,axes=plt.subplots(2,2,figsize=(12,8),constrained_layout=True)
        for ax,indicator in zip(axes.flat,("HPV_f","LSIL","HSIL","CC")):
            years=list(range(2017 if indicator=="CC" else 2016,2024))
            ax.plot(years,[float(annual[("reference_2B2",str(y),indicator)]["observed_or_reference_cases"]) for y in years],"ks-",label="SICAM registrado")
            if indicator=="CC":
                ax.plot(2016,float(annual[("reference_2B2","2016","CC")]["observed_or_reference_cases"]),"D",markerfacecolor="none",color="gray",label="CC 2016 reconstruido, excluido")
            for scenario in ["reference_2B2",*scenarios]:
                if (scenario,"2016",indicator) not in annual:
                    continue
                if scenario=="reference_2B2":
                    label="2B.2 libre"
                else:
                    spec=specs[scenario]
                    label=("If0="+number(spec["fixed_If0"]) if spec["fixed_If0"] is not None else "If0≥"+number(spec["lower_If0"]))
                    if spec["beta_m_multiplier"] is not None:
                        label+=", beta_m≤"+str(spec["beta_m_multiplier"])+"×anchor"
                converged=scenario=="reference_2B2" or next(r["converged"] for r in chosen if r["scenario"]==scenario)
                if not converged:
                    label+=" [no convergió]"
                ax.plot(range(2016,2024),[float(annual[(scenario,str(y),indicator)]["simulated_cases"]) for y in range(2016,2024)],"o-" if converged else "o--",label=label)
            ax.set(title=indicator,ylabel="Casos nuevos anuales equivalentes",yscale="symlog")
            ax.legend(fontsize=6)
            ax.grid(alpha=.2)
        fig.savefig(results/("incidence_"+family+".png"),dpi=180)
        plt.close(fig)


# Resume perfiles, estabilidad y compromisos sin convertir cotas exploratorias en evidencia clínica.
def build(results,report):
    results,report=Path(results),Path(report)
    if report.exists():
        raise FileExistsError(report)
    config=json.loads((results/"configuration.json").read_text(encoding="utf-8"))
    chosen=[r for r in json.loads((results/"selected_scenarios.json").read_text(encoding="utf-8")) if r["available"]]
    starts=json.loads((results/"multistart.json").read_text(encoding="utf-8"))
    metrics=json.loads((results/"metrics.json").read_text(encoding="utf-8"))
    stability=json.loads((results/"numerical_stability.json").read_text(encoding="utf-8"))
    refinements=json.loads((results/"tight_refinements.json").read_text(encoding="utf-8"))
    reproduction=json.loads((results/"reference_reproduction.json").read_text(encoding="utf-8"))
    annual={(r["scenario"],r["year"],r["indicator"]):r for r in read_csv(results/"annual_incidence.csv")}
    trends=read_csv(results/"temporal_changes.csv")
    specs={s["name"]:s for s in config["specifications"]}
    selected={r["scenario"]:r for r in chosen}
    domain_audit=audit_domains(config,chosen)
    write_json(results/"nested_domain_audit.json",domain_audit)
    figures(results,config,chosen,metrics,annual)
    indicator_rows,trend_rows=[],[]
    for scenario,value in metrics.items():
        for indicator,error in value["indicators"].items():
            indicator_rows.append([scenario,indicator,error["RMSE_cases"],error["MAE_cases"],error["SSE_relative"],error["max_absolute_relative_error"]*100])
            changes=[r for r in trends if r["scenario"]==scenario and r["indicator"]==indicator]
            trend_rows.append([scenario,indicator,sum(r["same_direction"]=="True" for r in changes),len(changes),
                               float(np.mean([abs(float(r["observed_change_percent"])-float(r["simulated_change_percent"])) for r in changes]))])
    write_csv(results/"indicator_metrics.csv",["scenario","indicator","RMSE_cases","MAE_cases","SSE_relative","max_absolute_relative_error_percent"],indicator_rows)
    write_csv(results/"trend_summary.csv",["scenario","indicator","correct_directions","total_directions","mean_absolute_change_difference_percentage_points"],trend_rows)
    write_csv(results/"numerical_stability.csv",["scenario","repeat_max_prediction_difference","tight_J","tight_delta_J","tight_max_relative_prediction_change"],
              [[r[k] for k in ("scenario","repeat_max_prediction_difference","tight_J","tight_delta_J","tight_max_relative_prediction_change")] for r in stability])
    similar=[r for r in chosen if r["J"]<=1.10*config["reference_J"]]
    eligible=[r for r in chosen if r["theta"][0]>=.001*(1-1e-6) and r["theta"][4]<=100*config["beta_m_anchor"]*(1+1e-6) and r["converged"]]
    compromise=min(eligible,key=lambda r:r["J"]) if eligible else None
    quantitative={"similar_error_definition":"J within 10% of 2B.2; descriptive threshold, not confidence interval or epidemiological validation",
                  "similar_scenarios":[r["scenario"] for r in similar],
                  "less_extreme_definition":"If0 >= 0.001 and beta_m <= 100*anchor2016; purely exploratory comparator",
                  "best_less_extreme_scenario":compromise["scenario"] if compromise else None,
                  "best_less_extreme_J_ratio":compromise["J"]/config["reference_J"] if compromise else None,
                  "all_scenarios_available":len(chosen)==len(specs),
                  "exhausted_starts":sum(r["budget_exhausted"] for r in starts),
                  "nonconverged_selected_scenarios":[r["scenario"] for r in chosen if not r["converged"]]}
    large_initials=[r for r in chosen if r["theta"][0]>max(config["profile_If0"])+1e-8]
    quantitative["If0_above_largest_examined_reference"]=[r["scenario"] for r in large_initials]
    write_json(results/"interpretation_summary.json",quantitative)
    # Describe de forma legible cada dominio y los parámetros resultantes, sin ocultar los límites activos.
    def scenario_table(family):
        rows=[]
        for r in chosen:
            spec=specs[r["scenario"]]
            if spec["family"]!=family:
                continue
            restriction="If0="+number(spec["fixed_If0"])+" fijo" if spec["fixed_If0"] is not None else "If0≥"+number(spec["lower_If0"])
            if spec["beta_m_multiplier"] is not None:
                restriction+=", beta_m≤"+str(spec["beta_m_multiplier"])+"×anchor"
            rows.append([r["scenario"],restriction,*[number(v) for v in r["theta"]],number(r["J"]),number(r["delta_J"]),r["converged"]])
        return table(["ID","Restricción",*NAMES,"J","ΔJ","Convergió"],rows)
    selected_metrics=[r for r in indicator_rows if r[0] in ("reference_2B2","A_fixed_03","A_fixed_08","A_fixed_10","B_cap_1","B_cap_10","B_cap_100","C_lower_0p001_cap_100","C_lower_0p021_cap_100","C_lower_0p021_cap_10")]
    stability_rows=[[r["scenario"],number(r["repeat_max_prediction_difference"]),number(r["tight_delta_J"]),number(r["tight_max_relative_prediction_change"])] for r in stability]
    profile_values=[r for r in chosen if specs[r["scenario"]]["family"]=="A_fixed_profile"]
    reference_points=[r for r in profile_values if specs[r["scenario"]]["fixed_If0"]>=.021]
    high_conflict=max(chosen,key=lambda r:r["J"]) if chosen else None
    case_name=compromise["scenario"] if compromise else "reference_2B2"
    case_metrics=metrics[case_name]
    compromise_text=("La menor J entre las candidatas convergidas con If0≥0.001 y beta_m≤100×anchor corresponde a **"+case_name+"**, J="+number(compromise["J"])+", incremento "+number(compromise["delta_J"])+" y razón "+number(compromise["J"]/config["reference_J"])+" respecto a 2B.2. Theta="+str(compromise["theta"])+". Este criterio de selección es descriptivo entre experimentos ya terminados; no modifica el objetivo ni constituye validación epidemiológica.") if compromise else "No se obtuvo una candidata convergida que satisfaga simultáneamente If0≥0.001 y beta_m≤100×anchor dentro del presupuesto."
    within_text="Sí aparece una candidata dentro de ese margen descriptivo con ambas condiciones." if compromise and compromise["J"]<=config["reference_J"]*1.1 else "No se encontró una candidata con ambas condiciones dentro del 10% de J libre; no es una prueba de imposibilidad global."
    sections=[
        "# Tr4 — Etapa 2B.3: análisis de calibración con restricciones\n\nFecha: 5 de noviembre de 2026. Se conserva el modelo, datos y objetivo de [2B.2](tr4_stage2_joint_least_squares.md). No se modifican ecuaciones, entradas, tasas históricas ni resultados anteriores. Todos los perfiles y multiplicadores son exploratorios; no se buscaron fuentes nuevas.",
        "## 1. Reproducción y diseño preespecificado\n\nLa solución 2B.2 se reprodujo antes de optimizar: J="+number(reproduction["J"])+"; diferencia máxima normalizada respecto a sus predicciones="+number(reproduction["max_archived_prediction_difference"])+". La ejecución se detiene si falla esta condición.\n\n"+table(["Parámetro","Referencia 2B.2"],[[name,number(config["reference_theta"][name])] for name in NAMES])+"\n\nSe conserva Tr4 de ocho estados, LSODA rtol=1e-9/atol=1e-12 y paso máximo 0.05 años, integración t=0..8, demografía `constant_population_differentiated`, calendario vacunal histórico y eficacia 0.93. Vf0/Cf0/Im0 permanecen fijos. PL_hist, PH, PrC y demás tasas se leen de los archivos congelados, sin recálculo. Solo PL recibe el factor local a_L. Se conserva interpolación histórica y cierre no vacunal en valores de 2023 durante [7,8].\n\nObjetivo **inalterado**: suma de los 31 residuos relativos cuadrados de HPV femenino/LSIL/HSIL 2016–2023 y CC 2017–2023. CC 2016 permanece como referencia reconstruida fuera del objetivo y de las métricas principales. No se incorpora incidencia masculina derivada. Cinco acumuladores anuales originales; las integrales femeninas se convierten a casos con el denominador SICAM de cada año. No hay penalizaciones ni cambios de pesos.\n\nLos 25 dominios se fijaron antes de observar resultados: 11 valores If0 fijos, cinco límites inferiores, tres cotas beta_m y seis combinaciones. El perfil fijo libera cinco parámetros; una cota inferior libera seis dentro del dominio restringido. No se confunden ambos problemas. If0 en 0.021–0.028 reutiliza referencias previamente documentadas, **no un intervalo mexicano de 2016 validado**. Los multiplicadores beta_m tampoco son intervalos clínicos.\n\nSe reutiliza la transformación de simplex de 2B.2 para respetar Sf0≥0, Nf=Nm=1 y los estados no negativos. Las cotas beta_m se aplican en las coordenadas log1p; If0 fijo se elimina del vector libre. Se conservan los techos numéricos exploratorios de 2B.2 para beta_f/beta_m/a_L cuando no se estrechan explícitamente. No se recortan ni renormalizan trayectorias.",
        "## 2. Presupuesto, inicios y convergencia\n\nDos inicios por escenario: (i) candidata 2B.2 adaptada al dominio y (ii) CI/betas centrales con a_L previo de 2B.1. Solo las semillas se adaptan: se fija/eleva If0 cuando lo exige el dominio y se limita la semilla beta_m al 95% del techo si lo supera. Esto no recorta estados simulados ni cambia límites durante el ajuste.\n\nPor inicio: `least_squares(method='trf',loss='linear')`, ftol=xtol=1e-7, gtol=1e-6, máximo 70 evaluaciones residuales, 520 simulaciones reales y 90 segundos. Presupuesto global principal: 900 segundos. Los pasos del Jacobiano cuentan como simulaciones aunque no figuren en nfev. Los límites de tiempo pueden interrumpir en puntos distintos según el equipo. Se selecciona la candidata admisible con menor J entre los dos inicios, sin declarar mínimo global.\n\nEscenarios terminados="+str(len(chosen))+"/"+str(len(specs))+"; inicios con presupuesto agotado="+str(quantitative["exhausted_starts"])+"; candidatas seleccionadas no convergidas="+str(quantitative["nonconverged_selected_scenarios"])+". Tiempo principal="+number(config["main_elapsed_seconds"])+" segundos. Los mensajes, evaluaciones, restricciones activas y ambas soluciones están en `multistart.json` y archivos por escenario; `evaluation_log.csv` conserva cada simulación y sus verificaciones.\n\nLa estabilidad de todos los escenarios se contrasta repitiendo la integración y usando rtol=1e-11/atol=1e-14 a parámetros fijos. Cuatro casos predefinidos reciben además un refinamiento corto (máximo 20 evaluaciones residuales, 150 simulaciones y 60 segundos por caso), desde la candidata original sin proyectar su semilla de nuevo al 95% del techo. No sustituyen silenciosamente las candidatas principales.",
        "## 3. Experimento A: If0 fijo y cotas inferiores\n\n### Perfil fijo\n\n"+scenario_table("A_fixed_profile")+"\n\nCada fila reoptimiza L0,H0,beta_f,beta_m,a_L manteniendo exactamente If0. La curva es un perfil numérico local multiinicio, no un intervalo de confianza ni una prueba de mínimo global. Se conserva el valor de J sin recortar diferencias negativas diminutas debidas a precisión numérica.\n\n### Límites inferiores\n\n"+scenario_table("A_lower_bound")+"\n\nEn estas filas If0 puede superar el mínimo impuesto; el indicador de actividad se guarda por separado. No se deduce la solución de una cota inferior únicamente mirando el perfil fijo. Dentro de If0 fijo 0.021–0.028, las J obtenidas abarcan "+number(min(r["J"] for r in reference_points))+" a "+number(max(r["J"] for r in reference_points))+", frente a "+number(config["reference_J"])+" libre. Si se activa el techo beta_m=1000, la conclusión también queda condicionada a ese límite puramente numérico, no a una cota epidemiológica.\n\n![Perfil If0 y compensación beta_m](RESULTS/If0_profile.png)\n\n![Incidencias del experimento A](RESULTS/incidence_A.png)",
        "## 4. Experimento B: beta_m acotada, If0 libre\n\nReferencia anchor2016 beta_m="+number(config["beta_m_anchor"])+" año⁻¹; cotas 1×,10×,100× = "+", ".join(number(config["beta_m_anchor"]*v) for v in (1,10,100))+". No se convierten en intervalos epidemiológicos validados.\n\n"+scenario_table("B_beta_cap")+"\n\nRestricciones activas:\n\n"+table(["Escenario","If0 en mínimo","beta_m en techo","Sf0","Otros en cero","Otros techos numéricos"],[[r["scenario"],r["active_constraints"]["If0_lower_active"],r["active_constraints"]["beta_m_cap_active"],number(r["active_constraints"]["Sf0"]),str(r["active_constraints"]["other_near_zero_parameters"]),str([k for k in ("beta_f_numerical_upper_active","a_L_numerical_upper_active") if r["active_constraints"][k]])] for r in chosen if specs[r["scenario"]]["family"]=="B_beta_cap"])+"\n\nActividad del techo beta_m: distancia ≤ max(1e-8,0.0001×techo); actividad del piso If0: distancia ≤ max(1e-8,0.0001×piso). Son tolerancias numéricas para etiquetar restricciones, no errores epidemiológicos.\n\n![Contribuciones al objetivo con beta_m limitada](RESULTS/beta_caps.png)\n\n![Incidencias del experimento B](RESULTS/incidence_B.png)",
        "## 5. Experimento C: restricciones simultáneas\n\nSe cruzan If0≥0.001 y If0≥0.021 con las tres cotas beta_m; las seis combinaciones se definieron antes de optimizar. No se amplía a toda una malla de pares para limitar el costo.\n\n"+scenario_table("C_combined")+"\n\n"+table(["Escenario","If0 en mínimo","beta_m en techo","Sf0","Convergió"],[[r["scenario"],r["active_constraints"]["If0_lower_active"],r["active_constraints"]["beta_m_cap_active"],number(r["active_constraints"]["Sf0"]),r["converged"]] for r in chosen if specs[r["scenario"]]["family"]=="C_combined"])+"\n\n![Incidencias del experimento C](RESULTS/incidence_C.png)",
        "## 6. Errores y tendencias por indicador\n\nSe guardan RMSE, MAE y Σr² para **cada escenario y cada indicador** en `indicator_metrics.csv` y `metrics.json`; los errores relativos de cada año están en `annual_incidence.csv`. Las cuatro contribuciones suman la misma J. El registro de CC 2016 no se cuenta como observación independiente.\n\nResumen de casos representativos:\n\n"+table(["Escenario","Indicador","RMSE casos","MAE casos","Σr²","Máximo |error relativo| %"],[[r[0],r[1],*[number(v) for v in r[2:]]] for r in selected_metrics])+"\n\nLa concordancia de tendencias se calcula con el mismo conjunto de observaciones: siete cambios para HPV/LSIL/HSIL y seis para CC. Coincidir en signo no implica reproducir amplitud. Los cambios de casos y porcentuales están en `temporal_changes.csv`; el resumen completo por escenario se conserva en `trend_summary.csv`. No entran al objetivo de mínimos cuadrados.\n\n"+table(["Escenario","HPV sentido correcto","LSIL","HSIL","CC"],[[scenario,*[str(next(r[2] for r in trend_rows if r[0]==scenario and r[1]==indicator))+"/"+str(next(r[3] for r in trend_rows if r[0]==scenario and r[1]==indicator)) for indicator in ("HPV_f","LSIL","HSIL","CC")]] for scenario in ["reference_2B2",*[r["scenario"] for r in chosen]]]),
        "## 7. Estabilidad numérica y preservación\n\n"+table(["Escenario","Máxima diferencia al repetir","J estricto−J principal","Máximo cambio relativo de predicción"],stability_rows)+"\n\nRefinamientos cortos predefinidos:\n\n"+table(["Escenario","J estricto refinado","Cambio J respecto al principal","Convergió","Agotó presupuesto","Simulaciones"],[[r["scenario"],number(r["J"]),number(r["delta_J_from_main"]),r["success"],r["budget_exhausted"],r["actual_simulations"]] for r in refinements])+"\n\nCada evaluación verifica finitud, no negatividad dentro de 20×atol y conservación poblacional hasta 1e-9, usando los pasos internos y la malla del integrador validado. Los acumuladores no se recortan y las trayectorias no se renormalizan. Todas las integraciones completas llegan a t=8. Un fallo numérico interrumpe en lugar de producir una penalización artificial. Las verificaciones muestreadas no constituyen una prueba continua de positividad.\n\nSe conservan las huellas SHA-256 de los antecedentes, incluidas las cuatro etapas previas, código científico, MATLAB y resultados originales. Los tres archivos nuevos de 2B.3 se verifican separadamente. Los datos y ecuaciones no se modificaron. Los límites activos numéricos, la convergencia local o la reproducibilidad no convierten un conjunto en epidemiológicamente validado.",
        "## 8. Compromisos científicos y configuración recomendada\n\nPara describir «error similar» se utiliza un margen explícito J≤1.10×J_2B2. Este 10% es **solo un comparador descriptivo**, no un intervalo de confianza, criterio de equivalencia estadística o validación epidemiológica. Casos en ese margen: "+str([r["scenario"] for r in similar])+".\n\n"+compromise_text+" "+within_text+"\n\nLa condición If0≥0.001 evita el límite cero en esta comparación pero es exploratoria y queda muy por debajo de 0.021–0.028. Un beta_m≤100×anchor es menor que el estimado libre, pero sigue sin tener validación externa. «Menos extremo» se refiere exclusivamente a la comparación numérica con 2B.2.\n\nEl mayor J de los escenarios ensayados se obtiene en "+str(high_conflict["scenario"] if high_conflict else None)+" (J="+number(high_conflict["J"] if high_conflict else None)+"). El deterioro debe interpretarse por indicador y frente a las restricciones activas, no solo por su suma. Restringir If0 y beta_m puede trasladar la compensación hacia a_L, L0, H0 o beta_f: la tabla conserva los seis valores para no presentar una restricción aislada como solución clínica.\n\nLa referencia de 2B.2 ya presentaba déficit de HPV/LSIL en 2017–2019 y ausencia de caída simulada en 2020. Si una restricción empeora magnitudes o cambia signos de tendencia, eso debe distinguirse de eliminar valores incómodos de parámetros. Perfiles y límites evalúan la configuración actual (transmisión constante, cobertura aplicada a todo Sf, tasas históricas y operador de observación); no demuestran que las ecuaciones sean erróneas ni autorizan modificarlas.\n\nRecomiendo estudiar a continuación la configuración indicada como compromiso, conservando también la solución libre como referencia y revisando sus residuos temporales y las correspondencias epidemiológicas pendientes. No recomiendo imponerla como calibración definitiva solo por ser menos extrema. Si no hay error similar con ambas restricciones, se debe resolver explícitamente ese conflicto de configuración antes de atribuir validez a las referencias. Esta entrega no ejecuta otra calibración ni modifica Tr6/Tr8.",
        "## 9. Comparación anual de la candidata de compromiso\n\nCandidata mostrada: "+case_name+". Las observaciones son incidencias/eventos anuales; no se comparan con stocks poblacionales. El CSV incluye todos los experimentos, no solo esta selección.\n\n"+table(["Indicador","Año","SICAM/referencia","Simulado 2B.2","Simulado restringido","Error restringido %"],[[indicator,str(year),number(annual[(case_name,str(year),indicator)]["observed_or_reference_cases"]),number(annual[("reference_2B2",str(year),indicator)]["simulated_cases"]),number(annual[(case_name,str(year),indicator)]["simulated_cases"]),number(annual[(case_name,str(year),indicator)]["relative_error_percent"])] for indicator in ("HPV_f","LSIL","HSIL","CC") for year in range(2016,2024)])+"\n\nCC 2016 se muestra únicamente como referencia reconstruida y no contribuye a J, RMSE/MAE principales ni tendencias de CC.",
        "## 10. Reproducción y artefactos\n\nDesde la raíz y con el entorno del proyecto activo; elegir rutas nuevas:\n\n```powershell\npython -m hpv.models.tr4.stage2_constrained_calibration --source results/tr4_stage2_initial_conditions/diagnostic_20261105 --prior results/tr4_stage2_joint_least_squares/calibration_20261105 --output results/tr4_stage2_constrained_calibration/otra_ejecucion\npython examples/tr4_stage2_constrained_report.py --results results/tr4_stage2_constrained_calibration/otra_ejecucion --report docs/otro_informe_restringido.md\npython -m unittest discover -s tests -p test_tr4_stage2_constrained.py\npython -m unittest discover -s tests -p 'test_tr4*.py'\n```\n\n`configuration.json` guarda los 25 dominios y presupuesto; `reference_reproduction.json` registra la reproducción; `scenario_summary.csv`, `selected_scenarios.json`, `multistart.json` y cada archivo de escenario guardan parámetros, convergencia y límites; `evaluation_log.csv` conserva simulaciones; `annual_incidence.csv`, `indicator_metrics.csv` y `metrics.json` guardan errores; `temporal_changes.csv` y `trend_summary.csv` guardan tendencias; `numerical_stability.json/csv`, `tight_refinements.json` y `preservation_manifest.json` guardan verificaciones. `interpretation_summary.json` conserva el criterio descriptivo de comparación. Se rechazan sobrescrituras.\n\n[Configuración](RESULTS/configuration.json). [Resumen de escenarios](RESULTS/scenario_summary.csv). [Implementación](../src/hpv/models/tr4/stage2_constrained_calibration.py). [Pruebas focalizadas](../tests/test_tr4_stage2_constrained.py)."
    ]
    sections.insert(-2,"## 8.1. Compensaciones extremas y siguiente configuración\n\nUna cota inferior positiva de If0 no lo confina al intervalo de referencia 0.021–0.028. Se obtuvieron puntos con If0 mayor que la mayor referencia examinada en "+str([r["scenario"] for r in large_initials])+".\n\n"+table(["Escenario","If0","beta_m","a_L","J","Convergió"],[[r["scenario"],number(r["theta"][0]),number(r["theta"][4]),number(r["theta"][5]),number(r["J"]),r["converged"]] for r in large_initials])+"\n\nEstos resultados no son soluciones de parámetros menos extremos: desplazan la compensación a un If0 cercano a 0.97 y a_L cercano a 0.00147. Satisfacen el dominio matemático, pero quedan muy alejados de las referencias examinadas y agotan el presupuesto. Tampoco una trayectoria estable a parámetros fijos significa que el optimizador haya convergido. Los refinamientos de los casos beta_m≤10×anchor siguen agotando sus 20 evaluaciones y desplazan If0 todavía hacia el extremo del simplex. No se siguió optimizando ni se ocultaron esos puntos.\n\nEl caso convergido de compromiso debe conservarse solo como comparador del costo de evitar simultáneamente If0≈0 y beta_m muy grande; una mejor apariencia de sus parámetros no compensa automáticamente el aumento de errores ni un H0 próximo a cero. Para una siguiente exploración controlada recomiendo confinar If0 al intervalo **exploratorio** 0.021–0.028, usando por ejemplo valores fijos 0.021 y 0.024 junto con beta_m≤100×anchor, y compararlos con ese compromiso y la referencia libre. Esto impediría el escape a If0≈0.97 y mediría explícitamente el conflicto pendiente; no se predice que mejore el ajuste ni se presentan esas cotas como epidemiológicamente validadas. Esa nueva exploración **no se ejecutó** en esta etapa. Antes de interpretar sus resultados como estimación epidemiológica seguirá siendo necesario resolver correspondencia de stocks/eventos, población y alcance vacunal.")
    sections.insert(-2,"## 8.2. Auditoría de dominios anidados\n\nPara mínimos globales, estrechar un dominio no puede disminuir J. Se compararon las candidatas ya calculadas para identificar puntos factibles de otro escenario que mejoran el valor local reportado, sin volver a optimizar ni cambiar el objetivo.\n\n"+table(["Dominio destino","J local reportado","Candidata factible conocida","J de esa candidata","Convergió esa candidata","If0 de esa candidata"],[[r["target_domain"],number(r["reported_J"]),r["known_feasible_candidate"],number(r["known_feasible_J"]),r["candidate_converged"],number(r["candidate_If0"])] for r in domain_audit["findings"]])+"\n\nLa rama con If0≈0.97 de C_lower_0p021_cap_100 es factible también para C_lower_0p001_cap_100 y tiene J menor, aunque no convergió. Por tanto, el valor 10.50175 de la rama convergida de este último caso no puede presentarse como su mínimo global ni como costo inevitable de esa restricción. La candidata transferible es solo una cota superior factible; conserva el problema de If0 extremo y la falta de convergencia. No se sustituyen los resultados de los dos inicios ni se ejecutan búsquedas adicionales. `nested_domain_audit.json` conserva esta comprobación. Las curvas B_cap_10, C_lower_0p021_cap_10 y C_lower_0p021_cap_100 de las figuras corresponden a puntos no convergidos de presupuesto, no a óptimos certificados.")
    validation=results/"validation_result.json"
    if validation.exists():
        data=json.loads(validation.read_text(encoding="utf-8"))
        sections.append("## Validación de pruebas\n\nCódigo de salida unittest="+str(data["unittest_returncode"])+". [Registro completo](RESULTS/validation_tr4.txt). Generar el informe no vuelve a ejecutar pruebas.")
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
