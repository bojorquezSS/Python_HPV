# Etapa 2D.1: diagnóstico de la suite integrada

Fecha: 03/11/2026. Ejecución, diagnóstico y documentación; no se modificaron producción, pruebas ni referencias anteriores.

## 1. Resultado principal

La suite descubre y ejecuta **440 pruebas**: las 354 anteriores más las 86 añadidas en 2A/2B/2C. Las nuevas pruebas pasan íntegramente. Persisten los **26 registros históricos, correspondientes a 18 métodos**, con los mismos identificadores y mensajes de aserción. Se reproduce además **un error de infraestructura de codificación** en una prueba de CLI existente, ajeno a las ecuaciones.

| Resultado | Cantidad |
|---|---:|
| Pruebas ejecutadas | 440 |
| Métodos aprobados | 421 |
| Métodos con fallos de aserción | 18 |
| Registros de fallo, incluidos subtests | 26 |
| Métodos con error de ejecución | 1 |
| Omisiones | 0 |
| Expected failures / unexpected successes | 0 / 0 |
| Nuevos registros de fallo de aserción | 0 |
| Registros históricos con mensaje cambiado | 0 |

La contabilidad de métodos es **421+18+1=440**, no 421+26+1. No se declara resuelto ningún registro histórico ni se interpreta su persistencia como inocuidad científica.

Evidencia principal:

- [Salida completa de la ejecución con registro estructurado válido](full_tests_verified.log).
- [Resultados, entorno, descubrimiento, identificadores, tracebacks y observaciones](results_verified.json).
- [Comparación individual de 26 registros y aserciones de 18 métodos](comparison.json).
- [Duplicaciones de horizontes deterministas de 24 años](duplicates.json).
- [Diagnóstico aislado de codificación](encoding_probes.json), [reproducción del error](encoding_probe_default.log) y [control con UTF-8 heredado](encoding_probe_inherited_utf8.log).

## 2. Preparación, entorno y reproducibilidad

Se revisaron los informes del plan, 2A, 2B y 2C indicados en la solicitud. Se conservaron los logs y JSON de `constant_population_differentiated_2026-11-03`, que contienen los 26 identificadores originales. La comparación usa el log histórico completo, no únicamente el resumen de la segunda auditoría.

Entorno registrado: Python **3.13.16**, Windows **11 build 26200**, NumPy **2.5.4**, SciPy **1.18.1**, Matplotlib **3.11.2**. `results_verified.json::environment` conserva versión completa, ejecutable, directorio de trabajo, configuración NumPy, PYTHONPATH y PYTHONHASHSEED. Los detalles de codificación del padre y de un hijo del mismo ejecutable están en `encoding_probes.json`.

Comando principal:

```powershell
.venv/Scripts/python.exe -B -X utf8 docs/test_separation_2D1_2026-11-03/run_suite.py --suffix _verified
```

Descubrimiento: `unittest.defaultTestLoader.discover(<raíz>/tests, pattern='test*.py')`, sin lista de exclusión, sin `-k`, sin selección por resultados previos. `failfast=False`, `buffer=False`, verbosidad 2. Los 440 identificadores descubiertos se guardan en el JSON. No se añaden `skip`, `xfail`, cambios de expectativas ni marcas de fallo esperado.

El ejecutor solo añade observación en memoria mediante `sys.setprofile`: no reemplaza funciones, parámetros, resultados ni módulos de producción. Registra llamadas reales a `simulate`, argumentos resumidos por hashes y hashes de salidas. El tiempo incluye esa sobrecarga; no constituye un benchmark sin instrumentación.

La ejecución principal tardó **307,498 s según unittest** y **310,984 s incluyendo el descubrimiento y la ejecución medidos por el ejecutor**. No incluye la comprobación final de hashes. Se conservaron stdout/stderr y el informe completo de unittest, incluidos errores de los hilos lectores de subprocesos.

Hubo una primera ejecución completa, también de 440 pruebas y con 26 fallos más el mismo error de CLI, en **322,102 s según unittest**. Su log íntegro está en `full_tests.log`. Después de terminar las pruebas, su guardado JSON falló porque el observador había registrado el NaN que una prueba suministra deliberadamente como entrada inválida. Ese **error del ejecutor diagnóstico**, posterior a la suite, no se cuenta como otro error de los modelos ni de unittest.

