"""Annual incident-case accumulation from frozen, saved Tr4 trajectories.

Only quadrature and plotting: no ODE solver, calibration module or optimizer.
All output files are new, and all historical experiment files are hashed twice.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import inspect
import json
import platform

import numpy as np
import scipy
from scipy.integrate import cumulative_simpson


INDICATORS = ("HPV_f", "LSIL", "HSIL", "CC")
TITLES = {"HPV_f": "HPV femenino", "LSIL": "LSIL", "HSIL": "HSIL", "CC": "CC"}
COMPARTMENTS = ("Sf", "Vf", "If", "L", "H", "Cf", "Sm", "Im")
ATOL_CASES = 1e-3
RTOL = 1e-8


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def csv_rows(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def write_json(path, value):
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, indent=2, ensure_ascii=False, allow_nan=False)


def write_csv(path, header, rows):
    with path.open("x", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def protected_files(root, source, output):
    files = [p for p in source.rglob("*") if p.is_file() and not p.is_relative_to(output)]
    for folder in (root/"src", root/"docs"):
        files.extend(p for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(set(files))}


def compute_curves(source):
    selected = read_json(source/"selected_solution.json")
    config = read_json(source/"configuration.json")
    p, efficacy = selected["theta"], selected["conditioning"]["eV"]
    if config["vaccination_population"] != "quinquenio_15_19":
        raise ValueError("Unexpected vaccination population in the frozen experiment")
    if config["demography_mode"] != "constant_population_differentiated":
        raise ValueError("Unexpected demographic mode in the frozen experiment")
    if "LSODA" not in config["method"]:
        raise ValueError("The original trajectories must be from the LSODA experiment")
    freeze = read_json(source/"selection_freeze_manifest.json")
    if not all(hashlib.sha256((source/name).read_bytes()).hexdigest() == digest
               for name, digest in freeze.items()):
        raise ValueError("The frozen original selection has changed")
    trajectory = np.genfromtxt(source/"trajectories.csv", delimiter=",", names=True, encoding="utf-8")
    if np.any(np.diff(trajectory["t"]) <= 0):
        raise ValueError("Saved trajectory times must be strictly increasing")
    observations, denominators = {}, {}
    for phase in ("training", "validation"):
        for row in csv_rows(source/f"observations_{phase}.csv"):
            year = int(row["year"])
            denominators[year] = float(row["denominator"])
            value = float(row["observed"]) if row["observed"] else None
            observations[year, row["indicator"]] = value
    annual = {(int(row["year"]), row["indicator"]): row
              for row in csv_rows(source/"annual_predictions_2016_2023.csv")}
    curves, checks, previous_last = {}, [], None
    continuity_error = 0.
    for year in range(2016, 2024):
        start, end = year-2016, year-2015
        selection = (trajectory["t"] >= start-1e-10) & (trajectory["t"] <= end+1e-10)
        states = trajectory[selection]
        t = states["t"]-start
        if len(t) < 5 or abs(t[0]) > 1e-10 or abs(t[-1]-1) > 1e-10:
            raise ValueError(f"Insufficient saved trajectory for {year}")
        if (len(t)-1) % 4:
            raise ValueError("This verification expects a nested Simpson grid in each year")
        if not np.allclose(np.diff(t), np.diff(t)[0], rtol=0, atol=1e-10):
            raise ValueError("Saved trajectory is not uniformly sampled within the year")
        stock = np.column_stack([states[name] for name in COMPARTMENTS])
        if not np.all(np.isfinite(stock)) or np.any(stock < -1e-12):
            raise ValueError("Nonfinite or negative saved epidemiological state")
        if previous_last is not None:
            continuity_error = max(continuity_error, float(np.max(np.abs(stock[0]-previous_last))))
        previous_last = stock[-1].copy()
        nf, nm = stock[:, :6].sum(axis=1), stock[:, 6:].sum(axis=1)
        if not np.allclose(nf, 1., rtol=0, atol=1e-9) or not np.allclose(nm, 1., rtol=0, atol=1e-9):
            raise ValueError("Population totals in the saved trajectory differ from one")
        flows = np.column_stack([
            p["beta_f"]*states["Im"]/nm*(states["Sf"]+(1-efficacy)*states["Vf"]),
            p["PL"]*states["If"], p["PH"]*states["L"], p["PrC"]*states["H"]])
        cumulative = denominators[year]*cumulative_simpson(flows, x=t, axis=0, initial=0.)
        coarse = denominators[year]*cumulative_simpson(flows[::2], x=t[::2], axis=0, initial=0.)
        if not np.all(np.isfinite(cumulative)) or not np.all(cumulative[0] == 0):
            raise ValueError("Annual accumulators must start exactly at zero and remain finite")
        if np.min(np.diff(cumulative, axis=0)) < -1e-9:
            raise ValueError("A cumulative incident-case curve decreased")
        phase = "training" if year <= 2021 else "validation"
        for j, indicator in enumerate(INDICATORS):
            row = annual[year, indicator]
            observed = observations[year, indicator]
            recorded_observation = float(row["observed"]) if row["observed"] else None
            if recorded_observation != observed or row["phase"] != phase:
                raise ValueError("Saved observation/phase tables disagree")
            predicted = float(cumulative[-1, j])
            reference = float(row["predicted"])
            tolerance = ATOL_CASES+RTOL*abs(reference)
            error = predicted-reference
            passed = abs(error) <= tolerance
            check = {"year": year, "indicator": indicator, "points": len(t),
                     "reconstructed_end_cases": predicted, "reference_end_cases": reference,
                     "signed_endpoint_error_cases": error, "absolute_endpoint_error_cases": abs(error),
                     "tolerance_cases": tolerance, "passed": passed,
                     "coarse_grid_endpoint_difference_cases": float(predicted-coarse[-1, j]),
                     "max_common_grid_curve_difference_cases": float(np.max(np.abs(cumulative[::2, j]-coarse[:, j])))}
            checks.append(check)
            curves[year, indicator] = {"months": t*12, "cumulative": cumulative[:, j],
                                      "flow_cases_per_year": flows[:, j]*denominators[year],
                                      "phase": phase, "observed": observed, "predicted": predicted,
                                      "reference": reference}
            if not passed:
                raise ValueError(f"Saved-trajectory quadrature is insufficient for {year}/{indicator}: {error} cases")
    if continuity_error > 1e-12:
        raise ValueError("Saved states are discontinuous at annual boundaries")
    return curves, checks, {"saved_trajectory_points": len(trajectory),
                            "annual_state_continuity_error": continuity_error,
                            "source_ode_integrator": "LSODA", "new_ode_integrations": 0,
                            "new_optimizations": 0, "quadrature": "cumulative Simpson on saved states",
                            "endpoint_atol_cases": ATOL_CASES, "endpoint_rtol": RTOL,
                            "all_annual_endpoints_passed": all(item["passed"] for item in checks),
                            "max_absolute_endpoint_error_cases": max(item["absolute_endpoint_error_cases"] for item in checks),
                            "all_annual_curves_start_at_zero": True,
                            "all_annual_curves_nondecreasing": True,
                            "frozen_selection_matches": True}


def format_cases(value, decimals=1):
    return f"{value:,.{decimals}f}".replace(",", " ")


def figures(output, curves):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    from matplotlib.ticker import FuncFormatter
    names = []
    for indicator in INDICATORS:
        fig, axes = plt.subplots(2, 4, figsize=(18, 9), sharex=True, sharey=True)
        maximum = max(max(curves[year, indicator]["predicted"], curves[year, indicator]["observed"] or 0.)
                      for year in range(2016, 2024))
        for year, ax in zip(range(2016, 2024), axes.flat):
            item = curves[year, indicator]
            training = item["phase"] == "training"
            color, background = ("#1664a5", "#f3f8fc") if training else ("#c65a09", "#fff3e5")
            ax.set_facecolor(background)
            ax.plot(item["months"], item["cumulative"], color=color, linewidth=2)
            ax.plot([12], [item["predicted"]], "o", color=color, markeredgecolor="white",
                    markersize=7, markeredgewidth=.8, clip_on=False, zorder=5)
            text = f"Predicho: {format_cases(item['predicted'])}"
            if item["observed"] is not None:
                observed = item["observed"]
                ax.axhline(observed, color="#424242", linestyle="--", linewidth=1.35)
                difference = 100*(item["predicted"]-observed)/observed
                text += f"\nSICAM: {format_cases(observed, 0)}\nΔ: {difference:+.2f}%"
            else:
                text += "\nSin observación SICAM\nΔ: no aplica"
            ax.text(.035, .97, text, transform=ax.transAxes, ha="left", va="top", fontsize=9.5,
                    bbox={"boxstyle": "round,pad=.35", "facecolor": "white", "edgecolor": "#d5d5d5", "alpha": .94})
            phase = "Entrenamiento" if training else "Validación"
            ax.set_title(f"{year} · {phase}", fontsize=11.5, color=color, pad=9)
            ax.set_xlim(0, 12)
            ax.set_xticks([0, 3, 6, 9, 12])
            ax.tick_params(axis="x", labelbottom=True)
            ax.set_ylim(0, 1.38*maximum)
            ax.yaxis.set_major_formatter(FuncFormatter(lambda number, position: f"{number:,.0f}".replace(",", " ")))
            ax.grid(alpha=.2, linewidth=.6)
            ax.set_xlabel("Meses desde el inicio del año", fontsize=9.5)
        for ax in axes[:, 0]:
            ax.set_ylabel("Casos nuevos acumulados en el año", fontsize=10)
        fig.suptitle(f"Tr4 · {TITLES[indicator]} — acumulación anual de casos nuevos", fontsize=17, y=.97)
        fig.text(.5, .915, "Cada curva comienza en cero; los ocho estados epidemiológicos mantienen su continuidad.",
                 ha="center", fontsize=10.5)
        handles = [Line2D([], [], color="#1664a5", linewidth=2, label="Curva Tr4: entrenamiento"),
                   Line2D([], [], color="#c65a09", linewidth=2, label="Curva Tr4: validación"),
                   Line2D([], [], color="#424242", linestyle="--", label="SICAM: total anual observado"),
                   Line2D([], [], color="#424242", marker="o", linestyle="None", label="Tr4: total acumulado al mes 12")]
        fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(.5, .067), ncol=4,
                   frameon=False, fontsize=10)
        fig.text(.5, .032, "La línea SICAM es una referencia del total anual, no una trayectoria mensual medida.  "
                 "Δ = 100 × (predicho − observado) / observado.", ha="center", fontsize=10)
        fig.subplots_adjust(left=.065, right=.98, bottom=.19, top=.855, hspace=.5, wspace=.18)
        for extension in ("png", "pdf", "svg"):
            path = output/f"{indicator}_annual_accumulation.{extension}"
            if path.exists():
                raise FileExistsError(path)
            fig.savefig(path, dpi=180, metadata={"Creator": "Tr4 annual accumulation visualization"})
            names.append(path.name)
        plt.close(fig)
    return names


def run(source, output=None, report=None):
    root = Path(__file__).resolve().parents[1]
    source = Path(source).resolve()
    output = Path(output).resolve() if output else source/"annual_accumulation_visualization"
    report = Path(report).resolve() if report else root/"docs/tr4_annual_accumulation_visualization.md"
    if output.exists() or report.exists():
        raise FileExistsError("Visualization output and report must be new; existing files are preserved")
    before = protected_files(root, source, output)
    curves, checks, summary = compute_curves(source)
    output.mkdir(parents=True, exist_ok=False)
    write_json(output/"historical_hashes_before.json", before)
    comparison, curve_rows = [], []
    for year in range(2016, 2024):
        for indicator in INDICATORS:
            item = curves[year, indicator]
            observed, predicted = item["observed"], item["predicted"]
            difference = predicted-observed if observed is not None else None
            comparison.append([year, indicator, item["phase"], predicted, observed, difference,
                               abs(difference) if difference is not None else None,
                               100*difference/observed if observed is not None else None])
            curve_rows.extend([year, indicator, item["phase"], float(month), float(value), float(flow)]
                              for month, value, flow in zip(item["months"], item["cumulative"], item["flow_cases_per_year"]))
    header = ["year", "indicator", "phase", "predicted_cumulative_end_cases", "observed_sicam_cases",
              "signed_difference_cases", "absolute_difference_cases", "percent_difference"]
    write_csv(output/"annual_comparison.csv", header, comparison)
    write_csv(output/"annual_cumulative_curves.csv",
              ["year", "indicator", "phase", "months_in_year", "cumulative_cases", "flow_cases_per_year"], curve_rows)
    write_csv(output/"endpoint_checks.csv", list(checks[0]), [[item[key] for key in checks[0]] for item in checks])
    paths = figures(output, curves)
    summary.update({"figures": paths, "comparison_rows": len(comparison), "curve_rows": len(curve_rows),
                    "saved_points_per_year": 101, "observation_cells": sum(row[4] is not None for row in comparison),
                    "newly_selected_parameters": False,
                    "versions": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__},
                    "source": source.relative_to(root).as_posix(), "output": output.relative_to(root).as_posix()})
    changed = [name for name, digest in before.items()
               if not (root/name).exists() or hashlib.sha256((root/name).read_bytes()).hexdigest() != digest]
    summary["preservation"] = {"protected_files": len(before), "changed_or_missing": changed, "passed": not changed}
    if changed:
        raise RuntimeError("A protected historical file changed: "+str(changed))
    write_json(output/"verification.json", summary)
    # Exclusive creation makes reruns safe. The CSV remains the full-precision comparison.
    relative = "../"+output.relative_to(root).as_posix()
    table = ["| Año | Indicador | Fase | Predicho | SICAM | Diferencia absoluta | Diferencia, % |",
             "|---|---|---|---:|---:|---:|---:|"]
    for year, indicator, phase, predicted, observed, signed, absolute, percent in comparison:
        table.append(f"| {year} | {TITLES[indicator]} | {'Entrenamiento' if phase == 'training' else 'Validación'} | "
                     f"{predicted:.2f} | {observed:.0f} | {absolute:.2f} | {percent:+.2f} |" if observed is not None else
                     f"| {year} | {TITLES[indicator]} | Entrenamiento | {predicted:.2f} | Sin observación SICAM | — | — |")
    images = "\n\n".join(f"![{TITLES[name]}: acumulación anual]({relative}/{name}_annual_accumulation.png)\n\n"
                           f"[PDF]({relative}/{name}_annual_accumulation.pdf) · [SVG]({relative}/{name}_annual_accumulation.svg)"
                           for name in INDICATORS)
    body = f"""# Tr4 — Visualización de casos nuevos acumulados por año

