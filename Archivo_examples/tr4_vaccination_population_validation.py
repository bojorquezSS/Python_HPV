"""Compara ambos selectores con entradas idénticas, sin ajustes y con referencia anterior protegida."""
from hpv.utils.result_paths import resolve_result_path
from pathlib import Path
import csv
import hashlib
import io
import json
import sys
import time
import types
import unittest
from unittest.mock import patch
import numpy as np
from hpv.models.tr4 import adapt_parameters,initial_conditions,derivatives
from hpv.models.tr4.central_inputs import central_inputs
from hpv.models.tr4.simulation import simulate,validate_result
from hpv.models.tr4.stage2_diagnostics import incidence_flows
from hpv.utils import vaccination_schedule
from hpv.utils.integration import integrate_ode


# Guarda artefactos nuevos y rechaza sobrescrituras de resultados.
def write_json(path,value):
    with path.open('x',encoding='utf-8') as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2,allow_nan=False)


# Guarda tablas de tasas, estados e incidencias en archivos nuevos.
def write_csv(path,header,rows):
    with path.open('x',encoding='utf-8',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(header)
        writer.writerows(rows)


# Ejecuta las pruebas elegidas con barreras que prohíben ajustes auxiliares o de Tr4.
def focused_tests(root,output):
    suite=unittest.TestSuite()
    for pattern in ('test_tr4.py','test_tr4_simulation.py','test_tr4_vaccination_population.py','test_vaccination_schedule.py'):
        suite.addTests(unittest.defaultTestLoader.discover(str(root/'tests'),pattern=pattern))
    log=io.StringIO()
    with patch('scipy.optimize.least_squares',side_effect=AssertionError('No optimization authorized')) as optimizer, \
         patch('numpy.polyfit',side_effect=AssertionError('No antibody fit authorized')) as antibody:
        result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    with (output/'focused_tests.txt').open('x',encoding='utf-8') as stream:
        stream.write(log.getvalue())
    summary={'tests_run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),
             'least_squares_calls':optimizer.call_count,'antibody_fit_calls':antibody.call_count}
    write_json(output/'test_summary.json',summary)
    if not result.wasSuccessful():
        raise AssertionError(log.getvalue())
    return summary


# Integra los mismos ocho estados y acumula incidencias sobre esa misma trayectoria.
def incidence_run(parameters,ci,mode):
    grid=np.linspace(0,8,801)
    # Usa el mismo objeto de parámetros en las derivadas y los cinco flujos de incidencia.
    def augmented(t,z):
        p=parameters.at_time(t)
        return np.r_[derivatives(z[:8],p,demography_mode=mode),incidence_flows(z[:8],p)]
    states=integrate_ode(augmented,np.r_[ci.state,np.zeros(5)],grid,method='lsoda',rtol=1e-10,atol=1e-13,breakpoints=np.arange(1,9))
    annual=np.diff(states[np.arange(0,801,100),8:],axis=0)
    assert np.all(np.isfinite(states)) and np.min(states)>=-2e-12 and np.min(annual)>=-2e-12
    balance=max(float(np.max(abs(states[:,:6].sum(1)-1))),float(np.max(abs(states[:,6:8].sum(1)-1))))
    assert balance<1e-9
    return grid,states,annual,{'min_state':float(states[:,:8].min()),'max_population_error':balance}


# Genera figuras científicas separando casos incidentes de stocks normalizados.
def figures(output,grid,runs,den):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,2,figsize=(12,8),constrained_layout=True)
    for ax,(label,index) in zip(axes.flat,(('HPV femenino',0),('LSIL',2),('HSIL',3),('CC',4))):
        for name,value in runs.items():
            ax.plot(np.arange(2016,2024),value['annual'][:,index]*den,marker='o',label=name)
        ax.set(xlabel='Año',ylabel='Casos incidentes anuales equivalentes SICAM',title=label)
        ax.grid(alpha=.2)
        ax.legend()
    fig.savefig(output/'annual_incidence.png',dpi=160)
    plt.close(fig)
    fig,axes=plt.subplots(2,3,figsize=(13,8),constrained_layout=True)
    for ax,(state,index) in zip(axes.flat,(('Sf',0),('Vf',1),('If',2),('L',3),('H',4),('Cf',5))):
        for name,value in runs.items():
            ax.plot(2016+grid,value['states'][:,index],label=name)
        ax.set(xlabel='Año',ylabel='Stock normalizado',title=state)
        ax.grid(alpha=.2)
        ax.legend()
    fig.savefig(output/'state_trajectories.png',dpi=160)
    plt.close(fig)