Se conservan `run_suite_attempt1.py` y `results_attempt1_partial.json`; este último es deliberadamente un archivo parcial **no utilizable como JSON válido**. Se corrigió únicamente el ejecutor nuevo para representar entradas no finitas como texto y se repitió toda la suite, con el mismo descubrimiento y la misma codificación. No se sobrescribió la primera salida. La fuente válida para los resultados estructurados de esta entrega es `results_verified.json`.

Los ejecutores rechazan sobrescribir sus salidas. Para reproducirlos en esta misma carpeta será necesario conservar primero los artefactos actuales y emplear una copia de trabajo diagnóstica; no se deben eliminar ni actualizar referencias para permitir la ejecución.

## 3. Error nuevo: codificación padre–subproceso

Identificador exacto:

`test_antibody_comparison.AntibodyComparisonTests.test_cli_overlay_implies_compare_and_prints_table`.

La prueba ejecuta `python -B -m hpv.visualization.antibodies` con `capture_output=True, text=True`. El padre de la suite se inició con `-X utf8`; el argumento `-X` no se transmite automáticamente a ese hijo. En este entorno:

| Proceso | Modo UTF-8 | Codificación pertinente |
|---|---:|---|
| Padre | 1 | Lectura de texto UTF-8 |
| Hijo sin ajuste de entorno | 0 | stdout CP1252 |

El hilo `_readerthread` de `subprocess` lanza `UnicodeDecodeError` al leer el byte `0xf3` de la tabla emitida por el hijo. Después `result.stdout` queda `None`; la aserción `assertIn('Err.K[%]', result.stdout)` produce el **TypeError** que registra unittest. El retorno del CLI había sido cero; el problema está en la captura del texto, no en un balance poblacional o una trayectoria.

Se verificó aisladamente la **misma prueba, sin modificarla**:

- Entorno predeterminado con padre `-X utf8`: vuelve a fallar con el mismo error; código 1.
- Únicamente en el proceso de control se añadió `PYTHONUTF8=1`, heredado por el hijo: la prueba pasa; código 0.

Los comandos exactos y el ajuste del control están en `encoding_probes.json`. La suite completa principal **no** recibió ese ajuste para ocultar el error: conserva el resultado desfavorable. No se ha ejecutado toda la suite bajo el entorno de control, por lo que no se afirma cómo se comportaría el resto en esa configuración.

Propuesta para 2D.2: acordar una convención explícita de codificación que alcance padre e hijos, o revisar el contrato de la llamada CLI para asegurar que emisor y lector usan la misma codificación. No basta con imponer `encoding='utf-8'` al lector si el hijo continúa emitiendo CP1252. No se aplicó esa corrección. Los registros anteriores no documentan suficientemente su configuración de codificación para fechar cuándo apareció esta incompatibilidad.

No se identificó otro error de ejecución en la suite. No se confirmó una nueva regresión matemática o numérica de los modelos; esa conclusión tiene el alcance de las pruebas ejecutadas.

## 4. Comparación de los 26 registros originales

`comparison.json::records` conserva los identificadores exactos, ambos tracebacks y las cadenas de `AssertionError` completas. La comparación excluye únicamente la ubicación de la pila como criterio causal; compara exactamente el contenido de la aserción, incluidos valores esperados/obtenidos. Los **26 coinciden** y ninguno desaparece. Los hashes abreviados siguientes son solo para lectura: los completos permanecen en los JSON y manifiestos originales.

Abreviaturas de cobertura nueva: **H** = integridad de snapshots 2A; **T** = evidencia de los 34 tramos 2B, con el resto de etapas conservadas; **P** = integridad del paquete actual 2C; **F** = regresión actual de 49 escenarios y equivalencia Tr6–Tr8; **S** = contratos algebraicos actuales. Son comprobaciones complementarias, no sustitutos automáticos del contrato histórico.