Fecha: 9 de noviembre de 2026. Fuente: primer experimento `run_20261109_1c0e0fe1`. Esta entrega solo reconstruye integrales y genera visualizaciones; no ejecuta simulaciones, calibraciones ni selección de parámetros.

Se crearon cuatro figuras, una por indicador, con ocho paneles anuales de 2016–2023 en cuadrícula 2 × 4. Azul identifica entrenamiento 2016–2021 y naranja validación 2022–2023. Los ocho estados originales mantienen su continuidad; únicamente los acumuladores de eventos comienzan en cero al inicio de cada año.

## Lectura de las figuras

El eje horizontal muestra meses transcurridos dentro del año (0–12). La curva continua es el número esperado de casos nuevos acumulados del modelo desde ese inicio anual. El marcador del mes 12 muestra su total anual predicho. La línea horizontal discontinua representa el **total anual registrado por SICAM**; no es una medición mensual, un acumulador observado ni una trayectoria mensual reconstruida. La posición del cruce con esa línea tampoco estima el momento real de detección de los casos SICAM.

Cada panel anota predicción final, conteo anual observado y diferencia porcentual firmada `100·(predicho−observado)/observado`. Una diferencia positiva indica sobreestimación; una negativa, subestimación. En CC 2016 se presenta exclusivamente el modelo y el rótulo **Sin observación SICAM**, sin usar el CC reconstruido como observación. Las curvas del modelo pueden tener fracciones de caso porque representan valores esperados, no historias individuales.

