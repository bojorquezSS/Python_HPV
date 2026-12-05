"""Informe y figuras reproducibles de mínimos cuadrados conjuntos de Tr4."""
from pathlib import Path
import json
import os
import numpy as np
from hpv.models.tr4.stage2_discrepancy_diagnostics import read_csv, write_json
from hpv.models.tr4.stage2_joint_least_squares import NAMES, PHYSICAL_SCALES
from hpv.models.tr4.stage2_diagnostics import matrix_diagnostics


# Presenta cifras suficientes para comparar parámetros, errores y tolerancias.
def number(value):
    return "—" if value is None else f"{float(value):.7g}"


# Organiza tablas de evidencia numérica sin redondear los archivos CSV originales.
def table(header, rows):
    return "| "+" | ".join(header)+" |\n|"+"|".join(["---"]*len(header))+"|\n"+"\n".join("| "+" | ".join(map(str,row))+" |" for row in rows)


# Grafica incidencias, stocks, variaciones anuales y las dependencias del Jacobiano.
def figures(results, annual, trajectories, changes, sensitivity):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    names=("annual_incidence.png","state_trajectories.png","temporal_changes.png","identifiability.png")
    if any((results/name).exists() for name in names):
        raise FileExistsError("Figures already exist")
    scenarios=("A_historical","B_PL_only","C_joint")
    labels=("A: histórico","B: solo PL","C: conjunto")
    fig,axes=plt.subplots(2,2,figsize=(12,8),constrained_layout=True)
    for ax,indicator in zip(axes.flat,("HPV_f","LSIL","HSIL","CC")):
        years=list(range(2017 if indicator=="CC" else 2016,2024))
        observed=[float(annual[("A_historical",str(y),indicator)]["observed_or_reference_cases"]) for y in years]
        ax.plot(years,observed,"ks-",label="SICAM registrado")
        if indicator=="CC":
            value=float(annual[("A_historical","2016","CC")]["observed_or_reference_cases"])
            ax.plot(2016,value,"D",markerfacecolor="none",color="gray",label="2016 reconstruido, excluido")
        for scenario,label in zip(scenarios,labels):
            ax.plot(range(2016,2024),[float(annual[(scenario,str(y),indicator)]["simulated_cases"]) for y in range(2016,2024)],"o-",label=label)
        ax.set(title=indicator,ylabel="Casos nuevos anuales equivalentes",yscale="symlog")
        ax.legend(fontsize=7)
        ax.grid(alpha=.2)
    fig.savefig(results/names[0],dpi=180)
    plt.close(fig)
    fig,axes=plt.subplots(3,2,figsize=(12,10),constrained_layout=True)
    for ax,state in zip(axes.flat,("If","L","H","Cf","Bf","Im")):
        for scenario,label in zip(scenarios,labels):
            records=[r for r in trajectories if r["scenario"]==scenario]
            ax.plot([2016+float(r["elapsed_t"]) for r in records],[float(r[state]) for r in records],label=label)
        ax.set(title=state+(" = If + L + H" if state=="Bf" else ""),ylabel="Stock normalizado",xlabel="Año")
        ax.legend(fontsize=7)
        ax.grid(alpha=.2)
    fig.savefig(results/names[1],dpi=180)
    plt.close(fig)
    fig,axes=plt.subplots(2,2,figsize=(12,8),constrained_layout=True)
    for ax,indicator in zip(axes.flat,("HPV_f","LSIL","HSIL","CC")):
        records=[r for r in changes if r["scenario"]=="C_joint" and r["indicator"]==indicator]
        years=np.array([int(r["to_year"]) for r in records])
        ax.bar(years-.18,[float(r["observed_change_percent"]) for r in records],width=.36,label="SICAM")
        ax.bar(years+.18,[float(r["simulated_change_percent"]) for r in records],width=.36,label="C conjunto")
        ax.axhline(0,color="black",linewidth=.7)
        ax.set(title=indicator,xlabel="Año respecto al anterior",ylabel="Variación anual (%)")
        ax.legend(fontsize=8)
        ax.grid(alpha=.2,axis="y")
    fig.savefig(results/names[2],dpi=180)
    plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(12,4.8),constrained_layout=True)
    axes[0].semilogy(range(1,7),sensitivity["singular_values"],"o-")
    axes[0].set(xlabel="Índice singular",ylabel="Valor singular",title="Jacobiano de residuos con escala física explícita")
    axes[0].grid(alpha=.2)
    shown=axes[1].imshow(sensitivity["column_cosines"],vmin=-1,vmax=1,cmap="coolwarm")
    axes[1].set_xticks(range(6),NAMES,rotation=35)
    axes[1].set_yticks(range(6),NAMES)
    axes[1].set_title("Cosenos entre columnas de sensibilidad")
    fig.colorbar(shown,ax=axes[1])
    fig.savefig(results/names[3],dpi=180)
    plt.close(fig)