| Nº | Registro histórico | Expectativa que continúa fallando | Cobertura complementaria / decisión pendiente |
|---:|---|---|---|
| 1 | Demography, MATLAB de trabajo | `main_BD_ParamRev2016_2040.m`: 9fbf82… frente a 721f50… | H verifica copia; falta decidir el tratamiento de identidad documental con el workspace |
| 2 | Reorganización, comentarios | Mismas siete cadenas literales ausentes | Sin sustituto nuevo del contador literal; decisión documental |
| 3 | Reorganización, modelos intactos | Primera aserción Tr0 init: 27a5fd… frente a e82c69… | T demuestra A en esa fuente; H/F/S no resuelven el resto del bucle ni Tr0/Tr4 |
| 4 | Reorganización, libro de linaje | Primer conflicto demography: 837381… frente a e96b76… | H/T informan 33+1; E y autorización completa siguen pendientes |
| 5 | PROJ `[demography.py]` | 837381… frente a e96b76… | T: tramo E, validación numérica no recupera fuente |
| 6 | PROJ `[__init__.py]` | 76fdfa… frente a ecbd28… | T: E; falta contenido esperado |
| 7 | PROJ `[transmission.py]` | 5dd8b9… frente a 4feb69… | T: E; no aprobar cadena por un traslado parcial |
| 8 | PROJ `[progression.py]` | c1654e… frente a 1aa333… | T: E; alias y CI funcionales no prueban identidad completa |
| 9 | PROJ `[waning.py]` | 135f02… frente a c80227… | H/T por versión; revisiones científicas conocidas no completan ese tramo E |
| 10 | PROJ, aserción sin subtest | Mismo MATLAB de trabajo del registro 1 | H de captura; misma decisión documental que 1 |
| 11 | Tr0, integridad general | Demography postraslado; luego hay entradas no alcanzadas | H/T; sin contrato actual de Tr0 en 2C |
| 12 | Tr0 diagnostics, integridad | Dependencias postraslado distintas | H/T; no inferir validez ni error de R0 por hash |
| 13 | Tr0 main, integridad | Dependencias distintas; empaquetado/otras fuentes quedan parcialmente ocultos | H/T; revisar todas las expectativas de esa etapa |
| 14 | Tr0 plotting, integridad | Dependencias distintas; bucles de Python/MATLAB mezclados | H/T; la batería nueva no valida figuras de Tr0 |
| 15 | Tr6, source_snapshot | Primera dependencia postraslado distinta | H/T/P/F/S; J_d documentado y modos actuales no prueban toda la historia |
| 16 | Tr8, source_snapshot | Primera dependencia postraslado distinta | H/T/P/F/S; conservar políticas CI y huecos históricos |
| 17 | Utils, coverage AST/API | AST todavía incluye docstring | H/T de fuentes; falta separar y aprobar comparación ejecutable/API sin perder firma, tipos y errores |
| 18 | Utils, integridad | Tr0/vaccination: 440e11… frente a 654e2a… | H/T; wrapper completo esperado sigue E |
| 19 | Utils, rounding AST/alias | AST difiere por documentación tras normalizar nombre | No hay comparador funcional nuevo equivalente; decisión sobre docstring y preservación de API |
| 20 | Waning, MATLAB de trabajo | `CaidaDeAnticuerpos.m`: c51249… frente a f64d7b… | H de captura; pendientes versionado HPV18 y ejecución MATLAB aislada |
| 21 | WAN `[demography.py]` | Mismo par del registro 5 | H/T; mantener ambos identificadores y su E |
| 22 | WAN `[__init__.py]` | Mismo par del registro 6 | H/T; E no resuelto |
| 23 | WAN `[transmission.py]` | Mismo par del registro 7 | H/T; E no resuelto |
| 24 | WAN `[progression.py]` | Mismo par del registro 8 | H/T; conservar etapa postraslado |
| 25 | Waning recalculation, otros módulos | Progression 0c2398… frente a 1aa333… | H/T; etapa distinta de c1654e…, no intercambiar referencias |
| 26 | Scientific corrections, ecuaciones/CI | Primera CI Tr0: 40cf99… frente a c3e15f… | T: E; F/S actual de Tr6/Tr8 no certifica Tr0 ni todo el bucle |

Los registros 1 y 10 son la misma diferencia de fuente MATLAB con dos contratos de prueba. Los 5–8 y 21–24 comparten causas, pero conservan sus orígenes y expectativas. La nueva clasificación de evidencia sigue siendo A=3, C=3, E=28 en los 34 tramos conocidos, sin B/D demostrados ni aprobación formal inferida. No equivale a clasificar o resolver los 26 registros como si fueran 26 defectos independientes.

## 5. Correspondencia verificable de los 18 métodos

Los archivos son relativos a `tests/`. El JSON incluye por método su identificador completo `módulo.Clase.método`, línea, SHA-256 actual, código original íntegro y cada llamada de aserción con su línea/expresión. También enumera los identificadores exactos y el resultado aprobado de las nuevas comprobaciones vinculadas. Por tanto, la tabla no depende únicamente de nombres parecidos.

