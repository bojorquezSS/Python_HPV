# Etapa 2C: regresión de la implementación actual de Tr6 y Tr8

Fecha: 03/11/2026. Se ejecutó directamente `src/hpv` frente a las 49 referencias existentes. Resultado de la ejecución integrada: **86 pruebas aprobadas, cero fallos, errores u omisiones**, en **91,722 s**. Las 49 comparaciones fueron exactas, con diferencia máxima **0,0**, sin estados negativos ni valores no finitos.

## 1. Archivos nuevos y alcance

Se crean únicamente estos seis archivos:

1. `tests/tr6_tr8_baseline_support.py`: lector del paquete, construcción mediante adaptadores actuales, control del origen de módulos, caché en memoria y ejecutor de las pruebas seleccionadas.
2. `tests/test_tr6_tr8_current_baseline.py`: 49 regresiones individuales y cinco pruebas de entorno, origen, caché y equivalencia entre modelos.
3. `tests/test_tr6_tr8_scientific_contracts.py`: seis contratos de balances, ingresos, egreso de CC, Vm, CI y modo predeterminado.
4. `tests/test_baseline_package_integrity.py`: tres pruebas de integridad, cobertura y rutas del paquete.
5. `docs/test_separation_2C_2026-11-03/results.json`: diagnóstico de ejecución; contiene tiempos, diferencias, resultados por método, entorno y módulos importados. No contiene referencias nuevas ni trayectorias exportadas.
6. `docs/test_separation_2C_2026-11-03/informe.md`: este informe.

No se modifican producción, pruebas anteriores, recolectores 2A/2B, `tests/source_lineage.py`, manifiestos, snapshots, referencias MATLAB o la línea base. No se introducen dependencias.

## 2. Construcción y origen de la implementación evaluada

El soporte no importa `baseline.py`, no extrae el ZIP y no ejecuta fuentes congeladas. Importa `hpv.data`, utilidades y los modelos desde `src/hpv`. Antes y después de construir escenarios y ejecutar simulaciones inspecciona los módulos `hpv` cargados: su archivo real debe pertenecer a la ruta absoluta del proyecto `src/hpv`. Un módulo histórico o externo preexistente provoca un fallo explícito y exige usar un proceso limpio; no se elimina silenciosamente de `sys.modules`.

En esta ejecución se registraron **32 módulos HPV**, todos de producción actual. Sus rutas completas están en `results.json::loaded_hpv_modules`. Se comprueba además el rechazo de un módulo extranjero sintético, sin crear un archivo ni importar código histórico.

Se construyen siete escenarios mediante `original_dataset`, `recalculate`, los constructores de CI y `adapt_parameters` actuales. Las entradas centrales y las configuraciones completas —series, CI, unidades, metadatos, selección omega, beta y vacunación— se comparan exactamente con los JSON archivados. Los parámetros esperados no se cargan como parámetros reales de integración.

Se mantiene la selección A16, alpha=0,01, variante central y fuente group. Los cinco escenarios documentados usan beta calculada y el calendario `historical_then_fixed`. Los dos diagnósticos no unitarios usan beta explícita sintética 0,5/0,8, con su procedencia original; no representan una recalibración epidemiológica.

## 3. Lectura e integridad de las referencias

Se comprueban el manifiesto y su checksum lateral, los hashes y tamaños de todos los artefactos, el conjunto de archivos del paquete y los miembros del ZIP (rutas, duplicados, tamaño y hash). El ZIP solo se lee como bytes para verificar integridad.

La matriz esperada de 49 identificadores se construye independientemente de la lista del manifiesto. Por ello un descriptor desaparecido no elimina silenciosamente su prueba de regresión. Se verifican identificadores únicos, dimensiones, nombres y orden de estados, cuadrícula de tiempo, año, condiciones iniciales y coherencia de totales/desviaciones.

- Las **27 referencias CSV** se leen en su ubicación existente, mediante los punteros `.ref.json`, comprobando hash, cabecera y columnas. No se copian.
- Los **22 NPZ** existentes se cargan con `allow_pickle=False`, comprobando las cuatro claves y sus dimensiones. No se regeneran.
- Los arreglos de referencia y resultados compartidos se entregan con escritura deshabilitada. Los arreglos de parámetros del proveedor también se protegen frente a escritura accidental.

Identidad del paquete no equivale a autorización histórica ni a validez científica. El checksum no es una firma externa de aprobación. La comparación del ZIP no exige que una fuente actual sea idéntica a una versión histórica como condición para integrar: la producción actual se evalúa por sus resultados y contratos.

## 4. Resultados y cobertura efectiva

| Grupo | Pruebas | Aprobadas | Fallidas / errores / omitidas |
|---|---:|---:|---|
| Integridad del paquete 2C | 3 | 3 | 0 / 0 / 0 |
| Regresión y controles actuales 2C | 54 | 54 | 0 / 0 / 0 |
| Contratos científicos 2C | 6 | 6 | 0 / 0 / 0 |
| Etapa 2A, sin modificaciones | 12 | 12 | 0 / 0 / 0 |
| Etapa 2B, sin modificaciones | 11 | 11 | 0 / 0 / 0 |
| **Total integrado** | **86** | **86** | **0 / 0 / 0** |

