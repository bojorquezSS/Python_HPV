# T1: cierre documental de la investigación histórica con reservas

Fecha: **05/11/2026**, America/Hermosillo. Estado: **investigación histórica y búsqueda local concluidas con reservas**. Este cierre formal se emite por autorización expresa del usuario y crea únicamente este informe suplementario. No cambia resultados ni estados de pruebas anteriores.

## 1. Acto de cierre, autoridad y alcance

El usuario ha aprobado como plan documental el [Plan de cierre de auditoría histórica y transición a validación Python](../historical_audit_transition_2026-11-05/informe.md) y ha autorizado exclusivamente **T1**. Se registra con ello el cierre de la fase de investigación histórica desarrollada hasta ese plan, incluidas CP1 y CP2, en el alcance documentado de las auditorías.

El cierre significa que la evidencia disponible, las discrepancias y las limitaciones quedan conservadas y que no se continúa la búsqueda local ya realizada. **No significa migración terminada, modelos científicamente validados, aprobación de cambios científicos ni desaparición de fallos históricos.**

Este registro es adicional: no reescribe informes, manifiestos, marcas de autorización antiguas ni estados PEI. La aprobación documental de CP1 conserva su alcance limitado; el cierre de CP2 conserva sus resultados negativos. El usuario no ha autorizado T2–T5, CP3–CP7, correcciones o nuevas ejecuciones mediante este acto.

| Expediente o actividad | Estado formal en T1 | Reserva conservada |
|---|---|---|
| Auditorías históricas y trazabilidad hasta el plan de transición | Investigación concluida en su alcance documentado | No acredita continuidad completa, autorización científica ni conocimiento de toda diferencia posible. |
| **CP1: preparación de evidencia y propuestas documentales** | Concluida; sus 20 decisiones directas constan como aprobadas en el registro suplementario previo | Solo relaciones documentales, versiones y etiquetas. No restauración de comentarios ni validación científica de valores, calendarios o referencias. |
| **CP2: recuperación local y diagnóstico de empaquetado** | Investigación local concluida | Cero de las 28 fuentes E recuperadas exactamente; diagnóstico técnico de pyproject sin corrección ni prueba de instalación. |
| Plan documental de transición | Aprobado como plan por el usuario | Su implementación T2–T5 no queda autorizada por aprobar el documento. |
| **T1** | Cierre documental formalizado mediante este informe | No modifica los contratos originales ni declara resueltos sus identificadores. |

No se prescribe ejecutar todos los bloques correctivos antiguos para poder cerrar esta investigación. Sus tareas todavía pertinentes se trasladan por finalidad al trabajo Python; no se cancelan por ello decisiones científicas pendientes.

## 2. Tres estados diferentes que deben conservarse

| Ámbito | Estado | Consecuencia |
|---|---|---|
| **Investigación histórica y búsqueda local** | Concluidas con reservas | Expediente preservado, huecos declarados y sin nuevos barridos generales de las mismas fuentes. |
| **Migración MATLAB–Python** | Todavía en curso | Cada componente pendiente necesita una formulación y evidencia de implementación explícitas; este cierre no lo declara migrado. |
| **Validación técnica y científica Python** | Todavía en desarrollo | API, datos, numerics, ecuaciones, propiedades y pertinencia epidemiológica requieren contratos y resultados propios en su alcance. |

Se conserva la dirección del proyecto: **MATLAB es referencia histórica**, y las comparaciones MATLAB–Python siguen siendo pertinentes cuando sean necesarias para un componente pendiente de la **misma formulación científica**. Tras migrarlo y validarlo, el desarrollo posterior continuará en Python sin comparaciones recurrentes obligatorias con MATLAB.

MATLAB no se presume científicamente correcto ni Python incorrecto por diferir. Reproducir un error histórico no es criterio de aceptación científica. M1/M2/M3 del plan se mantienen: verificar diferencias de migración con formulación común, validar revisiones posteriores Python independientemente y conservar M3 cuando no se pueda determinar el origen. Un hash no decide esa clasificación.

## 3. Evidencia y resultados que quedan preservados