## Reconstrucción y comprobación

`trajectories.csv` contiene {summary['saved_trajectory_points']} estados temporales, con 101 puntos por año (paso 0.01 años, equivalente a 0.12 meses). No contiene acumuladores anuales densos guardados; se reconstruyeron a partir de esos estados y de las tasas congeladas, sin volver a integrar la EDO. Se usaron los flujos originales:

`q_f=beta_f·Im/Nm·[Sf+(1−eV)·Vf]`, `q_L=PL·If`, `q_H=PH·L`, `q_C=PrC·H`.

Para cada intervalo anual, la cuadratura acumulada de Simpson se multiplicó por `Pob_F(y)` de las tablas de observación originales. Cada integral inicia exactamente en cero; no se suman eventos de años previos. Los conteos SICAM no entran en la construcción de las curvas: solo se usan después para líneas de referencia, anotaciones y comparación.

Se conservaron los estados producidos con LSODA, `quinquenio_15_19`, demografía `constant_population_differentiated` y los cierres originales de 2021 y 2023. No se interpolaron nuevos estados ni se aplicaron correcciones o reescalamientos para hacer coincidir los totales. La comprobación compara la reconstrucción con `annual_predictions_2016_2023.csv`, no con SICAM.

Las **32 terminaciones anuales** pasaron la tolerancia `|reconstruido−referencia| ≤ 0.001 casos + 1e−8·|referencia|`. La mayor diferencia fue **{summary['max_absolute_endpoint_error_cases']:.9f} casos**. También se verificaron finitud, acumuladores no decrecientes, inicio cero y continuidad de los ocho estados entre años (diferencia máxima {summary['annual_state_continuity_error']:.1g}). La comparación adicional con una malla de la mitad de puntos se guarda como diagnóstico de cuadratura; no es un intervalo de incertidumbre epidemiológica.

