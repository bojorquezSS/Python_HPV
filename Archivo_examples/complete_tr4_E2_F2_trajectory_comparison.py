"""Complete the archived E2/F2 diagnosis without overwriting any prior artifact.

Run the original independent audit first if artifact_checks.json is absent.
Only the original comparison's arithmetic functions are reused; its main,
plotting, simulation and calibration routines are never called.
"""
import argparse
import csv
from datetime import datetime, timezone
import math
from pathlib import Path

import tr4_E2_F2_trajectory_comparison as comparison


ROOT = comparison.ROOT
OUT = comparison.OUTPUT
COMPLETION = OUT / 'completion'
REPORT = ROOT / 'docs/tr4_E2_F2_trajectory_comparison_completed.md'
INDICATORS = comparison.INDICATORS
MODELS = ('E2', 'F2')


def read(name):
    return comparison.read_csv(OUT / name)


def verify_rows(name, expected):
    """Compare every cell, including missing values and categorical labels."""
    with (OUT / name).open(encoding='utf-8-sig', newline='') as handle:
        reader = csv.reader(handle)
        header = next(reader)
        actual = list(reader)
    assert len(actual) == len(expected), (name, len(actual), len(expected))
    for index, (row, values) in enumerate(zip(actual, expected), start=2):
        assert len(row) == len(values) == len(header), (name, index)
        for field, saved, value in zip(header, row, values):
            if value is None:
                valid = saved == ''
            elif isinstance(value, (str, bool)):
                valid = saved == str(value)
            else:
                valid = math.isclose(float(saved), float(value), rel_tol=1e-12, abs_tol=1e-10)
            assert valid, (name, index, field, saved, value)
    return {'filename': name, 'rows': len(actual), 'columns': len(header), 'passed': True}


def verify_tables(result):
    checks = []
    for name, key in (
        ('annual_level_errors.csv', 'annual'), ('level_metrics.csv', 'levels'),
        ('interannual_changes_long.csv', 'changes'), ('shape_metrics.csv', 'shapes'),
        ('event_comparison.csv', 'events'), ('normalized_series.csv', 'normalized'),
        ('descriptive_criterion_comparison.csv', 'winners'),
    ):
        checks.append(verify_rows(name, result[key]))
    checks.append(verify_rows('normalized_shape_metrics.csv', [
        [model, indicator, row['year'], row['observed_base'], row['predicted_base'], row['RMSE'], row['MAE']]
        for (model, indicator), row in result['norm_map'].items()
    ]))
    wide = []
    events = []
    pointwise = []
    tallies = []
    decomposition = []
    annual = {(r[0], r[1], r[2]): r for r in result['annual']}
    changes = {(r[0], r[1], r[3]): r for r in result['changes']}
    event_map = {(r[0], r[1], r[4]): r for r in result['events']}
    gain = result['J_totals']['E2'] - result['J_totals']['F2']
    for indicator in INDICATORS:
        for year in range(2018 if indicator == 'CC' else 2017, 2024):
            a, b = (changes[m, indicator, year] for m in MODELS)
            wide.append([indicator, a[2], year, a[4], a[5], b[5], a[7], b[7], a[8], b[8],
                         a[9], b[9], a[10], a[11], b[11], a[12], b[12], a[13], b[13]])
        for year in (2020, 2022, 2023):
            a, b = (event_map[m, indicator, year] for m in MODELS)
            events.append([comparison.TITLES[indicator], a[2],
                           comparison.winner(a[9], b[9]), comparison.winner(a[14], b[14]),
                           comparison.winner(a[10], b[10])])
        counts = {'E2': 0, 'F2': 0, 'Empate': 0}
        for year in comparison.YEARS:
            a, b = (annual[m, year, indicator] for m in MODELS)
            preferred = 'Sin observación' if a[4] is None else comparison.winner(a[6], b[6])
            if a[4] is not None:
                counts[preferred] += 1
            pointwise.append([year, indicator, a[4], a[3], b[3], a[6], b[6], preferred])
        tallies.append([indicator, sum(counts.values()), counts['E2'], counts['F2'], counts['Empate']])
        a, b = (result['metric_map'][m, indicator]['J_bal'] for m in MODELS)
        decomposition.append([indicator, a, b, a-b, 100*(a-b)/gain if gain else None])
    for name, rows in (
        ('interannual_changes_comparison.csv', wide), ('event_criterion_comparison.csv', events),
        ('pointwise_level_comparison.csv', pointwise), ('pointwise_level_summary.csv', tallies),
        ('objective_difference_decomposition.csv', decomposition),
    ):
        checks.append(verify_rows(name, rows))
    assert len(checks) == 13
    assert math.isclose(sum(r[3] for r in decomposition), gain, abs_tol=1e-14)
    return checks, pointwise, tallies, decomposition