Se conservan fuentes, hashes esperados, libros de linaje, manifiestos, snapshots, MAT/NPZ/CSV, respaldos B0, parches, logs, JSON y resultados B2.1–B2.5; también C0, CP1, su aprobación, CP2 y el plan aprobado. No se sobrescribe ni genera una referencia numérica.

Fuentes de consulta del cierre:

- [C0](../historical_correction_plan_2026-11-04/informe.md), [CP1](../historical_correction_CP1_2026-11-04/informe.md), [aprobación CP1](../historical_correction_CP1_approval_2026-11-05/informe.md), [CP2](../historical_correction_CP2_investigation_2026-11-05/informe.md).
- [Plan aprobado](../historical_audit_transition_2026-11-05/informe.md), [matriz 2D.2B](../test_separation_2D2B_2026-11-03/informe.md) y [B1.1](../test_separation_2D2C_B1_1_2026-11-04/mapping_diagnostics.json).
- [B2.5 consolidado](../test_separation_2D2C_B2_5_2026-11-04/informe.md), [resultados finales](../test_separation_2D2C_B2_5_2026-11-04/final/results.json), [comparación de IDs](../test_separation_2D2C_B2_5_2026-11-04/final/comparison.json), [PEI](../test_separation_2D2C_B2_5_2026-11-04/final/pei_diagnostic.json) y [regresiones finales](../test_separation_2D2C_B2_5_2026-11-04/final/regression_results.json).
- [Libro R1](../../tests/fixtures/initial_conditions_reorganization/source_lineage.json), [índice B0](../../tests/fixtures/revision_evidence/index.v1.json), [línea base Tr6/Tr8](../baseline_tr6_tr8_2026-11-03/informe.md), su [manifiesto](../baseline_tr6_tr8_2026-11-03/manifest.json) y su [verificación](../baseline_tr6_tr8_2026-11-03/verification.json).

### Resultados B2.5 archivados, no repetidos en T1

| Evidencia | Resultado conservado | Límite |
|---|---|---|
| Suite general | **596 métodos**, 578 aprobados, **18 métodos fallidos**, **72 registros brutos de fallo**, cero errores y omisiones | No es un resultado nuevo ni una suite aprobada. |
| Comparación con IDs originales | **26 identificadores pendientes**; 24 persistían literalmente y dos se representaban por pilotos | Los 21 fallos M03 y 27 M17, más otros 24, explican 72 registros; no son 72 defectos científicos independientes. |
| Mecanismo e integración B2.5 | 28 pruebas nuevas aprobadas y 125 focalizadas de compatibilidad aprobadas | Aprobar el mecanismo no hace coincidir la historia. |
| PEI H/T+F | 609 identidades, 314 coincidencias, 260 diferencias y 35 ramas no aplicables; comando con salida **1** | Las 21 observaciones F no sobrescriben H/T. No se altera la política de estados 0/1/2. |
| Contratos funcionales independientes | **21 coincidentes** en el alcance M12/M14 | No equivalen a módulos completos ni hacen pasar los AST históricos. |
| Contratos científicos focalizados Tr6/Tr8 | Seis métodos aprobados en su alcance | No acreditan validez epidemiológica universal. |
| Regresiones Tr6/Tr8 | **49/49** exactas contra sus referencias; máximo absoluto **0,0** | Matriz, parámetros, CI, pasos y entorno certificado declarados; no toda la migración, Tr0/Tr4/R0 ni todos los escenarios científicos posibles. |

Las 49 comprobaciones ejecutaron la implementación actual de src/hpv durante su etapa autorizada y la compararon con referencias congeladas; este cierre no las ejecuta otra vez. La integridad del paquete y la coincidencia numérica no aprueban por sí solas las hipótesis ni recuperan versiones E.

### Clasificaciones de evidencia conservadas

- **A=3:** pares documentales exactos de `data/inputs.py`, `data/__init__.py` y `models/tr0/__init__.py`, preservados por B0 y contextualizados por CP1. No son identidad de bytes ni aprobación científica.
- **C=3:** tramos de `data/provenance.py`, `data/recalculate.py` y `models/tr6/parameters.py` con cambios científicos documentados. Su aprobación científica sigue pendiente; no se convierten en A por un cierre documental.
- **E=28:** contenido exacto esperado no recuperado. Ni la documentación aprobada ni las 49 regresiones cambian ese estado.
- No se inventan nuevas clasificaciones B/D o un cuarto A/C para absorber otras diferencias. Los 34 pares concretos A/C/E no son una clasificación exhaustiva de cada diferencia de los 609 descriptores.

