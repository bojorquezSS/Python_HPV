# Correccion de interfaz LSODA: solve_ivp

## Alcance

Se sustituye exclusivamente la llamada SciPy del integrador determinista compartido por `solve_ivp(method="LSODA")`. Las ecuaciones de HPV y CC, parametros, condiciones iniciales, normalizacion, orden de compartimentos, escenarios y modos demograficos no se modificaron. Tampoco se modificaron minimos cuadrados, control optimo, MATLAB, hashes ni referencias historicas existentes.

Archivos de codigo modificados: `src/hpv/utils/integration.py` y `tests/test_lsoda_integration.py`. Herramienta nueva: `docs/validate_solve_ivp_lsoda.py`. Documentacion: se actualizo la arquitectura vigente en `docs/lsoda_migration.md`; se anadieron este informe y `docs/solve_ivp_lsoda_comparison.md`. Todos los resultados de esta correccion tienen nombres nuevos; los resultados anteriores permanecen intactos.

## Interfaz, discontinuidades y errores

La rama LSODA llama `solve_ivp(interval_rhs, (start, end), x, method="LSODA", t_eval=grid, rtol=rtol, atol=atol)`. Se mantienen `rtol=1e-8`, `atol=1e-10` y su configuracion publica, incluido atol por compartimento. Se transpone `sol.y` para conservar la estructura temporal por filas. Antes de aceptar la solucion se comprueban `sol.success`, tiempos solicitados, dimensiones y finitud. En caso de fallo se informa el intervalo y `sol.message`; no se acepta una trayectoria parcial.

Se conserva el particionado anual y el estado final de cada tramo se usa como condicion inicial del siguiente. `t_span` limita la integracion a cada tramo, sustituyendo el anterior `tcrit`. En el cierre anual se reutiliza exactamente el limite izquierdo representable `nextafter(2016+end, -inf)-2016`; al iniciar el siguiente ano se usa su nuevo valor. No se modifica la interpolacion de parametros ni se duplican muestras. Una prueba nueva audita directamente ambos extremos y la transferencia del estado cuando el tiempo del salto no pertenece a la malla solicitada.

RK4 conserva su rama y sus resultados de referencia; Euler-Maruyama conserva la simulacion estocastica y su consumo aleatorio. No se cambiaron las interfaces de los modelos ni del controlador Tr0.

Referencia de la interfaz: [documentacion oficial de solve_ivp](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html).

## Comparacion de las 13 configuraciones

Antes de editar el integrador se capturaron las 13 trayectorias completas odeint en `results/odeint_interface_baseline.npz`. Sus estados finales coinciden exactamente con los del informe anterior `results/lsoda_validation.json`, que no fue modificado.

Se repitieron Tr0 fijo sin ruido, Tr4 caso 0, Tr6 caso 0 y Tr8 casos 0 y 4; estos tres ultimos modelos cubren los modos original, constant_population y constant_population_differentiated. Se conservaron mallas, parametros y condiciones iniciales. Se repitieron tambien las referencias RK4 con pasos 0.1, 0.05 y 0.025 y el refinamiento de tolerancias a 1e-10/1e-12 y 1e-12/1e-14.

Resultados:

- Diferencia maxima absoluta solve_ivp frente a odeint en todas las trayectorias: **8.23355e-9**, en Tr8 caso 4, modo original.
- Diferencia maxima absoluta en estados finales: **1.21383e-9**.
- Las 13 configuraciones son finitas y convergen al reducir tolerancias.
- Minimo observado: **-2.41802e-11**, dentro de la tolerancia absoluta de no negatividad 1e-9; no se recortaron estados.
- Residuo algebraico poblacional maximo: **4.44644e-16**. Cambio maximo de poblacion en modos constantes: **7.99361e-15**.
- Las diferencias respecto de RK4 .025 mantienen el orden de magnitud anterior (hasta aproximadamente 3.8e-7 en Tr4/Tr6/Tr8).

