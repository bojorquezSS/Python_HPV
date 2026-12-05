# Etapa 2D.2B: propuesta de reorganización por aserción

Fecha: 03/11/2026. **Solo planificación. Único archivo creado: este informe.** Ninguna propuesta de esta entrega constituye autorización para implementarla o cerrar un fallo.

## 1. Punto de partida y trazabilidad del inventario

Se contrastaron el plan inicial, el informe 2B, `comparison.json` y el informe 2D.1, y el informe/resultados 2D.2A. Los hashes actuales de los archivos de los 18 métodos coinciden con los registrados en `comparison.json`. Por tanto, sus métodos y expresiones originales siguen siendo una fuente verificable para esta planificación.

Estado previo, **no ejecutado de nuevo aquí**: 440 métodos, 422 aprobados, 18 métodos con 26 registros de fallo, cero errores y omisiones. La codificación se corrigió mediante `run_tests.py`; no se modifica. Se mantienen los 26 identificadores, todos pendientes de revisión individual.

Referencias:

- [Plan inicial](../test_separation_plan_2026-11-03/informe.md).
- [Evidencia 2B](../test_separation_2B_2026-11-03/informe.md).
- [Aserciones, código íntegro, líneas, hashes e identificadores exactos](../test_separation_2D1_2026-11-03/comparison.json).
- [Diagnóstico integrado](../test_separation_2D1_2026-11-03/informe.md).
- [Corrección UTF-8 y validación vigente](../test_separation_2D2A_2026-11-03/informe.md).
- [Segunda auditoría: fuentes exactas y tabla A–E](../integrity_audit_2026-11-03/informe.md).

Se inventarían **55 puntos de comprobación** en los métodos: 40 aserciones directas y 15 delegaciones (12 a `assert_source_hash`, tres a `assert_current_matlab_reference`). Se expanden también los cuatro sitios de aserción internos de esos helpers. No son 55 ejecuciones: los bucles generan múltiples instancias y las ramas pueden no alcanzarse. No se confunden esos sitios con los 26 registros de fallo o los 28 tramos E.

Una instancia debe identificarse por `(método, punto de aserción, manifiesto/sección, clave, etapa, ruta, hash esperado)`. Las dos rutas de un mismo bucle MATLAB —copia y workspace— son contratos distintos aunque compartan una línea de código. Las expectativas diferentes no se deduplican por nombre de archivo.

## 2. Nomenclatura y criterios de decisión

Propósitos: **H** integridad de archivo archivado; **T** relación entre revisiones/documentación/fuente viva; **F** comportamiento/API/resultado numérico; **S** hipótesis y fórmulas científicas explícitas. Un hash de ecuaciones es T, aunque su intención sea proteger S; no acredita matemáticas por sí mismo.

Tratamiento principal, indicado en cada fila: **Conservar**, **Separar**, **Complementar**, **Reformular** o **Pendiente**. Separar conserva los operandos y expectativas; Reformular cambia el contrato y requiere decisión expresa. Pendiente nunca equivale a omitir, aprobar o convertir a fallo esperado.

Cobertura: **EQ** = misma proposición, ruta, etapa y expectativa; **PA** = parte del dominio/propósito; **CT** = evidencia contextual, contrato diferente; **NO** = no hay equivalente nuevo. Consultar el mismo archivo no basta para EQ.

Mecanismos actuales citados en la matriz:

| Código | Prueba/mecanismo nuevo | Alcance y límite |
|---|---|---|
| H1 | `test_historical_snapshot_integrity.HistoricalSnapshotIntegrityTests.test_archived_references_and_manifest_coverage` y catálogo 2A | Hash/tamaño de copias declaradas. EQ solo para la misma expectativa archivada; no identidad del workspace |
| T1 | `test_source_revision_traceability.KnownRevisionTraceabilityTests.test_known_33_and_extra_are_assessed_without_approval` | Clasifica 33+1 pares concretos. No valida todas las aristas anteriores ni concede aprobación |
| T2 | Misma clase, `test_original_ids_and_every_collector_expectation_are_preserved` | Preserva 26 IDs y 871 expectativas; no demuestra que cada relación entre hashes sea correcta |
| P1 | `test_baseline_package_integrity.BaselinePackageIntegrityTests.test_all_archived_artifacts_and_49_references` | Integridad de la raíz actual independiente; no de todos los archivos históricos |
| F1 | `test_tr6_tr8_current_baseline.CurrentBaselineTests.test_regression_*` | 49 referencias actuales. No cubre Tr0/Tr4 ni todos los argumentos de utilidades |
| F2 | Misma clase: `test_shared_parameters_ci_and_zero_male_vaccination`, `test_reduction_and_active_male_vaccination` | CI/parámetros compartidos y vacunación en los escenarios declarados |
| S1 | `test_tr6_tr8_scientific_contracts.ScientificContractsTests` | Seis contratos actuales de demografía, Vm, CI y default; no certifica una fuente histórica perdida |

Las pruebas funcionales de proyecciones, anticuerpos, utilidades y Tr0 que ya existían siguen siendo valiosas; no se presentan como cobertura **nueva** ni se eliminan porque otra prueba consulte sus entradas.

## 3. Identificadores de los 18 métodos

Todos los archivos de esta tabla están en `tests/`. El identificador canónico completo con clase se conserva en `comparison.json::methods[].id`; no se renombraría sin una correspondencia versionada.

| ID | Archivo y método | Registros originales |
|---|---|---|
| M01 | `test_demography.py::test_reference_matches_current_matlab_files_when_available` | 1 |
| M02 | `test_initial_conditions_reorganization.py::test_all_associated_comments_preserved_verbatim` | 2 |
| M03 | Mismo archivo, `test_all_model_files_unchanged` | 3 |
| M04 | Mismo archivo, `test_historical_manifests_preserved_and_new_source_hashes` | 4 |
| M05 | `test_projections.py::test_earlier_module_hashes_and_matlab_references_remain_unchanged` | 5–10 |
| M06 | `test_tr0.py::test_reference_and_existing_module_integrity` | 11 |
| M07 | `test_tr0_diagnostics.py::test_original_sources_and_existing_modules_unchanged` | 12 |
| M08 | `test_tr0_main.py::test_all_previous_sources_and_packaging_unchanged` | 13 |
| M09 | `test_tr0_plotting.py::test_all_previous_python_and_matlab_sources_unchanged` | 14 |
| M10 | `test_tr6.py::test_source_snapshot` | 15 |
| M11 | `test_tr8.py::test_source_snapshot` | 16 |
| M12 | `test_utils.py::test_coverage_exact_function_and_import_compatibility` | 17 |
| M13 | Mismo archivo, `test_hash_lineage_sources_and_all_utility_files` | 18 |
| M14 | Mismo archivo, `test_rounding_original_function_and_alias` | 19 |
| M15 | `test_waning.py::test_current_matlab_sources_match_snapshots_when_available` | 20 |
| M16 | Mismo archivo, `test_snapshot_integrity_and_earlier_modules_unchanged` | 21–24 |
| M17 | `test_waning_recalculation.py::test_other_production_modules_are_unchanged` | 25 |
| M18 | `test_waning_scientific_corrections.py::test_epidemiological_equations_and_initial_conditions_unchanged` | 26 |

