# Tr4 retrospectivo: migracion numerica a LSODA

Fecha: 05/11/2026. Alcance: integracion retrospectiva y adaptaciones tecnicas necesarias. No se reabre la auditoria historica ni se alteran formulaciones, observaciones, normalizacion, parametros o hipotesis provisionales.

## Auditoria anterior al cambio

`trajectory.integrate` avanzaba con RK4 a paso `1/round(1/config.step)`, en anos calendario desde `2016-horizon` hasta 2017. Integraba simultaneamente siete estados `(Sf, If, L, H, Cf, Sm, Im)` y cinco acumuladores `(HPV_f, HPV_m, LSIL, HSIL, CC)`. El estado inicial era `configuration.initial` y los cinco acumuladores comenzaban exactamente en cero.

Las derivadas reducidas reutilizan las de Tr4 mediante un adaptador con Vf=0; los flujos se toman de `incidence_flows`. Los casos de 2016 se calculan restando los acumuladores entre 2016 y 2017 y multiplicando por las mismas escalas SICAM de 2016. Ninguna de esas funciones, formulas o escalas se modifico.

La politica implementada es exclusivamente `constant_2016`, con vacunacion nula. **No hay discontinuidades anuales de parametros en esta ruta** ni habia reinicios RK4 anuales independientes de su malla. Se conserva exactamente el calendario y el indice de 2016; no se introducen cortes, extrapolaciones, interpolaciones de parametros ni escenarios nuevos. Las discontinuidades anuales de las simulaciones deterministas generales siguen usando el tratamiento previo del integrador compartido.

`horizons.py` inyecta la prediccion en `fitting.solve`; `diagnostics.py` integra para refinar y medir sensibilidad. El objetivo capturaba cualquier ValueError y podia convertir errores de programacion en penalizaciones. El ejemplo generaba descripciones fijas de RK4. La auditoria no identifico una decision cientifica nueva necesaria para migrar.

## Implementacion y compatibilidad

- `Configuration` incorpora al final `method="lsoda"`, `rtol=1e-8`, `atol=1e-10`. `atol` admite un escalar o 12 entradas en el orden de estados mas acumuladores. Se validan opciones sin alterar las anteriores. Los argumentos posicionales anteriores conservan su orden.
- LSODA usa `integrate_ode`, que llama `solve_ivp(method="LSODA")`. Recibe los anos calendario originales y el mismo vector aumentado de dimension 12. `step` define las salidas, no el paso interno adaptativo.
- `method="rk4"` conserva el bucle anterior, su paso exacto `1/annual`, sus validaciones y su secuencia de evaluaciones. La comparacion automatica contra la secuencia anterior dio igualdad exacta de los 12 componentes.
- Se conservan `Trajectory`, sus dimensiones, propiedades, escalas, indice y formato de persistencia. `horizons.py`, `dynamics.py`, `adapters.py`, `historical_parameters.py`, `observations.py`, `objective.py` y `storage.py` permanecen intactos.
- El diagnostico conserva sus claves anteriores y anade diferencias al reducir tolerancias LSODA, incluidas las de acumuladores. El contraste de step se etiqueta como comparacion de malla para LSODA y como refinamiento de paso para RK4. Las firmas de horizons, diagnostics y fitting se conservan.
- El ejemplo conserva `--all-horizons` y anade `--method`, `--rtol`, `--atol`; sus escenarios y parametros no cambian. Todas sus configuraciones reciben las mismas opciones numericas, tambien en las comparaciones de sensibilidad.

Uso con parametros y observaciones ya construidos:

```python
config = Configuration(method="lsoda", rtol=1e-8, atol=1e-10)
trajectory = integrate(config, parameters, observations)
reference = integrate(replace(config, method="rk4", step=.025), parameters, observations)
```

## Errores numericos y de programacion

El integrador compartido emite `IntegrationError`, subclase de RuntimeError, solo cuando SciPy declara `sol.success=False` o la salida es incompleta/no finita. Los errores RuntimeError de la llamada/RHS ya no se envuelven indiscriminadamente como fallos numericos.

La ruta retrospectiva emite `InvalidTrajectoryError`, subclase de ValueError, para estados/derivadas no finitos o estados negativos. Se conserva el rechazo estricto de estados negativos, incluidas las evaluaciones intermedias: no se recorta ni renormaliza nada y no se relaja la condicion previa.

El objetivo conserva la penalizacion de cinco entradas 1e6 y el registro de candidatos rechazados. Captura especificamente IntegrationError, InvalidTrajectoryError, FloatingPointError y OverflowError durante la prediccion. ValueError, RuntimeError ordinario, TypeError, IndexError, dimensiones incorrectas y errores del calculo de residuos se propagan. Una prediccion numericamente no finita/negativa sigue siendo rechazada; una forma distinta de (5,) se considera error de interfaz. Un inicio o resultado final invalido sigue interrumpiendo el ajuste, sin convertirse en falsa convergencia sobre una penalizacion plana.

## Comparacion numerica sin ajuste

Se usaron los cinco horizontes existentes (5, 10, 15, 20, 30 anos), con betas fijas (1,1), mas cuatro diagnosticos de horizonte 10 con pares fijos (.3,.5), (2,3), (10,10) y (1e-6,1e-6), dentro de los limites existentes. **No son estimaciones calibradas ni escenarios cientificos adoptados.** Las condiciones iniciales y demas parametros son los existentes en todos los casos.

