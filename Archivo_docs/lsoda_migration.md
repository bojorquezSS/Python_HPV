# Migracion determinista a solve_ivp / LSODA - 2026-11-05

La interfaz definitiva es `scipy.integrate.solve_ivp(method="LSODA")`. La correccion posterior y sus resultados estan en [el informe de validacion](solve_ivp_lsoda_validation.md). Las cifras y ejecuciones de la seccion de validacion original de este documento corresponden a odeint y se conservan como antecedente.

## Auditoria previa

- `src/hpv/utils/integration.py` contiene la unica implementacion RK4 productiva (`rk4_step`). La consumian Tr4, Tr6 y Tr8, con bucles practicamente identicos y division de pasos en los cambios anuales. Tambien la consume `retrospective_reconstruction/trajectory.py`; esa reconstruccion y los minimos cuadrados no se modificaron.
- Tr0 no usaba RK4: su integrador historico es Euler?Maruyama, incluso con sigma=0. Su ruta estocastica publica permanece disponible. Se anadio una ruta determinista que exige sigma=0; el controlador y la CLI seleccionan LSODA para la referencia determinista, manteniendo el consumo original del generador aleatorio.
- En Tr4/Tr6/Tr8 las series se evaluan en 2016+t. Las tasas de vacunacion k_f y k_m usan el valor anual previo, con nuevo valor en el limite derecho. Betas, demografia, progresion y omega conservan su seleccion escalar o interpolacion lineal existente. Tr0 conserva parametros fijos de 2022 durante 25 anos.
- La transicion historico/proyeccion de 2024 corresponde a t=8. No se modificaron el selector de escenarios, adaptadores, ecuaciones, datos, condiciones iniciales, politicas masculinas ni normalizacion.
- Se conservan los modos `original`, `constant_population` y `constant_population_differentiated`, incluidos sus diferentes balances de CC. El modo original no requiere poblacion constante.
- Riesgos: integrar sin reinicios puede omitir saltos; evaluar el extremo anual con la nueva tasa contamina el intervalo anterior; comparar resultados con igualdad exacta confunde algoritmos distintos; cambiar sigma altera la formulacion cientifica. Las pruebas historicas incluyen hashes de fuentes que ya registran discrepancias de revisiones anteriores.

## Arquitectura y configuracion

La interfaz definitiva solicitada es `solve_ivp(method="LSODA")`. LSODA conserva su seleccion automatica para problemas rigidos y no rigidos. Referencia: [documentacion oficial SciPy](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html).

`integrate_ode` reutiliza las RHS existentes con firma `(t, state)`. Comprueba `sol.success` y transmite `sol.message` con el intervalo si falla. Verifica tiempos, dimensiones y finitud; devuelve `sol.y.T` para conservar filas temporales y columnas de estado, sin recortar ni renormalizar.

Valores predeterminados: `method="lsoda"`, `rtol=1e-8`, `atol=1e-10`. `atol` admite un escalar o vector por compartimento. `step` define la malla de salida con LSODA; no representa su paso interno. `t_eval` permite mallas no uniformes que incluyan 0 y duration; se conservan las validaciones previas de step/duration. RK4 usa la malla de salida como pasos y queda disponible con `method="rk4"`.

Cada ano se reinicia LSODA con el estado final del anterior, se incluye el extremo aunque no sea solicitado, y se usa `t_span=(start, end)` con `t_eval` limitado al intervalo. En el extremo anual se evalua el limite izquierdo representable en el calendario 2016+t; el siguiente intervalo comienza con la nueva tasa. No se interpolan estados entre tramos ni se duplican tiempos de salida.

Ejemplo Tr4/Tr6/Tr8, con parametros y condiciones iniciales ya construidos:

```python
result = simulate(parameters, initial, rtol=1e-8, atol=1e-10)
reference = simulate(parameters, initial, method="rk4", step=0.025)
custom = simulate(parameters, initial, t_eval=[0, 0.3, 1, 8, 12.5, 24])
```

Tr0:

```python
from hpv.models.tr0.simulation import simulate_deterministic
# parameters debe tener sigma=0; no se modifica automaticamente.
result = simulate_deterministic(parameters, initial)
```

`tr0.simulation.simulate` conserva Euler?Maruyama por defecto para compatibilidad historica; admite `method="lsoda"` o `"rk4"` exclusivamente con sigma=0. `tr0.main.RunConfig` y la CLI usan `deterministic_method="lsoda"` por defecto. La CLI admite `--deterministic-method`, `--rtol` y `--atol`. Puede recuperarse la referencia Euler historica con `--deterministic-method euler_maruyama`. La ruta estocastica conserva su integrador y secuencia aleatoria.

## Validacion

[Tabla y estados finales normalizados](lsoda_comparison.md). [Resultados completos](../results/lsoda_validation.json) incluyen las comparaciones contra RK4 con pasos 0.1, 0.05 y 0.025, estados finales de ambos integradores y estados LSODA por cada 100,000 de la poblacion inicial de cada sexo (N0F/N0M). Los valores relativos se calculan solo donde la referencia supera 1e-8 en magnitud; se reporta por separado el maximo absoluto. No se interpretan compartimentos prevalentes como incidencias.