## 4. Matriz completa de los 55 puntos de comprobación

Notación: `SHA(p)` es el SHA-256 de los bytes, no un AST. Los campos entre comillas son los campos exactos del manifiesto original. **G** y **W** remiten a las expansiones de helpers en la sección 5; no son aprobaciones abreviadas.

Manifiestos/etapas: R1 = `fixtures/initial_conditions_reorganization`; U = `fixtures/utils`; REN = `fixtures/incidence_rename`; CENTRAL = `fixtures/centralized/module_changes.json`; W0 = `fixtures/waning`; W61 = `fixtures/waning_month61`; WSCI = `fixtures/waning_scientific_20261028`. Las rutas `fixtures/` son relativas a `tests/`.

| Aserción / línea | Contrato original y dominio histórico | Propósito | Cobertura nueva | Propuesta principal y condición |
|---|---|---|---|---|
| M01.a / 48 | W(workspace_source o source, `demography/manifest.files[*].sha256`) para cada fuente disponible | T | H1 CT; no clasificador MATLAB equivalente en T1 | **Reformular**, solo tras D-MAT: separar identidad de copia y relación documental con trabajo; mientras tanto conservar W |
| M02.a / 157 | `assertFalse(old_comments-new_comments)` sobre tres before R1 y los cuatro módulos actuales | T documental | NO | **Pendiente** de D-C01…07; mantener las siete cadenas y multiplicidades |
| M03.a / 163 | `SHA(ROOT/name)==before_python_sha256[name]` para **todos** los modelos enumerados en R1 | T, intención S | T1 PA; F1/S1 PA; no EQ de bytes vivos | **Separar** por archivo/etapa; primera fuente A admite D-A3, resto C/E sigue pendiente |
| M04.a / 175 | `SHA(ROOT/path)==digest` para `source_lineage.historical_manifests[*]` | H | H1 EQ para esas mismas entradas | **Conservar**; hacer visible cada instancia sin modificar el libro |
| M04.b / 177 | `SHA(ROOT/path)==python[path].after_sha256`, etapa postraslado R1 | T | T1 PA; T2 CT | **Separar** H/T y decisiones A/C/E; no sustituir el hash histórico por el actual |
| M04.c / 180 | `SHA(ROOT/path)==new_python[path]`, constructor central nuevo en R1 | T | T1 PA, E28; F2 CT | **Pendiente** de E28; conservar comprobación independiente de M04.b |
| M05.a / 79 | `authorized_module_changes[name].previous_sha256==digest` de `projections.unchanged_modules` | T, arista previa→rename | H1 CT; T2 CT; NO EQ de arista | **Conservar**; añadir prueba explícita de esta arista y su rama |
| M05.b / 81 | `current_sha256==REN.modules[name].after_sha256` | T, arista entre manifiestos | H1 CT; NO EQ de relación | **Conservar** sin inferir aprobación del texto «authorized» |
| M05.c / 85 | `digest==CENTRAL[name].before`, antes de adoptar CENTRAL.after | T, centralización | T2 CT | **Conservar**; validar continuidad de esta arista concreta |
| M05.d / 91 | `digest==U.python[relative].before_sha256`, antes de adoptar after | T, extracción de utilidades | H1/T2 CT | **Conservar**; no aplicar after de otra etapa por nombre de módulo |
| M05.e / 93 | G(path,digest) después de las transformaciones anteriores, por cada unchanged_module | T | T1 PA; T2 CT | **Pendiente** por tramo; no ampliar G con una lista global de hashes aceptados |
| M05.f / 96 | `SHA(FIXTURE/name)==files[name].sha256`; FIXTURE demography, copias MATLAB reutilizadas | H | H1 EQ en esas copias | **Separar** de dependencias Python y workspace, conservando cada hash |
| M05.g / 99 | W sobre cada fuente MATLAB si **todas** existen | T | H1 CT; catálogo informa diferencias, no EQ de aceptación | **Reformular** solo por D-MAT; no omitir silenciosamente las restantes fuentes |
| M06.a / 72 | SHA de cada copia `fixtures/tr0/files` frente a su sha256 | H | H1 EQ | **Conservar** |
| M06.b / 74 | `assertTrue(Path(record.source).is_file())`, por fuente MATLAB Tr0 | T, disponibilidad | Catálogo PA: registra ausencia pero cambia el tipo de resultado | **Separar** disponibilidad e identidad; una ausencia no queda aprobada por H |
| M06.c / 75 | `SHA(source)==record.sha256`, fuente MATLAB viva de Tr0 | T | H1 CT | **Conservar** hasta decidir revisión de cada fuente; no asimilar a captura |
| M06.d / 81 | `digest==U.python[name].before_sha256` cuando esa entrada existe | T, arista de extracción | T2 CT; NO EQ de arista | **Conservar**, cubriendo rama verdadera y falsa |
| M06.e / 83 | G sobre `tr0/manifest.unchanged_python`, tras transformación U | T | T1 PA, no cobertura completa de etapas | **Pendiente** por E/dependencias; F1 no cubre Tr0 |
| M07.a / 138 | G sobre `tr0_diagnostics.unchanged_python` | T, intención S | T1 PA | **Pendiente**; preservar todos los módulos, no solo primer fallo |
| M07.b / 140 | G sobre `tr0_diagnostics.new_python` | T, etapa nueva de diagnósticos | T1 PA; T2 CT | **Pendiente**; estas entradas no son la sección new_python del constructor R1 |
| M07.c / 143 | SHA de copias MATLAB indicadas por `matlab_manifest` | H | H1 EQ si misma ruta/hash | **Separar** del workspace |
| M07.d / 144 | SHA de `record.source` frente al hash capturado | T | H1 CT | **Conservar** hasta decisión por fuente; no valida R0 numérico |
| M08.a / 38 | G sobre `tr0_main.unchanged_python` | T | T1 PA | **Pendiente** de sus revisiones completas |
| M08.b / 39 | `SHA(pyproject.toml)==manifest.pyproject_sha256` | T, etapa de empaquetado | NO EQ nuevo; H1 solo puede proteger manifiestos | **Complementar** con contrato de empaquetado actual, manteniendo esta identidad de etapa |
| M08.c / 43 | SHA de fuentes MATLAB originales referidas por `matlab_manifest` | T | H1 CT | **Conservar**; separar disponibilidad de identidad |
| M08.d / 45 | G sobre `tr0_main.new_python` | T | T1 PA | **Pendiente**, sin heredar aprobación del nombre «new» |
| M09.a / 55 | G sobre `tr0_plotting.unchanged_python` | T | T1 PA | **Pendiente**; figuras aprobadas no recuperan fuente |
| M09.b / 57 | G sobre `tr0_plotting.new_python` | T | T1 PA | **Pendiente** por su propia etapa |
| M09.c / 60 | SHA de cada copia MATLAB de figuras/Tr0 | H | H1 EQ si misma ruta/hash | **Separar** de la fuente viva |
| M09.d / 61 | SHA de cada fuente MATLAB de trabajo | T | H1 CT | **Conservar** hasta decisión específica, sin inferir igualdad por una figura |
| M10.a / 64 | Misma aserción SHA en dos subdominios: `record.path` **vivo** y `folder/(name+'.txt')` **archivado**, `tr6.matlab[*]` | T / H | H1 EQ solo copia; T1 CT para workspace | **Separar** en dos instancias con ruta/propósito distintos, mismo esperado original |
| M10.b / 67 | G sobre `tr6.unchanged_python` | T, intención S | T1 PA; F1/F2/S1 PA; P1 CT | **Pendiente** de cadena completa, conservando validación actual por separado |
| M11.a / 63 | Misma partición vivo/copia de `tr8.matlab[*]` | T / H | H1 EQ solo copia; T1 CT para workspace | **Separar**, sin equiparar la reducción Tr8→Tr6 a identidad MATLAB |
| M11.b / 66 | G sobre `tr8.unchanged_python` | T, intención S | T1 PA para dependencias; F1/F2/S1 PA | **Pendiente**; las políticas CI actuales no demuestran toda su historia |
| M12.a / 47 | `assertIs(old,coverage_to_rate)`, alias público Tr0→utilidad | F/API | NO EQ nuevo | **Conservar** como prueba autónoma de alias |
| M12.b / 51 | Igualdad de `ast.dump(FunctionDef, include_attributes=False)`, incluidos docstrings, R4 antes→actual | T/F | H1 CT; T1 CT de módulo E, no de función | **Reformular** solo por D-AST1: ejecutable y documentación separados, sin relajación general |
| M12.c / 57 | `assert_array_equal` contra función antes compilada, 3 entradas × 3 duraciones | F numérica | F1 CT, no cubre esa cuadrícula de formas/duraciones | **Separar** para ejecutarla aunque falle AST; conservar igualdad exacta y las nueve instancias |
| M12.d / 58 | Igualdad de tipos de retorno para las mismas nueve instancias | F/API | NO EQ nuevo | **Separar**; no sustituir por igualdad de valores |
| M12.e / 59 | Igualdad de `inspect.signature` con la función histórica | F/API | NO EQ nuevo | **Separar**; no inferir firma por unas llamadas exitosas |
| M13.a / 36 | G sobre `U.python[*].after_sha256` | T | T1 PA; T2 CT | **Pendiente** para módulos completos E; una función no los reemplaza |
| M13.b / 38 | SHA de `before_snapshot` cuando before_sha256 no es None | H | H1 EQ para rutas explícitas | **Conservar**, incluida la condición original; una copia declarada ausente es fallo |
| M13.c / 41 | SHA de `U.matlab[*].snapshot` | H | H1 EQ | **Separar** de la fuente de trabajo |
| M13.d / 43 | W sobre `U.matlab[*].source` | T | H1 CT; T1 no adjudica esos pares MATLAB | **Pendiente** de D-MAT y revisión por fuente, sin omisiones nuevas |
| M14.a / 68 | `assertIs(_matlab_round,matlab_round)` | F/API | NO EQ nuevo | **Conservar**; las pruebas Decimal existentes no sustituyen identidad de alias |
| M14.b / 73 | AST exacto de función previa tras normalizar solo su nombre, todavía con docstring | T/F | H1 CT; T1 CT del módulo E | **Reformular** solo por D-AST2; preservar normalización de nombre ya explícita y todo lo demás |
| M15.a / 108 | SHA de fuentes vivas de `WSCI/manifest.files`, si todas existen | T | H1 CT de las capturas; NO EQ de versión viva | **Pendiente** de S4 para HPV18 y revisión individual de los otros archivos WSCI; no aplicar D-MAT demográfico a esta aserción |
| M16.a / 79 | `len(raw)==record.bytes` para todos los archivos de W0 | H | H1 EQ de tamaño | **Conservar** independientemente de SHA |
| M16.b / 80 | `SHA(raw)==record.sha256` para esos archivos | H | H1 EQ de hash | **Conservar**; no eliminar tamaño por parecer redundante |
| M16.c / 86 | `change.previous_sha256==digest` de `W0.unchanged_modules` | T, arista previa→rename | H1/T2 CT | **Conservar**; domain distinto del de M05 |
| M16.d / 88 | `change.current_sha256==REN.modules[name].after_sha256` | T, relación entre manifiestos | H1/T2 CT | **Conservar**, sin tratar el rótulo como autorización formal |
| M16.e / 92 | `digest==CENTRAL[name].before` | T, centralización | T2 CT | **Conservar** y complementar con arista explícita |
| M16.f / 98 | `digest==U.python[relative].before_sha256` | T, extracción | H1/T2 CT | **Conservar** con su condición, sin usar una etapa posterior diferente |
| M16.g / 100 | G sobre cada módulo anterior de W0, tras las transformaciones | T | T1 PA | **Pendiente** por versión; no fusionar con PROJ por coincidir ruta |
| M17.a / 123 | SHA actual==`W61/audit_before.before_python_sha256[name]` para toda entrada no perteneciente a las siete excepciones originales | T | H1/T1 CT/PA; no EQ de todas las etapas | **Pendiente**; conservar exactamente el conjunto de excepciones, no ampliarlo para acomodar cambios |
| M18.a / 139 | SHA actual==`WSCI/audit_before.python_before[name]` para modelos y sufijos equations/initial_conditions | T, intención S | T1 PA; F1/F2/S1 PA solo Tr6/Tr8 | **Separar** identidad de etapa y ciencia actual; CI Tr0 y otros E permanecen pendientes |