# Compara contra el adaptador anterior y conserva explícitamente la política histórica.
def run(output):
    started=time.perf_counter()
    root=Path.cwd()
    output=Path(output).resolve()
    if (output/'comparison_summary.json').exists():
        raise FileExistsError('Validation already exists')
    output.mkdir(parents=True,exist_ok=True)
    reference=resolve_result_path(root/'results/tr4_vaccination_population_selector/validation_20261109', prefer_existing=True)
    if not (output/'baseline_parameters.py.txt').exists():
        with (output/'baseline_parameters.py.txt').open('xb') as stream:
            stream.write((reference/'baseline_parameters.py.txt').read_bytes())
        before={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest()
                for folder in ('src','tests','docs','examples','results') for p in (root/folder).rglob('*')
                if p.is_file() and '__pycache__' not in p.parts and output not in p.parents}
        write_json(output/'preservation_before.json',before)
    tests=focused_tests(root,output)
    g=central_inputs()
    ci=initial_conditions(g)
    schedule=vaccination_schedule(scenario='historical_then_fixed',case=0)
    frozen=json.loads((resolve_result_path(root/'results/tr4_stage2_initial_conditions/diagnostic_20261105/configuration.json', prefer_existing=True)).read_text(encoding='utf-8'))
    bf,bm=frozen['betas']['anchor2016']
    common=dict(beta_f=bf,beta_m=bm,beta_source='Stage 2A fixed anchor2016; no recalculation or fitting',vaccination_schedule=schedule)
    # Carga solamente la copia anterior del adaptador, sin leer ni ejecutar MATLAB.
    legacy=types.ModuleType('hpv.models.tr4._selector_validation_baseline')
    legacy.__package__='hpv.models.tr4'
    sys.modules[legacy.__name__]=legacy
    exec(compile((output/'baseline_parameters.py.txt').read_text(encoding='utf-8'),'baseline_parameters.py.txt','exec'),legacy.__dict__)
    old=legacy.adapt_parameters(g,**common)
    total=adapt_parameters(g,**common,vaccination_population='poblacion_total')
    weighted=adapt_parameters(g,**common,vaccination_population='quinquenio_15_19')
    for name in old.values:
        np.testing.assert_array_equal(old.values[name],total.values[name])
        if name!='k_f':
            np.testing.assert_array_equal(total.values[name],weighted.values[name])
    for name,value in frozen['parameters'].items():
        if name in ('beta_f','beta_m'):
            continue
        actual=total.values[name]
        np.testing.assert_array_equal(np.asarray(actual)[:8] if np.ndim(actual) else actual,value)
    np.testing.assert_array_equal(ci.state[1:6],list(frozen['initial_reference'].values())[:5])
    mode='constant_population_differentiated'
    options=dict(step=.01,duration=8,demography_mode=mode,rtol=1e-10,atol=1e-13)
    base=simulate(old,ci,**options)
    original=simulate(total,ci,**options)
    new=simulate(weighted,ci,**options)
    np.testing.assert_array_equal(base.states,original.states)
    grid,old_aug,old_annual,_=incidence_run(old,ci,mode)
    runs={}
    for label,p,ordinary in (('poblacion_total',total,original),('quinquenio_15_19',weighted,new)):
        t,states,annual,check=incidence_run(p,ci,mode)
        validation=validate_result(ordinary,negative_tolerance=2e-12)
        assert validation['finite'] and validation['nonnegative_within_tolerance']
        assert max(validation['max_total_change_f'],validation['max_total_change_m'])<1e-9
        difference=float(np.max(abs(states[:,:8]-ordinary.states)))
        assert difference<2e-7
        check.update(validation=validation,max_8_vs_13_state_integration_difference=difference)
        runs[label]={'states':states[:,:8],'annual':annual,'checks':check}
    np.testing.assert_array_equal(old_aug[:,:8],runs['poblacion_total']['states'])
    np.testing.assert_array_equal(old_annual,runs['poblacion_total']['annual'])
    den=g.inputs.original_data['sicam']['Pob_F']
    indicators=(('HPV_f',0),('LSIL',2),('HSIL',3),('CC',4))
    annual_rows=[]
    for year in range(8):
        for indicator,index in indicators:
            a=runs['poblacion_total']['annual'][year,index]
            b=runs['quinquenio_15_19']['annual'][year,index]
            annual_rows.append([2016+year,indicator,float(a),float(b),float(a*den[year]),float(b*den[year]),float((b-a)*den[year]),float(100*(b/a-1))])
    write_csv(output/'annual_incidence_comparison.csv',['year','indicator','total_normalized','quinquenio_normalized','total_cases','quinquenio_cases','difference_cases','relative_difference_percent'],annual_rows)
    rate_rows=[[2016+j,float(schedule.coverage_f[j]),float(total.values['k_f'][j]),float(weighted.metadata['vaccination_population']['weights'][j]),float(weighted.values['k_f'][j])] for j in range(25)]
    write_csv(output/'vaccination_rates_2016_2040.csv',['year','coverage_fraction','original_rate','population_weight','effective_rate'],rate_rows)
    write_csv(output/'trajectories.csv',['population','t','year','Sf','Vf','If','L','H','Cf','Sm','Im'],
              [[label,float(t),2016+float(t),*map(float,state)] for label,value in runs.items() for t,state in zip(grid,value['states'])])
    comparisons={indicator:{'total_cases_sum':float(sum(r[4] for r in annual_rows if r[1]==indicator)),
                            'quinquenio_cases_sum':float(sum(r[5] for r in annual_rows if r[1]==indicator))} for indicator,index in indicators}
    summary={'vaccination_populations':list(runs),'demography_mode':mode,'duration_years':8,'years':[2016,2023],
             'integration':'LSODA, annual restarts, rtol=1e-10, atol=1e-13',
             'other_rates_policy':'Unchanged central rates, including original linear interpolation towards 2024 for non-vaccination parameters during 2023.',
             'betas':[bf,bm],'beta_policy':'Fixed archived anchor2016, no new calibration',
             'initial_state':ci.state.tolist(),'baseline_parameters_equal':True,'baseline_8_state_trajectories_bitwise_equal':True,
             'baseline_augmented_trajectories_bitwise_equal':True,'baseline_annual_incidence_bitwise_equal':True,
             'max_trajectory_difference_between_populations':float(np.max(abs(original.states-new.states))),
             'checks':{k:v['checks'] for k,v in runs.items()},'annual_cases_sum':comparisons,
             'test_summary':tests,'least_squares_calls':0,'elapsed_seconds':time.perf_counter()-started}
    figures(output,grid,runs,den)
    allowed={'src/hpv/models/tr4/parameters.py','src/hpv/models/tr4/__init__.py','examples/tr4_deterministic.py','tests/test_tr4.py','tests/test_tr4_simulation.py'}
    before=json.loads((output/'preservation_before.json').read_text(encoding='utf-8'))
    changed=[name for name,h in before.items() if hashlib.sha256((root/name).read_bytes()).hexdigest()!=h]
    assert all(name.replace('\\','/') in allowed for name in changed),changed
    write_json(output/'preservation_check.json',{'changed_authorized_files':changed,'unchanged_previous_files':len(before)-len(changed),
               'archived_configurations_and_results_unchanged':True,'equations_initial_conditions_shared_vaccination_Tr6_Tr8_MATLAB_unchanged':True})
    historical=[name for name in before if name.startswith('results\\tr4_') and name.endswith('configuration.json')]
    write_json(output/'historical_population_policy.json',{'selection':'poblacion_total','scope':'Direct/frozen Tr4ParameterSeries retain the explicit historical field; only adapt_parameters defaults to quinquenio_15_19.',
               'archived_configurations_not_rewritten':historical})
    write_json(output/'comparison_summary.json',summary)
    print(json.dumps(summary,indent=2,ensure_ascii=True))
    return summary