Se compararon los 7 estados y los 5 acumuladores durante toda la trayectoria y los casos de 2016, con salidas comunes de .1 anos. RK4 se ejecuto a pasos .1, .05 y .025. LSODA se ejecuto con tolerancias 1e-8/1e-10, 1e-10/1e-12 y 1e-12/1e-14. La referencia estricta es numerica, no una solucion exacta cientifica.

[Tabla de las nueve comparaciones](retrospective_lsoda_comparison.md). [Resumen JSON completo](../results/retrospective_lsoda_validation/summary.json). Los NPZ del mismo directorio conservan todas las trayectorias y acumuladores de ambos metodos y sus refinamientos; el JSON incluye diferencias por componente, errores relativos donde la referencia supera 1e-8, finales y casos en las escalas originales.

Resultados:

- Las nueve configuraciones son finitas, reproducibles, no negativas y con acumuladores crecientes. Minimo de estados y acumuladores: 0; minimo incremento acumulado: 2.83e-17. Condiciones iniciales, orden e indice 2016 conservados.
- Con betas (1,1), maximos absolutos frente a RK4 .025: **4.37e-9 en estados**, **2.98e-8 en acumuladores** y **0.02471 casos**. Las cantidades normalizadas no son conteos; los casos usan las mismas poblaciones fijas.
- En el extremo numerico (10,10), diferencias frente a RK4 .025: **1.89e-5 en estados**, **2.45e-5 en acumuladores** y **2.411 casos**. El error de estados RK4 frente a LSODA estricto baja de 2.96e-3 a 2.56e-4 y 1.89e-5 al refinar su paso. Se identifica como discrepancia numerica del paso RK4, sin alterar formulacion ni descartar el candidato.
- Las nueve configuraciones convergen al reducir tolerancias, tanto en estados como en acumuladores y casos. En (10,10), el error de estados LSODA frente a la referencia estricta baja de 3.71e-8 a 5.32e-10; el de acumuladores, de 4.36e-8 a 6.63e-10.
- Residuo algebraico maximo del balance poblacional: **5.38e-16**. Se comprueba el balance original, sin imponer poblacion constante.
- Cuadratura Simpson independiente de los cinco flujos sobre salidas estrictas .025: diferencia maxima **1.60e-8** en acumulados normalizados y **3.61e-5 casos** en 2016. Es una comprobacion de consistencia con error de cuadratura; no sustituye los acumuladores integrados. Una solucion analitica independiente comprueba tambien estados y acumulacion femenina con error absoluto inferior a 2e-12 a tolerancias estrictas.

## Pruebas ejecutadas

Comando final:

```powershell
.venv/Scripts/python.exe run_tests.py test_retrospective_lsoda test_retrospective_reconstruction test_lsoda_integration test_tr4_simulation test_tr6_simulation test_tr8_simulation
```

**43 pruebas, OK, 14.879 s**, en [el registro final](../results/retrospective_lsoda_final_tests.txt). Cubren errores del solver/objetivo, programacion no ocultada, calendario y dimensiones, analitica, RK4 exacto, refinamiento, finitud, no negatividad, monotonicidad, reproducibilidad, persistencia, diagnosticos y las simulaciones deterministas compartidas.

En la primera ejecucion, dos pruebas existentes dependian de RK4: una cota analitica 2e-12 a paso fijo y el rechazo de un paso grueso con beta_f=1e4. Se selecciono RK4 explicitamente en esas dos llamadas, manteniendo las aserciones y valores esperados; no se modificaron snapshots ni pruebas historicas de integridad. Se anadieron pruebas independientes LSODA, incluida la misma cota analitica con tolerancias estrictas. El registro inicial se conserva y no se sustituye por un resultado exitoso.

Las pruebas incluyen el ejercicio tecnico preexistente de ajuste de un ano, limitado a 35 evaluaciones y sus comprobaciones de persistencia. Las pruebas nuevas del objetivo usan un optimizador simulado. **No se ejecuto el ejemplo de calibracion completo ni una calibracion cientifica definitiva**; solo se comprobo su CLI mediante --help. No se repitio la suite general ni se reabrieron los 77 fallos historicos.

Para repetir exclusivamente las comparaciones, `python docs/validate_retrospective_lsoda.py` genera un directorio nuevo y rechaza sobrescribir el resultado existente. No llama a least_squares.

## Archivos modificados y decisiones pendientes

Produccion: `src/hpv/retrospective_reconstruction/trajectory.py`, `configuration.py`, `fitting.py`, `diagnostics.py`; `src/hpv/utils/integration.py` (excepcion especifica); `examples/tr4_retrospective_least_squares.py` (opciones y texto). Pruebas: dos selecciones RK4 en `tests/test_retrospective_reconstruction.py`, y nuevo `tests/test_retrospective_lsoda.py`. Documentacion/herramientas: este informe, tabla y `docs/validate_retrospective_lsoda.py`. Resultados nuevos bajo `results/retrospective_lsoda*`. Los archivos MATLAB, referencias, hashes y snapshots existentes permanecen intactos.

**Ninguna decision metodologica nueva requiere aprobacion para este cambio numerico.** Siguen pendientes, fuera del alcance y sin modificarse, las hipotesis cientificas provisionales del ajuste: semilla sintetica, vacunacion nula, politica constante de 2016 y correspondencia de datos/poblaciones. Antes de una calibracion definitiva tambien convendra evaluar la sensibilidad del ajuste/Jacobiano a las tolerancias elegidas. La validacion actual cubre los candidatos fijos descritos; no garantiza todo parametro arbitrario ni la aceptacion de cada candidato por el rechazo estricto de estados negativos.
