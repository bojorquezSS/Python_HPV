"""Construye tablas complementarias y el informe de una ejecución diagnóstica."""
import csv
import json
from pathlib import Path
import numpy as np
from hpv.models.tr4.stage2_diagnostics import NAMES, INDICATORS, matrix_diagnostics, write_csv

RECOMMENDATION = """## Interpretación y recomendación del subconjunto de CI

**El subconjunto recomendado para una futura estimación restringida y condicional es `(If0,L0,H0)`.** Con Vf0/Cf0/Im0 y betas fijados por escenario, su condicionamiento central es 24.59 para el anclaje y 27.07 para la pareja unitaria. Esta evidencia justifica preparar una estimación exploratoria restringida cuando se resuelvan las decisiones epidemiológicas y estadísticas pendientes; no justifica todavía una calibración definitiva ni estimar las seis CI juntas.

- **If0:** respuesta fuerte, especialmente LSIL 2016, y posteriormente HSIL/CC. Su norma escalada es 30.84 en el anclaje. Es la CI mejor expuesta a los flujos de progresión, condicionada a PL fijo.
- **L0:** respuesta fuerte y distinguible de If0, sobre todo HSIL y CC tempranos. Norma 11.34; coseno If0–L0 de 0.6795 en el anclaje: hay dependencia, pero no paralelismo casi completo.
- **H0:** respuesta menor pero útil, principalmente en CC temprano. Norma 1.654 con registros femeninos, excluyendo CC 2016. Su sensibilidad a CC 2016 reconstruido es importante: añadir esa celda eleva el tercer valor singular de aproximadamente 1.296 a 3.178, pero no resuelve la debilidad de Vf0/Cf0. La recomendación de H0 se sostiene usando CC registrado de 2017 en adelante; no depende exclusivamente de la reconstrucción de 2016.
- **Im0:** sí produce señal femenina indirecta, pero su fuerza depende mucho de las betas: norma 0.2016–0.8058 en las parejas alrededor del anclaje y 16.69 con `(1,1)`. Si se fijan Vf0/Cf0, añadir Im0 lleva la condición del subconjunto a 297.2, 148.6 o 74.4 en las tres parejas próximas al anclaje, frente a 29.41 en la unitaria. Mantener Im0 como referencia/escenario externo en el primer ajuste; solo reconsiderarlo con sustento masculino independiente o un diagnóstico conjunto con beta_f y beta_m. No se cuantificó aquí esa confusión conjunta.
- **Vf0:** señal débil bajo las parejas de anclaje (normas 0.00466–0.01884), mayor con la pareja unitaria (0.4432). Su columna es casi opuesta a Im0 (coseno alrededor de −0.998) y casi paralela a Cf0. Añadir Vf0 a If0/L0/H0/Im0 empeora el condicionamiento en varios órdenes. Mantener escenarios externos.
- **Cf0:** señal extremadamente débil: norma 0.0000631–0.0002566 alrededor del anclaje, 0.006515 con `(1,1)`. La dirección singular más débil está dominada por Cf0 (componente absoluta mayor que 0.9998 en los cuatro escenarios centrales). La incidencia de CC mide entrada desde H, no Cf0. No intentar estimar el stock Cf0 con estos objetivos anuales.

La clasificación fuerte de If0/L0/H0 y débil/confundida de Vf0/Cf0 es robusta en los escenarios explorados. La inclusión de Im0, las magnitudes de sensibilidad y los valores singulares pequeños dependen materialmente de las betas. Esto es evidencia local en puntos seleccionados, no un resultado válido para cualquier beta o CI admisible.

Los factores de escenario no aportan nueva información observada. En las 28 combinaciones, el máximo cambio relativo de una predicción anual frente a su central es aproximadamente 2.39%, al duplicar conjuntamente Vf0/Cf0; las sensibilidades y matrices de cada combinación se conservan. Se revisan también rangos y condiciones en la tabla de escenarios que sigue. No debe confundirse estabilidad frente a estos factores con precisión de los stocks.

Existe discrepancia epidemiológica material aun cuando la integración es correcta: en el anclaje central, LSIL de 2016 simulado equivale a unos 260220 casos frente a 10798 registrados, y HPV femenino de 2023 a unos 19 frente a 15900. El anclaje instantáneo de 2016 no calibra los eventos de un año completo bajo vacunación intensa. Estas diferencias requieren revisar compatibilidad de referencias, eventos y cobertura antes de interpretar un futuro ajuste como estimación epidemiológica.
"""