### Dominios y puntos que una separación no puede perder

- M03 recorre todos los `src/hpv/models/` de `before_python_sha256`, no solo Tr0 init. M04 recorre las tres secciones, incluso `new_python` que hoy queda oculto por un fallo anterior.
- M05 conserva todas las entradas de `unchanged_modules` de proyecciones; M16 conserva las de waning. Sus dominios y épocas no son iguales. Las aristas REN/CENTRAL/U son comprobaciones adicionales, no simples asignaciones prescindibles.
- M06–M11 conservan las listas `unchanged_python`, `new_python` y `matlab_manifest` de **su** manifiesto. No se equiparan con `new_python` de R1.
- M12 conserva entradas `.48`, `[0,.48,.7,.9]` y `[[0,.2],[.4,.9]]`, con duraciones `.5,1,2`, sus tipos y firma. Las comprobaciones de errores de cobertura y redondeo Decimal/formas ya existentes siguen intactas.
- M17 conserva sus siete excepciones exactas: waning, data/inputs, data/recalculate, data/provenance, visualization/antibodies y parameters de Tr6/Tr8. No se añade progression ni el constructor central a esa lista para eliminar fallos.
- M18 conserva todos los modelos y ambos sufijos, incluidos Tr0 y Tr4. No se limita a los que hoy tienen nueva línea base.

Por el flujo del código y los tracebacks se sabe que quedan instancias no alcanzadas: M03 tras Tr0 init; M04 después del primer conflicto de `python`; M07–M09 tras sus primeras dependencias; M12.c–e después del fallo AST; M13.b–d tras su primera fuente Python; M18 tras CI Tr0. Los bucles de workspace sin subtests también pueden ocultar fuentes posteriores. No se afirma que todas las ramas condicionales previas hayan sido instrumentadas: aquí se preserva su inventario completo, no se deduce cobertura de línea de un método globalmente aprobado o fallido.