## 4. Los 18 métodos históricos fallidos permanecen conservados

Los nombres y archivos se toman de la matriz B1.1; el fallo se refiere al resultado archivado B2.5, no a una nueva ejecución. Ningún cuerpo, hash esperado, filtro, guarda o helper se cambia.

| Método | Identificador canónico y archivo | IDs originales asociados | Estado conservado |
|---|---|---|---|
| M01 | `test_demography.DemographyEquivalenceTests.test_reference_matches_current_matlab_files_when_available` — `tests/test_demography.py` | 1 | Fallido en B2.5; sin corrección en T1. |
| M02 | `test_initial_conditions_reorganization.InitialConditionsReorganizationTests.test_all_associated_comments_preserved_verbatim` — `tests/test_initial_conditions_reorganization.py` | 2 | Fallido en B2.5; sin corrección en T1. |
| M03 | `test_initial_conditions_reorganization.InitialConditionsReorganizationTests.test_all_model_files_unchanged` — `tests/test_initial_conditions_reorganization.py` | 3 | Fallido en B2.5; sin corrección en T1. |
| M04 | `test_initial_conditions_reorganization.InitialConditionsReorganizationTests.test_historical_manifests_preserved_and_new_source_hashes` — `tests/test_initial_conditions_reorganization.py` | 4 | Fallido en B2.5; sin corrección en T1. |
| M05 | `test_projections.ProjectionEquivalenceTests.test_earlier_module_hashes_and_matlab_references_remain_unchanged` — `tests/test_projections.py` | 5, 6, 7, 8, 9, 10 | Fallido en B2.5; sin corrección en T1. |
| M06 | `test_tr0.Tr0Tests.test_reference_and_existing_module_integrity` — `tests/test_tr0.py` | 11 | Fallido en B2.5; sin corrección en T1. |
| M07 | `test_tr0_diagnostics.Tr0DiagnosticsTests.test_original_sources_and_existing_modules_unchanged` — `tests/test_tr0_diagnostics.py` | 12 | Fallido en B2.5; sin corrección en T1. |
| M08 | `test_tr0_main.Tr0MainTests.test_all_previous_sources_and_packaging_unchanged` — `tests/test_tr0_main.py` | 13 | Fallido en B2.5; sin corrección en T1. |
| M09 | `test_tr0_plotting.Tr0PlottingTests.test_all_previous_python_and_matlab_sources_unchanged` — `tests/test_tr0_plotting.py` | 14 | Fallido en B2.5; sin corrección en T1. |
| M10 | `test_tr6.Tr6Tests.test_source_snapshot` — `tests/test_tr6.py` | 15 | Fallido en B2.5; sin corrección en T1. |
| M11 | `test_tr8.Tr8Tests.test_source_snapshot` — `tests/test_tr8.py` | 16 | Fallido en B2.5; sin corrección en T1. |
| M12 | `test_utils.UtilitiesTests.test_coverage_exact_function_and_import_compatibility` — `tests/test_utils.py` | 17 | Fallido en B2.5; sin corrección en T1. |
| M13 | `test_utils.UtilitiesTests.test_hash_lineage_sources_and_all_utility_files` — `tests/test_utils.py` | 18 | Fallido en B2.5; sin corrección en T1. |
| M14 | `test_utils.UtilitiesTests.test_rounding_original_function_and_alias` — `tests/test_utils.py` | 19 | Fallido en B2.5; sin corrección en T1. |
| M15 | `test_waning.WaningEquivalenceTests.test_current_matlab_sources_match_snapshots_when_available` — `tests/test_waning.py` | 20 | Fallido en B2.5; sin corrección en T1. |
| M16 | `test_waning.WaningEquivalenceTests.test_snapshot_integrity_and_earlier_modules_unchanged` — `tests/test_waning.py` | 21, 22, 23, 24 | Fallido en B2.5; sin corrección en T1. |
| M17 | `test_waning_recalculation.WaningRecalculationTests.test_other_production_modules_are_unchanged` — `tests/test_waning_recalculation.py` | 25 | Fallido en B2.5; sin corrección en T1. |
| M18 | `test_waning_scientific_corrections.WaningScientificCorrectionsTests.test_epidemiological_equations_and_initial_conditions_unchanged` — `tests/test_waning_scientific_corrections.py` | 26 | Fallido en B2.5; sin corrección en T1. |