Nombres de mecanismos nuevos: H corresponde a `HistoricalSnapshotIntegrityTests.test_archived_references_and_manifest_coverage`; T a `KnownRevisionTraceabilityTests.test_known_33_and_extra_are_assessed_without_approval`; P a `BaselinePackageIntegrityTests.test_all_archived_artifacts_and_49_references`; F/S a los métodos actuales enumerados en `comparison.json::methods[].complementary_tests`.

| Método histórico | Aserciones originales / archivos | Complemento nuevo | Sin cobertura equivalente / decisión antes de modificar |
|---|---|---|---|
| `test_demography::test_reference_matches_current_matlab_files_when_available` | Bytes de fuentes MATLAB de trabajo frente a `fixtures/demography/manifest.json` | H comprueba las copias archivadas; el catálogo informa `current_source` | H no comprueba identidad del workspace; T de 2B no clasifica este par MATLAB. Decidir versionado documental |
| `test_initial_conditions_reorganization::test_all_associated_comments_preserved_verbatim` | Multiconjunto de comentarios de tres before frente a parámetros/CI actuales | Ninguna nueva aserción literal equivalente | Conservar las siete expectativas; decidir restauración contextual o criterio semántico explícito |
| `test_initial_conditions_reorganization::test_all_model_files_unchanged` | Hash actual de cada modelo frente a before_python_sha256 | H/T; F/S solo Tr6/Tr8 actuales | Primer Tr0 init A no resuelve otros modelos/etapas. Revisar todo el inventario y los huecos E |
| `test_initial_conditions_reorganization::test_historical_manifests_preserved_and_new_source_hashes` | Hashes de manifiestos, `python.after_sha256` y `new_python` | H para archivos; T para 33+1, con expectativas conservadas; F/S parcial | No se demuestra autorización de toda cadena ni equivalencia de las otras etapas. Decisiones por tramo |
| `test_projections::test_earlier_module_hashes_and_matlab_references_remain_unchanged` | Cadena de hashes centrales, snapshots y MATLAB de trabajo | H/T | No sustituye el contrato de cada revisión ni MATLAB actual; no añadir la raíz actual como continuidad ficticia |
| `test_tr0::test_reference_and_existing_module_integrity` | Capturas, fuentes MATLAB y dependencias Python | H/T contextual | 2C no cubre ciencia de Tr0 ni todo su código. Recuperar fuentes o adoptar raíz independiente explícita |
| `test_tr0_diagnostics::test_original_sources_and_existing_modules_unchanged` | Python previo/nuevo, manifiesto MATLAB y capturas | H/T contextual | No prueba R0 ni su referencia científica actual; separar integridad y diagnósticos manteniendo sus expectativas |
| `test_tr0_main::test_all_previous_sources_and_packaging_unchanged` | Dependencias, pyproject, MATLAB y nuevos módulos | H/T contextual | No hay sustituto nuevo de empaquetado ni comportamiento main. Revisar versión de cada contrato |
| `test_tr0_plotting::test_all_previous_python_and_matlab_sources_unchanged` | Fuentes Python, capturas y MATLAB de trabajo | H/T contextual | No hay validación nueva de figuras Tr0. No cambiar hashes por el mero hecho de que otras figuras pasen |
| `test_tr6::test_source_snapshot` | Copias/working MATLAB y dependencias Python | H/T/P/F/S | F/S cubre 49 escenarios, no todas las versiones MATLAB o todos los parámetros; conservar tramos E y decidir revisiones C |
| `test_tr8::test_source_snapshot` | Igual estructura de integridad que Tr6 | H/T/P/F/S, Vm y políticas | No demuestra toda su historia ni autoriza normalizaciones. Distinguir CI originales y alternativas explícitas |
| `test_utils::test_coverage_exact_function_and_import_compatibility` | Alias, AST, valores, tipos y firma contra función R4 | H/T de archivos, no reemplazo funcional completo | El fallo AST impide alcanzar varias aserciones posteriores. Separarlas sin eliminar el contrato; aprobar exclusión limitada de docstring |
| `test_utils::test_hash_lineage_sources_and_all_utility_files` | Fuentes actuales y snapshots Python/MATLAB | H/T | Función disponible no equivale a módulo completo recuperado. Revisar wrapper E y cada expectativa no alcanzada |
| `test_utils::test_rounding_original_function_and_alias` | Alias y AST con nombre normalizado | H/T de contexto, sin comparador nuevo equivalente | Mantener pruebas Decimal/API existentes; decidir comparador ejecutable y documentación por separado |
| `test_waning::test_current_matlab_sources_match_snapshots_when_available` | Fuentes actuales frente al snapshot científico | H de captura; catálogo de diferencias | No hay ejecución MATLAB nueva ni clasificación automática de este par en 2B. Versionar HPV18 antes de aceptar otra referencia |
| `test_waning::test_snapshot_integrity_and_earlier_modules_unchanged` | Tamaños/hashes de copias y cadenas centrales | H/T | Identidad de snapshots no completa la cadena de fuentes actuales. Conservar versiones científicas de anticuerpos |
| `test_waning_recalculation::test_other_production_modules_are_unchanged` | audit_before y exclusiones concretas de aquella revisión | H/T contextual | No equiparar progression 0c2398… con c1654e…. Revisar alcance exacto de las excepciones sin ampliarlo globalmente |
| `test_waning_scientific_corrections::test_epidemiological_equations_and_initial_conditions_unchanged` | Hashes de ecuaciones/CI de todos los modelos antes de esa corrección | H/T; F/S actual de Tr6/Tr8 | Falta CI Tr0 exacta y cobertura equivalente de Tr0/Tr4. Preservar referencias antes de descomponer el bucle |