# Construye el informe a partir de las simulaciones ya guardadas, sin volver a integrarlas.
def write_report(output,target):
    output,target=Path(output),Path(target)
    if target.exists():
        raise FileExistsError(target)
    summary=json.loads((output/'comparison_summary.json').read_text(encoding='utf-8'))
    preservation=json.loads((output/'preservation_check.json').read_text(encoding='utf-8'))
    with (output/'vaccination_rates_2016_2040.csv').open(encoding='utf-8') as stream:
        rates=list(csv.DictReader(stream))
    with (output/'annual_incidence_comparison.csv').open(encoding='utf-8') as stream:
        annual=list(csv.DictReader(stream))
    # Presenta tablas legibles sin modificar la precisión de los CSV.
    def table(headers,rows):
        return '| '+' | '.join(headers)+' |\n|'+'|'.join(['---']*len(headers))+'|\n'+'\n'.join('| '+' | '.join(map(str,row))+' |' for row in rows)
    prefix='../'+output.relative_to(Path.cwd()).as_posix()+'/'
    rate_table=table(['Año','Cobertura %','w=P15–19/Nf','k original','k quinquenio'],
                     [[r['year'],f"{100*float(r['coverage_fraction']):.4f}",f"{float(r['population_weight']):.12f}",f"{float(r['original_rate']):.12f}",f"{float(r['effective_rate']):.12f}"] for r in rates[:8]])
    sums=[]
    for name,value in summary['annual_cases_sum'].items():
        a,b=value['total_cases_sum'],value['quinquenio_cases_sum']
        sums.append([name,f'{a:.6f}',f'{b:.6f}',f'{100*(b/a-1):.6f}'])
    annual_tables=[]
    for indicator in ('HPV_f','LSIL','HSIL','CC'):
        annual_tables.append('### '+indicator+'\n\n'+table(['Año','Total, casos','Quinquenio, casos','Diferencia, casos','Diferencia %'],
            [[r['year'],*[f"{float(r[k]):.6f}" for k in ('total_cases','quinquenio_cases','difference_cases','relative_difference_percent')]] for r in annual if r['indicator']==indicator]))
    state_table=table(['Estado al inicio de 2024','poblacion_total','quinquenio_15_19'],
        [[name,f"{summary['checks']['poblacion_total']['validation']['final_state'][name]:.12f}",f"{summary['checks']['quinquenio_15_19']['validation']['final_state'][name]:.12f}"] for name in ('Sf','Vf','If','L','H','Cf','Sm','Im')])
    text=f'''# Tr4 — Selector de población vacunada

Fecha: 9 de noviembre de 2026. Se implementó el selector autorizado en la parametrización, sin cambiar las ocho ecuaciones, sus compartimentos, las CI, la eficacia, las coberturas ni las demás tasas. No se ejecutaron mínimos cuadrados, incluidos ajustes auxiliares de anticuerpos. [Estudio previo](tr4_vaccination_quinquennial_study.md) y [auditoría científica](tr4_vaccination_scientific_audit.md).

## Opciones y aplicación única

| Opción | Tasa entregada a las ecuaciones | Uso |
|---|---|---|
| `quinquenio_15_19` | `k_efectiva[y]=k_original[y]·P15_19_f[y]/Nf_datos[y]` | Predeterminada en `adapt_parameters` y simulaciones ordinarias |
| `poblacion_total` | `k_efectiva=k_original`, sin operaciones aritméticas adicionales | Reproducción de la parametrización anterior |

El flujo sigue siendo `qV=k_efectiva·Sf`. La ponderación se aplica **solo en adapt_parameters**, sobre una copia de la tasa original. `at_time`, las ecuaciones, los acumuladores y los integradores no vuelven a ponderarla. No se multiplica por eV. Las entradas explícitas `k_f=` y `schedule.k_f` deben ser tasas originales sin ponderar; para reutilizar tasas ya efectivas sin transformación adicional se debe seleccionar explícitamente `poblacion_total` y registrar su procedencia. No puede inferirse de un vector arbitrario si fue ponderado fuera de esta API.

Se validan los 25 años, poblaciones finitas positivas y `P15_19_f≤Nf_datos`. Los datos proceden de `general.inputs.original_data.demography`, usando el escenario central recibido; nunca Pob_F de SICAM. La opción total no exige leer poblaciones adicionales y conserva el tipo escalar/vector de k original. Si k sigue pendiente (`None`), el selector no la inventa.

Se mantiene la selección por valor anual previo de k_f, los cortes en años enteros y el uso del límite izquierdo al cerrar cada intervalo. El producto anual w·k se calcula antes de seleccionar el escalón; no se interpola w por separado. Las demás series conservan su interpolación original.

Los metadatos `vaccination_population` registran selección, calendario, pesos, tasa original y efectiva, fórmula, punto único de aplicación y ausencia de ponderación por eficacia o denominador SICAM. La serie también expone `.vaccination_population`.

## Compatibilidad histórica

La ruta ordinaria que llama `adapt_parameters` usa el nuevo valor predeterminado. Las series directas `Tr4ParameterSeries` utilizadas por los módulos históricos y por `load_frozen` conservan explícitamente el campo `vaccination_population="poblacion_total"`, sin transformación automática de sus valores. Sus fuentes de calibración y JSON archivados no se editaron ni migraron. La política se registra además en [historical_population_policy.json]({prefix}historical_population_policy.json), como archivo nuevo, sin reescribir configuraciones anteriores.

Para llamadas históricas al adaptador se debe indicar `vaccination_population="poblacion_total"`. Las pruebas históricas de Tr4 lo fijan explícitamente. No se garantiza el comportamiento anterior de una llamada antigua que omita el nuevo argumento: el cambio de valor predeterminado es deliberado para las simulaciones ordinarias.

La validación cargó una copia del adaptador anterior guardada **antes de editarlo**. Con `poblacion_total` se verificó igualdad exacta de todas sus tasas y reproducción **bit a bit** de trayectorias e incidencias bajo idéntico integrador y condiciones. Se conservaron las configuraciones/resultados archivados por huellas SHA-256. Esto valida compatibilidad de parametrización; no recalibra ni reinterpreta estimaciones anteriores.

## Archivos modificados y añadidos

Modificados: `src/hpv/models/tr4/parameters.py` (selector, pesos y metadatos), `src/hpv/models/tr4/__init__.py` (exportaciones), `examples/tr4_deterministic.py` (argumento CLI, visualización de la opción y carpeta por población), `tests/test_tr4.py` y `tests/test_tr4_simulation.py` (configuración total histórica explícita y construcción sin ajustes).

Añadidos: `src/hpv/models/tr4/central_inputs.py`, `tests/test_tr4_vaccination_population.py`, `examples/tr4_vaccination_population_validation.py`, este informe y los resultados nuevos. `central_inputs` reutiliza los constructores centrales de demografía, transmisión, progresión, CI y proyecciones que requiere Tr4, con sus mismas fórmulas y entradas; omite los bloques de anticuerpos/waning que Tr4 no utiliza. Su selección anual conserva el orden de precedencia central. Las tasas históricas se contrastaron con la configuración congelada de 2A. No es una nueva parametrización científica.

Permanecen intactos `equations.py`, las CI centrales y de Tr4, el módulo compartido de vacunación, las fuentes de calibración anteriores, MATLAB, Tr6 y Tr8. No se añadió ningún campo al objeto instantáneo `Tr4Parameters` ni se alteró la estructura de derivadas.

## Tasas 2016–2023

Todas las tasas están en año⁻¹. T=1 año, `k_original=−ln(1−c)`. La columna original es exactamente la opción total.

{rate_table}

[CSV de 2016–2040 con precisión completa]({prefix}vaccination_rates_2016_2040.csv). Se conserva la serie indicada por la usuaria como histórica OMS; los metadatos Python mantienen la atribución interna a la investigadora y OFFICIAL de 2018. Esta implementación no aporta una nueva verificación externa de fuente, dosis o edad objetivo.

## Diseño de las simulaciones comparativas

Horizon­te: inicio de 2016 a inicio de 2024, incluyendo ocho años completos. Mismas CI centrales: `{summary['initial_state']}`. Betas constantes archivadas anchor2016: `{summary['betas']}`; se fijaron antes de comparar y no se recalcularon al cambiar la población. Se conservaron PL/PH/PrC históricas, recuperaciones, regresiones, demografía y eV=0.93. No se usó la candidata no convergida de once parámetros como si fuera una estimación validada.

Modo explícito `constant_population_differentiated` para comprobar Nf=Nm=1. No se cambió el modo predeterminado del simulador ordinario, `original`, cuyos ingresos/egresos no garantizan población constante. LSODA con reinicios anuales, rtol=1e-10 y atol=1e-13; malla de salida 0.01 años. Se evaluó cada opción con ocho estados y, adicionalmente, con cinco acumuladores auxiliares sobre la misma dinámica. Los acumuladores no son compartimentos epidemiológicos.

El calendario ordinario completo conserva la interpolación de tasas **no vacunales hacia el nodo 2024 durante 2023**; no se cambió ese supuesto para esta comparación. Algunas calibraciones archivadas usaron un cierre distinto de tasas no vacunales durante el último año. No se confunden esos contratos ni se exige reproducir sus predicciones con entradas distintas.

HPV femenino, LSIL, HSIL y CC son integrales anuales de los flujos existentes. Los casos equivalentes se obtienen multiplicando por Pob_F SICAM, como operador de presentación; ese denominador no se usa en w. CC 2016 se muestra solo como predicción entre escenarios, no como observación independiente. No se calculó una función objetivo ni se compararon stocks con casos SICAM.

## Resultados de incidencias

| Indicador | Suma de casos equivalentes 2016–2023, total | Suma, quinquenio | Diferencia % |
|---|---|---|---|
'''+'\n'.join('| '+' | '.join(map(str,row))+' |' for row in sums)+f'''

Esta tabla describe una comparación con parámetros centrales fijos, no un ajuste ni evidencia de mayor precisión epidemiológica. La menor presión vacunal produce más incidencia en esta configuración; la magnitud no debe extrapolarse a otro conjunto de parámetros.

'''+ '\n\n'.join(annual_tables)+f'''

[Tabla anual completa]({prefix}annual_incidence_comparison.csv). ![Incidencias anuales]({prefix}annual_incidence.png)

## Trayectorias y balances

{state_table}

La diferencia máxima de un estado en la malla entre opciones fue {summary['max_trajectory_difference_between_populations']:.12f}. La mayor separación puede ocurrir antes del final, por lo que no equivale a una diferencia de prevalencia final ni a casos nuevos.

Ambas opciones resultaron finitas y no negativas sin recorte ni renormalización. En los estados/acumuladores, el error máximo de conservación fue {max(v['max_population_error'] for v in summary['checks'].values()):.3g}. La mayor diferencia de estados entre las integraciones de ocho y trece variables fue {max(v['max_8_vs_13_state_integration_difference'] for v in summary['checks'].values()):.3g}. [Chequeos detallados]({prefix}comparison_summary.json).

![Stocks normalizados, separados de incidencias]({prefix}state_trajectories.png)

## Pruebas y preservación

Pasaron **{summary['test_summary']['tests_run']} pruebas**, con cero fallos/errores. Se ejecutaron `test_tr4.py`, `test_tr4_simulation.py`, `test_tr4_vaccination_population.py` y `test_vaccination_schedule.py`. Cubren los pesos de los 25 años, escenarios demográficos recibidos, exclusión del denominador SICAM, producto único w·k, tasas originales exactas, todas las demás tasas/CI, copias independientes, fronteras temporales, escalares y pendientes, entradas inválidas, reproducción determinista y balances. [Registro completo]({prefix}focused_tests.txt).

Se bloquearon `scipy.optimize.least_squares` y `numpy.polyfit` durante las pruebas: cero llamadas. No se ejecutó la batería de optimización. Las tres integraciones de referencia/total/quinquenio en ocho variables y las tres con acumuladores son deterministas y no realizan búsqueda de parámetros.

Se verificaron {preservation['unchanged_previous_files']} archivos previos sin cambios; solo cambiaron los cinco archivos existentes autorizados enumerados anteriormente. [Preservación]({prefix}preservation_check.json). El presupuesto de pruebas y comparación antes de figuras/comprobación de huellas fue {summary['elapsed_seconds']:.2f} segundos; no hubo presupuesto de calibración.

## Uso desde Python y ejecución

```python
from hpv.models.tr4 import adapt_parameters

# Predeterminada; las tasas suministradas deben ser originales, sin ponderar.
p = adapt_parameters(general, beta_mode="tr4_calculated",
                     vaccination_schedule=schedule)

# Reproducción de la parametrización histórica.
p_total = adapt_parameters(general, beta_mode="tr4_calculated",
                           vaccination_schedule=schedule,
                           vaccination_population="poblacion_total")
```

```powershell
python examples/tr4_deterministic.py --vaccination-population quinquenio_15_19 --demography-mode constant_population_differentiated --output results/tr4_nueva_simulacion_quinquenio
python examples/tr4_deterministic.py --vaccination-population poblacion_total --demography-mode constant_population_differentiated --output results/tr4_nueva_simulacion_total
python examples/tr4_vaccination_population_validation.py --output results/tr4_vaccination_population_selector/otra_validacion --report docs/otra_validacion_selector.md
```

Los destinos deben ser nuevos. La validación reproducible reutiliza la copia protegida del adaptador original en `validation_20261109/baseline_parameters.py.txt`. El ejemplo ordinario imprime la población elegida en su configuración y la incluye en títulos y en su carpeta predeterminada; usa betas anuales `tr4_calculated` como antes, mientras la comparación de este informe usa las dos betas anchor2016 constantes indicadas arriba. Son dos diseños explícitamente distintos.

## Limitaciones científicas

La implementación está autorizada como aproximación agregada. Requiere `Sf15–19≈(P15–19/P15–49)·Sf`, que no se deduce de los conteos demográficos. Infección, recuperación, vacunación y recambio pueden cambiar la composición de susceptibles. No se rastrea edad, elegibilidad, agotamiento del grupo o historia de vacunación; no demuestra vacunación exclusiva de 15–19.

Multiplicar la tasa por w no conserva automáticamente la cobertura del grupo original: en un grupo cerrado y con w constante, la fracción agregada sería `1−(1−c)^w`, diferente de `w·c` para un subconjunto elegible fijo. Tampoco representa por sí sola vacunación previa de niñas de 9–11 ni corrige la incertidumbre de Vf0. Se preservan eficacia, CI y convenciones HPV/CC. Una tasa menor o más casos simulados no valida epidemiológicamente el selector ni demuestra mejor identificabilidad; no se continuó con otras calibraciones.
'''
    with target.open('x',encoding='utf-8') as stream:
        stream.write(text)
    print('Report saved: '+str(target))


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',required=True)
    parser.add_argument('--report')
    parser.add_argument('--report-only',action='store_true')
    args=parser.parse_args()
    if not args.report_only:
        run(args.output)
    if args.report:
        write_report(Path(args.output).resolve(),Path(args.report))