Se mantienen los pilotos M03/M17 ya existentes y sus versiones originales respaldadas: 22 comparaciones M03 (una coincidencia, 21 diferencias) y 38 M17 (11 coincidencias, 27 diferencias), con las siete exclusiones M17 intactas. T1 no restaura versiones anteriores ni extiende adaptadores.

## 5. Los 26 identificadores originales mantienen su estado pendiente

Transcripción literal de `B2.5/final/comparison.json`. Se conserva `resolved=false` para todos, sin reinterpretar el fallo como aprobado, omitido o esperado. La disposición individual histórica/vigente/evidencia faltante/ciencia pendiente del plan aprobado permanece aplicable; no sustituye la ejecución original.

| Nº | Identificador original exacto | Representación archivada B2.5 | Estado tras el cierre |
|---|---|---|---|
| 1 | `test_demography.DemographyEquivalenceTests.test_reference_matches_current_matlab_files_when_available (file='main_BD_ParamRev2016_2040.m.txt')` | ID literal persistente | **Pendiente; no resuelto.** |
| 2 | `test_initial_conditions_reorganization.InitialConditionsReorganizationTests.test_all_associated_comments_preserved_verbatim` | ID literal persistente | **Pendiente; no resuelto.** |
| 3 | `test_initial_conditions_reorganization.InitialConditionsReorganizationTests.test_all_model_files_unchanged` | Enlace original conservado; expandido por piloto | **Pendiente; no resuelto.** |
| 4 | `test_initial_conditions_reorganization.InitialConditionsReorganizationTests.test_historical_manifests_preserved_and_new_source_hashes` | ID literal persistente | **Pendiente; no resuelto.** |
| 5 | `test_projections.ProjectionEquivalenceTests.test_earlier_module_hashes_and_matlab_references_remain_unchanged (module='demography.py')` | ID literal persistente | **Pendiente; no resuelto.** |
| 6 | `test_projections.ProjectionEquivalenceTests.test_earlier_module_hashes_and_matlab_references_remain_unchanged (module='__init__.py')` | ID literal persistente | **Pendiente; no resuelto.** |
| 7 | `test_projections.ProjectionEquivalenceTests.test_earlier_module_hashes_and_matlab_references_remain_unchanged (module='transmission.py')` | ID literal persistente | **Pendiente; no resuelto.** |
| 8 | `test_projections.ProjectionEquivalenceTests.test_earlier_module_hashes_and_matlab_references_remain_unchanged (module='progression.py')` | ID literal persistente | **Pendiente; no resuelto.** |
| 9 | `test_projections.ProjectionEquivalenceTests.test_earlier_module_hashes_and_matlab_references_remain_unchanged (module='waning.py')` | ID literal persistente | **Pendiente; no resuelto.** |
| 10 | `test_projections.ProjectionEquivalenceTests.test_earlier_module_hashes_and_matlab_references_remain_unchanged` | ID literal persistente | **Pendiente; no resuelto.** |
| 11 | `test_tr0.Tr0Tests.test_reference_and_existing_module_integrity` | ID literal persistente | **Pendiente; no resuelto.** |
| 12 | `test_tr0_diagnostics.Tr0DiagnosticsTests.test_original_sources_and_existing_modules_unchanged` | ID literal persistente | **Pendiente; no resuelto.** |
| 13 | `test_tr0_main.Tr0MainTests.test_all_previous_sources_and_packaging_unchanged` | ID literal persistente | **Pendiente; no resuelto.** |
| 14 | `test_tr0_plotting.Tr0PlottingTests.test_all_previous_python_and_matlab_sources_unchanged` | ID literal persistente | **Pendiente; no resuelto.** |
| 15 | `test_tr6.Tr6Tests.test_source_snapshot` | ID literal persistente | **Pendiente; no resuelto.** |
| 16 | `test_tr8.Tr8Tests.test_source_snapshot` | ID literal persistente | **Pendiente; no resuelto.** |
| 17 | `test_utils.UtilitiesTests.test_coverage_exact_function_and_import_compatibility` | ID literal persistente | **Pendiente; no resuelto.** |
| 18 | `test_utils.UtilitiesTests.test_hash_lineage_sources_and_all_utility_files` | ID literal persistente | **Pendiente; no resuelto.** |
| 19 | `test_utils.UtilitiesTests.test_rounding_original_function_and_alias` | ID literal persistente | **Pendiente; no resuelto.** |
| 20 | `test_waning.WaningEquivalenceTests.test_current_matlab_sources_match_snapshots_when_available (file='CaidaDeAnticuerpos.m')` | ID literal persistente | **Pendiente; no resuelto.** |
| 21 | `test_waning.WaningEquivalenceTests.test_snapshot_integrity_and_earlier_modules_unchanged (module='demography.py')` | ID literal persistente | **Pendiente; no resuelto.** |
| 22 | `test_waning.WaningEquivalenceTests.test_snapshot_integrity_and_earlier_modules_unchanged (module='__init__.py')` | ID literal persistente | **Pendiente; no resuelto.** |
| 23 | `test_waning.WaningEquivalenceTests.test_snapshot_integrity_and_earlier_modules_unchanged (module='transmission.py')` | ID literal persistente | **Pendiente; no resuelto.** |
| 24 | `test_waning.WaningEquivalenceTests.test_snapshot_integrity_and_earlier_modules_unchanged (module='progression.py')` | ID literal persistente | **Pendiente; no resuelto.** |
| 25 | `test_waning_recalculation.WaningRecalculationTests.test_other_production_modules_are_unchanged` | Enlace original conservado; expandido por piloto | **Pendiente; no resuelto.** |
| 26 | `test_waning_scientific_corrections.WaningScientificCorrectionsTests.test_epidemiological_equations_and_initial_conditions_unchanged` | ID literal persistente | **Pendiente; no resuelto.** |