Se compararon Tr0 fijo sin ruido, Tr4 caso 0, Tr6 caso 0 y Tr8 casos 0 y 4, con los tres modos demograficos donde corresponden (13 configuraciones). Las tolerancias se contrastaron con 1e-10/1e-12 y 1e-12/1e-14. En todas las configuraciones el refinamiento de tolerancias reduce la discrepancia contra la solucion mas estricta. La diferencia maxima respecto de RK4 .025 es aproximadamente 4.5e-10 en Tr0 y 3.8e-7 en Tr4/Tr6/Tr8. No se observaron NaN ni infinitos. El minimo observado fue -2.42e-11, dentro del margen absoluto de no negatividad 1e-9; no se recortaron estados.

Las pruebas nuevas separan discontinuidades con solucion analitica, mallas diferentes, dimensiones, errores del integrador, parametros temporales, reproducibilidad, balances y equivalencia Tr6/Tr8 con vacunacion masculina nula. La cota de 1e-7 relativa/1e-9 absoluta de la prueba analitica contempla error global acumulado; rtol controla error local. La no negatividad se comprueba con margen absoluto 1e-9 sin modificar estados. Se valida conservacion numerica en modos constantes con 1e-12 y balances algebraicos con 1e-14.

Las pruebas numericas antiguas de convergencia RK4 y las 49 referencias archivadas seleccionan ahora `method="rk4"`; se mantienen sus expectativas exactas. La prueba de etapas RK4 con poblaciones no unitarias tambien selecciona RK4. No se modificaron archivos de referencia, manifiestos, snapshots ni hashes esperados para ocultar discrepancias.

Comandos reproducibles:

```powershell
.venv/Scripts/python.exe docs/validate_lsoda.py
.venv/Scripts/python.exe run_tests.py test_lsoda_integration
.venv/Scripts/python.exe run_tests.py test_tr4_simulation test_tr6_simulation test_tr8_simulation test_demography_modes
.venv/Scripts/python.exe run_tests.py test_tr6_tr8_current_baseline test_tr6_tr8_scientific_contracts
.venv/Scripts/python.exe run_tests.py
```

## Archivos modificados y limites

Produccion: `utils/integration.py`, `models/tr0/simulation.py`, `models/tr0/main.py`, `models/tr4/simulation.py`, `models/tr6/simulation.py`, `models/tr8/simulation.py` y `pyproject.toml` (SciPy pasa a dependencia obligatoria).

Pruebas: `test_lsoda_integration.py` (nuevo), `test_tr0_main.py` (referencia determinista), `test_tr4_simulation.py`, `test_tr6_simulation.py`, `test_tr8_simulation.py`, `test_demography_modes.py`, `test_demography_differentiated.py`, `tr6_tr8_baseline_support.py`, `test_tr6_tr8_current_baseline.py` y `test_tr6_tr8_scientific_contracts.py` (seleccion explicita de RK4). Los archivos historicos MATLAB, minimos cuadrados y control optimo permanecen intactos.

Documentacion/herramientas: este informe, `validate_lsoda.py`, `lsoda_comparison.md` y los resultados bajo `results/lsoda_*`/`results/rk4_regression_tests.txt`.

La convergencia observada cubre los escenarios indicados; no certifica cualquier parametro arbitrario. Las tolerancias pueden necesitar ajuste para magnitudes o regimenes distintos. Los fallos de identidad historica de fuentes se conservan visibles y no equivalen a un error numerico.


## Resultados de ejecucion

- Regresion numerica RK4 de Tr4/Tr6/Tr8 y modos demograficos: **26 pruebas, OK** (`results/rk4_regression_tests.txt`).
- LSODA y contrato de etapas RK4 no unitarias corregido: **6 pruebas, OK** (`results/lsoda_final_focused.txt`).
- LSODA y demografia diferenciada, despues de seleccionar RK4 en sus dos pruebas historicas restantes: **11 pruebas, OK** (`results/lsoda_differentiated_tests.txt`).
- LSODA, 49 regresiones archivadas Tr6/Tr8 y contratos cientificos: 65 pruebas, con un unico fallo inicial en la prueba especifica de etapas RK4 que todavia seleccionaba LSODA. Las 49 regresiones archivadas pasaron. Ese fallo se corrigio seleccionando RK4 y se verifico en la ejecucion de 6 pruebas anterior (`results/lsoda_scientific_tests.txt`).
- LSODA y controlador/CLI Tr0: 16 pruebas, con un fallo de identidad historica en `src/hpv/parameters/demography.py` (archivo no modificado por esta migracion); las comprobaciones funcionales pasaron (`results/lsoda_tr0_tests.txt`).
- Suite general: **601 pruebas, 102 entradas de fallo, 0 errores de ejecucion**, en 324.634 s (`results/lsoda_full_tests.txt`). Esta ejecucion detecto 25 entradas de fallo en las dos pruebas de demografia diferenciada pendientes de seleccionar RK4 (una de etapas y 24 subcasos con igualdad exacta); despues de corregirlas las 11 pruebas focalizadas indicadas arriba pasaron. No se repitio toda la suite despues de esa ultima adaptacion de pruebas. Las otras 77 entradas corresponden a identidad de fuentes, hashes, comentarios asociados o catalogos historicos. No se afirma que la suite general este en verde.

Entre las discrepancias historicas hay fuentes que esta tarea no modifico, como demografia, condiciones iniciales y utilidades. Otras corresponden a archivos que necesariamente cambiaron por la migracion. Cuatro comprobaciones de catalogo detectan que `tests/test_tr0_main.py` cambio su referencia determinista de Euler a LSODA. Las referencias y los hashes esperados se mantienen intactos para no convertir una actualizacion documental en evidencia cientifica. Resolver la identidad de versiones historicas queda pendiente de su auditoria especifica.