## 5. Aserciones delegadas y guardas originales

`tests/source_lineage.py` no se modifica en esta propuesta. Cada invocación G en la matriz implica las tres obligaciones condicionales siguientes; deben mapearse a su callsite y argumentos:

| ID / línea del helper | Contrato original | Propósito / cobertura | Propuesta |
|---|---|---|---|
| G1 / 23 | `assertIsNotNone(record)`: si el hash vivo no coincide con el histórico, debe existir entrada en `LEDGER.python` para la ruta | T; T2 CT, no EQ de aceptación | **Conservar** la condición de entrada y registrar ruta faltante. No inventar entrada ni acceder a None |
| G2 / 24 | `assertIn(historical, record.historical_sha256)` | T, origen admitido por el libro; no aprobación | **Conservar**. Nueva prueba de aristas debe evaluar la pertenencia exacta; T1 no la sustituye universalmente |
| G3 / 25 | `assertEqual(digest, record.after_sha256)` | T, endpoint postraslado | **Pendiente** por A/C/E. No aceptar cualquier hash visto en otra auditoría |
| W1 / 33 | `assertEqual(digest,historical)` sobre la fuente MATLAB viva | T; H1 CT | **Pendiente** por D-MAT/S4. No trasladar sin decisión la proposición al snapshot y afirmar que es la misma |

G retorna antes de G1–G3 si el hash vivo ya coincide con el histórico: esa rama de identidad directa también se conserva. Si falta `record`, G2/G3 quedan **bloqueadas**, no aprobadas; el recolector debe continuar con otras rutas sin producir un TypeError artificial ni falsear la evaluación de esas dos proposiciones.

Guardas que requieren tratamiento explícito: M01 y M15 omiten todo el método si falta alguna fuente de trabajo; M05.g no entra al bucle si no están todas; W contiene una excepción SkipTest para un par específico de hashes. No está activa para los fallos actuales. No se extiende ni se usa como solución. Una futura separación deberá informar disponibilidad por fuente y dejar H ejecutable aunque falte un workspace; cambiar la política de estado requiere aprobación de infraestructura y no se hará implícitamente al mover aserciones. Ninguna ausencia se convierte en «comprobado».

## 6. Decisiones documentales individuales

### 6.1 Los siete comentarios: D-C01…D-C07

Origen: los before de R1. M02 exige texto literal, no simplemente información equivalente en docstrings o en este informe. Las opciones siguientes no se ejecutan.

| Decisión / literal | Contexto exacto y riesgo | Opción de preservación propuesta |
|---|---|---|
| D-C01 `# OJO REVIZAR UBICACIÓN DE ESTA CI.` | before/demography, L460; nota de revisión junto a cohorte/CI. Presentarla como TODO actual puede reabrir una decisión ya reorganizada | Preservar como nota histórica con contexto de fecha/origen. Si se elige restauración literal, mantener el token exacto y contextualizar en una línea separada, cerca del constructor pertinente |
| D-C02 `# Programa masculino no introducido hasta 2025.` | before/demography, L464, junto a CI_Vm. No es una regla automáticamente válida para escenarios de vacunación desde 2024 | Preservar como afirmación del snapshot, sin imponer 2025 al calendario. No se verificó aquí su afirmación administrativa externa; no restaurarla como especificación general de todos los escenarios |
| D-C03 `# escala100milH: 100,000 habitantes.` | before/transmission, L30, junto a SCALE_100K=1e5 | Puede conservarse junto a la unidad/constante si se confirma que sigue describiéndola, sin cambiar su valor ni normalización |
| D-C04 `# 2016 R344 y 341; 2017-2023 - R442.` | before/transmission, L32, procedencia de observaciones | Preservar referencias y partición temporal, junto a los conteos o en mapa de procedencia versionado; no sustituir los conteos |
| D-C05 `# ¿Normalizar? No (comentario original; se conserva la operación).` | before/transmission, L134; el código calcula tasas y luego divide por SCALE_100K | Aclarar que es comentario histórico ambiguo, no instrucción de eliminar la división. Conservar literal con contexto o aprobar descripción semántica de las operaciones reales |
| D-C06 `# Mantener ambas operaciones, sin simplificar el recorrido numérico.` | before/transmission, L135, junto a esa división | Preservar la advertencia sobre el recorrido de coma flotante. No simplificar algebraicamente ni actualizar resultados para borrar diferencias de redondeo |
| D-C07 `# N0_z y vacunación proceden de demography; infección de transmission.` | before/progression, L215, constructor previo al traslado | Preservar el origen histórico y documentar por separado la arquitectura central actual. No presentarlo sin contexto como diagrama de imports vigente |

Dos alternativas, a decidir **por comentario**:

1. **Literal contextualizado:** restaurar el token completo dentro del dominio de cuatro módulos de M02, en el bloque pertinente y con contexto en comentarios separados. Un prefijo añadido al mismo token cambia el literal y no satisface M02. No añadir un «cementerio» de siete frases para hacer pasar el contador sin vinculación con sus datos.
2. **Preservación semántica versionada:** conservar el literal original en el snapshot y en una correspondencia comentario→información actual→ubicación, y aprobar un contrato documental nuevo. **Contrato anterior:** diferencia de multiconjuntos de tokens COMMENT vacía. **Propuesto:** cada entrada original tiene texto/origen preservados y una explicación actual revisada, con historial de decisión. Esto **reformula** M02; un docstring, este informe o una frase parecida no satisfacen por sí solos el contrato anterior.

La opción 1 modificaría bytes de hasta `parameters/demography.py`, `transmission.py`, `progression.py` e `initial_conditions.py`, aunque no cambiase operaciones. Eso afecta hashes actuales y el test 2B que compara contra endpoints auditados. Requiere autorización adicional para comentarios de producción, copia exacta previa y arista documental nueva. **No debe actualizarse la tabla ni los hashes históricos para acomodarla.** Se propone priorizar primero archivo/decisión documental y no intervenir en producción durante la reorganización inicial.

### 6.2 Tres diferencias A: D-A1…D-A3

| Decisión | Par exacto disponible | Demostración y opciones |
|---|---|---|
| D-A1 `data/inputs.py` | R2 before_python exacto: eaca03… → actual 2bcb82… | AST ejecutable igual; diferencias de comentarios/docstrings. Conservar original y documentación actual como versiones, sin reescribir la fuente para recuperar bytes antiguos |
| D-A2 `data/__init__.py` | Historial H2 `-3874ec08/h1ae.py`: 4966db… → 472469… | Mismas importaciones/exportaciones ejecutables; conservar ambas documentaciones y asegurar copia durable de H2 antes de depender de ella permanentemente |
| D-A3 `models/tr0/__init__.py` | Historial H1 `17d4fb9b/t1Yk.py`: 27a5fd… → e82c69… | Ambas versiones solo docstrings. No demuestra equivalencia de ecuaciones ni de otros archivos Tr0 |

**Contrato anterior** en aserciones de bytes vivos: `SHA(actual)==hash_histórico`. **Propuesto, solo para esos pares aprobados:** H verifica una copia histórica exacta; T verifica el endpoint documental declarado y que el delta ejecutable sea documental, manteniendo disponibles ambos textos y la decisión. No se afirma identidad de bytes vivos con el pasado. Otra opción es mantener la aserción estricta y su fallo hasta decidir; no se propone restaurar todo el archivo antiguo borrando mejoras documentales.