Se conserva la correspondencia de **18 métodos, 26 IDs, 55 puntos y 609 descriptores**, incluidas instancias no alcanzadas por una aserción anterior. G1–G3/W1, las guardas MATLAB y las expectativas de distintas etapas no se fusionan. Los bloqueos siguen siendo bloqueos, no aprobaciones.

## 6. Cierre de búsqueda de las 28 fuentes E

Se registra formalmente: **ninguna de las 28 fuentes E fue recuperada exactamente por su SHA-256 esperado**. La búsqueda local de CP2 está concluida. Sus candidatos, hashes completos, rutas, número de versiones examinadas y limitaciones permanecen en el [inventario CP2](../historical_correction_CP2_investigation_2026-11-05/informe.md) y el libro R1.

| Tramos | Alcance conservado | Estado |
|---|---|---|
| E01–E06 | Parámetros: demography, init, transmission, progression, waning, projections | Fuente exacta no recuperada. |
| E07–E12 | Utilidades: vaccination, numerics, colors, plotting, init, metrics | Fuente exacta no recuperada; funciones parciales disponibles no recuperan módulos completos. |
| E13–E20 | Tr0: CI, vaccination, parameters, equations, simulation, diagnostics, plotting, main | Fuente exacta no recuperada; validación actual debe delimitar Tr0. |
| E21–E24 | Tr4: init, parameters, CI, equations | Fuente exacta no recuperada. |
| E25–E27 | Tr6: CI, equations, init | Fuente exacta no recuperada, aunque existan regresiones actuales acotadas. |
| E28 | Constructor central de CI en new_python | Fuente exacta no recuperada; expectativa distinta de python y de G1 pyproject. |

No se recomienda repetir la búsqueda en los mismos fixtures, historiales o ZIP. Solo podrá reabrirse con **evidencia nueva y concreta**: ubicación/versión identificada no examinada, contenido accesible y relación con el tramo esperado. La posibilidad genérica de otros respaldos no reabre la actividad. Cualquier incorporación o restauración seguirá necesitando autorización posterior y hash exacto, sin reconstruir una aproximación como original.