Las 54 pruebas actuales contienen las 49 regresiones y cinco controles adicionales. Las 23 pruebas de 2A/2B son las solicitadas; no se ejecutó la suite histórica general. Antes de la ejecución integrada hubo una comprobación inicial de ocho pruebas de paquete y contratos cortos, también aprobadas; no se suma como ocho métodos distintos a la tabla final.

Cada escenario documentado cubre los tres modos y los pasos 0,1/0,05/0,025 años durante 2016–2040. Los dos diagnósticos cubren ambos modos conservativos con h=0,05. Se comparan exactamente tiempo, estados, totales y desviaciones, sin ampliar tolerancias.

| Escenario | Referencias ejecutadas | Máx. diferencia absoluta | Tiempo de integración acumulado (s) |
|---|---:|---:|---:|
| Tr6 caso 0 | 9 | 0,0 | 3,217214 |
| Tr8 caso 0 | 9 | 0,0 | 3,532983 |
| Tr6 caso 1 | 9 | 0,0 | 3,287880 |
| Tr8 caso 1 | 9 | 0,0 | 3,404595 |
| Tr8 caso 4 | 9 | 0,0 | 3,411209 |
| Tr6 caso 1, diagnóstico no unitario | 2 | 0,0 | 0,531915 |
| Tr8 caso 4, diagnóstico no unitario | 2 | 0,0 | 0,599193 |
| **Total** | **49/49** | **0,0** | **17,984989** |

Los tiempos de integración excluyen la lectura, los hashes, los contratos, las comparaciones y las otras pruebas. El tiempo total del ejecutor es 91,722 s; no es una garantía de rendimiento. `results.json::runs` conserva por cada uno de los 49 identificadores las diferencias máximas de t/estados/totales/desviaciones y el tiempo de su integración.

## 5. Equivalencia y vacunación masculina

Se verifican los parámetros compartidos y las CI de Tr6/0–Tr8/0 y de Tr6/1–Tr8/1–Tr8/4. Los controles de Tr8 tienen k_m=0, Vm(0)=0 y Vm(t)=0. En los tres modos y tres pasos, sus ocho estados compartidos coinciden exactamente con Tr6, mediante el mapeo explícito `[0,1,2,3,4,5,6,8]` de Tr8.

El caso activo Tr8/4 comparte la vacunación femenina con el caso 1; no se compara contra un escenario con vacunación femenina diferente. Se comprueba k_m=0 inmediatamente antes de 2024, k_m(2024)=−log(0,8), igualdad de trayectorias hasta la activación y Vm positivo después.

Al evaluar ambos RHS en el mismo estado activo, la diferencia directa corresponde exclusivamente a −k_m Sm en Sm y +k_m Sm en Vm. Los demás parámetros instantáneos coinciden. También se verifica independientemente:

`dVm/dt = k_m Sm − [beta_m (If+L+H)/Nf · (1−eV) + omega + J_dm] Vm`.

Las discrepancias indirectas posteriores entre trayectorias activas y controles son compatibles con esa vacunación y la dinámica acoplada; no se exige que solo Sm/Vm difieran a lo largo del tiempo. Los balances de las trayectorias se comprueban en las 49 ejecuciones.

## 6. Contratos matemáticos independientes

Las expectativas se formulan en las pruebas sin utilizar `effective_demography` como oráculo. Se prueban estados no triviales, Cf y Vm no nulos y tasas de egreso distintas (por ejemplo J_d=0,13 y J_df=0,04), para evitar que una coincidencia accidental oculte la diferencia de modos.

| Modo | Ingreso femenino | Ingreso masculino | Egreso Cf | Balance esperado |
|---|---|---|---|---|
| `original` | A_f original | A_m original | J_d Cf | dNf=A_f−J_df(Nf−Cf)−J_d Cf; dNm=A_m−J_dm Nm |
| `constant_population` | J_df Nf actual | J_dm Nm actual | J_df Cf | dNf=dNm=0 |
| `constant_population_differentiated` | J_df(Nf−Cf)+J_d Cf actuales | J_dm Nm actual | J_d Cf | dNf=dNm=0 |

Los ingresos se recuperan de las derivadas cancelando los demás flujos con expresiones independientes. Se comprueba Cf sin un egreso femenino adicional y se aísla la infección femenina para verificar que el denominador masculino de Tr8 incluya Vm.

Las pruebas RK4 son cortas (0,2 años, h=0,1): capturan los estados recibidos en las evaluaciones de RHS, comprueban Cf variable y contrastan el ingreso compensatorio con esos estados. No repiten horizontes de 24 años para verificar subpasos o el valor predeterminado. `derivatives`, `rhs` y `simulate` sin modo explícito reproducen `original`.

