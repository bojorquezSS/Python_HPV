"""Informe y figuras de la calibración escalar de PL con artefactos reproducibles."""
from pathlib import Path
import json
import os
import numpy as np
from hpv.models.tr4.stage2_discrepancy_diagnostics import read_csv


# Formatea magnitudes sin ocultar errores pequeños ni factores de escala.
def number(value):
    return f"{float(value):.8g}"


# Organiza tablas Markdown de observaciones, errores y comprobaciones.
def table(header, rows):
    return "| " + " | ".join(header) + " |\n|" + "|".join(["---"]*len(header)) + "|\n" + "\n".join("| " + " | ".join(map(str,row)) + " |" for row in rows)


# Grafica los cuatro indicadores, los stocks y el perfil del objetivo preespecificado.
def figures(results, annual, trajectories, grid, profile, fit):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    files = [results/n for n in ("annual_incidence.png", "state_trajectories.png", "objective_profile.png")]
    if any(p.exists() for p in files):
        raise FileExistsError("Figure files already exist")
    years = [str(y) for y in range(2016,2024)]
    fig, axes = plt.subplots(2,2,figsize=(12,8),constrained_layout=True)
    for ax, indicator in zip(axes.flat, ("LSIL","HPV_f","HSIL","CC")):
        observed = [float(annual[("historical",y,indicator)]["observed_or_reference_cases"]) for y in years]
        ax.plot(list(map(int,years)), observed, "ks-", label="SICAM (CC 2016 reconstruido)")
        for scenario, label in (("historical","PL histórico"),("calibrated","PL calibrado")):
            ax.plot(list(map(int,years)), [float(annual[(scenario,y,indicator)]["simulated_cases"]) for y in years], "o-", label=label)
        ax.set(title=indicator, ylabel="Casos anuales equivalentes", yscale="symlog")
        ax.grid(alpha=.2)
        ax.legend(fontsize=7)
    fig.savefig(files[0],dpi=180)
    plt.close(fig)
    fig, axes = plt.subplots(3,2,figsize=(12,10),constrained_layout=True)
    for ax, state in zip(axes.flat,("If","L","H","Cf","Im","Bf")):
        for scenario, label in (("historical","PL histórico"),("calibrated","PL calibrado")):
            selected = [r for r in trajectories if r["scenario"]==scenario]
            ax.plot([2016+float(r["elapsed_t"]) for r in selected], [float(r[state]) for r in selected], label=label)
        ax.set(title=state+(" = If + L + H" if state=="Bf" else ""),ylabel="Stock normalizado",xlabel="Año")
        ax.grid(alpha=.2)
        ax.legend(fontsize=8)
    fig.savefig(files[1],dpi=180)
    plt.close(fig)
    fig, axes = plt.subplots(1,2,figsize=(12,4.5),constrained_layout=True)
    selected = [r for r in grid if float(r["a_L"])>0]
    axes[0].plot([float(r["a_L"]) for r in selected], [float(r["J"]) for r in selected],".-")
    axes[0].axhline(fit["zero_J"],color="gray",linestyle="--",label="a_L=0")
    if fit["a_L"]>0:
        axes[0].plot(fit["a_L"],fit["J"],"ro",label="Mínimo seleccionado")
    axes[0].set(xscale="log",yscale="log",xlabel="a_L",ylabel="J",title="Malla logarítmica y límite cero")
    axes[0].legend(fontsize=8)
    selected = [r for r in profile if float(r["a_L"])<=max(2*fit["a_L"],1e-8)]
    axes[1].plot([float(r["a_L"]) for r in selected], [float(r["J_minus_minimum"]) for r in selected],"o-")
    axes[1].set(xlabel="a_L",ylabel="J − J mínimo",title="Perfil local; no es intervalo de confianza")
    for ax in axes:
        ax.grid(alpha=.2)
    fig.savefig(files[2],dpi=180)
    plt.close(fig)