Se conserva M3 para los deltas completos no reconstruidos; una revisión parcial posterior documentada no recupera el resto. Una nueva referencia actual independiente puede validarse después, pero mantendrá `historical_continuity_claim=false` y no cambiará el E ni su aserción histórica.

El before exacto de pyproject conservado en R4 es una evidencia distinta: no recupera su after ni modifica el denominador de 28 E. Su hash y expectativas siguen en CP2/manifiestos originales; no se crea E29.

## 7. Reservas científicas y técnicas transferidas

| Asunto | Pendiente científico con el asesor | Verificación técnica independiente posterior, sin ejecución en T1 |
|---|---|---|
| **C1: data/provenance.py** | Procedencia y versión científica elegida; el alcance del par no queda aprobado por tratar metadatos | Consistencia de campos, referencias y serialización por versión. |
| **C2: data/recalculate.py** | K histórica frente a ajustada, curva/ajuste y umbral; adopción de la etapa | Comparación con referencias de la misma formulación, datos, unidades y calendario. |
| **C3: tr6/parameters.py** | Egreso CC/J_d con muC, beta/calendario y otros deltas identificados | Balances, términos una vez, unidades y adaptación anual. |
| **MATLAB HPV18** | Umbral y representación científica; diferencia ejecutable `protect.alpha`/`alpha1` y llamadas activas | Verificación aislada o referencia independiente si sigue siendo necesaria para un componente equivalente pendiente. No copiar un error MATLAB. |
| **Calendario de vacunación masculino 2024/2025** | Qué calendario/escenario representa el estudio y qué afirman las fuentes | Comprobar fechas/tasas configuradas sin decidir científicamente el año ni alterar programas. |
| **Normalización y CI** | Escala, población de referencia y pertinencia de políticas/entradas | Orden, sumas, totales no unitarios, no negatividad y propagación de conteos sin recortes. Conservar Nm con Vm en Tr8 y sus políticas existentes. |
| **Prevalencias y referencias epidemiológicas** | Valores, intervalos, R520/R521/R522/R523 y otras fuentes; representatividad HPV16 y 15–49 años | Procedencia, unidades y transformaciones; no confundir tasa con probabilidad. La prueba no sustituye revisión bibliográfica. |
| **pyproject.toml y G1** | No precisa aprobación de ecuaciones para investigar instalación; revisión científica si una futura decisión afecta resultados | After esperado no recuperado, registro G1 ausente y metadatos instalados sin extra reconstruction declarado en TOML. Diagnóstico operativo en entorno aislado, con autorización técnica. |

El diagnóstico de empaquetado no confirmó ni descartó un fallo operativo. T1 no reinstala, construye, regenera metadatos ni inventa un registro en el libro. La aprobación de CP1 sigue limitada a documentar las inconsistencias y las versiones; **no aprueba los valores, calendarios, referencias, ecuaciones o cambios ejecutables**.

Cerrar el expediente histórico no elimina estos asuntos. Se transfieren con sus evidencias y limitaciones al trabajo posterior Python, sin ejecutar correcciones ni presuponer la decisión del asesor.

## 8. Transferencia de T2–T5, sin implementación

| Actividad transferida | Finalidad futura y evidencia a reutilizar | Condición antes de ejecutar |
|---|---|---|
| **T2: inventario por componente** | Formularios/contratos por modelo, versión, entradas, casos y referencias; M1/M2/M3; reutilizar H/F/S y 49 regresiones en su alcance | Autorización de artefactos/pruebas nuevas y revisión científica cuando se adopten hipótesis. No afirmar cobertura total por una referencia parcial. |
| **T3: empaquetado vigente** | Verificar build, instalación, extras y metadatos en entorno aislado; separar continuidad histórica y funcionalidad actual | Autorización técnica específica. Mantener instalación y evidencia vigente; la salida nueva no será el after histórico perdido. |
| **T4: tres conjuntos de pruebas** | Históricas: integridad/procedencia/trazabilidad; vigentes: API, técnica e integridad/regresión Python; científicas: ecuaciones, propiedades, parámetros y validación epidemiológica | Aprobación explícita de comandos, reporting y cualquier configuración; conservar originales y acceso a resultados globales sin ocultar fallos. |
| **T5: cierre de migración por componente y desarrollo Python** | Aplicar la puerta de aceptación del plan aprobado a Tr0/Tr4/Tr6/Tr8 y compartidos; comparar MATLAB solo cuando sea necesario y equivalente | Autorización de trabajo y revisión con asesor según alcance. Una versión Python validada con historia incompleta no se presenta como continuidad recuperada. |