Se verifican los totales iniciales efectivos 1,3 y 0,7 sin normalizarlos. Mediante una copia en memoria de las entradas centrales se ensaya Vm inicial=0,1: `matlab_original` conserva su construcción Sm=N0M−Im y total masculino 1,1; `population_consistent` usa Sm=N0M−(Vm+Im) y total 1. Ambos modos conservativos preservan el total correspondiente a cada política, sin alterar los constructores originales.

Las cotas algebraicas son 64 epsilon por la escala de derivadas, y para conservación de trayectorias 32 epsilon por número de muestras y escala del total inicial, con rtol=0. Los ensayos cortos tienen cota absoluta de 3e−15. Estas cotas de redondeo no son tolerancias epidemiológicas ni estimaciones del error global del integrador. La comparación con referencias exige igualdad exacta, incluso si el entorno deja de estar certificado.

## 7. Caché, entorno y diagnóstico de fallos

El ejecutor integrado reutiliza resultados con una clave que incluye descriptor completo, configuración reconstruida, origen de fuentes y hashes del código actual. La caché solo existe en memoria. Se registraron **49 simulaciones largas**, una por referencia: equivalencias y balances reutilizaron esas mismas trayectorias. Solo se añaden simulaciones cortas para subpasos, políticas y default.

Separar los módulos de pruebas en procesos diferentes crea cachés distintas y puede repetir integraciones. Para la ejecución conjunta se recomienda:

```powershell
.venv/Scripts/python.exe -B -X utf8 tests/tr6_tr8_baseline_support.py
```

Para conservar un diagnóstico nuevo se puede añadir `--report docs/test_separation_2C_2026-11-03/<nombre_nuevo>.json`. El ejecutor rechaza sobrescribir un informe existente y restringe esa salida a este directorio. El informe original de esta entrega es [results.json](results.json).

El entorno resultó **certificado** según versión completa de Python 3.13.16, NumPy 2.5.4, plataforma Windows-11-10.0.26200-SP0 y configuración de NumPy archivadas. SciPy y Matplotlib no son necesarios para estas integraciones. NumPy emitió el aviso opcional sobre `pyyaml` al mostrar su configuración; no se instaló esa dependencia ni afectó la comparación.

Si el entorno difiere, una prueba informa expresamente que la reproducción exacta no está certificada, con los campos distintos. El ejecutor continúa las comparaciones y registra las diferencias observadas sin aplicar otra tolerancia ni omitirlas. Los fallos/errores quedan en el JSON con su traceback. Los resultados con diferencias no finitas usan `null` en la magnitud correspondiente y conservan los indicadores de finitud, para poder guardar el diagnóstico sin generar un JSON inválido.

Se comprobó adicionalmente en memoria el rechazo de un estado sintético con NaN y la serialización de sus métricas de fallo, además de la asociación de una subprueba fallida con su prueba padre. Estos ensayos del diagnóstico no modificaron producción ni referencias y no corresponden a discrepancias reales de las 49 trayectorias.

## 8. Límites

- No se ha demostrado equivalencia universal con MATLAB ni validez clínica de las hipótesis. La regresión se refiere a estas 49 referencias Python y los contratos descritos.
- No se prueba positividad para cualquier entrada o tamaño de paso, ni convergencia de orden cuatro por el mero hecho de conservar población.
- Los pasos y escenarios certificados son los declarados; no se añaden otros grupos omega, políticas o calibraciones como valores esperados nuevos.
- Una identidad de trayectoria muestreada no demuestra identidad universal de fuentes. Los hashes de código forman parte de la clave de caché; la trazabilidad histórica se sigue tratando en 2A/2B.
- No se refactorizan los horizontes de las pruebas demográficas históricas: la restricción de no modificarlas se conserva. La reutilización en memoria implementada corresponde a los módulos nuevos cuando se ejecutan juntos.
- Los 26 fallos originales no se ejecutaron como suite general, no se eliminaron, no se marcaron como esperados y no se declaran resueltos. Las categorías E y las decisiones pendientes de 2B permanecen.

## 9. Preservación de archivos

Antes de crear los archivos nuevos se registraron en memoria los SHA-256 de **1 026 archivos** de `src`, `tests`, `examples`, `docs` y `pyproject.toml`, excluyendo bytecode. La comparación final exige que no cambie ni desaparezca ninguno y enumera únicamente las seis adiciones de la sección 1.

También se verifican los 1 226 archivos del inventario protegido anterior y los 64 archivos de la línea base Tr6/Tr8. Se trata de un alcance delimitado por esos inventarios, no de una lectura universal del disco. No se actualizan esos hashes para realizar la comprobación.

No se efectuaron correcciones de modelos ni se reemplazaron resultados esperados. Cualquier discrepancia futura deberá conservarse como diagnóstico y revisarse antes de modificar un archivo protegido.