# Redacta resultados condicionales y distingue LSIL de los demás indicadores y estados.
def build(results, report):
    results, report = Path(results), Path(report)
    if report.exists():
        raise FileExistsError(report)
    settings = json.loads((results/"configuration.json").read_text(encoding="utf-8"))
    fit = json.loads((results/"optimum.json").read_text(encoding="utf-8"))
    errors = json.loads((results/"error_comparison.json").read_text(encoding="utf-8"))
    checks = json.loads((results/"numerical_checks.json").read_text(encoding="utf-8"))
    annual = {(r["scenario"],r["year"],r["indicator"]):r for r in read_csv(results/"annual_incidence.csv")}
    states = {(r["scenario"],r["year"],r["position"]):r for r in read_csv(results/"annual_states.csv")}
    grid, profile = read_csv(results/"objective_grid.csv"), read_csv(results/"objective_local_profile.csv")
    trajectories = read_csv(results/"trajectories.csv")
    sensitivity = read_csv(results/"factor_sensitivity.csv")
    figures(results, annual, trajectories, grid, profile, fit)
    a = fit["a_L"]
    old, new = errors["historical"]["LSIL"], errors["calibrated"]["LSIL"]
    years = [str(y) for y in range(2016,2024)]
    summary = []
    worse = {}
    for indicator in ("HPV_f","LSIL","HSIL","CC"):
        previous, current = errors["historical"][indicator], errors["calibrated"][indicator]
        worse[indicator] = sum(float(annual[("calibrated",y,indicator)]["absolute_error_cases"]) > float(annual[("historical",y,indicator)]["absolute_error_cases"]) for y in years)
        summary.append([indicator,*[number(v) for v in (previous["SSE_relative"],current["SSE_relative"],previous["RMSE_cases"],current["RMSE_cases"],previous["sum_absolute_error_cases"],current["sum_absolute_error_cases"])],worse[indicator]])
    annual_sections = []
    for indicator in ("LSIL","HPV_f","HSIL","CC"):
        rows = []
        for year in years:
            h, c = annual[("historical",year,indicator)], annual[("calibrated",year,indicator)]
            rows.append([year,number(c["observed_or_reference_cases"]),number(h["simulated_cases"]),number(c["simulated_cases"]),
                         number(h["signed_error_cases"]),number(c["signed_error_cases"]),number(c["absolute_error_cases"]),
                         number(100*float(h["relative_error"])),number(100*float(c["relative_error"]))])
        annual_sections.append("### "+indicator+"\n\n"+table(["Año","SICAM/referencia","Sim. histórico","Sim. calibrado","Δ histórico","Δ calibrado","Abs. calibrado","Error histórico %","Error calibrado %"],rows))
    boundary = "El mínimo seleccionado está en el límite a_L=0." if a==0 else "El mínimo seleccionado es interior al dominio no negativo y no está en los extremos de los intervalos locales."
    near_zero = "Un óptimo nulo o cercano a cero debe interpretarse como señal de compensación potencialmente problemática, no como ausencia epidemiológicamente validada de progresión." if a<=1e-6 else "El factor es positivo; su reducción respecto a uno sigue siendo una calibración condicional de escala, no una validación epidemiológica de la tasa."
    maxerr = new["max_absolute_relative_error"]
    year_fit = "No reproduce uniformemente los ocho años: el máximo error relativo absoluto es "+number(100*maxerr)+"%. La tabla anual permite distinguir qué años mejoran y cuáles siguen lejos del registro."
    other_directions = "; ".join(ind+": "+("aumenta" if errors["calibrated"][ind]["SSE_relative"]>errors["historical"][ind]["SSE_relative"] else "disminuye")+" la suma descriptiva de errores relativos al cuadrado" for ind in ("HPV_f","HSIL","CC"))
    protected = checks["protected_files"]
    tail = checks["upper_tail_certificate"]
    sections = [
        "# Tr4 — Etapa 2B.1: calibración de PL mediante mínimos cuadrados\n\nFecha: 5 de noviembre de 2026. Alcance autorizado: estimar exclusivamente `a_L≥0` en `PL_cal(t)=a_L*PL_hist(t)` con CI y betas fijas. Referencias: [Etapa 2A](tr4_stage2_initial_conditions_identifiability.md) y [Etapa 2A.1](tr4_stage2_discrepancy_diagnosis.md). No se incorporaron nuevas fuentes epidemiológicas.",
        "## 1. Resultado y respuestas principales\n\n**a_L óptimo condicional = "+number(a)+".** J disminuye de "+number(fit["historical_J"])+" a "+number(fit["J"])+" (reducción "+number(100*fit["LSIL_J_reduction_fraction"])+"%). RMSE de LSIL pasa de "+number(old["RMSE_cases"])+" a "+number(new["RMSE_cases"])+" casos. "+boundary+" "+near_zero+"\n\n"+year_fit+"\n\nEn los demás indicadores: "+other_directions+". Estas métricas no entraron al objetivo; la mejora de LSIL no equivale por sí sola a mejora global. El número de años con deterioro aparece en la comparación de errores.\n\nLa estabilidad numérica del factor se verifica con distintos intervalos y tolerancias, y no elimina su dependencia de If0, las otras CI, las betas de anclaje y la vacunación. La discrepancia temporal residual obliga a revisar PL y su correspondencia con los stocks/observaciones antes de convertir este factor en un valor fijo para estimar CI y betas. No se inició esa estimación posterior.",
        "## 2. Configuración y reproducción obligatoria\n\nSe cargaron literalmente la configuración y observaciones de 2A. PL_hist se mantiene archivada sin recálculo; solo una copia local se multiplica por a_L. Modelo completo `(Sf,Vf,If,L,H,Cf,Sm,Im)`, LSODA, `constant_population_differentiated`, 2016 hasta inicio de 2024, rtol=1e-9, atol=1e-12, paso máximo 0.05 años. Se reutilizan los cinco acumuladores anuales de incidencia y las ecuaciones existentes.\n\nCI centrales: "+", ".join(k+"="+number(v) for k,v in settings["frozen_stage2_configuration"]["initial_reference"].items())+". Sf0/Sm0 por balance. Betas constantes anchor2016: "+str(settings["frozen_stage2_configuration"]["betas"]["anchor2016"])+". Eficacia 0.93; calendario vacunal histórico. PH, PrC, recuperación, regresiones y egresos permanecen sin cambios.\n\nPL y las otras tasas no vacunales conservan interpolación lineal histórica hasta t=7; en [7,8] se mantienen en 2023. k_f se selecciona por tramo anual y no toma cobertura 2024 en el extremo del integrador. Escalar los nodos PL por un único factor es equivalente a escalar su interpolación.\n\nAntes de calibrar, a_L=1 reprodujo LSIL 2016 = "+number(checks["baseline_LSIL2016_cases"])+" casos equivalentes. La diferencia máxima frente a las 40 predicciones archivadas fue "+number(checks["baseline_max_archived_abs_difference"])+"; la ejecución se detiene si falla esta comprobación. `effective_parameters.csv` conserva valores históricos y efectivos en inicio/mitad/final de cada año, junto con PH, PrC, vacunación, eficacia y betas.",
        "## 3. Objetivo inalterado y método de búsqueda\n\n`r_y=(Pob_F_SICAM_y*∫_[y,y+1) a_L*PL_hist(t)*If(t;a_L)dt−LSIL_SICAM_y)/LSIL_SICAM_y`,\n\n`J(a_L)=Σ_(2016..2023) r_y²`.\n\nSolo entran los ocho conteos LSIL registrados. El denominador es el SICAM femenino anual. Los errores se ponderan según los residuos relativos prescritos; no se atribuye a esas escalas una precisión estadística estimada. No se cambió el objetivo para mejorar otros indicadores o años. La trayectoria If se reintegra para cada factor; no se multiplica una incidencia histórica congelada.\n\nSe evaluó cero explícitamente (J(0)="+number(fit["zero_J"])+"), y una malla logarítmica de "+str(len(settings["grid"])-1)+" valores positivos desde "+number(settings["grid"][1])+" hasta "+number(settings["grid"][-1])+". No se impuso un límite inferior epidemiológico. Se refinaron los mínimos locales de la malla mediante `minimize_scalar(method='bounded')` y se contrastaron intervalos amplios predefinidos. No hay puntos iniciales en este método; la comprobación análoga son sus distintos intervalos y la exploración previa de cuencas.\n\n"+table(["Intervalo/etiqueta","Límite inferior","Límite superior","a_L","J","Éxito","Evaluaciones"],[[r["label"],*[number(v) for v in r["bounds"]],number(r["a_L"]),number(r["J"]),r["success"],r["nfev"]] for r in fit["optimizations"]])+"\n\nSe compara siempre el candidato interior con cero y con los puntos de malla. El valor mínimo seleccionado no queda definido por un extremo impuesto. El barrido y la coincidencia entre intervalos son comprobaciones numéricas de búsqueda; no una prueba general de unicidad estructural.\n\n### Exclusión de una cola superior sin techo arbitrario\n\nEn 2016, `If(t)≥If0*exp(−(a_L*PL_max+gamma_f+df_max)*t)`. Usando `PL_hist(t)≥PL_min`, resulta:\n\n`LSIL2016 ≥ Pob_F*If0*a_L*PL_min/(a_L*PL_max+gamma_f+df_max)*(1−exp(−(a_L*PL_max+gamma_f+df_max)))`.\n\nLos dos factores dependientes de a_L son crecientes. Para todo a_L≥1 se obtienen al menos "+number(tail["LSIL2016_cases_lower_bound_for_all_larger_factors"])+" casos de LSIL 2016 y, por ese año solo, J≥"+number(tail["J_lower_bound_for_all_larger_factors"])+". Esta cota es mayor que el mínimo encontrado: "+str(tail["excludes_all_factors_at_or_above_threshold"])+". Así se excluye toda la cola a_L≥1 bajo los supuestos fijos, independientemente del máximo de la malla.",
        "## 4. Casos anuales y residuos antes y después\n\nΔ = simulado − registrado; error absoluto = |Δ|; error relativo = Δ/registrado. Los CSV conservan diferencias con precisión completa y ambas variantes. CC 2016 está reconstruido, no registrado; se etiqueta como tal y no se presenta como observación independiente adicional. El indicador masculino derivado también se guarda, pero no se usa para ajustar ni para reclamar validación.\n\n"+"\n\n".join(annual_sections),
        "## 5. Comparación de errores y suficiencia de un factor\n\n"+table(["Indicador","Σr² histórico","Σr² calibrado","RMSE histórico","RMSE calibrado","Σ|Δ| histórico","Σ|Δ| calibrado","Años con mayor |Δ|"],summary)+"\n\nSolo la fila LSIL representa el objetivo de optimización. Las otras sumas son descripciones por indicador. Las métricas CC en esta tabla incluyen la referencia reconstruida de 2016; sus siete conteos registrados siguen diferenciados en la tabla anual. No se mezclan indicadores en un objetivo global posterior.\n\nPara LSIL: error total firmado = "+number(new["sum_signed_error_cases"])+" casos; suma de errores absolutos = "+number(new["sum_absolute_error_cases"])+"; suma de errores cuadrados en casos = "+number(new["SSE_cases"])+"; MAE = "+number(new["MAE_cases"])+"; error relativo absoluto medio = "+number(100*new["mean_absolute_relative_error"])+"%. `lsil_objective_terms.csv` muestra la contribución de cada año al J total.\n\n"+year_fit+" El factor conserva la forma histórica de PL, mientras modifica también el agotamiento de If y el reservorio de lesiones. La reducción global del J no demuestra que un multiplicador constante baste para toda la serie. La evidencia relevante son los patrones de residuos por año y los compromisos de la tabla; tampoco demuestra por sí sola que PL sea el único supuesto responsable, porque CI/betas/vacunación siguen condicionando la dinámica.\n\n![Incidencias anuales](RESULTS/annual_incidence.png)",
        "## 6. Trayectorias del modelo completo\n\nLas figuras comparan If, L, H, Cf, Im y `Bf=If+L+H`. **Bf es un stock poblacional normalizado, no incidencia anual.** Las CI no cambian entre escenarios. Cambiar PL redistribuye If/L y modifica sus interacciones con regresiones, recuperación e infección masculina; no es una simple reducción proporcional de los casos manteniendo los estados fijos.\n\n"+table(["Escenario","Año",*[s+" inicio→final" for s in ("If","L","H","Cf","Im","Bf")]],
            [[scenario,y,*[number(states[(scenario,y,"start")][s])+" → "+number(states[(scenario,y,"end")][s]) for s in ("If","L","H","Cf","Im","Bf")]]
             for scenario in ("historical","calibrated") for y in years])+"\n\nLos valores de mitad de año y la malla temporal completa están en `annual_states.csv` y `trajectories.csv`; no se ajustaron a datos de prevalencia.\n\n![Stocks del modelo](RESULTS/state_trajectories.png)",
        "## 7. Sensibilidad, mínimo e identificabilidad condicional\n\n"+boundary+" La comparación con J(0) y el perfil local se conservan sin traducirlos a intervalos de confianza. La curvatura por diferencias centradas con h=1% de a_L es "+str(checks["objective_local_curvature_h_1percent"])+"; la pendiente secante a esa escala es "+str(checks["objective_local_secant_slope_h_1percent"])+". Son diagnósticos numéricos de la forma local, no información de Fisher ni precisiones estadísticas.\n\n"+table(["a_L","J","J−J mínimo"],[[number(r["a_L"]),number(r["J"]),number(r["J_minus_minimum"])] for r in profile])+"\n\nLa tabla permite evaluar cuán plana es la región para perturbaciones de 1%, 5%, 10% y mayores, sin imponer un umbral epidemiológico inventado de planitud. En caso de mínimo cercano a cero se requiere especial cautela; el dominio matemático no lo convierte en una tasa validada.\n\nLa sensibilidad se calcula reintegrando con diferencias finitas alrededor del factor óptimo; paso central h="+number(checks["sensitivity"]["step"])+" y contraste con h/2 y 2h. Se conserva la sensibilidad absoluta en eventos normalizados y casos, la derivada del residuo relativo y su versión multiplicada por a_L.\n\n"+table(["Año","d casos LSIL / da_L","d residuo relativo / da_L","a_L × d residuo relativo / da_L"],
            [[r["year"],number(r["d_cases_da_L"]),number(r["d_relative_residual_da_L"]),number(r["relative_parameter_scaled_sensitivity"])] for r in sensitivity if r["indicator"]=="LSIL"])+"\n\nNorma de la columna de derivadas de los ocho residuos LSIL = "+number(checks["sensitivity"]["LSIL_relative_residual_jacobian_norm"])+". Una columna no nula respalda sensibilidad condicional al factor; no demuestra identificabilidad conjunta o una interpretación epidemiológica definitiva.\n\n### Dependencia PL–If0 y etapas posteriores\n\nEn el instante inicial, `q_L(0)=a_L*PL_hist(0)*If0`: las elasticidades respecto a a_L e If0 son ambas uno cuando son positivos. Aumentar uno y reducir el otro en forma inversa conserva ese flujo inicial. Durante el año la dinámica rompe esa equivalencia exacta, porque PL altera el egreso de If, la entrada a L y la retroalimentación; el diagnóstico no presupone separabilidad a partir de esa ruptura. If0 no se perturbó ni se estimó en esta calibración.\n\nEste óptimo está condicionado a If0=0.024, las demás CI centrales y ambas betas anchor2016. Fijarlo como conocido y luego ajustar `theta=(If0,L0,H0,beta_f,beta_m)` ignoraría su dependencia e incertidumbre. Hace falta revisar esa dependencia y la forma residual de PL antes de una estimación posterior; no se ejecutó ningún ajuste de theta.\n\n![Perfil del objetivo](RESULTS/objective_profile.png)",
        "## 8. Estabilidad numérica y preservación\n\n"+table(["Reoptimización con tolerancias estrictas","Intervalo","a_L","J"],[[r["label"],str(r["bounds"]),number(r["a_L"]),number(r["J"])] for r in fit["tighter_optimizations"]])+"\n\n"+table(["Comprobación","Resultado"],[
            ["Repetición del óptimo: máxima diferencia normalizada",number(checks["repeat_optimum_max_abs_difference"])],
            ["Cambio absoluto de a_L al reducir tolerancias",number(checks["tighter_optimum_absolute_factor_change"])],
            ["Cambio relativo de a_L al reducir tolerancias",str(checks["tighter_optimum_relative_factor_change"])],
            ["Cambio absoluto del J mínimo",number(checks["tighter_J_absolute_change"])],
            ["Máximo cambio relativo de predicción a factor fijo",number(checks["tighter_at_fixed_factor_max_relative_prediction_change"])],
            ["Cambio de sensibilidad con h/2",number(checks["sensitivity"]["half_step_relative_change"])],
            ["Cambio de sensibilidad con 2h",number(checks["sensitivity"]["double_step_relative_change"])],
            ["Archivos protegidos con huellas iguales",protected]])+"\n\nCada evaluación verifica finitud, no negatividad dentro de 20*atol y conservación de Nf=Nm=1; se integra 2023 completo. No se recortan ni renormalizan estados. Histórica y calibrada se contrastaron con la integración instrumentada de 2A.1 y sus balances de flujos. El registro de errores numéricos se guarda en `numerical_checks.json`; fallos de integración interrumpen la calibración en vez de convertirse en penalizaciones arbitrarias.\n\nSe preservaron código científico, datos, pruebas históricas, MATLAB, informes previos y resultados 2A/2A.1 mediante huellas SHA-256; las escrituras se limitan a rutas nuevas. PL_hist permanece intacta. Las comprobaciones no convierten las referencias clínicas pendientes en evidencia validada.",
        "## 9. Decisión antes de mínimos cuadrados de CI y betas\n\nLa calibración escalar permite cuantificar el cambio de escala requerido por LSIL con la configuración solicitada. El mínimo es condicional y la serie anual residual muestra lo que ese factor no explica. Antes de continuar con theta recomiendo revisar la parametrización de PL y su interpretación como transición desde If, incluyendo su interpolación y la correspondencia entre prevalencias HPV16 y notificaciones SICAM. También permanecen pendientes el alcance de la vacunación sobre todas las susceptibles y los supuestos poblacionales documentados en 2A.1.\n\nNo se recomienda congelar automáticamente a_L como una tasa epidemiológica conocida ni concluir que un ajuste posterior de CI/betas corregirá simultáneamente HPV, LSIL, HSIL y CC. Si se autoriza una futura exploración condicionada, debe conservar escenarios de PL y evaluar la confusión con If0 y las betas; esa exploración no forma parte de esta entrega. No se proponen aquí nuevos datos, tasas libres ni hipótesis científicas.",
        "## 10. Artefactos y reproducción\n\nCon el entorno del proyecto activo, desde su raíz y con rutas nuevas:\n\n```powershell\npython -m hpv.models.tr4.stage2_pl_calibration --source results/tr4_stage2_initial_conditions/diagnostic_20261105 --output results/tr4_stage2_pl_calibration/otra_ejecucion\npython examples/tr4_stage2_pl_report.py --results results/tr4_stage2_pl_calibration/otra_ejecucion --report docs/otro_informe_pl.md\npython -m unittest discover -s tests -p test_tr4_stage2_pl_calibration.py\npython -m unittest discover -s tests -p 'test_tr4*.py'\n```\n\n`configuration.json`: configuración completa, factor óptimo y objetivo exacto; `optimum.json`: malla e intervalos/refinamientos; `objective_grid.csv`, `objective_local_profile.csv`, `evaluation_log.csv`: búsqueda y perfil; `annual_incidence.csv`, `lsil_objective_terms.csv`, `error_comparison.json`: conteos y errores; `factor_sensitivity.csv`: derivadas; `annual_states.csv`, `trajectories.csv`, `effective_parameters.csv`: stocks y tasas; `numerical_checks.json` y `preservation_manifest.json`: validación y preservación. Los procedimientos rechazan sobrescribir resultados o informes.\n\n[Configuración de la ejecución](RESULTS/configuration.json). [Implementación](../src/hpv/models/tr4/stage2_pl_calibration.py). [Pruebas focalizadas](../tests/test_tr4_stage2_pl_calibration.py)."
    ]
    validation_path = results/"validation_result.json"
    if validation_path.exists():
        validation = json.loads(validation_path.read_text(encoding="utf-8"))
        sections.append("## Validación de pruebas\n\nCódigo de salida unittest: "+str(validation["unittest_returncode"])+". [Registro completo](RESULTS/validation_tr4.txt). La generación del informe no ejecuta pruebas.")
    report.parent.mkdir(parents=True,exist_ok=True)
    prefix = os.path.relpath(results.resolve(),report.parent.resolve()).replace("\\","/")
    with report.open("x",encoding="utf-8") as stream:
        stream.write("\n\n".join(sections).replace("RESULTS/",prefix+"/")+"\n")
    print(f"Informe generado: {report}")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results",required=True)
    parser.add_argument("--report",required=True)
    args = parser.parse_args()
    build(args.results,args.report)