Las asociaciones H/T son a veces **contextuales**, no pruebas del mismo tramo: T clasifica 34 pares concretos y conserva las demás etapas sin adjudicarlas. P protege únicamente el paquete actual. Ninguna fila reclama equivalencia total; el JSON marca `equivalence_claim=false`.

## 6. Validación actual dentro de la suite completa

| Grupo nuevo | Aprobadas |
|---|---:|
| Recolector 2A | 10/10 |
| Integridad histórica 2A | 2/2 |
| Trazabilidad 2B | 11/11 |
| Integridad del paquete 2C | 3/3 |
| Regresión actual y controles Tr6/Tr8 | 54/54 |
| Contratos científicos independientes | 6/6 |

La caché 2C ejecutó sus **49 integraciones largas**, cubrió las 49 referencias y registró máxima diferencia **0,0** en t/estados/totales/desviaciones. Sus módulos HPV proceden de `src/hpv`, según `results_verified.json::current_baseline.modules`. No se ejecutó el ZIP para aprobar la implementación actual ni se actualizó su contenido.

Esto verifica que la batería nueva funciona junto a la anterior en el alcance observado. No reconstruye fuentes E, no prueba validez clínica universal y no acredita que la nueva raíz descienda íntegramente de cada hash antiguo.

## 7. Duplicaciones observadas y oportunidades

Se observaron **252 llamadas a simulate** en el proceso principal. Incluyen entradas inválidas y ensayos cortos; no todas son integraciones completas. Se completaron **199 horizontes largos**: 118 de 24 años en Tr4/Tr6/Tr8 y 81 de 25 años en Tr0.

| Modelo | Integraciones largas observadas |
|---|---:|
| Tr0, 25 años | 81 |
| Tr4, 24 años | 19 |
| Tr6, 24 años | 42 |
| Tr8, 24 años | 57 |

Para Tr4/Tr6/Tr8 se encontraron **35 grupos repetidos** con el mismo modelo, paso, horizonte, modo y hash de la estructura completa de parámetros/CI. En todos coinciden también los hashes de las salidas observadas. Son **118 llamadas para 60 combinaciones distintas**, con **58 repeticiones potenciales**, no 58 ejecuciones automáticamente eliminables.

Ejemplos verificables en `duplicates.json::strict_groups`:

- Tr4 caso de referencia, `original`, h=0,1: cuatro ejecuciones entre los dos módulos demográficos, el fixture de simulación y una comprobación de reproducibilidad.
- Tr6 caso 0, `original`, h=0,1 y h=0,05: cuatro ejecuciones por paso entre demografía, 2C y reducción dinámica Tr8→Tr6.
- Tr6 caso 0, modo simplificado: tres ejecuciones por paso entre los dos módulos demográficos y 2C; modo diferenciado: dos.
- Tr8 caso 0, `original`, h=0,1: cuatro ejecuciones; caso 4, `original`/simplificado: tres por paso entre demografía y 2C.
- Tr6 sintético de transferencia de protección: duplicaciones entre solución analítica y convergencia; estas no son el escenario epidemiológico de 2C.

Oportunidades para 2D.2, **sin implementarlas ahora**:

1. Compartir resultados de escenarios deterministas idénticos entre los dos módulos demográficos y 2C, conservando las comparaciones contra cada CSV antiguo. Tr4 necesitaría soporte explícito adicional; no se debe forzar al proveedor exclusivo Tr6/Tr8.
2. Conservar integraciones independientes donde la prueba pretende demostrar reproducibilidad. Sustituir ambos lados por la misma caché volvería vacía esa aserción. Mantener las verificaciones de default, copia de entradas y ausencia de mutación.
3. Preservar referencias a objetos parámetros/CI y metadatos de cada prueba, no solo matrices numéricas coincidentes. Una caché compartida no debe cambiar la identidad o procedencia que se está comprobando.
4. Reutilizar las mismas trayectorias para balances/equivalencias, manteniendo contratos cortos de RK4 aparte; 2C ya lo hace internamente.
5. No compartir automáticamente Tr0: consume incrementos brownianos o RNG incluso en algunas situaciones con sigma=0. El observador no registró los incrementos ni el estado del generador, por lo que **no puede certificar equivalencia semántica de sus 81 llamadas**. Se identifican sus horizontes, pero su posible consolidación queda pendiente de instrumentación específica del ruido y de revisar las aserciones.

El observador no sigue integraciones que ocurren en subprocesos CLI; no se presenta este recuento como total universal del árbol de procesos. Las llamadas de fixtures de clase se etiquetan `class_or_module_fixture`. La igualdad de hash de salida solo prueba estas ejecuciones observadas. Los tiempos incluyen instrumentación y no permiten prometer un ahorro proporcional a 58 llamadas.

## 8. Decisiones pendientes para 2D.2

1. Acordar la codificación heredada de CLI, registrar el entorno elegido y volver a validar el error aislado; no cambiar ecuaciones o referencias por este problema de texto.
2. Aprobar una descomposición por aserción de los 18 métodos, usando el código/expresiones de `comparison.json`. Preservar integridad histórica, comprobaciones actuales y relaciones de etapas como contratos distintos.
3. Resolver por decisión documental los siete comentarios, los pares documentales demostrados y los comparadores AST. No normalizar constantes, operaciones o firmas para hacer pasar una comparación.
4. Mantener E donde falte fuente exacta; recuperar contenidos o adoptar una raíz independiente explícita, sin afirmar continuidad inexistente. La evidencia C y las pruebas numéricas no equivalen a aprobación formal de todo el tramo.
5. Definir versiones científicas de anticuerpos/egresos y el alcance de una futura validación MATLAB HPV18, sin reemplazar capturas antiguas.
6. Autorizar individualmente las refactorizaciones de simulaciones que preserven reproducibilidad, procedencia y cobertura. Las 58 repeticiones son oportunidades que requieren revisión, no una autorización para eliminarlas.
7. Tras implementar únicamente lo aprobado, repetir la suite sin filtros y clasificar cada cambio de identificador mediante su aserción y evidencia. No exigir una suite verde mediante omisiones o actualización masiva de hashes.

## 9. Archivos nuevos y preservación

Solo se crean archivos en este directorio:

- `run_suite.py`, `run_suite_attempt1.py`: ejecutor corregido y copia exacta del primer ejecutor diagnóstico.
- `full_tests.log`, `full_tests_verified.log`: las dos salidas completas, sin sobrescribirlas.
- `results_attempt1_partial.json`: guardado incompleto, conservado y etiquetado; no es fuente de análisis estructurado.
- `results_verified.json`: registro estructurado principal válido.
- `analyze.py`, `comparison.json`, `duplicates.json`: análisis reproducible de resultados, aserciones y duplicaciones deterministas.
- `encoding_probe.py`, `encoding_probes.json`, `encoding_probe_default.log`, `encoding_probe_inherited_utf8.log`: controles aislados de infraestructura.
- `informe.md`: este informe.

La ejecución principal inventarió antes y después **1 032 archivos previos** de `src`, `tests`, `examples`, `docs` y `pyproject.toml`, excluyendo bytecode y este directorio nuevo: **cero modificaciones, eliminaciones o adiciones fuera de este directorio**. El resultado está en `results_verified.json::preservation`.

La verificación final contrasta además los **1 226 archivos del inventario protegido** y los **64 archivos del paquete de línea base**, sin cambiar sus hashes. El alcance es el de esos inventarios, no todo el disco. No se ejecutó MATLAB ni se regeneraron snapshots o valores esperados.

Las únicas correcciones realizadas durante esta etapa afectan al ejecutor diagnóstico nuevo, no a pruebas, recolectores, modelos o referencias protegidas. No se aplicó una solución al error de codificación ni a los 26 fallos históricos: se conservaron para la decisión de 2D.2.