No se implementan T2–T5 ni CP3–CP7. La reformulación de AST históricos, restauración de comentarios, adopción de raíces y reorganización de métodos no se convierten en obligaciones automáticas de este cierre. Cualquier actividad futura tendrá alcance, riesgos, evidencia y verificaciones concretos antes de autorizarse.

## 9. Regla para las pruebas históricas y la aceptación de cambios futuros

Se establece, conforme a la autorización T1 y al plan aprobado:

1. **Las pruebas históricas conservan sus resultados originales y sus expectativas.** La decisión de cierre no hace pasar, desactiva, elimina o marca como esperado un fallo. No se actualizan los 26 estados ni se sustituye una fuente perdida por su versión actual.
2. **La aceptación de cambios futuros deberá basarse en contratos vigentes y científicos explícitamente validados**, adecuados al componente, versión y uso declarado: comportamiento/API, parámetros, ecuaciones, propiedades matemáticas, precisión, regresiones y pertinencia epidemiológica según corresponda.
3. La integridad de snapshots/manifiestos sigue siendo un contrato exacto. Las diferencias contra producción de otra etapa se conservan como historia; no obligan por sí solas a inmovilizar Python ni a restaurar formulaciones antiguas.
4. Equivalencia de implementación, revisión posterior y validación científica deben registrarse separadamente. Las 49 regresiones no reemplazan contratos faltantes de Tr0/Tr4/R0 ni una validación epidemiológica.
5. Un reporte futuro separará resultados históricos, vigentes, científicos y del mecanismo, con bloqueados/no evaluados visibles. No se anunciará «suite completa aprobada» porque haya aprobado únicamente un subconjunto. La política PEI 0/1/2 no se altera para dar éxito administrativo.
6. Ningún cambio de discovery, filtros, comandos o run_tests.py queda autorizado aquí. La suite general conserva el comportamiento existente; este cierre no evita que sigan apareciendo sus fallos históricos.
7. No se exigirá comparación continua con MATLAB después de migrar y validar un componente. Toda comparación pendiente debe justificar formulación común, versión, datos y necesidad; una diferencia histórica no implica por definición un error actual.

Estas reglas no sustituyen la especificación futura de cada contrato ni autorizan crear referencias, corregir ciencia o elegir tolerancias. Su implementación pertenece a tareas posteriores explícitamente autorizadas.

## 10. Anclas documentales de preservación

Los SHA-256 siguientes identifican los archivos existentes usados para este acto. **No son nuevos hashes esperados para pruebas ni modifican sus manifiestos**. Se conserva el expediente anterior por bytes; las aprobaciones nuevas se registran adicionalmente.