Los cuatro respaldos ya existentes de las seis fuentes recuperadas se reutilizarían por ruta/hash; no se duplicarían sin necesidad. H1/H2, hoy en el historial local del editor, necesitarían dos copias nuevas verificadas tras autorización. Su contenido acredita versiones, no aprobación del cambio. No se infiere categoría A para ningún E de `__init__.py` por tener hoy código vacío.

### 6.3 Comparadores AST: D-AST1 y D-AST2

- **Anterior M12.b:** igualdad literal del AST de coverage_to_rate, docstring incluido. **Propuesto D-AST1:** conservar una comprobación de documentación versionada y comparar por separado AST ejecutable de la función, retirando solo su docstring inicial. Mantener alias, firma, tipos, nueve resultados exactos y errores como pruebas F autónomas. Evidencia: función antes de R4 disponible y delta documental contrastable; no prueba identidad del módulo completo esperado de utils, que sigue E.
- **Anterior M14.b:** igualdad de AST con normalización ya existente del nombre `_matlab_round`→`matlab_round`, docstring incluido. **Propuesto D-AST2:** misma normalización de nombre y exclusión únicamente del docstring inicial de la función comparada; preservar operadores, constantes, args/defaults, decoradores, anotaciones, excepciones y cadenas ejecutables. Alias y Decimal/formas siguen comprobaciones independientes.

No eliminar todos los nodos de texto ni aplicar regex globales a AST. Usar copias del AST, manteniendo el original para auditoría. Probar negativamente que cambiar una constante, argumento, valor predeterminado, cuerpo, cadena asignada o excepción sigue detectándose. Una segunda expresión de texto en el cuerpo no debe desaparecer por parecer documentación. No introducir tolerancias numéricas nuevas.

Separar las aserciones F hoy bloqueadas se puede autorizar sin cambiar el contrato AST. Excluir docstrings del comparador **sí** requiere aprobación documental expresa. Los textos originales se preservan; las API introspectables como `__doc__` no se declaran idénticas.

### 6.4 MATLAB de trabajo frente a snapshots: D-MAT y S4

- `main_BD_ParamRev2016_2040.m`: esperado histórico 9fbf82… y trabajo 721f50…; la auditoría documentó delta de comentarios. **Anterior M01/M05.g/M13.d:** identidad de fuente viva y captura. **Propuesto D-MAT:** identidad estricta de la captura, más relación versionada con la fuente de trabajo y evidencia ejecutable/documental independiente. Aprobar esto cambia ese contrato de inmovilidad; no cambia el hash antiguo.
- `CaidaDeAnticuerpos.m`: snapshot científico c51249… y trabajo f64d7b…; activa HPV18 y cambia `protect.alpha` por `protect.alpha1`. **No es diferencia exclusivamente documental.** M15 requiere S4: decidir la versión de referencia y validar ejecución aislada del bloque actual antes de adoptar otras salidas. El cruce Python con el umbral no sustituye ejecutar ese MATLAB.
- El resto de fuentes vivas de Tr0/Tr6/Tr8/utilidades se evalúa individualmente. Ni ser `.m` ni compartir fuente con una captura autoriza a quitar la comparación.

No validar MATLAB «quitando todo lo que sigue a %»: hay cadenas y sintaxis que exigen análisis apropiado. Conservar las copias exactas y sus MAT. Una ausencia del workspace se informa por fuente, sin convertir H aprobado en T aprobado ni extender el SkipTest especial del helper.

## 7. Decisiones científicas: los tres tramos C

| Tramo / decisión | Evidencia de modificación | Justificación documentada | Validación disponible / límite | Aprobación formal |
|---|---|---|---|---|
| C1 `data/provenance.py`, ed7c5f…→5ff4f9… | Copia exacta R2 y diferencia ejecutable de metadatos | K histórica deja de describirse como operativa; procedencia de calendario, C16 y matrices corregidas | Se comprueba origen de datos y coherencia con R2/R3; cambiar metadatos no equivale por sí solo a cambiar una trayectoria | No acreditada para todo el delta; pendiente decisión de versión/procedencia |
| C2 `data/recalculate.py`, 748a15…→22db77… | Copia exacta R2; selecciones de K cambian a fit.K_monthly | Curvas y variante lineal se calculan con ajuste del escenario, no con K almacenada | R2/R3, Decimal/MAT y pruebas de propagación respaldan sus etapas; no valida clínicamente omega ni equipara K ajustada con K histórica | No inferida de que exista documentación o una prueba aprobada |
| C3 `models/tr6/parameters.py`, f6bb35…→9223bc… | Copia exacta R3; J_d pasa de omitir muC a pf.d; también betas/calendario/metadatos | Egresos centrales directos, muC una sola vez, referencia fija de beta y vacunación documentadas | Pruebas corregidas y F1/F2/S1 actuales; no equivalencia universal con MATLAB que omitía muC ni aprobación de cada byte modificado | Pendiente aprobación de alcance exacto; no revertir ecuaciones para igualar hash |

Para cada C se necesita una decisión que identifique archivo, par exacto de hashes, alcance científico, referencias empleadas, validaciones y aprobación suministrada explícitamente. Una nota `authorized` del manifiesto o el registro `scientific_change_documented` no sustituye esa aprobación. No hay evidencia para declarar D por ausencia de aprobación acreditada.

Contratos que deben conservarse por etapa:

- K histórica almacenada, ajuste month61 y corrección científica posterior son referencias distintas. No igualar ajustes de 60/61 meses ni C16=17891/17861 bajo un esperado único.
- Mantener la diferencia de celdas HPV18 antiguas cruzadas y corregidas por genotipo, y el calendario/origen de las curvas. K mensual, omega anual y t_cross gráfico no son la misma magnitud.
- `original` conserva entradas A originales y egreso CC J_d; `constant_population` usa ingresos J_df Nf/J_dm Nm y egreso CC J_df; el modo diferenciado compensa J_df(Nf−Cf)+J_d Cf conservando J_d. Son formulaciones distintas, no tres maneras de exigir idénticas trayectorias.
- Conservar Nm incluyendo Vm, los totales iniciales efectivos y ambas políticas de CI, sin normalizar a uno para hacer coincidir una referencia.

Propuesta: nuevas pruebas **versionadas de revisión científica**, con referencias ya existentes de su etapa, separadas de integridad de snapshots y de la comparación de producción actual. No proponer ecuaciones nuevas, recalibración, modificación de CI o actualización automática de MAT/CSV/NPZ en ningún bloque de reorganización.

## 8. Los 28 tramos E, individualmente conservados

E01–E27 corresponden al contenido esperado `R1/source_lineage.json::python[path].after_sha256`; E28 a `new_python[path]`. Las rutas son relativas a `src/hpv/`. Se muestra el hash completo para no confundir etapas. **No se ha efectuado aquí otra búsqueda exhaustiva de versiones**: son los huecos que siguen abiertos en la evidencia examinada; su no recuperación no demuestra inexistencia universal.

Alternativas comunes, aplicadas individualmente en la última columna:

- **R:** localizar bytes de la versión indicada en respaldos, historial/exportaciones o repositorios externos accesibles por el usuario; exigir coincidencia exacta del hash antes de comparar. La auditoría anterior no disponía de Git local utilizable y revisó 175 versiones más 12 del constructor; no se promete que una nueva búsqueda tenga éxito. R no implica aprobación del delta recuperado.
- **N:** aprobar una raíz actual independiente con contenido, alcance F/S y decisiones expresos. Puede reutilizar el paquete actual para Tr6/Tr8 **en su alcance**, pero no llena el hueco. N por sí sola **no hace pasar** la aserción histórica ni la declara recuperada; añade pruebas actuales. Cualquier posterior cambio del contrato histórico necesitaría autorización separada, conservando E y su identificador.
- Familias N-P parámetros, N-U utilidades, N-0 Tr0, N-4 Tr4, N-6 Tr6, N-CI constructor central. La presencia de un archivo en el ZIP actual no valida toda su API ni toda su historia. Tr0/Tr4 no quedan cubiertos por las 49 referencias de Tr6/Tr8.

| E | Fuente exacta esperada / SHA-256 | Evidencia parcial disponible | Recuperación focalizada R | Alternativa N y consecuencia en aserciones |
|---|---|---|---|---|
| E01 | `parameters/demography.py` `837381dcaefd04ea4e42eeff7090578598d22f0b0ad34d176fbeeebee459404d` | Before R1 y regresión R6, no postraslado exacto | Buscar estado inmediatamente posterior al traslado, no el before | N-P independiente; M04/M05/M06–11/M16 dependientes siguen E |
| E02 | `parameters/__init__.py` `76fdfafc3864124655e6a7a774b524a0cfd18ea34bc7918c2fc3e0d8d5775585` | Actual documental, esperado no recuperado | Buscar archivo íntegro de esa etapa, no inferirlo del actual vacío | N-P documental explícita; M05/M16 y G no quedan demostrados |
| E03 | `parameters/transmission.py` `5dd8b9f9cc6149c25364bad4756a63dc520be6cb42a7d7aa23af7ade9794ecb5` | Before R1, traslado y resultados parciales | Buscar postraslado exacto | N-P con contratos de unidades/datos; M04/M05/M16 conservan el hueco |
| E04 | `parameters/progression.py` `c1654e46bf01cc9e14da4a69d0e310267207f21dec8f7838cd06cba8a90b5edc` | Before R1, alias y regresión CI | Buscar postraslado; no sustituir por 0c2398… de otra época | N-P; M05/M16 siguen E y M17 conserva su expectativa distinta |
| E05 | `parameters/waning.py` `135f02baff9a7c1d210c4d4218b51d944964970c1804a6488244f47a28bbeba6` | R2/R3 documentan ajustes y matrices de etapas diferentes | Buscar la fuente específica previa a esas revisiones; parches ya ensayados no bastaron | N-P científica por versión; M05/G no equivalen a ciencia actual aprobada |
| E06 | `parameters/projections.py` `b791df269166df0bf91e7e5e3fe74d6aebf70b09647b3e29b89b76575a844c48` | Valores históricos/logísticas y R6 | Recuperar fuente, incluidas validaciones y configuración | N-P con cobertura propia de proyecciones; F1 no sustituye M04/G |
| E07 | `utils/vaccination.py` `5a7b0f382799f62364ae43c115188e2acfafb80c79d38cf10eb418cf7258e27e` | Función anterior R4 disponible; no módulo esperado completo | Buscar módulo después de extracción, no solo función Tr0 anterior | N-U por API/calendario; M13 sigue E aunque se apruebe D-AST1 |
| E08 | `utils/numerics.py` `2535668afc4615052df172f33004e8a209075274a42f1faecce6bd5da1f43a13` | Algoritmo de redondeo previo y pruebas Decimal | Recuperar módulo nuevo postextracción | N-U; aprobar D-AST2 no recupera el módulo de M13 |
| E09 | `utils/colors.py` `62a466e73920894f743e9501c586263f987cbb00a1ab0bdc8c5cc3345f9f0623` | Referencias MATLAB/API actuales | Buscar fuente Python exacta de extracción | N-U con colores/índices/errores; M13 mantiene diferencia histórica |
| E10 | `utils/plotting.py` `7c4331d0d95baf468bbb8563678cc2a91d6dfca1bb2fa6fb927a7a839a1d4757` | R4, herramientas y pruebas actuales | Buscar módulo íntegro de esa etapa | N-U con efectos laterales/exportación; M13 no se resuelve por una figura |
| E11 | `utils/__init__.py` `b89983f82199b06170a9f1cab8607d89f1d3c2ced2d03562f9035409a881fff1` | Exportaciones actuales, sin anterior exacto | Recuperar texto/importaciones/exportaciones completas | N-U de API; M13/G siguen pendientes, no clasificar A por nombre |
| E12 | `utils/metrics.py` `4a665ab9d86511a369462a7f4f2df7c60014dd48395b8bf533dbce3b226fdec7` | Referencias métricas actuales parciales | Buscar versión de esa entrega de diagnósticos | N-U con métricas propias; M04/G no se sustituyen por F1 |
| E13 | `models/tr0/initial_conditions.py` `40cf992e68ce723edc97f1e15f21da92fee1a5fe5d7669a0d11b4be8d8fd9990` | Fórmula actual y R6, historial sin coincidencia | Recuperar copia exacta desde otra ubicación, no recomponer por fórmula | N-0/CI; M03/M18 conservan E, no cambiar valores CI |
| E14 | `models/tr0/vaccination.py` `440e1106bda854ba51cf598a3e67cdd8f268451d4b7c7421152efc9b981a057f` | R4 antes de extracción y alias actual | Buscar wrapper postextracción, no función anterior de otro hash | N-0/U; M13/G siguen E aunque función compartida se valide |
| E15 | `models/tr0/parameters.py` `61178b40dcbd26d1bf32dc74b1ed96acde80edcde2168a72f1cbd3d7b81f11e6` | Adaptador/documentación y valores disponibles | Buscar fuente completa con validaciones/procedencia | N-0 con contratos propios; M03/G permanecen pendientes |
| E16 | `models/tr0/equations.py` `a9572af21d6daf3d331148dc6b9764f9b7f7579f6fd88eb6d3543748fbb183fc` | MATLAB/fixtures Tr0 y pruebas actuales | Recuperar Python exacto; MATLAB no reconstruye imports/validaciones | N-0 científica explícita; M03/M18 no prueban el tramo |
| E17 | `models/tr0/simulation.py` `5f23e5b5e5f8cb957e5c15632abb3dfebbe6b4088eee89e4316ad0ad725c5e6e` | Referencias de integración y ruido actuales | Buscar fuente con manejo exacto de RNG/incrementos | N-0 numérica/estocástica; M03/G siguen E; no optimizar ejecuciones |
| E18 | `models/tr0/diagnostics.py` `75a7cb6c1763bba936319ba0732441c6f70d6b74633e2b76b54b2606bb605b5d` | Fixtures de diagnósticos, no delta completo | Recuperar versión exacta del módulo R0 | N-0 con evidencia R0 independiente; M07 no se sustituye por S1 |
| E19 | `models/tr0/plotting.py` `0275a485ae8fcac61bb3ceafb238845211d56081158d6006f99853028d440eb1` | Pruebas/figuras disponibles | Buscar módulo completo de esa entrega | N-0 de presentación; M09 conserva hueco de fuente |
| E20 | `models/tr0/main.py` `a03aa0644cceffc7bda4cf4ab83b571c3efcd0e2645543b5d70be31bc9ba2966` | Coordinación/CLI actuales | Recuperar fuente/configuración de la etapa main | N-0 con CLI/empaquetado; M08 mantiene expectativa histórica |
| E21 | `models/tr4/__init__.py` `5e62e7b8271adc19f105485488d15ebdca1e82107cd8cc0f51ddac2ab16cf8d8` | API actual y documentación | Buscar exports/imports originales, no asumir docstrings solamente | N-4 de API; M03/M04 siguen pendientes |
| E22 | `models/tr4/parameters.py` `2513cd0714e27d06d57c72101bb3ab2094609bdf139337a3411d4035bd81f24a` | Egresos/beta documentados y referencias parciales | Recuperar adaptador exacto anterior | N-4 científica propia; no derivar autorización de igualdad Tr6/Tr8 |
| E23 | `models/tr4/initial_conditions.py` `8ed2721a0dc54447b5035e88aee6b99c6300f08ae307b6c344856e046c861a5f` | Fórmulas y R6 numérica | Buscar constructor íntegro esperado | N-4/CI con alcance propio; M03/M18 siguen E |
| E24 | `models/tr4/equations.py` `62f286f7aaee83d902e88ca0331b5f2aba5562e3260e764396bfe7524a534586` | R5 registra modos posteriores; existe hueco anterior | Recuperar endpoint R1 y etapas intermedias, no solo hashes R5 | N-4 con modos/egresos versionados; M03/M18 no acreditan cadena completa |
| E25 | `models/tr6/initial_conditions.py` `97777c9d10e58c8ad9fdacf42617c4c6df81e2e295af3490c386f7a7592064c7` | CI actuales equivalentes a Tr4 y R6 | Buscar fuente exacta del constructor R1 | N-6 dentro del alcance F1/F2, sin afirmar recuperación de M03/M18 |
| E26 | `models/tr6/equations.py` `9719cfd09282313b40c539a7e6c53446c0bab2f97b99183744f9a66cdbb54710` | Egresos y selectores posteriores documentados, F1/S1 actual | Recuperar fuente R1 y tramo anterior a R5 | N-6 actual independiente; M03/M18 y G conservan hueco histórico |
| E27 | `models/tr6/__init__.py` `84fe49c863f77bd42058f83a9f70b859f18214cd562620c280b284bf8fadcd41` | Exports actuales; sin versión esperada | Recuperar API completa de la etapa indicada | N-6 de API; M03/G no pasan por llamarlo init |
| E28 | `parameters/initial_conditions.py` `b6234fa7cf99bd5e5c266dbcc5502cb17623278ea6353b2d0531adb40a2566a7` | Alias/fórmulas actuales y R6; 12 versiones locales sin coincidencia previa | Buscar constructor nuevo exacto postraslado | N-CI con escenarios explícitos; M04.c queda E aunque F2 pase |