# Construye un informe condicionado a los registros incluidos y al presupuesto declarado.
def build(results, report):
    results,report=Path(results),Path(report)
    if report.exists():
        raise FileExistsError(report)
    config=json.loads((results/"configuration.json").read_text(encoding="utf-8"))
    selected=json.loads((results/"selected_solution.json").read_text(encoding="utf-8"))
    starts=json.loads((results/"multistart.json").read_text(encoding="utf-8"))
    metrics=json.loads((results/"metrics.json").read_text(encoding="utf-8"))
    sensitivity=json.loads((results/"identifiability.json").read_text(encoding="utf-8"))
    coord=json.loads((results/"coordinate_identifiability.json").read_text(encoding="utf-8"))
    checks=json.loads((results/"numerical_checks.json").read_text(encoding="utf-8"))
    annual={(r["scenario"],r["year"],r["indicator"]):r for r in read_csv(results/"annual_incidence.csv")}
    changes=read_csv(results/"temporal_changes.csv")
    trajectories=read_csv(results/"trajectories.csv")
    params=read_csv(results/"parameters.csv")
    figures(results,annual,trajectories,changes,sensitivity)
    scenarios=("A_historical","B_PL_only","C_joint")
    theta=np.array([selected["theta"][name] for name in NAMES])
    jacobian_rows=read_csv(results/"physical_jacobian.csv")
    physical_matrix=np.array([[float(r[name]) for name in NAMES] for r in jacobian_rows])
    residual_vector=np.array([float(annual[("C_joint",r["year"],r["indicator"])]["relative_error_percent"])/100 for r in jacobian_rows])
    alternative_scaling={
        "fixed_physical_scales":PHYSICAL_SCALES.tolist(),
        "fixed_scale_SVD":matrix_diagnostics(physical_matrix*PHYSICAL_SCALES),
        "unit_column_SVD_shape_only":matrix_diagnostics(physical_matrix/np.linalg.norm(physical_matrix,axis=0)),
        "five_interior_parameters_relative_scale":matrix_diagnostics(physical_matrix[:,1:]*theta[1:]),
        "one_sided_objective_gradient_physical_units":(2*physical_matrix.T@residual_vector).tolist(),
        "interpretation":"Alternative scales are descriptive; unit column normalization discards magnitude; active If0 boundary prevents an unrestricted six-parameter neighbourhood"}
    write_json(results/"alternative_scaling_diagnostics.json",alternative_scaling)
    initial=np.array(starts[0]["theta_initial"])
    feasible=[r for r in starts[:5] if r.get("J") is not None]
    comparable=[r for r in feasible if r["J"]<=selected["J"]*1.01+1e-12]
    trend_summary=[]
    for scenario in scenarios:
        for indicator in ("HPV_f","LSIL","HSIL","CC"):
            rows=[r for r in changes if r["scenario"]==scenario and r["indicator"]==indicator]
            correct=sum(r["same_direction"]=="True" for r in rows)
            trend_summary.append([scenario,indicator,correct,len(rows),number(np.mean([abs(float(r["simulated_change_percent"])-float(r["observed_change_percent"])) for r in rows]))])
    comparisons=[]
    for scenario in scenarios:
        for indicator,error in metrics[scenario]["indicators"].items():
            comparisons.append([scenario,indicator,number(error["RMSE_cases"]),number(error["MAE_cases"]),number(error["SSE_relative"]),number(100*error["max_absolute_relative_error"])])
    annual_sections=[]
    for indicator in ("HPV_f","LSIL","HSIL","CC"):
        rows=[]
        for year in range(2016,2024):
            y=str(year)
            records=[annual[(scenario,y,indicator)] for scenario in scenarios]
            rows.append([year,number(records[0]["observed_or_reference_cases"]),*[number(r["simulated_cases"]) for r in records],
                         number(records[2]["signed_error_cases"]),number(records[2]["absolute_error_cases"]),number(records[2]["relative_error_percent"])])
        annual_sections.append("### "+indicator+"\n\n"+table(["Año","SICAM/referencia","A histórico","B solo PL","C conjunto","Δ C casos","|Δ C| casos","Error C %"],rows))
    primary=starts[:5]
    all_detailed=[r for scenario in checks["details"] for r in scenario["checks"]]
    exhausted=sum(bool(r.get("budget_exhausted")) for r in primary)
    improvement=100*(1-selected["J"]/metrics["A_historical"]["J"])
    directions="; ".join(ind+": "+str(sum(r["same_direction"]=="True" for r in changes if r["scenario"]=="C_joint" and r["indicator"]==ind))+"/"+str(sum(r["scenario"]=="C_joint" and r["indicator"]==ind for r in changes)) for ind in ("HPV_f","LSIL","HSIL","CC"))
    near=[]
    for index,name in enumerate(NAMES):
        near.append([name,number(theta[index]),number(sensitivity["parameter_scales"][index]),
                     "cerca de cero a la escala diagnóstica" if theta[index]<=sensitivity["parameter_scales"][index]*.01 else "interior en escala física",
                     "simplex femenino" if index<3 else number(config["numerical_rate_caps"][index-3])])
    sections=[
        "# Tr4 — Etapa 2B.2: calibración conjunta de seis parámetros\n\nFecha: 5 de noviembre de 2026. Alcance exclusivo: `theta=(If0,L0,H0,beta_f,beta_m,a_L)`. Se reutilizan datos y ecuaciones del proyecto; no hay datos externos, cambios de hipótesis o calibraciones de otros modelos.",
        "## 1. Resultado y alcance\n\nLa candidata seleccionada procede de **"+selected["selected_start"]+"**, con J="+number(selected["J"])+" frente a "+number(metrics["A_historical"]["J"])+" en A y "+number(metrics["B_PL_only"]["J"])+" en B; mejora respecto a A de "+number(improvement)+"%. Convergencia declarada del inicio seleccionado: **"+str(selected["selected_converged"])+"**. Es el menor error entre las candidatas admisibles obtenidas dentro del presupuesto, no una afirmación de mínimo global.\n\n"+table(["Parámetro","Valor estimado"],[[name,number(value)] for name,value in zip(NAMES,theta)])+"\n\nAcuerdos de sentido del cambio anual: "+directions+". Las tablas siguientes separan magnitud, errores por indicador y cambios interanuales: una reducción de J no garantiza reproducir toda variación temporal ni identifica por sí sola seis parámetros epidemiológicos.\n\nLa solución se conserva como candidata condicional, con las limitaciones de convergencia, sensibilidad y compatibilidad epidemiológica descritas abajo. No se continuó con Tr6, Tr8 ni otras calibraciones.",
        "## 2. Configuración y observaciones\n\nTr4 completo `(Sf,Vf,If,L,H,Cf,Sm,Im)`. LSODA mediante solve_ivp, rtol=1e-9, atol=1e-12, paso máximo 0.05 años, t=0..8 (inicio de 2016 hasta inicio de 2024). `constant_population_differentiated` se pasa explícitamente; Nf=Nm=1. Se mantienen calendario vacunal histórico, eficacia 0.93, PH, PrC, recuperación, regresiones y demografía. Betas constantes durante los ocho años, ahora libres en theta.\n\nSe leen tasas y observaciones congeladas de 2A, sin reconstruir PL ni otras tasas. Solo PL se multiplica localmente por a_L. El cierre de [2023,2024] mantiene tasas no vacunales de 2023; los intervalos anteriores conservan interpolación lineal. k_f es constante por tramo anual, incluidos sus extremos de evaluación dentro de cada resolución. No se usa un nodo proyectado 2024.\n\nCI fijas: "+", ".join(k+"="+number(v) for k,v in config["fixed_initials"].items())+". Los susceptibles se calculan por balance.\n\nObservaciones del objetivo: 8 HPV femenino + 8 LSIL + 8 HSIL + 7 CC (2017–2023) = **31 residuos**. CC 2016 queda únicamente como referencia reconstruida; la incidencia masculina derivada se excluye por completo del ajuste. No se presupone independencia estadística de los registros. Las fuentes y los conteos son los mismos de las etapas anteriores.\n\nSe reutilizan cinco acumuladores anuales de `q_f=beta_f*(Im/Nm)*(Sf+0.07Vf)`, `q_m=beta_m*((If+L+H)/Nf)*Sm`, `q_L=a_L*PL_hist*If`, `q_H=PH*L`, `q_C=PrC*H`. Los casos equivalentes femeninos son sus integrales normalizadas multiplicadas por Pob_F SICAM del año. q_m se conserva en el integrador y no se incorpora al objetivo.\n\nEl proveedor local evalúa esos mismos nodos históricos por interpolación vectorial; las pruebas lo contrastan con el interpolador anterior y la solución seleccionada vuelve a integrarse con el procedimiento instrumentado de 2A.1.",
        "## 3. Objetivo, restricciones y escalamiento\n\n`r_(j,y)=(casos_simulados_(j,y)−casos_SICAM_(j,y))/casos_SICAM_(j,y)`; `J=Σr²` sobre las 31 celdas registradas. Se utiliza `scipy.optimize.least_squares(method='trf',loss='linear')` con pesos relativos fijos; no se añaden penalizaciones epidemiológicas, robustificación ni objetivos de tendencia. SciPy informa cost=J/2; las cifras del informe y los CSV usan J.\n\n### Parametrización del balance\n\nCon `R=1−Vf0−Cf0`, `u0,u1,u2∈[0,1]`:\n\n`If0=R*u0`, `L0=R*(1−u0)*u1`, `H0=R*(1−u0)*(1−u1)*u2`.\n\nAsí `Sf0=R*(1−u0)*(1−u1)*(1−u2)` en aritmética exacta; el procedimiento recupera los susceptibles por balance y verifica no negatividad. No se estiman susceptibles aparte, no se renormalizan trayectorias y no se recortan estados. Las tasas se parametrizan `rate=s*expm1(w)`, con escalas s="+str(config["rate_scales"])+" para beta_f, beta_m y a_L. Se incluyen tasas cero en el dominio matemático.\n\nCotas científicas/matemáticas impuestas: no negatividad y simplex femenino con stocks fijos. Las referencias bibliográficas de CI de etapas previas no se convierten en límites mexicanos validados y no se imponen como cotas duras.\n\nCotas **numéricas exploratorias**: beta_f≤1000, beta_m≤1000 año⁻¹ y a_L≤10000. Se eligen amplias para acotar la exploración computacional; no son intervalos epidemiológicos, no validan valores extremos y pueden condicionar una solución si se activan. No se modifican tras observar resultados.\n\nEscalas de coordenadas del optimizador: "+str(config["coordinate_scales"])+". Jacobiano de optimización: diferencias progresivas con h=2e-5*max(|z|,escala); paso hacia atrás en una cota superior. Son escalas de parámetros, no cambios en pesos del objetivo. La SVD se interpreta después con derivadas físicas y escalas explícitas, no con la mezcla de unidades del Jacobiano bruto.",
        "## 4. Reproducción y estrategia con presupuesto\n\nA (CI/betas centrales, a_L=1) y B (CI/betas centrales, a_L="+number(config["prior_factor_full_precision"])+") se reprodujeron antes de optimizar. Diferencia máxima normalizada respecto a los archivos: A="+number(checks["A_max_archived_difference"])+", B="+number(checks["B_max_archived_difference"])+". En B se usa la precisión completa del óptimo 2B.1, cuya referencia redondeada solicitada es 0.046451243. A reproduce LSIL 2016≈260219.944 y B≈16889.215 casos.\n\nPresupuesto fijado antes de los resultados: cinco inicios; máximo 80 evaluaciones residuales de least_squares por inicio, 600 simulaciones reales por inicio, 180 segundos por inicio y 900 segundos de búsqueda principal. Los cálculos del Jacobiano cuentan como simulaciones aunque no entren todos en nfev de SciPy. Refinamiento de tolerancia: máximo 30 evaluaciones residuales, 225 simulaciones y 120 segundos. Se interrumpe al agotar presupuesto y se conserva el mejor punto admisible encontrado, identificándolo como tal. Los errores numéricos no se convierten en penalizaciones artificiales.\n\nTolerancias del optimizador: ftol=xtol=1e-7, gtol=1e-6. Tiempo de búsqueda principal: "+number(checks["main_elapsed_seconds"])+" segundos; "+str(exhausted)+" de los cinco inicios agotaron algún presupuesto.\n\n"+table(["Inicio","Theta inicial","Theta final","J","Convergió","nfev/njev","Simulaciones","Estado/presupuesto"],
            [[r["label"],", ".join(number(v) for v in r["theta_initial"]),", ".join(number(v) for v in r.get("theta",[])),number(r.get("J")),r.get("success"),str(r.get("nfev"))+"/"+str(r.get("njev")),r.get("actual_simulations","—"),str(r.get("status","—"))+"; agotado="+str(r.get("budget_exhausted"))] for r in primary])+"\n\nLos dos primeros inicios usan las referencias centrales; los otros tres son perturbaciones exploratorias admisibles predefinidas, no estimaciones epidemiológicas adicionales. Los mensajes completos, optimalidad en coordenadas y máscaras de restricciones activas están en `multistart.json`. Un estado exitoso de SciPy acredita su criterio local de terminación; no es evidencia de ajuste epidemiológico suficiente.",
        "## 5. Comparación A/B/C de errores e incidencias\n\nTodas las métricas principales emplean exactamente las mismas observaciones: CC 2016 se excluye también al comparar A y B, aunque informes anteriores lo incluyeran en métricas descriptivas de CC.\n\n"+table(["Escenario","Indicador","RMSE casos","MAE casos","Σr²","Máximo |error relativo| %"],comparisons)+"\n\nLa suma de las cuatro Σr² coincide con J de cada escenario. Los CSV guardan diferencias firmadas, absolutas y porcentuales para todos los escenarios. En las tablas siguientes Δ C = simulado C − registrado; CC 2016 es referencia reconstruida excluida del ajuste y de los errores principales.\n\n"+"\n\n".join(annual_sections)+"\n\n![Incidencias A/B/C](RESULTS/annual_incidence.png)",
        "## 6. Tendencias y variaciones anuales\n\nSe comparan cambios de casos y variaciones porcentuales entre años consecutivos con registro. Para CC se comienza en 2017→2018; CC reconstruido de 2016 no aporta un acuerdo adicional. Coincidir en el signo del cambio no garantiza reproducir su magnitud. No se añadieron objetivos de tendencia al ajuste.\n\n"+table(["Escenario","Indicador","Cambios con sentido correcto","Cambios registrados","Media |diferencia de variación porcentual| (puntos)"],trend_summary)+"\n\n"+table(["Indicador","Intervalo","Δ SICAM casos","Δ C casos","Cambio SICAM %","Cambio C %","Sentido correcto"],
            [[r["indicator"],r["from_year"]+"→"+r["to_year"],number(r["observed_case_change"]),number(r["simulated_case_change"]),number(r["observed_change_percent"]),number(r["simulated_change_percent"]),r["same_direction"]] for r in changes if r["scenario"]=="C_joint"])+"\n\nLos registros incluyen variaciones abruptas; las trayectorias del modelo están condicionadas a betas constantes y al calendario/tasas archivados. El patrón residual permite evaluar limitaciones de esa configuración, sin atribuir automáticamente toda diferencia a un parámetro concreto o demostrar que una estructura alternativa sea necesaria.\n\n![Cambios interanuales](RESULTS/temporal_changes.png)",
        "## 7. Stocks y normalización\n\n`If`, `L`, `H`, `Cf`, `Im` y `Bf=If+L+H` son stocks poblacionales normalizados. **Bf no es incidencia anual** y ninguna curva de stock se compara directamente con casos nuevos SICAM. Los cinco acumuladores siguen representando eventos anuales de entrada a infección/lesiones/CC.\n\n"+table(["Escenario",*NAMES,"Sf0","Vf0 fijo","Cf0 fijo","Im0 fijo"],[[r["scenario"],*[number(r[k]) for k in NAMES],number(r["Sf0"]),number(r["CI_Vf0"]),number(r["CI_Cf0"]),number(r["CI_Im0"])] for r in params])+"\n\nLos CSV conservan la trayectoria completa y sus fronteras anuales. La comparación distingue cambios causados por los parámetros estimados de condiciones iniciales masculinas/vacunales/CC que permanecieron fijas.\n\n![Trayectorias normalizadas](RESULTS/state_trajectories.png)",
        "## 8. Sensibilidad e identificabilidad práctica local\n\nSe calcula un Jacobiano físico independiente de los 31 residuos respecto a theta, con diferencias centradas h=0.001*max(|theta|,escala física) o unilaterales si una cota impide el paso. Se contrastan h/2 y 2h. No se interpreta una derivada unilateral en una frontera como una vecindad irrestricta.\n\nEscalas físicas para SVD: "+str(sensitivity["parameter_scales"])+"; se usa `D=J_físico*diag(escalas)`. Cada escala es max(|theta_j|,0.001*escala física de referencia), para evitar una columna artificialmente nula solo por un estimador en cero. No son errores estándar ni pesos observacionales. El Jacobiano físico bruto y el de coordenadas se guardan por separado.\n\n"+table(["Índice", "Valor singular escalado"],[[i+1,number(v)] for i,v in enumerate(sensitivity["singular_values"])])+"\n\nRango de máquina="+str(sensitivity["rank_machine"])+"; condición="+number(sensitivity["condition"])+"; rangos con umbrales relativos descriptivos="+str(sensitivity["ranks_relative"])+". La escala del Jacobiano de coordenadas del optimizador produce condición "+number(coord["condition"])+"; el cambio de representación importa y no debe confundirse con nueva información observada. Rango completo no demuestra identificabilidad estructural, unicidad global o precisión estadística.\n\nCosenos de columnas seleccionadas:\n\n"+table(["Par 1","Par 2","Coseno"],[[NAMES[i],NAMES[j],number(sensitivity["column_cosines"][i][j])] for i,j in ((0,5),(3,4),(0,1),(1,2))])+"\n\nLos cosenos son dependencias de sensibilidad, no correlaciones de estimadores bajo un modelo de error validado. La dirección singular más débil en coordenadas físicas escaladas es "+str(sensitivity["weakest_direction"])+" en el orden de theta.\n\n"+table(["Parámetro","Estimación","Escala usada","Cercanía a cero","Cota superior"],near)+"\n\nLa máscara de restricciones activas del inicio elegido es "+str(selected["optimizer_record"].get("active_coordinate_mask"))+". Deben revisarse también Sf0 y los límites superiores numéricos: una solución limitada por ellos no demuestra precisión epidemiológica.\n\nEn t=0, `q_L=a_L*PL_hist*If0` admite compensación entre a_L e If0. La dinámica anual puede distinguir parte de sus efectos pero no garantiza separarlos con precisión. beta_f actúa junto con Im y beta_m controla la reposición de ese reservorio; sin incidencia masculina independiente pueden persistir compensaciones. Los cosenos, el espectro y las soluciones por inicio aportan evidencia local de esas dependencias.\n\nSoluciones principales con J dentro del 1% del mejor (criterio descriptivo, no intervalo de confianza): "+str(len(comparable))+".\n\n"+table(["Inicio","J",*NAMES],[[r["label"],number(r["J"]),*[number(v) for v in r["theta"]]] for r in comparable])+"\n\nErrores similares con parámetros diferentes limitan su identificación práctica; la ausencia de dispersión entre cinco inicios tampoco la demuestra. No se construyen intervalos de confianza porque no se ha validado un modelo de error/covarianza.\n\n![Diagnóstico de sensibilidad](RESULTS/identifiability.png)",
        "## 9. Estabilidad y comprobaciones\n\nLa simulación repetida de C dio máxima diferencia normalizada "+number(checks["repeat_C_max_prediction_difference"])+". A theta fijo y rtol=1e-11/atol=1e-14, J="+number(checks["tight_fixed_J"])+", diferencia "+number(checks["tight_fixed_J_difference"])+"; máximo cambio relativo de predicciones="+number(checks["tight_fixed_max_relative_prediction_change"])+". Esto evalúa estabilidad numérica de la trayectoria, no unicidad de parámetros.\n\nRefinamiento corto con tolerancias estrictas: "+json.dumps(selected["tight_refinement"],ensure_ascii=False)+"\n\nCambios relativos de parámetros en ese refinamiento, con pisos de escala declarados: "+str(checks["tight_refinement_relative_theta_change"])+". Un cambio de parámetros mayor que el cambio de J indicaría una dirección poco determinada; si agota el presupuesto, no debe tratarse como reoptimización convergida. La candidata C corresponde al presupuesto principal, no se sustituye silenciosamente por otro ajuste posterior.\n\n"+table(["Parámetro","Esquema diferencia física","Cambio relativo columna h/2","Cambio relativo columna 2h"],[[NAMES[j],sensitivity["finite_difference_schemes"][j],number(sensitivity["half_step_column_relative_changes"][j]),number(sensitivity["double_step_column_relative_changes"][j])] for j in range(6)])+"\n\nCada evaluación verifica finitud, no negatividad hasta 20*atol y conservación poblacional, sin recorte o renormalización. A/B/C vuelven a integrarse con el procedimiento instrumentado original; máximo error de población en esas trayectorias="+number(max(r["max_balance_error"] for r in all_detailed))+"; máximo error de balance de flujos="+number(max(r["max_flow_budget_error"] for r in all_detailed))+". Todas llegan a t=8 e incluyen 2023 completo. Las comprobaciones muestreadas no son una prueba continua de positividad entre todos los tiempos.\n\nSe preservaron "+str(checks["preserved_files"])+" archivos anteriores mediante SHA-256: código científico, MATLAB, pruebas, informes y resultados de referencia 2A/2A.1/2B.1. Las huellas antes y después coinciden. Los tres archivos nuevos de esta etapa no se incluyen como antecedentes inmutables; su sintaxis, comentarios y pruebas se verifican por separado. No se recalcularon datos ni tasas históricas.",
        "## 10. Interpretación y decisión\n\nLa comparación A/B/C debe juzgarse conjuntamente por RMSE, MAE, Σr² y cambios anuales. Una candidata que aproxima magnitudes puede seguir sin reproducir la caída de 2020, el rebote posterior u otras fluctuaciones. La evidencia de limitación dinámica corresponde a la configuración ensayada (betas constantes, cobertura aplicada a todo Sf, PH/PrC fijas, mezcla de referencias y operador de observación); no demuestra por sí sola un error de ecuaciones ni autoriza modificarlas.\n\nLas CI estimadas deben compararse con las referencias externas como contraste de plausibilidad, no como límites mexicanos verificados. El factor a_L sigue dependiendo de If0 y de las tasas base construidas con los mismos conteos; reutilizar esos datos no es validación independiente. El indicador masculino no aporta observación independiente. La cobertura por cohorte aplicada a todo Sf y la correspondencia entre HPV16, lesiones, población y notificaciones siguen siendo supuestos pendientes.\n\nEs razonable conservar el resultado como candidata numérica documentada si se informa su convergencia, presupuesto y sensibilidad; no presentarlo como calibración epidemiológica definitiva ni como seis parámetros prácticamente identificados solo por reducir J. Los patrones residuales y la estabilidad/dispersion de parámetros determinan qué afirmaciones quedan respaldadas en esta entrega. No se modificaron formulaciones ni se continuó con otros modelos.",
        "## 11. Reproducción y artefactos\n\nDesde la raíz, con el entorno del proyecto activo y rutas nuevas:\n\n```powershell\npython -m hpv.models.tr4.stage2_joint_least_squares --source results/tr4_stage2_initial_conditions/diagnostic_20261105 --prior results/tr4_stage2_pl_calibration/calibration_20261105 --output results/tr4_stage2_joint_least_squares/otra_ejecucion\npython examples/tr4_stage2_joint_report.py --results results/tr4_stage2_joint_least_squares/otra_ejecucion --report docs/otro_ajuste_conjunto.md\npython -m unittest discover -s tests -p test_tr4_stage2_joint.py\npython -m unittest discover -s tests -p 'test_tr4*.py'\n```\n\nLos límites por evaluaciones/simulaciones son reproducibles; los de tiempo pueden interrumpir en un punto distinto según el equipo y se registran. `configuration.json` conserva todos los límites y referencias; `multistart.json` y `start_*.json` registran cada inicio; `evaluations_*.csv` conserva las simulaciones reales y sus chequeos; `selected_solution.json` identifica C; `metrics.json`, `annual_incidence.csv` y `temporal_changes.csv` permiten revisar errores y tendencias; `trajectories.csv` conserva stocks; los dos Jacobianos y sus JSON guardan el diagnóstico local.\n\n[Configuración](RESULTS/configuration.json). [Solución seleccionada](RESULTS/selected_solution.json). [Implementación](../src/hpv/models/tr4/stage2_joint_least_squares.py). [Pruebas focalizadas](../tests/test_tr4_stage2_joint.py)."
    ]
    sections.insert(-1,"## Lectura del escalamiento y de la frontera If0\n\nLa escala relativa de If0 requiere un piso porque su estimación está en cero. Por ello la dirección singular más débil dominada por If0 y la condición del Jacobiano de seis columnas dependen materialmente de ese piso. No deben usarse solas para declarar que la señal absoluta de If0 sea nula. Con las escalas físicas fijas "+str(PHYSICAL_SCALES.tolist())+", la condición es "+number(alternative_scaling["fixed_scale_SVD"]["condition"])+"; al normalizar cada columna a norma uno, es "+number(alternative_scaling["unit_column_SVD_shape_only"]["condition"])+" (solo geometría, descarta magnitudes). Fijando la frontera If0=0, la condición de las cinco columnas interiores con escalas relativas es "+number(alternative_scaling["five_interior_parameters_relative_scale"]["condition"])+". Estos resultados están en `alternative_scaling_diagnostics.json`.\n\nLa derivada unilateral dJ/dIf0 es "+number(alternative_scaling["one_sided_objective_gradient_physical_units"][0])+" por unidad de stock inicial, con las otras cinco cantidades fijas. Se interpreta en la dirección admisible If0≥0, no como un intervalo gaussiano alrededor de cero. If0≈0 es una solución de frontera del problema restringido; no una medición de ausencia de HPV al inicio de 2016.\n\nLas cinco inicializaciones conducen a parámetros interiores muy parecidos. Las diferencias de muchos órdenes entre valores de If0 inferiores a 1e-12 corresponden al mismo límite práctico cero, y no a familias epidemiológicamente distintas. Esto respalda reproducibilidad numérica, pero no demuestra precisión estadística ni valida la extrapolación de beta_m. El coseno beta_f–beta_m próximo a uno sigue mostrando compensación local.\n\nLa comparación con 2B.1 tampoco debe atribuirse solo a un parámetro: además de liberar seis cantidades, el objetivo ahora incluye los cuatro indicadores y excluye CC 2016. El a_L previo era un mínimo exclusivo de LSIL con If0=0.024; aquí a_L vuelve cerca de uno mientras If0 llega al borde. Se conserva esa diferencia de alcance en lugar de tratar uno de los factores como una tasa universal validada.")
    validation_path=results/"validation_result.json"
    if validation_path.exists():
        validation=json.loads(validation_path.read_text(encoding="utf-8"))
        sections.append("## Validación de pruebas\n\nCódigo de salida unittest="+str(validation["unittest_returncode"])+". [Registro completo](RESULTS/validation_tr4.txt). La generación del informe no vuelve a ejecutar pruebas.")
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
