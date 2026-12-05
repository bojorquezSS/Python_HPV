"""Construye o verifica esta línea base independiente; no modifica producción."""
import argparse
from contextlib import redirect_stdout
from copy import deepcopy
from dataclasses import asdict, is_dataclass, replace
import hashlib
import importlib
import importlib.metadata
import io
import json
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
from unittest.mock import patch
import zipfile

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
DATE = '2026-11-03'
MODES = ('original', 'constant_population', 'constant_population_differentiated')
STEPS = (.1, .05, .025)
OMEGA = dict(group='A16', alpha=.01, variant='central', source='group')


# Calcula el SHA-256 de bytes o archivos sin cambiar su contenido.
def sha(value):
    return hashlib.sha256(value if isinstance(value, bytes) else Path(value).read_bytes()).hexdigest()


# Convierte dataclasses y arreglos a JSON sin perder sus valores numéricos.
def serial(value):
    import numpy as np
    if is_dataclass(value):
        return serial(asdict(value))
    if isinstance(value, dict):
        return {str(k): serial(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [serial(v) for v in value]
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, Path):
        return value.as_posix()
    return value


# Guarda un JSON UTF-8 dentro de la carpeta nueva de la línea base.
def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(serial(value), indent=2, ensure_ascii=False, allow_nan=False)+'\n', encoding='utf-8')