Si R tiene éxito: preservar ambos contenidos, comparar ejecutable/documentación, reevaluar la categoría **y** solicitar decisión sobre la modificación; no actualizar expectativas solo por haber encontrado una copia. Si se elige N: mantener literalmente el hash perdido en el registro histórico y su estado E. La raíz Tr6/Tr8 no se utiliza como reconstrucción de los hashes de esta tabla.

## 9. Bloques de implementación propuestos

Todos los archivos de esta sección son destinos futuros; **no se crean ni se editan hoy**. Cada bloque debe tener autorización propia y registro de reversión. No hay optimización de simulaciones en ninguno.

Comandos base, después de implementar solo lo autorizado:

```powershell
python run_tests.py test_integrity_catalog test_historical_snapshot_integrity test_source_revision_traceability -v
python run_tests.py test_baseline_package_integrity test_tr6_tr8_current_baseline test_tr6_tr8_scientific_contracts -v
python run_tests.py
```

Los dos primeros son validaciones focalizadas; el último siempre es completo y sin filtros. Actualmente el último devuelve 1 por los 26 registros. Las pruebas nuevas propuestas se añaden a los comandos de su bloque cuando existan; no se anuncian como ejecutadas.

| Bloque / prioridad | Archivos que se modificarían o crearían | Aserciones / pruebas nuevas | Riesgo y aceptación | Validación y reversión |
|---|---|---|---|---|
| B0: conservar evidencia documental exacta | Nuevos `tests/fixtures/revision_evidence/` con referencias a cuatro copias existentes y dos copias H1/H2, índice nuevo; `test_documentary_evidence.py` | D-A1…3; pruebas de hash exacto, procedencia, disponibilidad y AST ejecutable; no modificar M03 todavía | Bajo numérico; alto si se pierde la procedencia. Exigir los seis hashes esperados y cero aprobación inferida; no duplicar los cuatro snapshots existentes | `python run_tests.py test_documentary_evidence -v` más H/T. Si falla, no integrar referencias; conservar diagnóstico y no sobrescribir historial del editor |
| B1: visibilidad por aserción sin cambiar contratos | Nuevos `historical_assertion_support.py`, `test_assertion_mapping.py`; cambios controlados en los 13 archivos que contienen M01–M18 | 55 puntos, G/W, dominios/guardas; subtests por ruta/etapa y estados bloqueados. Conservar operandos, excepciones y nombres originales durante transición | Riesgo de transformar bloqueos en passes o perder entradas. Aceptar solo si cada ID original tiene todos sus descendientes y las discrepancias completas siguen visibles; no exigir todavía verde | Ejecutar test de correspondencia con dos errores, ausencia y aristas rotas temporales; H/T y suite completa. Revertir los archivos de tests a bytes previos si falta una obligación |
| B2: liberar F que queda tras AST | `tests/test_utils.py`; pruebas de alias, valores, tipos y firma como métodos autónomos adicionales | M12.a,c,d,e y M14.a; no tocar M12.b/M14.b ni expected values | Sin decisión científica: mismo comportamiento y nueve instancias, sin tolerancias nuevas. Compilación de la función histórica solo con fixture verificado; no importar indiscriminadamente respaldos | `python run_tests.py test_utils -v` y suite completa. Las fallas AST originales persisten hasta D-AST. Restaurar bytes previos del test si cambia firma/cuadrícula/cobertura |
| B3: reformulación AST aprobada | `test_utils.py`, nuevo helper/comprobaciones de comparador y registro suplementario de decisión | M12.b y M14.b, D-AST1/2, pruebas negativas de constantes/args/cadenas/cuerpo/errores | Requiere decisión documental explícita. Aceptar solo exclusión del docstring inicial y nombre ya normalizado; preservar documentación original y alias/API independientes | Utilidades y nueva batería de negativos, H/T y suite completa. Reversión del comparador y test a bytes anteriores; no borrar el registro ni los logs de la decisión |
| B4: relación documental A y MATLAB demográfico | M01/M03/M04/M05/M13 solo en entradas aprobadas; nuevo `documentary_revision_assertions.py`/test y decisiones adicionales | D-A1…3 y D-MAT demográfico; H de copia exacta, T del endpoint documental declarado; no ampliar G global | Requiere decisión documental, no ecuaciones. No aceptar por hash alternativo únicamente; verificar contenido exacto y tipo de delta. M03 completo puede seguir fallando por C/E | Pruebas de pares exactos y rechazo de otro hash/ejecutable cambiado, H/T y suite completa. Restaurar tests previos; conservar nuevas fuentes/evidencias como historia de la revisión |
| B5: siete comentarios, elección individual | Preferencia: documento/mapa de preservación y test documental nuevo; M02 solo si se autoriza reformular. Opción literal: cuatro módulos de parámetros/CI y actualización **suplementaria** de trazabilidad actual, fuera del alcance inicial de reorganización | D-C01…07; literales, contexto y decisión por cadena; no fórmulas ni valores | La opción literal cambia hashes de producción y puede romper el test 2B de endpoint actual. Exigir copia previa, AST igual y arista documental adicional. No reescribir la auditoría ni reclasificar E como recuperado | Test documental y negativos de pérdida de una entrada; si se autorizan bytes de producción, también 86 pruebas y suite completa. Restaurar bytes exactos anteriores y mantener registro de ambas revisiones |
| B6: versiones científicas C, sin nuevas ecuaciones | Nuevos `test_scientific_revision_contracts.py`/índice de versiones; ajustes solo de las aserciones históricas expresamente aprobadas | C1–3 y contratos de sección 7. S4 MATLAB HPV18 requiere validación/propuesta aparte antes de generar referencias | Requiere decisión científica de alcance y aprobación formal; no basta aprobar un hash. Preservar etapas históricas y referencias Decimal/MAT existentes; no calibrar ni sobrescribir datos | Pruebas actuales de waning, waning_month61, waning_scientific_corrections y waning_recalculation; F/S y suite completa. Revertir selección de contratos de tests, no cambiar modelos ni MAT |
| B7: E, recuperación o raíz nueva | Solo evidencias nuevas verificadas/índice suplementario y pruebas de raíz actual con alcance aprobado; M/G dependientes quedan pendientes | Cada E01…E28 por separado. Negativo: raíz actual que funciona no convierte E en recuperado | No admitir cierre por una nueva baseline. Si no hay bytes exactos, N agrega cobertura actual y mantiene E/fallos históricos. Tr0/Tr4 y APIs generales requieren validaciones propias | Trazabilidad, negativos de candidato incorrecto y, para N, batería de su dominio y suite completa. Retirar activación de la raíz nueva por decisión inversa; no eliminar hashes perdidos ni fingir continuidad |