La [tabla por configuracion](solve_ivp_lsoda_comparison.md) contiene diferencias absolutas, relativas y finales. El [JSON completo](../results/solve_ivp_lsoda_validation.json) incluye estados finales de solve_ivp, odeint y RK4, convergencia y cantidades por 100,000 de la poblacion inicial de cada sexo. Los errores relativos excluyen referencias de magnitud menor o igual a 1e-8 y se presentan junto al error absoluto. No se exige igualdad exacta entre las dos interfaces LSODA: la inicializacion y el control de sus pasos pueden producir diferencias numericas sin cambiar las ecuaciones.

## Reproduccion

```powershell
.venv/Scripts/python.exe docs/validate_solve_ivp_lsoda.py
.venv/Scripts/python.exe run_tests.py test_lsoda_integration test_tr4_simulation test_tr6_simulation test_tr8_simulation test_demography_modes test_demography_differentiated test_tr6_tr8_current_baseline test_tr6_tr8_scientific_contracts test_tr0_main
.venv/Scripts/python.exe run_tests.py discover -s tests -p 'test*.py'
```

La captura odeint se genero antes de cambiar la interfaz, con `--capture-odeint`; la herramienta impide sobrescribirla. No se actualizaron `results/lsoda_current_sources.json`, manifiestos ni hashes historicos.

## Pruebas

Las siete pruebas especificas de LSODA pasaron, incluidos fallo por sol.success=False, rechazo de salidas incompletas/no finitas, extremos anuales, convergencia, balances, reproducibilidad, mallas no uniformes y equivalencia Tr6/Tr8. Los registros completos de las ejecuciones finales son `results/solve_ivp_focused_tests.txt` y `results/solve_ivp_full_tests.txt`. Los resultados y la clasificacion final se indican a continuacion.


### Resultado final de las ejecuciones

| Ejecucion | Pruebas | Resultado funcional | Fallos de integridad historica | Errores de ejecucion |
|---|---:|---|---:|---:|
| LSODA especificas | 7 | Todas pasan | 0 | 0 |
| Focalizadas completas | 110 | 109 pasan; la restante comprueba identidad de fuentes | 1 | 0 |
| Suite general final | 603 | Ningun fallo funcional identificado | 77 entradas de asercion fallida | 0 |

La suite general se ejecuto despues de todos los cambios de codigo y pruebas y termino en **340.925 s**. No se hicieron cambios posteriores de implementacion ni pruebas; solo se completo este informe y la clasificacion de sus resultados. Su estado global sigue siendo FAILED por integridad historica.

El unico fallo focalizado es `test_tr0_main.Tr0MainTests.test_all_previous_sources_and_packaging_unchanged`: detecta una discrepancia previa de identidad en `src/hpv/parameters/demography.py`, que esta correccion no modifico.

Las 77 entradas de fallo de la suite general coinciden, incluido el numero de subcasos, con las 77 aserciones historicas del registro anterior una vez separadas sus dos pruebas RK4 de demografia diferenciada, que ya habian sido corregidas. No aparecen encabezados nuevos de fallo. Se verifico la igualdad de ambos multiconjuntos; la [clasificacion completa](../results/solve_ivp_test_classification.json) conserva cada encabezado. Algunas discrepancias corresponden a revisiones previas de archivos ajenos a esta correccion; otras detectan fuentes cambiadas en la migracion anterior. No se afirma que todas las discrepancias sean inocuas: su auditoria de integridad permanece pendiente y no se altera para hacer pasar las pruebas numericas.

Categorias historicas: hashes/identidad de fuentes Python y MATLAB; comentarios y contenido archivado; AST de utilidades; numero o identidad de elementos de catalogos y evidencia de revisiones anteriores. Las comparaciones AST de cobertura y redondeo exigen identidad de codigo fuente, mientras sus comprobaciones funcionales independientes pasan. Las pruebas de trayectorias LSODA/RK4, contratos cientificos, balances, equivalencia Tr6/Tr8, Tr0 y ejemplos focalizados no presentan fallos funcionales.

No se modificaron hashes, referencias, snapshots ni formulaciones cientificas. La limitacion pendiente es la integridad historica registrada; la validacion numerica de la interfaz solve_ivp es satisfactoria para las 13 configuraciones evaluadas.