def write_report(result, pointwise, tallies, decomposition, audit, inventory):
    gain = result['J_totals']['E2'] - result['J_totals']['F2']
    percentage = 100 * gain / result['J_totals']['E2']
    point_table = comparison.table(
        ['Año', 'Indicador', 'SICAM', 'E2', 'F2', 'Error absoluto E2', 'Error absoluto F2', 'Más próximo'],
        [[*r[:2], 'Sin observación' if r[2] is None else r[2], *r[3:]] for r in pointwise])
    tally_table = comparison.table(
        ['Indicador', 'Años observados', 'E2 más próximo', 'F2 más próximo', 'Empates'], tallies)
    # Six decimal places retain the small HPV contribution and its negative gain.
    decomposition_table = comparison.table(
        ['Indicador', 'J_bal E2', 'J_bal F2', 'Reducción E2−F2', '% de reducción neta'],
        [[r[0], *(f'{v:.6f}' for v in r[1:4]), f'{r[4]:.3f}'] for r in decomposition])
    delivery_table = comparison.table(
        ['Archivo', 'Tipo', 'Filas de datos', 'Ruta completa de Windows'],
        [[r[0], r[1], r[2] if r[2] is not None else 'No aplica', f'`{r[3]}`'] for r in inventory])
    introduction = f'''# Tr4 — Diagnóstico E2–F2 frente a SICAM: informe completado

## Estado recuperado y trabajo completado

Al retomar el diagnóstico se revisaron íntegramente `examples/tr4_E2_F2_trajectory_comparison.py` y `examples/audit_tr4_E2_F2_trajectory_comparison.py`. El primero ya implementaba la lectura de fuentes congeladas, la reproducción de J_bal, los errores de nivel, los cambios interanuales, las tres ventanas de caída/recuperación, la normalización, las seis figuras y el informe. Entre las salidas de ambos scripts estaban presentes: **14 CSV, seis PNG y el informe original**.

El segundo implementaba una auditoría aritmética independiente y tres tablas adicionales: comparación por año, recuento de años más próximos a SICAM y descomposición de la reducción de J_bal. Esas tres tablas ya estaban guardadas, pero **faltaba `artifact_checks.json`**, evidencia de finalización de la auditoría. Tampoco estaban integradas en el informe. No faltaban PNG de los seis previstos: se comprobaron y conservaron, sin regenerarlos.

Se ejecutó la auditoría pendiente, se contrastaron todas las celdas de las **13 tablas de resultados** contra los cálculos sobre las predicciones archivadas, y se integraron las tres tablas complementarias y las conclusiones en este informe. Estas 13 tablas incluyen las comparaciones de criterios y eventos. El CSV restante es el inventario de figuras, validado por la auditoría y por sus archivos.

El informe anterior, los dos scripts previos, todos sus CSV/PNG y los experimentos E2/F2 permanecen intactos. Esta versión conserva íntegro el cuerpo del informe anterior y añade el cierre. No se ejecutaron simulaciones ni optimizaciones ni se cambiaron ecuaciones, parámetros, condiciones iniciales, pesos o candidatos.

## Conclusiones de la comparación

**F2 reduce J_bal de {result['J_totals']['E2']:.9f} a {result['J_totals']['F2']:.9f}: {percentage:.3f} %. E2 conserva el menor error de nivel para HPV femenino.** F2 tiene menor RMSE, MAE y MAPE para LSIL, HSIL y CC. Los signos de los cambios anuales concordantes pasan de 14/27 en E2 a 19/27 en F2. Esto describe los mismos datos utilizados en los ajustes originales, sin validación independiente ni selección nueva de modelos.

La forma temporal depende del criterio. E2 tiene menor error de crecimiento en puntos porcentuales para HPV, LSIL y HSIL; F2 para CC. El RMSE de las series divididas por su propia base favorece E2 en HPV y LSIL, y F2 en HSIL y CC. En LSIL la ventaja de E2 en crecimiento es pequeña (66.378 frente a 66.583 pp); no demuestra una diferencia estadísticamente significativa. Dividir por bases diferentes oculta el error de nivel inicial y no cambia los resultados en casos absolutos.

F2 aproxima mejor la caída 2019→2020 de los cuatro indicadores por error de cambio en casos, aunque los dos modelos subestiman el tamaño de las cuatro caídas. Ambos predicen descensos de los cuatro indicadores entre 2020 y 2021 cuando SICAM registra aumentos: ninguno reproduce el sentido de esa recuperación.

En 2021→2022, F2 acierta los cuatro sentidos de recuperación; E2 sólo HPV. Sin embargo, F2 exagera los cuatro aumentos. En LSIL predice +20,037.748 casos frente a +6,096 observados: su error de cambio (13,941.748) supera el de E2 (9,822.956), aunque E2 se equivoca de dirección. En HSIL y CC F2 sí reduce ese error de cambio.

En 2022→2023 ambos modelos aciertan el aumento de HPV, pero predicen descensos de LSIL, HSIL y CC frente a aumentos observados. E2 tiene menor error de cambio en casos en los cuatro indicadores durante ese último intervalo; F2 sigue más próximo al **nivel final** de LSIL, HSIL y CC. Esta distinción explica por qué una curva puede mejorar el objetivo de ajuste y conservar discrepancias visibles en su evolución anual. No se infiere un mecanismo epidemiológico a partir de estos residuos.

## Comparación de cercanía por año

{tally_table}

F2 queda más próximo en 20 de los 31 datos observados y E2 en 11. En HPV hay cuatro años a favor de cada uno, pero E2 tiene menor RMSE y MAE: contar años no mide el tamaño de los errores. No se agrega este recuento al objetivo original.

{point_table}

CC 2016 conserva ambas predicciones, sin imputar observación ni error. Los cambios de CC comienzan en 2017→2018 y su normalización utiliza 2017.

## De dónde procede la reducción del objetivo original

{decomposition_table}

La reducción neta es {gain:.9f}. CC explica el 72.673 % y HSIL el 20.869 % de esa reducción; LSIL aporta 7.674 %, mientras el empeoramiento de HPV resta 1.216 %. Son diferencias algebraicas entre los aportes del **J_bal original**, con las mismas escalas y pesos. El porcentaje negativo de HPV es necesario para que los aportes netos sumen 100 %; no se convierte en una mejora ni se toma su valor absoluto.

## Auditoría, preservación y reproducción

La auditoría independiente terminó con `passed=true`: {audit['historical_files_unchanged']} archivos históricos conservan sus SHA-256; hay 31 observaciones por modelo, 54 filas de cambios interanuales, 62 filas normalizadas, seis PNG válidos y 12 paneles registrados. El cierre verifica además las tablas de eventos, las métricas normalizadas, las comparaciones por criterio, las tres tablas complementarias y las contribuciones originales de J_bal, además de conservar hashes de todos los entregables previos.

La comprobación adicional reutiliza exclusivamente las funciones aritméticas `prepare_data()` y `calculate()` del generador original; no se presenta como un segundo cálculo independiente. La independencia aritmética corresponde al script `audit_tr4_E2_F2_trajectory_comparison.py`. Los hashes y los controles de coordenadas documentan la procedencia; la inspección visual confirma títulos, etiquetas, leyendas y tratamiento de CC 2016.

Evidencia original: `{OUT / 'artifact_checks.json'}`.

Evidencia de cierre: `{COMPLETION / 'completion_checks.json'}`.

Inventario con rutas, filas y hashes: `{COMPLETION / 'delivery_inventory.csv'}`.

Informe final: `{REPORT}`.

Informe anterior conservado: `{comparison.REPORT}`.

El generador original utiliza creación exclusiva y no debe ejecutarse sobre sus destinos existentes. El auditor original también crea `artifact_checks.json` una sola vez. Para volver a verificar este cierre sin sobrescribir archivos, desde la raíz del proyecto:

```powershell
& '.\\.venv\\Scripts\\python.exe' -B 'examples/complete_tr4_E2_F2_trajectory_comparison.py' --verify-only
```

## Inventario exacto de tablas y figuras conservadas

{delivery_table}

## Cuerpo íntegro del informe previo

'''
    original = comparison.REPORT.read_text(encoding='utf-8')
    with REPORT.open('x', encoding='utf-8') as handle:
        handle.write(introduction + original)