| Archivo conservado | SHA-256 observado |
|---|---|
| [docs/historical_audit_transition_2026-11-05/informe.md](../../docs/historical_audit_transition_2026-11-05/informe.md) | `98a407fbb1763329af1c3de1d0dd58cc16b17c59022b8d9fffed40714d1b06e3` |
| [docs/historical_correction_plan_2026-11-04/informe.md](../../docs/historical_correction_plan_2026-11-04/informe.md) | `240044a5c5bf513b69aa19557cb1d77b97fc923e863dc5424abc6ae966b4b3da` |
| [docs/historical_correction_CP1_2026-11-04/informe.md](../../docs/historical_correction_CP1_2026-11-04/informe.md) | `c141fe1e6ab8120eb29309fb9b120ed994ee2e80f6aee76fbbc637da00dd04a9` |
| [docs/historical_correction_CP1_approval_2026-11-05/informe.md](../../docs/historical_correction_CP1_approval_2026-11-05/informe.md) | `02f07d64a94f38d0d6990e95f3c6a0b0551b66c30b3f794a73f9f467c7fd3f2e` |
| [docs/historical_correction_CP2_investigation_2026-11-05/informe.md](../../docs/historical_correction_CP2_investigation_2026-11-05/informe.md) | `4f10841c6627b1342250b8f930d218f51a3a7b8565ff1e3a63048cf5b35650c9` |
| [docs/test_separation_2D2C_B2_5_2026-11-04/final/results.json](../../docs/test_separation_2D2C_B2_5_2026-11-04/final/results.json) | `4647c93c634249911151ac66eb05cad287459ff1bebb7a09de195e4338976de5` |
| [docs/test_separation_2D2C_B2_5_2026-11-04/final/comparison.json](../../docs/test_separation_2D2C_B2_5_2026-11-04/final/comparison.json) | `6b6a8832e7d76ffd348cc1403ad8dbd1b9fbacda382b747ab6b4143bb231df6d` |
| [docs/test_separation_2D2C_B2_5_2026-11-04/final/pei_diagnostic.json](../../docs/test_separation_2D2C_B2_5_2026-11-04/final/pei_diagnostic.json) | `21f6d1c13b11024666767371976d1439743ac990aa2f29f322cde5b0bf1befa0` |
| [docs/test_separation_2D2C_B2_5_2026-11-04/final/regression_results.json](../../docs/test_separation_2D2C_B2_5_2026-11-04/final/regression_results.json) | `39f676f3ec17b9f9308d17acaa19bce81f853cfa3dcf85ca66b9696138575108` |
| [tests/fixtures/initial_conditions_reorganization/source_lineage.json](../../tests/fixtures/initial_conditions_reorganization/source_lineage.json) | `9bd25ec9cd63f55dff7b560403fcd7a5e2c9ab11f81bd46557258839ce6bfe2a` |
| [tests/fixtures/revision_evidence/index.v1.json](../../tests/fixtures/revision_evidence/index.v1.json) | `2f575e0e9aaedb92214912d884ea9f5b8bf15214ccfaf7022c1dfe9c43348829` |
| [docs/baseline_tr6_tr8_2026-11-03/manifest.json](../../docs/baseline_tr6_tr8_2026-11-03/manifest.json) | `84fbf05dcb1e1f498c62a98f21c5eb9c3f56f88dec1c776cf2742f7a73a743e3` |
| [docs/baseline_tr6_tr8_2026-11-03/verification.json](../../docs/baseline_tr6_tr8_2026-11-03/verification.json) | `d547f1a28617f1022d8fd60c2cbe9c0f7dfbfd766858afb2b04894483d406ab8` |

Los textos y hashes individuales A/C/E y los respaldos exactos siguen en sus índices e informes originales. Este cuadro de anclas no los sustituye, no añade aristas de linaje ni acredita una fuente E faltante.

## 11. Integridad y conclusión del acto T1

Se realizan únicamente lecturas documentales/JSON y hashes de preservación. No se ejecutaron suites, simulaciones, evaluadores PEI ni MATLAB, no se importaron modelos y no se construyó o instaló el paquete.

Se conservó en memoria el inventario SHA-256 de **1 374 archivos anteriores** bajo src, tests, docs, examples, results y archivos de la raíz, excluyendo .venv y bytecode. La comparación final confirmó **cero modificaciones y cero eliminaciones**; la única adición es `docs/historical_audit_closure_T1_2026-11-05/informe.md`. El inventario incluye producción, pruebas, manifiestos, snapshots, referencias, resultados B2.1–B2.5, C0, CP1 y su aprobación, CP2, el plan de transición y la línea base Tr6/Tr8. Se comprobó además la presencia literal de los 18 métodos y los 26 IDs, sus estados pendientes archivados y la existencia de todos los enlaces locales. No se guardó otro manifiesto o script auxiliar. Esta incorporación del resultado solo edita el informe nuevo. El alcance es delimitado, no una auditoría universal del disco.

**Queda formalmente cerrada con reservas la fase de investigación histórica y búsqueda local**, incluidas CP1 y CP2, con la evidencia disponible y los pendientes descritos. La migración MATLAB–Python sigue en curso y la validación técnica/científica Python sigue en desarrollo. Los 18 métodos, 26 IDs pendientes y A=3/C=3/E=28 no cambian. T2–T5 quedan transferidas sin ejecución.

La entrega termina en este informe. Una reapertura o modificación posterior se documentará suplementariamente, sin reescribir el expediente, y requerirá la autorización pertinente.