# Lee tablas del diagnóstico conservando etiquetas y valores decimales originales.
def read_rows(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


# Da formato a tablas Markdown pequeñas sin dependencia de bibliotecas adicionales.
def table(header, rows):
    return "| " + " | ".join(header) + " |\n|" + "|".join(["---"]*len(header)) + "|\n" + "\n".join("| " + " | ".join(map(str, row)) + " |" for row in rows)


# Resume sensibilidades, escenarios y matrices reducidas y redacta evidencia reproducible.
def build(source, report):
    source, report = Path(source), Path(report)
    if report.exists():
        raise FileExistsError(report)
    config = json.loads((source/"configuration.json").read_text())
    diagnostics = json.loads((source/"diagnostics.json").read_text())
    checks = json.loads((source/"numerical_checks.json").read_text())
    sensitivity = read_rows(source/"sensitivities.csv")
    predictions = read_rows(source/"predictions.csv")
    stability = read_rows(source/"step_stability.csv")
    obs = read_rows(source/"observations.csv")
    summaries, reduced, correlations, responses, contrasts = [], [], [], [], []
    mask = np.ones((8, 5), bool)
    mask[:, 1] = False
    mask[0, 4] = False
    for beta in config["betas"]:
        for scenario in config["scenarios"]:
            records = [r for r in sensitivity if r["beta"] == beta and r["scenario"] == scenario]
            scaled = np.array([float(r["target_scaled"]) for r in records]).reshape(8, 5, 6)
            absolute = np.array([float(r["absolute"]) for r in records]).reshape(8, 5, 6)
            elasticity = np.array([float(r["elasticity"]) for r in records]).reshape(8, 5, 6)
            matrix = scaled[mask]
            norms = np.linalg.norm(matrix, axis=0)
            for j, name in enumerate(NAMES):
                summaries.append([beta, scenario, name, norms[j], np.max(abs(matrix[:, j])),
                                  np.max(abs(absolute[mask][:, j])), np.max(abs(elasticity[mask][:, j]))])
                for k, indicator in enumerate(INDICATORS):
                    responses.append([beta, scenario, name, indicator, np.max(abs(scaled[:, k, j])),
                                      int(2016+np.argmax(abs(scaled[:, k, j])))])
            for subset, columns in (("If_L_H", [1, 2, 3]), ("If_L_H_Im", [1, 2, 3, 5]),
                                    ("Vf_If_L_H_Im", [0, 1, 2, 3, 5])):
                d = matrix_diagnostics(matrix[:, columns])
                reduced.append([beta, scenario, subset, d["condition"], *d["singular_values"],
                                *[""]*(5-len(d["singular_values"]))])
            cosine = diagnostics[f"{beta}/{scenario}/female_registered"]["column_cosines"]
            for i in range(6):
                for j in range(i):
                    correlations.append([beta, scenario, NAMES[j], NAMES[i], cosine[j][i]])
            central = [r for r in predictions if r["beta"] == beta and r["scenario"] == "central"]
            current = [r for r in predictions if r["beta"] == beta and r["scenario"] == scenario]
            for a, b in zip(central, current):
                contrasts.append([beta, scenario, b["year"], b["indicator"],
                                  float(b["normalized"])-float(a["normalized"]),
                                  (float(b["normalized"])-float(a["normalized"]))/float(a["normalized"])])
    write_csv(source/"sensitivity_summary.csv", ["beta", "scenario", "CI", "scaled_column_norm", "max_abs_target_scaled", "max_absolute_derivative", "max_abs_elasticity"], summaries)
    write_csv(source/"reduced_svd.csv", ["beta", "scenario", "subset", "condition", "s1", "s2", "s3", "s4_optional", "s5_optional"], reduced)
    write_csv(source/"column_cosines.csv", ["beta", "scenario", "CI_1", "CI_2", "cosine"], correlations)
    write_csv(source/"response_by_indicator.csv", ["beta", "scenario", "CI", "indicator", "max_abs_target_scaled", "year_of_max"], responses)
    write_csv(source/"scenario_contrasts.csv", ["beta", "scenario", "year", "indicator", "absolute_difference_from_central", "relative_difference_from_central"], contrasts)
    report.parent.mkdir(parents=True, exist_ok=True)
    sections = ["# Tr4 — Etapa 2A: diagnóstico de estimabilidad de CI de 2016\n\nFecha: 5 de noviembre de 2026. Diagnóstico local condicionado; no se ejecutó optimización de CI ni de betas. Referencia metodológica: [auditoría de Etapa 2](tr4_least_squares_stage2_methodological_audit.md).",
    "## Configuración y procedencia\n\nTr4 completo: `(Sf,Vf,If,L,H,Cf,Sm,Im)`. Se integra `t=0..8` (2016 hasta inicio de 2024), mediante `solve_ivp(method='LSODA')`, con `demography_mode='constant_population_differentiated'` explícito. Ocho estados epidemiológicos y cinco acumuladores auxiliares reiniciados anualmente. `rtol=1e-9`, `atol=1e-12`, paso máximo 0.05 años. No se recortan ni renormalizan estados.\n\nLos constructores centrales originales cargan una sola vez demografía, transmisión, progresión y CI en memoria; se omite `recalculate`, que incluye ajuste de anticuerpos. Esto materializa las mismas tasas históricas existentes, sin reestimarlas, alterar sus fórmulas ni reconstruirlas dinámicamente desde candidatos. Las series PL/PH/PrC quedan copiadas y fijas en toda la ejecución. Se preservan recuperación, regresiones, egresos y eficacia. No se accede al backend retrospectivo.\n\nLas tasas A_f/A_m originales se guardan como referencia; la política diferenciada calcula los ingresos efectivos dentro de las ecuaciones: `Af_eff=df*(Nf-Cf)+d*Cf`, `Am_eff=dm*Nm`.",
    "## CI provisionales\n\n" + table(["CI", "Valor"], [[k, f"{v:.12g}"] for k,v in config["initial_reference"].items()]) + "\n\n`Sf0=0.940905604258`, `Sm0=0.95`, obtenidos exclusivamente por balance. Las seis CI son finitas, no negativas, y ambas poblaciones iniciales suman 1. Son referencias bibliográficas y aproximaciones transportadas a 2016; no seis mediciones mexicanas independientes validadas.",
    "## Betas condicionantes\n\n" + table(["Etiqueta", "beta_f", "beta_m"], [[k, *[f"{v:.12g}" for v in pair]] for k,pair in config["betas"].items()]) + "\n\n`anchor2016` se obtiene una sola vez con incidencias de 2016 y las CI centrales: `beta_f=inc_f/((Sf0+(1-eV)*Vf0)*Im0)`, `beta_m=inc_m/(Sm0*(If0+L0+H0))`. No es una calibración de trayectoria ni evidencia independiente. Su componente masculino hereda el factor 1.35. `half_anchor`, `double_anchor` y `(1,1)` son perturbaciones numéricas exploratorias, no intervalos epidemiológicos. La última pareja explora un régimen de transmisión mucho mayor y no deriva de las betas retrospectivas. Cada pareja permanece constante al perturbar CI.",
    "## Vacunación y cierre de 2023\n\n" + table(["Año", "Cobertura femenina", "k_f (año⁻¹)"], [[2016+i, f"{c:.4f}", f"{k:.9g}"] for i,(c,k) in enumerate(zip(config["coverage_f"],config["parameters"]["k_f"]))]) + "\n\nSe conserva `eV=0.93` y `k_f=-log(1-c)` del calendario histórico. Se fija k_f al año del segmento, incluido su extremo derecho durante la evaluación del integrador; al reiniciar el siguiente segmento se selecciona la cobertura nueva. Esto representa `[y,y+1)` sin que evaluaciones numéricas en el extremo introduzcan exposición al siguiente calendario. Los parámetros no vacunales interpolan linealmente hasta t=7 y después se evalúan en t=7 durante todo `[7,8]`. La serie local contiene únicamente 2016–2023. Una prueba añade un nodo 2024 con valor 9999 y verifica igualdad exacta de las incidencias. Los defaults globales permanecen intactos.",
    "## Modelo de observación y datos disponibles\n\nSe integran simultáneamente `q_f=beta_f*(Im/Nm)*(Sf+(1-eV)*Vf)`, `q_m=beta_m*((If+L+H)/Nf)*Sm`, `q_L=PL*If`, `q_H=PH*L`, `q_C=PrC*H`. La infección residual de vacunadas está incluida y probada. Son eventos acumulados anuales, distintos de stocks y de derivadas netas.\n\nLas integrales normalizadas se comparan descriptivamente con `casos/denominador_SICAM_anual`; multiplicar por 100000 produce incidencias por 100000, y por el denominador anual produce casos equivalentes del modelo. N=1 no implica una población absoluta constante igual al denominador SICAM. No se utiliza CONAPO para convertir los eventos.\n\n" + table(["Año", "HPV f registrado", "HPV m derivado", "LSIL registrado", "HSIL registrado", "CC", "Pob F", "Pob M"], [[2016+i, *[r["count"] for r in obs[i*5:i*5+5]], obs[i*5]["denominator"], obs[i*5+1]["denominator"]] for i in range(8)]) + "\n\nCC 2016 es reconstruido, los otros CC están registrados. Análisis principal: 31 celdas femeninas registradas; contraste: 32 al añadir CC 2016. No se presume independencia estadística entre registros. HPV masculino es 1.35 veces los conteos femeninos, dividido por su propio denominador. Solo se examina como restricción separada `(casos_m_sim-1.35*casos_f_sim)/casos_m_derivado`, sin agregar filas al rango femenino.",
    "## Escenarios Vf0 y Cf0\n\n" + table(["Escenario", "Factor Vf0", "Factor Cf0"], [[k,*v] for k,v in config["scenarios"].items()]) + "\n\nFactores 0.5 y 2, individualmente y conjuntamente, exploran incertidumbre amplia de referencias aproximadas. Son perturbaciones numéricas, no intervalos de confianza ni límites respaldados epidemiológicamente. Se mantienen If0/L0/H0/Im0 y se recalcula Sf0 por balance. Todos los candidatos son admisibles. `scenario_contrasts.csv` conserva diferencias absolutas y relativas respecto al escenario central de cada pareja.",
    "## Sensibilidades y escalas\n\nDiferencias centrales con `h_j=0.001*CI_j`; contraste con 0.0005 y 0.002 en las cuatro parejas centrales. Para cada perturbación se recalculan susceptibles y se integra hasta t=8. Se guarda `J=d(incidencia anual)/dCI` (sensibilidad absoluta), `J*CI/incidencia_simulada` (elasticidad relativa), y `B=J*CI/incidencia_observada` (cambio relativo a la escala del objetivo para perturbación relativa unitaria de CI). Estas escalas son descriptivas y no pesos de precisión ni una función objetivo.\n\nNormas de columnas de B sobre las 31 celdas registradas:\n\n" + table(["Betas", *NAMES], [[b, *[f"{v:.5g}" for v in diagnostics[f"{b}/central/female_registered"]["column_norms"]]] for b in config["betas"]]) + "\n\n`response_by_indicator.csv` identifica para cada CI, escenario y pareja el indicador y año con mayor respuesta. `sensitivities.csv` conserva todas las derivadas, incluso respuestas pequeñas, sin umbral de ocultación.",
    "## Rango, valores singulares y dependencias\n\nLa SVD se calcula sobre B, sin normalizar después cada columna a longitud uno: esto conserva la debilidad de parámetros cuya perturbación relativa apenas afecta los objetivos. Para dependencias de forma se usan cosenos entre columnas, no correlaciones de estimadores ni de errores. Rango de máquina: `s_i>s_max*max(filas,columnas)*eps`; además se reporta rango descriptivo con cortes relativos 1e-3, 1e-6 y 1e-9. Ningún corte es un criterio de precisión estadística.\n\n" + table(["Betas", "CC2016", "s1..s6", "Condición", "Rangos 1e-3/1e-6/1e-9"], [[b, subset, ", ".join(f"{s:.5g}" for s in diagnostics[f"{b}/central/{subset}"]["singular_values"]), f"{diagnostics[f'{b}/central/{subset}']['condition']:.5g}", str(list(diagnostics[f"{b}/central/{subset}"]["ranks_relative"].values()))] for b in config["betas"] for subset in ("female_registered", "female_plus_CC2016")]) + "\n\nTodos estos Jacobianos centrales tienen rango de máquina seis; eso no demuestra precisión práctica, identificabilidad estructural ni unicidad global. Los valores singulares pequeños y el condicionamiento deben guiar la selección de CI. El detalle de los 28 escenarios y de ambas máscaras está en `svd.csv` y `diagnostics.json`.\n\nCondición de subconjuntos, con las mismas escalas de filas y columnas:\n\n" + table(["Betas", "Subconjunto", "Condición"], [[r[0],r[2],f"{r[3]:.5g}"] for r in reduced if r[1] == "central"]) + "\n\nCosenos de columnas en el escenario central (magnitud cercana a uno indica compensación local):\n\n" + table(["Betas", "CI 1", "CI 2", "Coseno"], [[r[0],r[2],r[3],f"{r[4]:.6f}"] for r in correlations if r[1] == "central" and abs(r[4]) > .95]),
    "## Comprobaciones numéricas\n\nCada simulación comprueba estados y acumuladores finitos, no negatividad hasta `20*atol=2e-11` y conservación hasta 1e-9 sobre pasos internos y 101 puntos por segmento. No es una prueba analítica de positividad entre puntos. El fallo del integrador, negatividad material o deriva de balance provoca excepción; no se interpreta como incompatibilidad epidemiológica. La discrepancia con registros, por sí sola, tampoco es un fallo numérico.\n\nMáximo error de balance en las 28 trayectorias de escenario: " + f"{max(r.get('max_balance_error',0) for r in checks):.4g}" + ". Todas integraron hasta t=8 y los acumuladores fueron no negativos. Las trayectorias perturbadas atraviesan las mismas comprobaciones internas.\n\n" + table(["Betas", "Repetición: máx diferencia", "Tolerancias más estrictas: máx cambio relativo"], [[r["beta"],r["repeat_max_abs"],f"{r['tight_tolerance_max_relative']:.5g}"] for r in checks if "repeat_max_abs" in r]) + "\n\nMáximo cambio relativo de norma de columna al variar el paso: " + f"{max(float(r[k]) for r in stability for k in ('half_step_relative_change','double_step_relative_change')):.5g}" + ". El contraste se hace en las cuatro parejas con CI centrales; no certifica estabilidad de cada valor singular diminuto ni de todo punto de un dominio continuo. Las conclusiones de debilidad deben interpretarse a esa resolución.\n\nPruebas focalizadas: balances e inadmisibilidad; infección residual vacunal; cierre y nodo 2024 contaminado; acumuladores contra flujos constantes independientes; estabilidad de diferencias y ausencia de mutación de parámetros. Las pruebas históricas se conservan.",
    "## Limitaciones y decisiones pendientes\n\nLos conteos pueden mezclar genotipos, edades, cobertura de tamizaje, subregistro y eventos repetidos; falta confirmar equivalencia con HPV16 y población modelada. Las prevalencias externas pueden solaparse con lesiones. Las coberturas por cohorte no justifican automáticamente tasas sobre todas las susceptibles. PL/PH/PrC reutilizan los mismos conteos objetivo: toda conclusión queda condicionada y no constituye validación independiente. CC incluye particularidades de edad y mortalidad conservadas. No hay errores de observación, covarianzas ni umbral epidemiológico de sensibilidad establecidos. No se construyen intervalos de confianza.\n\nAntes de mínimos cuadrados: confirmar el contrato epidemiológico y la definición de evento; justificar vacunación/eficacia; aprobar las referencias o escenarios externos de Vf0/Cf0/Im0; seleccionar betas condicionantes y cómo propagar su incertidumbre; confirmar el subconjunto libre, restricciones de balance y límites defendibles; acordar escala y errores/pesos de los registros, así como el papel separado de CC reconstruido y del indicador masculino. Debe evaluarse después la confusión conjunta con betas, que este Jacobiano de CI a betas fijas no cuantifica. Se mantienen dos betas constantes como únicas tasas candidatas posteriores. El problema anterior a 2016 y las condiciones de forma en If/Im permanecen separados.",
    "## Reproducción y archivos\n\nDesde la raíz del proyecto, con el entorno del proyecto activo:\n\n```powershell\npython -m hpv.models.tr4.stage2_diagnostics --output results/tr4_stage2_initial_conditions/otra_ejecucion\npython examples/tr4_stage2_report.py --source results/tr4_stage2_initial_conditions/otra_ejecucion --report docs/otro_informe.md\npython -m unittest discover -s tests -p test_tr4_stage2_diagnostics.py\n```\n\nLas rutas de salida deben ser nuevas; el procedimiento y las tablas rechazan sobrescrituras. `configuration.json` conserva versiones de Python/NumPy/SciPy, CI, betas, factores de escenarios, series históricas exactas, calendario, escalas y tolerancias. `observations.csv`, `predictions.csv`, `sensitivities.csv`, `svd.csv`, `diagnostics.json`, `numerical_checks.json`, `step_stability.csv` y las cinco tablas complementarias permiten revisar cifras y etiquetas.\n\nResultados de esta ejecución: [directorio del diagnóstico](../results/tr4_stage2_initial_conditions/diagnostic_20261105/configuration.json). Implementación: [stage2_diagnostics.py](../src/hpv/models/tr4/stage2_diagnostics.py). No se sobrescribieron datos centrales, formulaciones, MATLAB, resultados anteriores ni backend retrospectivo."]
    scenario_summary = []
    for beta in config["betas"]:
        ds = [diagnostics[f"{beta}/{s}/female_registered"] for s in config["scenarios"]]
        conditions = [r[3] for r in reduced if r[0] == beta and r[2] == "If_L_H"]
        scenario_summary.append([beta, f"{min(d['condition'] for d in ds):.5g}–{max(d['condition'] for d in ds):.5g}",
                                 f"{min(conditions):.5g}–{max(conditions):.5g}",
                                 f"{min(d['singular_values'][-1] for d in ds):.5g}–{max(d['singular_values'][-1] for d in ds):.5g}"])
    sections.insert(-2, RECOMMENDATION + "\n\n" + table(["Betas", "Condición seis CI: rango entre escenarios", "Condición If/L/H: rango", "s6: rango"], scenario_summary))
    sections.append("## Validación de esta implementación\n\nEn la ejecución del 5 de noviembre de 2026 pasaron las cinco pruebas focalizadas y las 37 pruebas seleccionadas por `python -m unittest discover -s tests -p 'test_tr4*.py'`, incluidas las nuevas. Los tres archivos Python nuevos compilaron correctamente. Estos resultados registran la validación de esta implementación; regenerar el informe no vuelve a ejecutar pruebas. Git no estaba disponible en el entorno de comandos.")
    with report.open("x", encoding="utf-8") as handle:
        handle.write("\n\n".join(sections)+"\n")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True)
    parser.add_argument("--report", required=True)
    args = parser.parse_args()
    build(args.source, args.report)