# Registra las versiones del entorno y la configuración de NumPy utilizada.
def environment():
    import numpy as np
    capture = io.StringIO()
    with redirect_stdout(capture):
        np.show_config()
    packages = {}
    for name in ('numpy', 'scipy', 'matplotlib'):
        try:
            packages[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            packages[name] = None
    return dict(python=sys.version, python_version=platform.python_version(), executable=sys.executable,
                platform=platform.platform(), packages=packages, numpy_configuration=capture.getvalue(),
                runtime_required=['Python', 'numpy'], reference_reading='numpy CSV/NPZ; no MATLAB runtime')


# Inventaría los archivos existentes que deben permanecer intactos.
def protected_inventory():
    result = {'pyproject.toml': sha(ROOT/'pyproject.toml')}
    for folder in ('src', 'tests', 'examples', 'docs'):
        for p in (ROOT/folder).rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts and BASE not in p.parents:
                result[p.relative_to(ROOT).as_posix()] = sha(p)
    matlab = ROOT.parent/'Matlab'
    for p in matlab.rglob('*'):
        if p.is_file() and p.suffix.lower() in ('.m', '.mat'):
            result[p.resolve().as_posix()] = sha(p)
    return result


# Confirma que ningún archivo protegido fue modificado o eliminado.
def check_protected(inventory):
    changed = [name for name, digest in inventory.items()
               if not (ROOT/name).is_file() or sha(ROOT/name) != digest]
    if changed:
        raise AssertionError('Protected files changed: '+repr(changed))


# Selecciona las fuentes necesarias y las utilidades compartidas incluidas como contexto.
def source_files():
    paths = [ROOT/'src/hpv/__init__.py', ROOT/'src/hpv/models/__init__.py',
             ROOT/'src/hpv/models/demography.py', ROOT/'pyproject.toml']
    for name in ('data', 'parameters', 'utils', 'models/tr6', 'models/tr8'):
        paths.extend((ROOT/'src/hpv'/name).rglob('*.py'))
    return sorted(set(paths))


# Construye los escenarios documentados y el ensayo matemático no unitario en memoria.
def scenarios(source_root):
    import numpy as np
    sys.path.insert(0, str(source_root/'src'))
    from hpv.data import original_dataset, recalculate
    from hpv.utils import vaccination_schedule
    data = original_dataset()
    general = recalculate(data)
    objects = {}
    configs = {}
    for n, case, diagnostic in ((6, 0, False), (8, 0, False), (6, 1, False),
                                (8, 1, False), (8, 4, False), (6, 1, True), (8, 4, True)):
        module = importlib.import_module(f'hpv.models.tr{n}')
        simulation = importlib.import_module(f'hpv.models.tr{n}.simulation')
        equations = importlib.import_module(f'hpv.models.tr{n}.equations')
        initial = module.initial_conditions(general)
        schedule = vaccination_schedule(scenario='historical_then_fixed', case=case)
        options = dict(beta_mode='explicit' if diagnostic else f'tr{n}_calculated',
                       vaccination_schedule=schedule, omega_selection=module.OmegaSelection(**OMEGA))
        if diagnostic:
            options.update(beta_f=.5, beta_m=.8,
                           beta_source='Synthetic nonunit verification; not calibration')
        if n == 8:
            options['reference_male_policy'] = initial.male_policy
        parameters = module.adapt_parameters(general, **options)
        if diagnostic:
            x = initial.state.copy()
            x[:6] *= 1.3
            x[6:] *= .7
            initial = replace(initial, values=tuple(x), N0F=1.3, N0M=.7)
        name = f'tr{n}_case{case}'+('_diagnostic' if diagnostic else '')
        objects[name] = (n, initial, parameters, simulation, equations)
        configs[name] = serial(dict(name=name, model=f'tr{n}', case=case,
            kind='mathematical_diagnostic_not_epidemiological' if diagnostic else 'documented_reference',
            beta_mode=options['beta_mode'], omega_selection=OMEGA,
            initial=initial, initial_state=initial.state, vaccination=schedule,
            parameters=parameters, modes=MODES[1:] if diagnostic else MODES,
            steps=[.05] if diagnostic else STEPS, duration=24., reference_year=2016,
            total_definition={'female': 'Sf+Vf+If+L+H+Cf',
                              'male': 'Sm+Vm+Im' if n == 8 else 'Sm+Im'}))
    # Verifica igualdad de todos los parámetros compartidos y las CI correspondientes.
    shared = [0, 1, 2, 3, 4, 5, 6, 8]
    for left, right in (('tr6_case0', 'tr8_case0'), ('tr6_case1', 'tr8_case1'),
                        ('tr6_case1', 'tr8_case4')):
        a, b = objects[left], objects[right]
        assert np.array_equal(a[1].state, b[1].state[shared])
        assert b[1].state[7] == 0
        assert all(np.array_equal(v, b[2].values[k]) for k, v in a[2].values.items())
    for name in ('tr8_case0', 'tr8_case1'):
        assert np.all(objects[name][2].values['k_m'] == 0)
    # La clausura importada no puede depender de módulos HPV fuera de la copia elegida.
    loaded = []
    source_dir = (source_root/'src').resolve()
    for name, module in tuple(sys.modules.items()):
        if name == 'hpv' or name.startswith('hpv.'):
            path = getattr(module, '__file__', None)
            if path:
                relative = Path(path).resolve().relative_to(source_dir)
                loaded.append(dict(module=name, source='src/'+relative.as_posix()))
    return objects, configs, serial(data), loaded


# Evalúa balances independientes, Vm y conservación del total inicial sobre cada trayectoria.
def run_metrics(n, result, equations):
    import numpy as np
    x = result.states
    totals = np.column_stack((x[:, :6].sum(1), x[:, 6:].sum(1)))
    balance = np.zeros(2)
    derivative_sum = np.zeros(2)
    vm_error = 0.
    bound = 0.
    for time, state in zip(result.t, x):
        p = result.parameters.at_time(float(time))
        dx = equations.derivatives(state, p, demography_mode=result.demography_mode)
        sums = np.array([sum(dx[:6]), sum(dx[6:])])
        expected = np.array([p.A_f-p.J_df*sum(state[:5])-p.J_d*state[5],
                             p.A_m-p.J_dm*sum(state[6:])]) if result.demography_mode == 'original' else np.zeros(2)
        balance = np.maximum(balance, abs(sums-expected))
        derivative_sum = np.maximum(derivative_sum, abs(sums))
        bound = max(bound, float(64*np.finfo(float).eps*max(1., sum(abs(dx)))))
        if n == 8:
            lm = p.beta_m*(sum(state[2:5])/max(sum(state[:6]), np.finfo(float).eps))
            expected_vm = p.k_m*state[6]-(lm*(1-p.eV)+p.omega+p.J_dm)*state[7]
            vm_error = max(vm_error, float(abs(dx[7]-expected_vm)))
    change = abs(totals-totals[0]).max(0)
    total_bound = 32*np.finfo(float).eps*len(result.t)*max(1., abs(totals[0]).max())
    assert np.isfinite(x).all() and (x >= 0).all()
    assert max(balance) <= bound and vm_error <= bound
    if result.demography_mode != 'original':
        assert max(change) <= total_bound
    return serial(dict(status='passed', initial_totals=totals[0], final_totals=totals[-1],
        max_total_change=change, max_balance_residual=balance, max_derivative_sum=derivative_sum,
        roundoff_balance_bound=bound, roundoff_population_bound=total_bound,
        negative_count=int((x < 0).sum()), nonfinite_count=int((~np.isfinite(x)).sum()),
        vm_equation_residual=vm_error if n == 8 else None,
        max_abs_Vm=float(abs(x[:, 7]).max()) if n == 8 else None,
        final_state=dict(zip(result.compartments, map(float, x[-1]))))), totals


# Construye un nombre explícito por modelo, caso, modo y paso.
def run_name(scenario, mode, step):
    return scenario+'__'+mode+'__h'+str(step).replace('.', 'p')


# Ejecuta los modelos únicamente después de seleccionar el origen de sus fuentes.
def execute(source_root):
    import numpy as np
    objects, configs, inputs, loaded = scenarios(source_root)
    from hpv.models.demography import effective_demography
    runs = {}
    metrics = {}
    frozen = {name: deepcopy(o[2].values) for name, o in objects.items()}
    for name, obj in objects.items():
        n, initial, parameters, simulation, equations = obj
        for mode in configs[name]['modes']:
            for h in configs[name]['steps']:
                result = simulation.simulate(parameters, initial, step=h, demography_mode=mode)
                key = run_name(name, mode, h)
                report, totals = run_metrics(n, result, equations)
                runs[key] = dict(t=result.t, states=result.states, totals=totals,
                                 deviations=totals-totals[0])
                metrics[key] = dict(scenario=name, model=f'tr{n}', case=configs[name]['case'],
                    mode=mode, step=h, duration=24., compartments=list(result.compartments), **report)
    comparisons = []
    for mode in MODES:
        for h in STEPS:
            for label, a, b in (('A_no_male_vaccination', 'tr6_case0', 'tr8_case0'),
                                ('B_female_matched_control', 'tr6_case1', 'tr8_case1')):
                left, right = runs[run_name(a, mode, h)], runs[run_name(b, mode, h)]
                error = float(abs(left['states']-right['states'][:, [0,1,2,3,4,5,6,8]]).max())
                assert error == 0 and np.all(right['states'][:, 7] == 0)
                comparisons.append(dict(check=label, mode=mode, step=h, status='passed',
                                        max_shared_difference=error, max_abs_Vm=0.))
            control = runs[run_name('tr8_case1', mode, h)]
            active = runs[run_name('tr8_case4', mode, h)]
            p_active, p_control = objects['tr8_case4'][2], objects['tr8_case1'][2]
            equations = objects['tr8_case4'][4]
            maximum = 0.
            for time, state in zip(active['t'], active['states']):
                p, q = p_active.at_time(float(time)), p_control.at_time(float(time))
                assert all(v == getattr(q, k) for k, v in vars(p).items() if k != 'k_m')
                delta = equations.derivatives(state, p, demography_mode=mode)-equations.derivatives(state, q, demography_mode=mode)
                expected = np.zeros(9)
                expected[6] = -p.k_m*state[6]
                expected[7] = -expected[6]
                maximum = max(maximum, float(abs(delta-expected).max()))
            prefix = active['t'] <= 8
            prefix_error = float(abs(active['states'][prefix]-control['states'][prefix]).max())
            assert prefix_error == 0 and maximum <= 64*np.finfo(float).eps
            comparisons.append(dict(check='B_only_male_vaccination_rhs', mode=mode, step=h,
                status='passed', max_rhs_difference_residual=maximum, before_activation_difference=prefix_error,
                activation_year=2024, female_rate_2024=p_active.at_time(8).k_f,
                male_rate_2024=p_active.at_time(8).k_m))
    stages = []
    for name in ('tr6_case1_diagnostic', 'tr8_case4_diagnostic'):
        n, initial, parameters, simulation, equations = objects[name]
        for mode in MODES[1:]:
            with patch.object(equations, 'effective_demography', wraps=effective_demography) as helper:
                simulation.simulate(parameters, initial, step=.1, duration=.2, demography_mode=mode)
            assert helper.call_count >= 9
            for call in helper.call_args_list:
                p, nf, nm = call.args
                cf = call.kwargs['Cf']
                effective = effective_demography(p, nf, nm, **call.kwargs)
                expected_f = p.J_df*nf if mode == 'constant_population' else p.J_df*(nf-cf)+p.J_d*cf
                assert effective.A_f == expected_f and effective.A_m == p.J_dm*nm
                assert effective.d == (p.J_df if mode == 'constant_population' else p.J_d)
            stages.append(dict(scenario=name, mode=mode, calls=helper.call_count,
                               distinct_Cf_values=len({c.kwargs['Cf'] for c in helper.call_args_list}), status='passed'))
    for name in ('tr6_case0', 'tr8_case0'):
        obj = objects[name]
        default = obj[3].simulate(obj[2], obj[1], step=.025)
        assert np.array_equal(default.states, runs[run_name(name, 'original', .025)]['states'])
    for name, obj in objects.items():
        assert all(np.array_equal(v, obj[2].values[k]) for k, v in frozen[name].items())
    return dict(runs=runs, metrics=metrics, comparisons=comparisons, stage_checks=stages,
                scenarios=configs, central_inputs=inputs, loaded_modules=loaded)


# Localiza una referencia Python archivada sin modificarla ni duplicarla.
def external_reference(metric):
    if metric['scenario'].endswith('_diagnostic') or metric['case'] == 1:
        return None
    return ROOT/'docs/constant_population_differentiated_2026-11-03/simulations'/(
        metric['model']+'_case_'+str(metric['case']))/metric['mode']/('states_dt_'+str(metric['step'])+'.csv')


# Valida el conjunto completo antes de incorporar cualquier referencia numérica nueva.
def validate_existing(computation):
    import numpy as np
    for name, metric in computation['metrics'].items():
        path = external_reference(metric)
        if path:
            a = np.loadtxt(path, delimiter=',', skiprows=1)
            run = computation['runs'][name]
            assert np.array_equal(a[:, 0], run['t'])
            assert np.array_equal(a[:, 1], 2016+run['t'])
            assert np.array_equal(a[:, 2:], run['states']), 'Scientific discrepancy: '+str(path)


# Genera un inventario comprobable de los artefactos propios excluyendo las dos autochecksums.
def artifacts():
    return [dict(path=p.relative_to(BASE).as_posix(), sha256=sha(p), bytes=p.stat().st_size)
            for p in sorted(BASE.rglob('*')) if p.is_file() and p.name not in ('manifest.json', 'manifest.sha256')]


# Escribe el manifiesto y una checksum lateral sin construir una dependencia circular.
def save_manifest(manifest):
    manifest['artifacts'] = artifacts()
    manifest['new_files'] = sorted([a['path'] for a in manifest['artifacts']]+['manifest.json', 'manifest.sha256'])
    write_json(BASE/'manifest.json', manifest)
    (BASE/'manifest.sha256').write_text(sha(BASE/'manifest.json')+'  manifest.json\n', encoding='ascii')


# Verifica todos los archivos propios, referencias externas y miembros del snapshot.
def verify_inventory(manifest):
    assert (BASE/'manifest.sha256').read_text().split()[0] == sha(BASE/'manifest.json')
    for a in manifest['artifacts']:
        p = BASE/a['path']
        assert p.is_file() and sha(p) == a['sha256'], 'Artifact hash: '+str(p)
    current = sorted(p.relative_to(BASE).as_posix() for p in BASE.rglob('*') if p.is_file())
    assert current == manifest['new_files'], 'Unexpected or missing baseline files'
    for r in manifest['runs']:
        if r['storage'] == 'external_csv_reference':
            p = ROOT/r['external_path']
            assert p.is_file() and sha(p) == r['external_sha256'], 'External reference: '+str(p)
    with zipfile.ZipFile(BASE/'source_snapshot.zip') as archive:
        assert set(archive.namelist()) == {s['path'] for s in manifest['production_sources']}
        for s in manifest['production_sources']:
            assert sha(archive.read(s['path'])) == s['sha256']
    return True


# Compara una ejecución fresca con las referencias y configuraciones guardadas.
def verify_results(manifest, computation):
    import numpy as np
    assert set(computation['runs']) == {r['id'] for r in manifest['runs']}
    for name, config in computation['scenarios'].items():
        assert config == json.loads((BASE/'configurations'/(name+'.json')).read_text(encoding='utf-8'))
    assert computation['central_inputs'] == json.loads((BASE/'central_inputs.json').read_text(encoding='utf-8'))
    for r in manifest['runs']:
        actual = computation['runs'][r['id']]
        if r['storage'] == 'external_csv_reference':
            ref = np.loadtxt(ROOT/r['external_path'], delimiter=',', skiprows=1)
            assert np.array_equal(ref[:, 0], actual['t'])
            assert np.array_equal(ref[:, 2:], actual['states'])
            pointer = json.loads((BASE/r['path']).read_text(encoding='utf-8'))
            assert pointer['external_path'] == r['external_path'] and pointer['external_sha256'] == r['external_sha256']
        else:
            with np.load(BASE/r['path'], allow_pickle=False) as ref:
                for key in ('t', 'states', 'totals', 'deviations'):
                    assert np.array_equal(ref[key], actual[key]), 'Numerical discrepancy: '+r['id']+'/'+key


# Reproduce la línea base usando las fuentes congeladas en un directorio temporal aislado.
def verify():
    manifest = json.loads((BASE/'manifest.json').read_text(encoding='utf-8'))
    verify_inventory(manifest)
    current = environment()
    assert current['python_version'] == manifest['environment']['python_version'], 'Python version differs'
    assert current['packages']['numpy'] == manifest['environment']['packages']['numpy'], 'NumPy version differs'
    with tempfile.TemporaryDirectory(prefix='hpv_baseline_') as temporary:
        target = Path(temporary)
        with zipfile.ZipFile(BASE/'source_snapshot.zip') as archive:
            for member in archive.namelist():
                destination = (target/member).resolve()
                assert destination.is_relative_to(target.resolve())
            archive.extractall(target)
        computation = execute(target)
        verify_results(manifest, computation)
    verify_inventory(manifest)
    print(json.dumps(dict(status='passed', source='frozen_snapshot', runs=len(manifest['runs']),
                         max_numerical_difference=0., inventory_verified=True), ensure_ascii=True))


# Redacta el informe de configuración, formulaciones y límites de esta referencia independiente.
def report(manifest, verification):
    rows = []
    for name, m in verification['run_checks'].items():
        rows.append('| '+name+' | '+' | '.join(f'{v:.6e}' for v in m['max_total_change'])+
                    ' | '+f"{max(m['max_balance_residual']):.6e}"+' |')
    text = '''# Línea base actual de Tr6 y Tr8

Fecha de establecimiento: 03/11/2026; zona de referencia America/Hermosillo.
Esta es una referencia independiente del estado actual validado. No sustituye snapshots,
manifiestos ni hashes históricos y no afirma haber reconstruido todos los cambios pasados.

## Configuración y entorno

Periodo 2016–2040, t=0…24 años. RK4, pasos 0,1/0,05/0,025 años en escenarios documentados.
Se respetan los cortes anuales y la evaluación por la izquierda de k4 antes de un cambio.
Los parámetros demográficos/transmisión se interpolan linealmente; la vacunación usa el valor
anual previo. No se recortan ni renormalizan estados. original sigue siendo predeterminado.

La selección de omega es A16, alpha=0,01, central, group: se obtiene del cálculo central
existente, sin calibración nueva. Los escenarios documentados usan beta calculada con CI
fijas de 2016. Cada configuración conserva todos los valores, series, metadatos, CI y tasas
de vacunación; central_inputs.json registra las entradas centrales originales seleccionadas.

## Escenarios preservados

A: Tr6 caso 0 y Tr8 caso 0, k_m=0 y Vm(0)=0, CI y parámetros compartidos exactamente iguales.
B: Tr6 caso 1, Tr8 caso 1 y Tr8 caso 4. Los tres comparten vacunación femenina; caso 4 activa
vacunación masculina desde 2024. k_f(2024)=0,6539264674066639 y k_m(2024)=0,2231435513142097
año⁻¹ en caso 4; el control masculino de caso 1 mantiene k_m=0. Hasta 2023 se conserva la
historia documentada. Todos estos escenarios se ejecutan en los tres modos y tres pasos.

C: diagnóstico matemático, no parametrización epidemiológica. Se escalan las CI femeninas
a 1,3 y masculinas a 0,7 en objetos nuevos; se preserva la política masculina existente.
Se usan betas sintéticas explícitas 0,5/0,8 año⁻¹ para respetar la restricción de referencia
fija del modo de beta calculada de Tr8. Se evalúan ambos modos conservativos, h=0,05 años,
en Tr6 caso 1 y Tr8 caso 4. Los parámetros centrales y las CI de producción no se modifican.

## Formulaciones matemáticas

Nf=Sf+Vf+If+L+H+Cf. Tr6: Nm=Sm+Im; Tr8: Nm=Sm+Vm+Im.

| Modo | Af efectivo | Am efectivo | Egreso de Cf | Balance femenino / masculino |
|---|---|---|---|---|
| original | Af original | Am original | d Cf | Af−df(Nf−Cf)−dCf / Am−dmNm |
| constant_population | df Nf | dm Nm | df Cf | 0 / 0 |
| constant_population_differentiated | df(Nf−Cf)+dCf | dm Nm | d Cf | 0 / 0 |

Las entradas compensatorias se calculan desde el estado recibido en cada evaluación RHS,
incluidos los subpasos RK4. Se conserva el total inicial, no se fuerza a uno. La variante
simplificada elimina el egreso diferenciado de CC; la diferenciada lo conserva. Ambos
reclutamientos compensatorios dejan de representar directamente ingresos por edad.

## Referencias, fuentes y reproducción

source_snapshot.zip congela las fuentes Tr6/Tr8 y sus dependencias compartidas, con inventario
individual en manifest.json. No incluye modelos Tr0/Tr4 como dependencias de ejecución.
Las utilidades compartidas se conservan completas, incluidas algunas no importadas en estas
simulaciones. El manifiesto distingue producción, pruebas de contexto y documentos.

Se conservan 49 referencias numéricas: 45 combinaciones documentadas y cuatro diagnósticas.
27 se reutilizan mediante archivos .ref.json con ruta y SHA-256 de CSV ya archivados; no se
duplican. 22 referencias nuevas se guardan como NPZ comprimidos sin pickle, con t, todos los
estados, totales y desviaciones. Las columnas se identifican en manifest.json/verification.json.
Las rutas externas deben conservarse junto con el proyecto; cualquier ausencia o alteración
es detectada por su hash. No se afirma inmutabilidad del sistema de archivos.

Comando desde la raíz del proyecto:

```powershell
.venv/Scripts/python.exe -B docs/baseline_tr6_tr8_2026-11-03/baseline.py verify
```

La verificación extrae el snapshot en un temporal, importa desde esa copia, regenera parámetros
y CI, verifica las configuraciones guardadas, reproduce las 49 referencias y comprueba el
inventario. No escribe resultados en producción. Requiere las versiones registradas de Python
y NumPy; SciPy y Matplotlib quedan registrados como entorno instalado, no son necesarios
para integrar estos escenarios. No se necesita MATLAB para reproducir esta línea base.

manifest.sha256 comprueba manifest.json; ambos se excluyen de la lista de hashes internos
para evitar autorreferencia circular. La checksum detecta alteraciones accidentales y no es
una firma de aprobación externa. El manifiesto enumera todos los archivos nuevos.

## Alcance y límites

Se verifica igualdad exacta de los ocho estados compartidos Tr6–Tr8 y Vm=0 en A y en el
control femenino equivalente de B; conservación numérica en los dos modos conservativos;
ecuación Vm y balances independientes; ausencia estricta de negativos/no finitos; igualdad
con CSV Python existentes; y diferencias directas de RHS en B limitadas al traslado k_m Sm.

Se aplican cotas de redondeo explícitas: 64 epsilon por escala de derivadas para residuos,
y 32 epsilon por número de muestras y escala del total inicial para conservación. No son
porcentajes de aceptación epidemiológica. La reproducción de referencias exige igualdad
exacta de arreglos (atol=rtol=0). Los residuos algebraicos no son cotas del error global.

No se demuestra equivalencia universal con MATLAB ni todas las combinaciones de parámetros,
positividad para cualquier paso o validez clínica de los supuestos. La mezcla de edades de
Cf y las políticas existentes de CI de Tr8 permanecen. Los 26 registros históricos de fallo
no se declaran resueltos; esta referencia solo habilita una separación posterior de pruebas.

## Resultados por referencia

| Referencia | Máx. cambio abs. Nf | Máx. cambio abs. Nm | Máx. residuo de balance |
|---|---:|---:|---:|
'''
    text += '\n'.join(rows)+'\n\n## Validación final\n\n'
    text += f"Estado de reproducción independiente: **{verification['independent_reproduction']['status']}**. "
    text += f"Archivos previos protegidos: **{verification['protected_files']['count']}**, sin cambios.\n\n"
    text += 'El único directorio nuevo es este. No se modificaron código de producción, pruebas, referencias MATLAB o auditorías anteriores.\n'
    text += '\n## Entorno registrado\n\n```json\n'+json.dumps(manifest['environment'], indent=2, ensure_ascii=False)+'\n```\n'
    (BASE/'informe.md').write_text(text, encoding='utf-8')


# Construye los artefactos solo después de verificar todas las referencias en memoria.
def build():
    import numpy as np
    if any(p.name != 'baseline.py' for p in BASE.iterdir()):
        raise FileExistsError('Baseline directory must contain only baseline.py before build; no outputs overwritten.')
    protected = protected_inventory()
    source_bytes = {p.relative_to(ROOT).as_posix(): p.read_bytes() for p in source_files()}
    computation = execute(ROOT)
    validate_existing(computation)
    check_protected(protected)
    for name, raw in source_bytes.items():
        assert sha(ROOT/name) == sha(raw)
    # Solo a partir de aquí se incorporan referencias numéricas verificadas.
    with zipfile.ZipFile(BASE/'source_snapshot.zip', 'x', compression=zipfile.ZIP_DEFLATED) as archive:
        for name, raw in source_bytes.items():
            archive.writestr(name, raw)
    write_json(BASE/'protected_inventory.json', protected)
    write_json(BASE/'central_inputs.json', computation['central_inputs'])
    for name, config in computation['scenarios'].items():
        write_json(BASE/'configurations'/(name+'.json'), config)
    entries = []
    (BASE/'simulations').mkdir()
    for name, metric in computation['metrics'].items():
        reference = external_reference(metric)
        entry = dict(id=name, scenario=metric['scenario'], model=metric['model'], case=metric['case'],
                     demography_mode=metric['mode'], step=metric['step'], duration_years=24.,
                     compartments=metric['compartments'], configuration='configurations/'+metric['scenario']+'.json')
        if reference:
            entry.update(storage='external_csv_reference', path='simulations/'+name+'.ref.json',
                         external_path=reference.relative_to(ROOT).as_posix(), external_sha256=sha(reference),
                         csv_columns={'t': 0, 'year': 1, 'states_start': 2})
            write_json(BASE/entry['path'], entry)
        else:
            entry.update(storage='owned_npz', path='simulations/'+name+'.npz',
                         array_keys=['t', 'states', 'totals', 'deviations'])
            with (BASE/entry['path']).open('xb') as stream:
                np.savez_compressed(stream, **computation['runs'][name])
        entries.append(entry)
    evidence_names = ['tests/test_demography_modes.py', 'tests/test_demography_differentiated.py',
                     'tests/test_tr6_simulation.py', 'tests/test_tr8_simulation.py',
                     'tests/test_tr6_corrected.py', 'tests/test_tr8_corrected.py',
                     'docs/integrity_audit_2026-11-03/informe.md',
                     'docs/constant_population_differentiated_2026-11-03/informe.md']
    manifest = dict(schema_version=1, baseline='current_tr6_tr8_independent', established_date=DATE,
        timezone='America/Hermosillo', historical_continuity_claim=False, environment=environment(),
        numerical_configuration=dict(method='RK4', start_year=2016, end_year=2040, steps=STEPS,
            diagnostic_steps=[.05], annual_boundary_policy='split; left-limit final RK4 stage',
            default_demography_mode='original', modes=MODES, omega_selection=OMEGA,
            stored_result_equality=dict(rtol=0., atol=0.)),
        production_sources=[dict(path=name, sha256=sha(raw), bytes=len(raw),
            category='project_configuration' if name=='pyproject.toml' else 'production_source',
            archive='source_snapshot.zip') for name, raw in source_bytes.items()],
        loaded_hpv_modules=computation['loaded_modules'],
        contextual_evidence=[dict(path=name, sha256=sha(ROOT/name),
            category='test_not_modified' if name.startswith('tests/') else 'previous_documentation_not_modified') for name in evidence_names],
        runs=entries, self_hash_policy='manifest.json and manifest.sha256 excluded from internal artifact hashes')
    verification = dict(status='passed_for_recorded_scope', run_checks=computation['metrics'],
        comparisons=computation['comparisons'], rk4_stage_checks=computation['stage_checks'],
        default_original={'status': 'passed', 'models': ['tr6', 'tr8']},
        existing_python_references={'status': 'passed', 'count': 27, 'max_difference': 0.},
        tolerances=dict(machine_epsilon=float(np.finfo(float).eps), algebraic='64*eps*max(1,sum(abs(rhs)))',
                        conservation='32*eps*sample_count*max(1,abs(initial_total))',
                        reproduction='exact arrays; rtol=atol=0', nonnegativity='strict x>=0'),
        independent_reproduction={'status': 'pending'},
        protected_files={'status': 'passed', 'count': len(protected)},
        not_verified=['Universal MATLAB equivalence', 'All parameter combinations', 'Historical 26 failures resolved'])
    write_json(BASE/'verification.json', verification)
    report(manifest, verification)
    save_manifest(manifest)
    verify_inventory(manifest)
    process = subprocess.run([sys.executable, '-B', str(BASE/'baseline.py'), 'verify'],
                             cwd=ROOT, capture_output=True, text=True, timeout=300)
    if process.returncode:
        raise RuntimeError('Independent reproduction failed; stop incorporation: '+process.stdout+process.stderr)
    verification['independent_reproduction'] = json.loads(process.stdout)
    check_protected(protected)
    write_json(BASE/'verification.json', verification)
    report(manifest, verification)
    save_manifest(manifest)
    verify_inventory(manifest)
    print(json.dumps(dict(status='passed', numeric_references=len(entries), external_csv_references=27,
        owned_npz=22, production_files=len(source_bytes), protected_files=len(protected),
        new_files=manifest['new_files'], independent_reproduction=verification['independent_reproduction']), ensure_ascii=True))


# Selecciona construcción única o reproducción desde las fuentes congeladas.
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('build', 'verify'))
    args = parser.parse_args()
    if args.action == 'build':
        build()
    else:
        verify()


if __name__ == '__main__':
    main()