Se comprobaron las huellas de {len(before)} archivos históricos/centrales protegidos: ninguno cambió. Los nuevos archivos se guardan únicamente en el subdirectorio independiente y este informe. El script reproducible añadido en `examples` rechaza destinos que ya existan. No se importan el calibrador, un integrador de EDO ni optimizadores.

## Figuras

{images}

## Comparación al finalizar cada año

La diferencia absoluta de la tabla es `|predicho−SICAM|`; el porcentaje conserva el signo. Los CSV incluyen también la diferencia firmada en casos y los valores con precisión completa.

{chr(10).join(table)}

## Archivos reproducibles

- [Comparación anual completa]({relative}/annual_comparison.csv).
- [Puntos de las 32 curvas y sus flujos]({relative}/annual_cumulative_curves.csv).
- [Comprobación de los valores finales y malla reducida]({relative}/endpoint_checks.csv).
- [Verificación y preservación]({relative}/verification.json).
- [Script de generación](../examples/tr4_annual_accumulation_visualization.py).

Esta visualización conserva las discrepancias del primer experimento; no constituye un ajuste nuevo ni resuelve sus limitaciones epidemiológicas. Para regenerarla, ejecutar el script con `--source` apuntando a la ejecución original y proporcionar destinos nuevos mediante `--output` y `--report`.
"""
    with report.open("x", encoding="utf-8") as handle:
        handle.write(body)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--report", type=Path)
    arguments = parser.parse_args()
    print(json.dumps(run(arguments.source, arguments.output, arguments.report), ensure_ascii=False, indent=2))