### Control de endpoints cuando un bloque edite comentarios actuales

El test 2B actual compara también hashes vivos con los endpoints de la auditoría. Una edición de comentarios puede invalidar esa coincidencia aun manteniendo fórmulas. Antes de B5 literal haría falta aprobar una extensión de `tests/source_revision_traceability.py` y su test: distinguir **par auditado congelado** de **head actual autorizado**. Las fuentes del endpoint actual previo pueden reutilizarse del ZIP independiente si su hash exacto coincide; eso demuestra únicamente ese endpoint conocido, **no** recupera el hash E anterior.

No cambiar los hashes ni categorías de la auditoría anterior, ni hacer que el clasificador C acepte un after diferente sin evidencia del nuevo tramo. Mantener la prueba histórica del par original, añadir la arista documental actual y comprobar producción actual por separado. Si esa extensión no se autoriza, no editar los cuatro módulos: elegir la opción documental sin cambios de producción o dejar la decisión pendiente.

### Reversión común y control de alcance

Antes de tocar cada archivo existente en un bloque futuro: guardar bytes completos y SHA-256, comando/entorno y lista de obligaciones afectadas. No se presupone Git disponible. Al revertir, restaurar literalmente esos bytes, verificar el hash previo y repetir los comandos del bloque más la suite completa con UTF-8. No ejecutar borrados recursivos ni sobrescribir snapshots para «volver atrás».

Las evidencias, decisiones y logs nuevos no se destruyen al revertir: se registra una decisión inversa de activación. Se mantiene intacta la raíz Tr6/Tr8 fechada y se versionan decisiones posteriores. Un cambio de identificadores/subtests requiere mapa viejo→nuevo por aserción y etapa; la desaparición de una línea roja no es criterio de aceptación.

## 10. Matriz de autorización por tipo de decisión

| Grupo solicitado | Qué puede revisarse/autorizarse | Qué no queda autorizado por ello |
|---|---|---|
| 1. Sin alterar contratos científicos | B0, B1 y B2: copias exactas, inventario completo, visibilidad H/T y extracción de F manteniendo expectativas | No excluir docstrings, sustituir hashes, cambiar comentarios de producción o dejar de comprobar E. Requiere igualmente autorización de implementación |
| 2. Decisión documental | D-C01…07, D-A1…3, D-AST1/2, D-MAT demográfico; B3–B5 en el alcance elegido | No convertir HPV18 ejecutable en «solo comentarios»; no resolver módulos E por fragmentos; no restaurar frases como reglas científicas nuevas |
| 3. Decisión científica | C1–3, S4 y selección explícita de versiones/contratos en B6 | No aprobar por defecto todo el delta, no cambiar ecuaciones para resolver integridad, no sobrescribir referencias de otras épocas |
| 4. Sigue no verificable | E01…E28 y otras expectativas de etapas no reconstruidas | Una raíz nueva no es recuperación; no añadir skip/xfail, aceptación masiva de hashes o aprobación retroactiva |

Orden recomendado: evidencia durable y correspondencia → visibilidad sin cambio de contrato → F autónoma → decisiones AST/documentales exactas → comentarios, considerando sus efectos de hash → versiones C y MATLAB según aprobación → tratamiento individual E. No incluir la consolidación de simulaciones en estos bloques.

## 11. Aceptación del plan y límites de esta entrega

Para autorizar un bloque, el usuario debe poder identificar exactamente sus aserciones, contratos anterior/propuesto, fuentes/etapas, archivos, decisión y rollback. Una implementación futura debe demostrar cobertura de todos los puntos de la matriz y de sus dominios, informar todo lo no verificable y mantener las referencias históricas. No se impone como objetivo convertir automáticamente la suite en verde.

Hoy no se ejecutaron pruebas, simulaciones, búsquedas exhaustivas de nuevas fuentes ni MATLAB. Se comprobaron en lectura las fuentes de las aserciones, las referencias y sus hashes. Se conserva el estado previo de los 26 registros y la separación A=3, C=3, E=28 de los 34 tramos conocidos; no se crean decisiones aprobadas ni categorías B/D sin evidencia.

El único archivo creado es `docs/test_separation_2D2B_2026-11-03/informe.md`. La verificación final compara en memoria los **1 054 archivos previos**, incluido `run_tests.py`, y contrasta adicionalmente los **1 226 archivos del inventario protegido** y los **64 del paquete de línea base**. Ningún archivo anterior se modifica, elimina o sustituye; no se crea un manifiesto nuevo para actualizar expectativas.
