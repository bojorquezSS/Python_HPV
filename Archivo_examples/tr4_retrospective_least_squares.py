"""Ejercicio reproducible: python examples/tr4_retrospective_least_squares.py."""
from dataclasses import asdict, replace
from datetime import datetime, timezone
from pathlib import Path
import argparse
import csv
import hashlib
import json
import platform
import numpy as np
import scipy
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from hpv.data import original_dataset, recalculate
from hpv.retrospective_reconstruction import Configuration, COMPARTMENTS, run, save
from hpv.retrospective_reconstruction.observations import INDICATORS
from hpv.retrospective_reconstruction.storage import write_json

# Convierte las estructuras centrales en valores serializables para procedencia.
def serializable(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(type(value).__name__)

# Genera figuras con objetivos observados y derivados visualmente diferenciados.
def figures(result, directory):
    t, o = result["trajectory"], result["observations"]
    end = t.index_2016+1
    fig, axes = plt.subplots(2, 1, figsize=(10, 8), sharex=True)
    for j, label in enumerate(COMPARTMENTS):
        axis = axes[0] if label in ("Sf", "Sm") else axes[1]
        axis.plot(t.years[:end], t.states[:end, j], label=label)
    for axis in axes:
        axis.set_ylabel("Cantidad normalizada")
        axis.legend(ncol=3); axis.grid(alpha=.2)
    axes[1].set_xlabel("Año")
    fig.suptitle("Tr4 reducido: trayectoria provisional, vacunación nula")
    fig.tight_layout(); fig.savefig(directory/"trajectory.png", dpi=160); plt.close(fig)
    fig, axes = plt.subplots(2, 3, figsize=(12, 7))
    for j, ax in enumerate(axes.flat):
        if j == 5:
            ax.axis("off"); continue
        annual = (t.cumulative[t.index_2016:, j]-t.cumulative[t.index_2016, j])*o.scales[j]
        ax.plot(t.years[t.index_2016:], annual, label="Calculado")
        marker = "o" if o.classification[j] == "observado" else "D"
        ax.scatter([2017], [o.targets[j]], marker=marker, color="black", label="Objetivo "+o.classification[j])
        ax.set_title(INDICATORS[j]); ax.set_ylabel("Eventos acumulados desde enero de 2016")
        ax.ticklabel_format(axis="x", style="plain", useOffset=False)
        ax.legend(fontsize=7); ax.grid(alpha=.2)
    fig.tight_layout(); fig.savefig(directory/"incidence_2016.png", dpi=160); plt.close(fig)
    fig, ax = plt.subplots(figsize=(10, 5))
    pos = np.arange(5)
    bars = ax.bar(pos-.2, o.targets, .4, label="Objetivo")
    for bar, kind in zip(bars, o.classification):
        if kind != "observado": bar.set_hatch("//")
    ax.bar(pos+.2, t.cases, .4, label="Calculado")
    ax.set_xticks(pos, INDICATORS); ax.set_ylabel("Casos durante 2016")
    ax.set_title("Objetivos y simulación; rayado = objetivo derivado o reconstruido")
    ax.legend(); fig.tight_layout(); fig.savefig(directory/"comparison.png", dpi=160); plt.close(fig)

# Redacta el reporte con números reales de la ejecución y preguntas metodológicas.
def report(results, root, project, sensitivity):
    result = next(r for r in results if r["configuration"].horizon == 10)
    t, o, opt, config = (result[k] for k in ("trajectory", "observations", "optimizer", "configuration"))
    relative = root.relative_to(project).as_posix()
    rows = "\n".join(f"| {name} | {kind} | {target:,.2f} | {case:,.2f} | {case-target:,.2f} | {abs(case-target):,.2f} | {(case-target)/target:.2%} |"
        for name,kind,target,case in zip(INDICATORS,o.classification,o.targets,t.cases))
    states = "\n".join(f"| {name} | {value:.10g} |" for name,value in zip(COMPARTMENTS,t.state_2016))
    fixed = "\n".join(f"| {name} | {value:.10g} |" for name,value in asdict(result["parameters"]).items() if name not in ("beta_f","beta_m"))
    horizons = "\n".join(f"| {r['configuration'].horizon} | {2016-r['configuration'].horizon} | {r['optimizer'].x[0]:.7g} | {r['optimizer'].x[1]:.7g} | {2*r['optimizer'].cost:.7g} | {r['optimizer'].success} |" for r in results)
    text = f'''# Tr4: reconstrucción retrospectiva mediante mínimos cuadrados

Ejercicio computacional condicionado, no reconstrucción epidemiológica validada.

## Objetivo y reproducción

Reconstruir una trayectoria provisional desde 2006 y comparar eventos de 2016 con objetivos centrales.
Desde la raíz: `python examples/tr4_retrospective_least_squares.py --all-horizons`.
Dependencias opcionales: `pip install -e ".[reconstruction]"`.
Resultados de esta ejecución: [{relative}](../{relative}/).
Recuperación sin ajuste: `hpv.retrospective_reconstruction.load(ruta_del_horizonte)`.

## Ecuaciones y observación

Se utilizan las derivadas existentes de Tr4, insertando Vf=0 y seleccionando
Sf, If, L, H, Cf, Sm, Im. No se duplican ni modifican las ecuaciones.
Las fuerzas de infección son λf=beta_f Im/Nm y λm=beta_m (If+L+H)/Nf.
Los cinco flujos son (λf Sf, λm Sm, PL If, PH L, PrC H).
Cinco acumuladores se integran junto a los estados con {config.method} (LSODA mediante solve_ivp cuando se selecciona lsoda). Los casos son
`escala * (acumulador(2017)-acumulador(2016))`, nunca los stocks ni sus diferencias netas.
Los acumuladores almacenados comienzan en el inicio histórico; las gráficas anuales restan su valor de 2016.

Escalas fijas SICAM de 2016: {o.scales.tolist()} personas, en orden HPV_f, HPV_m, LSIL, HSIL, CC.
Es una convención operativa: no hay divisiones adicionales por población ni renormalización.
Los ingresos demográficos centrales se calcularon con denominadores anuales distintos;
esta elección no prueba una equivalencia exacta con conteos demográficos absolutos.
Las CI centrales utilizan prevalencias HPV16 y los registros SICAM no confirman aquí
la misma atribución por genotipo, detección o población. No se confirmó esa correspondencia;
el ajuste es únicamente un ejercicio condicionado a ella. Los flujos cuentan eventos,
que pueden no equivaler a primeros diagnósticos o personas únicas.

## Supuestos e inicialización

Horizonte principal: 2006–2016, extendido hasta 2017 para observación.
Condición inicial sintética: {config.initial}; totales iniciales femenino=masculino=1.
Se supone infección inicial del 0.1% por sexo y lesiones/CC inicialmente nulos.
Esta semilla representa un inicio de escenario, no el comienzo conocido de la epidemia.
No se usaron las CI provisionales de 2016 como datos de 2006.
Los totales posteriores evolucionan con los balances del modelo y no se fuerzan a uno.
Para comparar horizontes se mantiene la misma semilla relativa en cada año inicial.

Políticas histórica y de observación: constantes de 2016; no se extrapola `at_time`.
Vacunación anterior a 2016: cero. Durante 2016–2017: cero solo como supuesto
demostrativo pendiente de aprobación. La configuración distingue ambos periodos.
La política observada de vacunación requiere posteriormente un backend con estados vacunados;
por ahora se rechaza explícitamente, no se simula incorrectamente en siete estados.
La referencia de mortalidad de CC incorpora información posterior a 2016:
extenderla hacia atrás también es un supuesto.

## Mínimos cuadrados

Solo se ajustan beta_f y beta_m; no se recalculan desde las CI.
Para HPV_f, LSIL, HSIL y CC: r_j=sqrt(w_j)(calculado_j-objetivo_j)/objetivo_j.
Para HPV_m: r_m=sqrt(w_m)(calculado_m-factor*calculado_f)/objetivo_m.
Se minimiza J=sum(r_j²); SciPy informa cost=J/2.
Pesos: {config.weights}; son decisiones de confianza, no precisiones estadísticas conocidas.
El objetivo masculino se deriva del factor central {o.male_factor}; CC se reconstruye
desde la tasa central de 6.08 por 100000 y el redondeo central existente.
PL, PH y PrC proceden de cocientes de esos mismos conteos: esto no es validación independiente.

| Parámetro | Inicio | Límite inferior | Límite superior | Ajustado (año⁻¹) |
|---|---:|---:|---:|---:|
| beta_f | {config.beta_initial[0]} | {config.beta_lower[0]} | {config.beta_upper[0]} | {opt.x[0]:.10g} |
| beta_m | {config.beta_initial[1]} | {config.beta_lower[1]} | {config.beta_upper[1]} | {opt.x[1]:.10g} |

Parámetros restantes fijos; tasas en año⁻¹, ingresos en cantidades normalizadas/año y eV adimensional:

| Parámetro | Valor |
|---|---:|
{fixed}

## Resultados del optimizador

Éxito numérico: {opt.success}; estado {opt.status}; mensaje: {opt.message}
Evaluaciones informadas por SciPy: nfev={opt.nfev}, njev={opt.njev}; las diferencias finitas
pueden requerir llamadas adicionales. Máximo nfev={config.max_nfev}.
Tolerancias ftol={config.ftol}, xtol={config.xtol}, gtol={config.gtol}.
J={2*opt.cost:.10g}; cost={opt.cost:.10g}; optimalidad={opt.optimality:.6g}.
Residuos ponderados: {opt.fun.tolist()}.
Máscara de límites activos: {opt.active_mask.tolist()}.
Evaluaciones inválidas registradas: {len(result['invalid'])}.
Un candidato inválido recibe penalización finita; un inicio o resultado final inválido produce error.
No se recortan estados negativos: se rechazan los estados negativos evaluados por el integrador.

| Indicador | Tipo | Objetivo | Calculado | Error firmado | Error absoluto | Error relativo firmado |
|---|---|---:|---:|---:|---:|---:|
{rows}

Convergencia del optimizador no implica coincidencia de los cinco indicadores.
Los errores elevados permanecen visibles; no se añadieron parámetros para eliminarlos.

![Trayectoria](../{relative}/horizon_10/trajectory.png)
![Incidencias acumuladas](../{relative}/horizon_10/incidence_2016.png)
![Comparación](../{relative}/horizon_10/comparison.png)

## Estado al inicio de 2016

| Estado | Cantidad normalizada |
|---|---:|
{states}

Nf(2016)={sum(t.state_2016[:5]):.10g}; Nm(2016)={sum(t.state_2016[5:]):.10g}.
Los adaptadores insertan vacunados cero sin cambiar estos totales.

## Verificación y sensibilidad

Malla principal={config.step}; contraste de malla={config.step/2}, en anos, con betas fijas.
Integrador={config.method}; rtol={config.rtol}; atol={config.atol}.
En LSODA, la convergencia se contrasta reduciendo tolerancias; step define las salidas.
Diagnósticos completos: [diagnostics.json](../{relative}/horizon_10/diagnostics.json).

```json
{json.dumps(result['diagnostics'], indent=2, ensure_ascii=False)}
```

Se compararon además inicios alternativos del optimizador y una semilla epidemiológica
distinta: [sensitivity.json](../{relative}/sensitivity.json).
Estos análisis son condicionales; un Jacobiano de rango dos no identifica las CI ni la historia.
No se construyen intervalos de confianza a partir de estos pesos arbitrarios.

## Comparación de horizontes

| Años | Inicio | beta_f | beta_m | J | Éxito |
|---:|---:|---:|---:|---:|---|
{horizons}

El menor J no identifica el origen epidemiológico: cambian la duración disponible y
la influencia de una semilla sintética. Los resultados dependen de CI, tasas, pesos y escalas.
La persistencia conserva trayectorias NPZ/CSV, configuración, parámetros, residuos,
objetivos, estado de 2016, versiones, huellas de ecuaciones y copia de entradas centrales.

## Preguntas para el asesor

1. ¿Qué horizonte retrospectivo conviene utilizar y cómo justificarlo?
2. ¿Es aceptable mantener constantes los parámetros de 2016 para años anteriores?
3. ¿Qué información adicional necesitamos para estimar las condiciones iniciales?
4. ¿Debemos ajustar solamente las betas o también las tasas de progresión?
5. ¿Cómo debemos interpretar los cocientes PL, PH y PrC como coeficientes efectivos?
6. ¿Cómo asegurar la correspondencia entre los registros SICAM y la población HPV16 modelada?
7. ¿Qué política de vacunación corresponde al intervalo 2016–2017?
8. ¿Qué criterio utilizar para seleccionar un horizonte si varios producen errores similares?

También deben acordarse las escalas de conteos, ponderaciones y la interpretación
de detecciones frente a eventos del modelo. Las etapas B, C y D quedan fuera del módulo.
'''
    (project/"docs"/"tr4_retrospective_least_squares.md").write_text(text, encoding="utf-8")

# Ejecuta el ejemplo, conserva su procedencia y prepara el material para clase.
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--all-horizons", action="store_true")
    parser.add_argument("--method", choices=("lsoda", "rk4"), default="lsoda")
    parser.add_argument("--rtol", type=float, default=1e-8)
    parser.add_argument("--atol", type=float, default=1e-10)
    args = parser.parse_args()
    integration_options = dict(method=args.method, rtol=args.rtol, atol=args.atol)
    project = Path(__file__).resolve().parents[1]
    root = project/"results"/"retrospective_reconstruction"/datetime.now(timezone.utc).strftime("run_%Y%m%dT%H%M%S_%fZ")
    root.mkdir(parents=True)
    dataset = recalculate(original_dataset())
    snapshot = asdict(dataset.inputs)
    content = json.dumps(snapshot, ensure_ascii=False, sort_keys=True, default=serializable)
    (root/"central_inputs.json").write_text(content, encoding="utf-8")
    metadata = {"numpy": np.__version__, "scipy": scipy.__version__, "python": platform.python_version(),
                "central_inputs_sha256": hashlib.sha256(content.encode("utf-8")).hexdigest(),
                "central_inputs": "../central_inputs.json", "timestamp_utc": datetime.now(timezone.utc).isoformat()}
    results = []
    for horizon in ([10,5,15,20,30] if args.all_horizons else [10]):
        result = run(dataset, Configuration(horizon=horizon, **integration_options))
        directory = save(result, root/f"horizon_{horizon}", metadata)
        figures(result, directory)
        results.append(result)
        print(json.dumps({"horizon": horizon, "betas": result["optimizer"].x.tolist(),
                          "cases": result["trajectory"].cases.tolist(), "J": float(2*result["optimizer"].cost)}), flush=True)
    sensitivity = []
    for label, config in [("beta_start_low", Configuration(beta_initial=(.5,.5), **integration_options)),
                          ("beta_start_high", Configuration(beta_initial=(2.,2.), **integration_options)),
                          ("initial_infection_0.2_percent", Configuration(initial=(.998,.002,0.,0.,0.,.998,.002), **integration_options))]:
        r = run(dataset, config)
        save(r, root/label, metadata)
        sensitivity.append({"scenario": label, "betas": r["optimizer"].x.tolist(),
                            "J": float(2*r["optimizer"].cost), "success": bool(r["optimizer"].success),
                            "state_2016": r["trajectory"].state_2016.tolist()})
        print(label, sensitivity[-1], flush=True)
    write_json(root/"sensitivity.json", sensitivity)
    with (root/"horizon_comparison.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f); writer.writerow(["horizon", "beta_f", "beta_m", "weighted_squared_error", "success"])
        for r in results: writer.writerow([r["configuration"].horizon, *r["optimizer"].x, 2*r["optimizer"].cost, r["optimizer"].success])
    report(results, root, project, sensitivity)
    print("RESULTS", root, flush=True)

if __name__ == "__main__":
    main()