def verify_preserved(before):
    changed = [name for name, digest in before.items()
               if not (ROOT / name).is_file() or comparison.sha(ROOT / name) != digest]
    assert not changed, changed


def main(verify_only=False):
    assert __debug__, 'Run without Python -O: assertions are verification checks'
    audit = comparison.load(OUT / 'artifact_checks.json')
    assert audit['passed'] and audit['simulations'] == audit['optimizations'] == 0
    assert comparison.sha(comparison.REPORT) == audit['report_sha256']
    assert comparison.sha(ROOT / 'examples/audit_tr4_E2_F2_trajectory_comparison.py') == audit['audit_script_sha256']
    provenance = comparison.load(OUT / 'provenance.json')
    assert comparison.sha(Path(comparison.__file__)) == provenance['script_sha256']
    for name, digest in provenance['source_sha256'].items():
        assert comparison.sha(ROOT / name) == digest, name
    for name, digest in audit['figure_sha256'].items():
        assert comparison.sha(OUT / 'figures' / name) == digest, name
    print('Verifying frozen inputs and every numeric table; no solver or optimizer', flush=True)
    predictions, observed, weights, scales, selected, _ = comparison.prepare_data()
    result = comparison.calculate(predictions, observed, weights, scales, selected)
    checks, pointwise, tallies, decomposition = verify_tables(result)
    if verify_only:
        verify_preserved(comparison.load(COMPLETION / 'preservation_before.json'))
        final = comparison.load(COMPLETION / 'completion_checks.json')
        for name, digest in final['new_artifact_sha256'].items():
            assert comparison.sha(ROOT / name) == digest, name
        # Recheck the complete historical baseline, not just the final audit flag.
        verify_preserved(comparison.load(OUT / 'preservation_before.json'))
        print({'passed': True, 'verified_numeric_tables': len(checks), 'files_written': 0}, flush=True)
        return
    assert not COMPLETION.exists() and not REPORT.exists(), 'Completion already exists; use --verify-only'
    prior_paths = [p for p in OUT.rglob('*') if p.is_file()]
    prior_paths += [comparison.REPORT, Path(comparison.__file__),
                    ROOT / 'examples/audit_tr4_E2_F2_trajectory_comparison.py']
    before = {p.relative_to(ROOT).as_posix(): comparison.sha(p) for p in prior_paths}
    COMPLETION.mkdir()
    comparison.write_json(COMPLETION / 'preservation_before.json', before)
    inventory = []
    for path in sorted(OUT.glob('*.csv')):
        inventory.append([path.name, 'CSV conservado', len(read(path.name)), str(path), comparison.sha(path)])
    for row in read('figure_inventory.csv'):
        path = OUT / 'figures' / row['filename']
        inventory.append([path.name, 'PNG conservado', None, str(path), comparison.sha(path)])
    comparison.write_csv(COMPLETION / 'delivery_inventory.csv',
                         ['filename', 'type', 'data_rows', 'windows_path', 'sha256'], inventory)
    write_report(result, pointwise, tallies, decomposition, audit, inventory)
    verify_preserved(before)
    for name, digest in provenance['source_sha256'].items():
        assert comparison.sha(ROOT / name) == digest, name
    new_paths = [REPORT, COMPLETION / 'delivery_inventory.csv',
                 COMPLETION / 'preservation_before.json', Path(__file__).resolve()]
    comparison.write_json(COMPLETION / 'completion_checks.json', {
        'passed': True, 'completed_utc': datetime.now(timezone.utc).isoformat(),
        'independent_audit': str(OUT / 'artifact_checks.json'),
        'historical_files_verified_by_independent_audit': audit['historical_files_unchanged'],
        'previous_diagnostic_files_preserved': len(before),
        'numeric_tables_verified': checks, 'figures_preserved': 6,
        'source_hashes_verified_before_and_after': True, 'simulations': 0, 'optimizations': 0,
        'archived_J_bal_reproduced': result['J_totals'],
        'new_artifact_sha256': {p.relative_to(ROOT).as_posix(): comparison.sha(p) for p in new_paths},
    })
    print({'passed': True, 'report': str(REPORT), 'tables_verified': len(checks),
           'previous_files_preserved': len(before), 'figures_preserved': 6}, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-only', action='store_true')
    main(parser.parse_args().verify_only)
