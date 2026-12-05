# Plan de cierre de auditoría histórica y transición a validación Python

Fecha: **05/11/2026**, America/Hermosillo. Etapa exclusivamente documental. Único archivo creado: este informe. No se declara finalizada la migración ni resuelto ningún identificador histórico.

## 1. Dirección del proyecto y cierre propuesto

Se registra la decisión expresa del usuario: **MATLAB se conserva como referencia histórica**. La migración a Python sigue incompleta. Las comparaciones MATLAB–Python se mantienen cuando sean necesarias para verificar componentes pendientes que representen la misma formulación científica. Una vez migrado y validado un componente, su desarrollo posterior se realizará en Python, sin exigir comparaciones continuas con MATLAB.

MATLAB no es un oráculo científico universal: reproducir una instrucción incorrecta no valida Python. Una divergencia intencional de formulación tampoco demuestra un error actual. Antes de comparar deben alinearse datos, estados, unidades, hipótesis, calendario, parámetros, condiciones iniciales y método numérico, o describir expresamente sus diferencias.

Se recomienda un **cierre de investigación histórica con reservas**, preservando evidencia, fallos y huecos, y trasladando a expedientes Python las tareas técnicas y científicas pertinentes. Cerrar una búsqueda no equivale a recuperar fuentes, cerrar una migración, aprobar ciencia o lograr una suite verde. El cierre formal y cualquier cambio de ejecución/configuración siguen pendientes de una autorización posterior; este informe solo prepara esas decisiones.

### Evidencia de partida

- [C0](../historical_correction_plan_2026-11-04/informe.md), [CP1](../historical_correction_CP1_2026-11-04/informe.md) y [aprobación documental limitada](../historical_correction_CP1_approval_2026-11-05/informe.md).
- [CP2 concluido](../historical_correction_CP2_investigation_2026-11-05/informe.md): cero fuentes E exactas recuperadas; búsqueda local documentada y diagnóstico de empaquetado.
- [Plan de separación](../test_separation_plan_2026-11-03/informe.md), [matriz por aserciones](../test_separation_2D2B_2026-11-03/informe.md), [B1.1](../test_separation_2D2C_B1_1_2026-11-04/mapping_diagnostics.json).
- [B2.5](../test_separation_2D2C_B2_5_2026-11-04/informe.md), [resultados finales](../test_separation_2D2C_B2_5_2026-11-04/final/results.json), [26 identificadores originales](../test_separation_2D2C_B2_5_2026-11-04/final/comparison.json) y [PEI consolidado](../test_separation_2D2C_B2_5_2026-11-04/final/pei_diagnostic.json).
- [B0](../test_separation_2D2C_B0_2026-11-03/informe.md), [índice exacto](../../tests/fixtures/revision_evidence/index.v1.json), [libro R1](../../tests/fixtures/initial_conditions_reorganization/source_lineage.json).

B2.5 archivó **596 métodos**, 578 aprobados, **18 métodos históricos fallidos**, 72 registros brutos, cero errores y omisiones; 49 regresiones Tr6/Tr8 exactas en su alcance certificado. Los 26 enlaces originales permanecen pendientes. Se conservan **A=3, C=3, E=28**, 55 puntos y 609 descriptores. Estos son resultados archivados, no ejecuciones de esta entrega.

## 2. Clasificación M1–M3: causa y formulación

M1/M2/M3 orienta el trabajo de migración y desarrollo. Es independiente de A/B/C/D/E, H/T/F/S y coincide/no coincide. Un hash distinto no asigna ninguna de estas clases. Un método o archivo puede contener subdiferencias de distintas causas.

| Clase | Evidencia necesaria | Tratamiento |
|---|---|---|
| **M1: diferencias de migración** | Formulación común y versiones/entradas equivalentes identificadas; evidencia de que la diferencia pertenece a su traslado o implementación | Verificar equivalencia de ecuaciones, parámetros, CI, unidades y cálculo. Usar MATLAB cuando sea necesario y adecuado; también especificación matemática, soluciones analíticas o referencias independientes. Proponer corrección técnica separada si una implementación viola el contrato común. |
| **M2: modificaciones posteriores en Python** | Revisión identificada respecto de una etapa Python previa, con alcance y cambio concretos demostrados | Validación independiente de la versión revisada y autorización científica cuando cambien hipótesis, datos o interpretación. No exigir identidad con MATLAB de una formulación diferente. |
| **M3: origen no determinado** | Falta contenido, secuencia o especificación suficiente para distinguir migración de modificación posterior | Mantener incertidumbre y resultado histórico. Una versión Python actual puede validarse por contrato independiente sin afirmar continuidad recuperada. |

### Aplicación prudente al expediente

| Caso | Clasificación/disposición propuesta | Límite |
|---|---|---|
| 28 tramos E completos | **M3 para el delta no reconstruido** | Hay revisiones parciales conocidas dentro de algunos tramos: pueden ser M2 en su alcance sin convertir todo E en M2 ni recuperarlo. |
| C1–C3 | **M2 para las modificaciones Python identificadas**, con decisión científica pendiente | C1 metadatos, C2 fuente operativa K, C3 J_d/muC y otros deltas identificados. No atribuir automáticamente a M2 todo subdelta cuya secuencia no se haya demostrado. |
| Modos conservativos documentados posteriormente en R5 | M2 para sus fórmulas/selectores explícitos | La revisión conocida no completa el tramo desde R1 ni valida otros componentes. |
| Tres pares A y comentarios del script demográfico | Diferencia documental demostrada, **no evidencia de defecto científico M1** | Si no está demostrada su posición en la secuencia migración/desarrollo, conservar M3 para esa atribución temporal. A por sí sola no implica M2 ni aprobación científica. |
| Función R4 y contratos F de M12/M14 | Equivalencia funcional acotada ya observada; no defecto M1 demostrado | F coincidente no recupera módulos E07/E08/E14 ni hace coincidir el AST con docstrings. |
| Componentes pendientes con formulación común demostrada | Candidatos a M1, a confirmar por componente | No etiquetar toda diferencia MATLAB–Python como M1 ni comparar versiones científicas incompatibles. |
| MATLAB HPV18 trabajo/captura | Cambio ejecutable demostrado; **M3 respecto de su atribución como migración/desarrollo Python** | No es por sí mismo una modificación M2 «en Python». Su umbral y validez científica siguen pendientes. |
| pyproject after perdido/G1 ausente | M3 para continuidad histórica de configuración | La desalineación de metadatos actuales es un hallazgo técnico separado, no una diferencia de ecuaciones. |

Reclasificar M3 exige citar evidencia concreta, versiones, formulación y alcance. No se debe confundir origen desconocido con comportamiento actual incorrecto. Una autorización científica tampoco reconstruye el contenido de una fuente perdida.

## 3. Destino de las pruebas históricas

Se propone conservar **los 18 métodos, sus cuerpos y expectativas**, además de sus resultados e IDs. «Uso exclusivamente histórico» describe una proposición, no una orden de eliminarla, moverla fuera de discovery o aprobarla. Los métodos mixtos requieren disposición por aserción/instancia, no por archivo entero.

| Métodos / familia | Proposición que conserva uso histórico | Contrato pertinente para Python actual | Destino propuesto |
|---|---|---|---|
| M01 y M05.g/W1 | Identidad del MATLAB de trabajo con una captura pasada | Integridad de captura y equivalencia de componentes demográficos pendientes de la misma formulación | Mantener originales/CP1. Comparación MATLAB solo cuando sea necesaria para migración, no recurrente para todo desarrollo. |
| M02 | Preservación literal de siete comentarios del traslado | Documentación clara, unidades y procedencia | Conservar contador fallido y anotaciones aprobadas; no restaurar cadenas para lograr verde. |
| M03/M04 | Inmovilidad de producción frente al estado postraslado y libros R1 | Integridad de copias, procedencia y detección de cambios de la versión Python adoptada | Mantener métodos/PEI y controlar referencias actuales por versión, sin reemplazar hashes antiguos. |
| M05/M16, partes Python | Cadenas de hashes de etapas distintas, con dominios de cinco/cuatro módulos | Parámetros, datos, API, unidades y ciencia vigente | Conservar etapas/huecos; validar la versión actual por contratos propios. |
| M06–M11 | Fuentes y dependencias de entregas anteriores | CI, adaptadores, ecuaciones, integración, diagnósticos y API por modelo | Conservar métodos; inventario vigente por componente, sin extrapolar Tr6/Tr8 a Tr0/Tr4. |
| M12/M14 | AST exacto con documentación y renombre histórico | Alias, firmas, tipos, resultados y redondeo | Reutilizar 21 observaciones F; conservar fallo AST sin normalizar docstrings para hacerlo pasar. |
| M13 | Módulos completos y after de empaquetado ligado a libro anterior | Integridad de snapshots, API y construcción/instalación vigente | Conservar G1 ausente; diagnóstico técnico separado, sin fabricar arista en R1. |
| M15 | Identidad de script HPV18 trabajo/captura | Definición y validación del componente científico pendiente | Preservar delta ejecutable y revisar umbral; no reproducir un acceso MATLAB inválido por fidelidad. |
| M17/M18 | «Todo lo demás intacto» de intervenciones históricas, filtros y ocho expectativas | Ecuaciones/CI y detección de cambios no intencionales de la versión elegida | Preservar pilotos, exclusiones y operandos. Contratos actuales independientes sin revertir revisiones por hashes viejos. |

La integridad de un snapshot archivado sigue siendo exacta. La identidad de producción con una versión antigua no debe convertirse en una prohibición perpetua de evolucionar Python. Una nueva referencia actual aprobada no sustituye las anteriores ni demuestra ciencia por ser una checksum.

## 4. Organización propuesta de pruebas

**No se implementa esta organización**, no se modifica run_tests.py ni el descubrimiento. La suite general actual conserva sus fallos. Se propone presentar tres conjuntos distinguibles:

| Conjunto | Contenido y recursos existentes | Qué acredita / qué no |
|---|---|---|
| **Históricas** | Integridad de snapshots/manifiestos, B0, procedencia, 2A/2B, B1.1, PEI H/T y ejecución de originales | Estado de evidencia y versiones, diferencias y huecos. No decide ciencia ni funcionalidad actual. |
| **Vigentes** | API, alias, firmas, tipos, errores, imports desde src/hpv, CLI, empaquetado, configuración e integridad de referencias actuales; F21 y regresiones 49 dentro de su alcance | Comportamiento del Python realmente ejecutado y deriva frente a referencia declarada. Regresión no demuestra por sí sola corrección científica. |
| **Científicas** | Ecuaciones independientes, parámetros/unidades, CI, balances, conservación de totales, positividad, numerics/convergencia, incertidumbre y validación epidemiológica | Propiedades matemáticas, numéricas y adecuación al uso científico con límites expresos. Un invariante no sustituye validación epidemiológica. |

Una trayectoria puede servir a varios contratos mediante referencia sin repetir ejecución; integridad del CSV, coincidencia numérica y balance son proposiciones diferentes. No se implementa optimización de simulaciones.

Los informes deben separar pruebas del mecanismo, coincidencias/diferencias, bloqueos/no evaluados, F/S y ejecución original. No contar un bloqueado como aprobado ni afirmar que PEI ejecutó un método histórico. La política PEI 0/1/2 de B2.5 no se cambia para obtener 0 por cierre administrativo.

Comandos por conjunto o criterios para aceptar desarrollo vigente con pendientes históricos requieren aprobación explícita de alcance y presentación. Debe seguir siendo posible ejecutar todo y ver los resultados sin filtros silenciosos ni omisiones nuevas. Pasar un conjunto no permite anunciar «suite completa aprobada». Mantener resultados separados no elimina los 26 fallos ni altera su significado.

## 5. Tratamiento de los 28 E

**Concluye la búsqueda local documentada en CP2.** No se recomienda repetir barridos de los mismos fixtures, 136 versiones locales o ZIP. Cero de las 28 fuentes fue recuperada con su SHA esperado.

Solo se recomendará reabrir una búsqueda si aparece una **ubicación o fuente concreta nueva**, por ejemplo un respaldo identificado en otro equipo o una versión específica disponible en una ubicación no examinada, con acceso y responsable definidos. La posibilidad genérica de más copias no justifica prolongar la auditoría. Incorporar copias seguirá necesitando autorización y SHA exacto; no se restauran aproximaciones.

| E | Archivo relativo a src/hpv | Disposición histórica | Contrato Python posterior que puede requerir referencia independiente |
|---|---|---|---|
| E01 | `parameters/demography.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | Demografía: entradas, series y unidades. |
| E02 | `parameters/__init__.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | API/imports de parámetros. |
| E03 | `parameters/transmission.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | Transmisión y procedencia de datos. |
| E04 | `parameters/progression.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | Progresión y alias/CI. |
| E05 | `parameters/waning.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | Ajustes, matrices, calendarios y omega por versión. |
| E06 | `parameters/projections.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | Proyecciones y límites temporales. |
| E07 | `utils/vaccination.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | Cobertura/calendario y API completa. |
| E08 | `utils/numerics.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | Redondeo, empates y precisión. |
| E09 | `utils/colors.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | Colores, índices y errores. |
| E10 | `utils/plotting.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | Gráficas/exportaciones y efectos laterales. |
| E11 | `utils/__init__.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | Exportaciones de utilidades. |
| E12 | `utils/metrics.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | Métricas y significado científico. |
| E13 | `models/tr0/initial_conditions.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | CI Tr0 con orden/unidades propios. |
| E14 | `models/tr0/vaccination.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | Wrapper vacunación Tr0, no solo función R4. |
| E15 | `models/tr0/parameters.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | Adaptador Tr0 y selección temporal. |
| E16 | `models/tr0/equations.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | Ecuaciones Tr0 de la formulación elegida. |
| E17 | `models/tr0/simulation.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | Integración/RNG Tr0. |
| E18 | `models/tr0/diagnostics.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | R0 y diagnósticos independientes. |
| E19 | `models/tr0/plotting.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | Datos/unidades de figuras Tr0. |
| E20 | `models/tr0/main.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | CLI/controlador Tr0. |
| E21 | `models/tr4/__init__.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | API Tr4. |
| E22 | `models/tr4/parameters.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | Adaptador, beta y egresos Tr4. |
| E23 | `models/tr4/initial_conditions.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | CI Tr4. |
| E24 | `models/tr4/equations.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | Ecuaciones/modos Tr4. |
| E25 | `models/tr6/initial_conditions.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | CI Tr6, referencia actual acotada. |
| E26 | `models/tr6/equations.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | Ecuaciones/modos Tr6 y subrevisiones conocidas. |
| E27 | `models/tr6/__init__.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | API Tr6. |
| E28 | `parameters/initial_conditions.py` | E no recuperada; M3 del delta completo; búsqueda local concluida | Constructor central, alias y políticas de CI. |

Los hashes completos y candidatos individuales siguen en CP2/R1, sin reescritura. E01–E27 son `python/<ruta>/after_sha256`; E28 es el constructor central en `new_python`. E04 postraslado no es el before diferente de M17. Una referencia actual futura tendrá `historical_continuity_claim=false` y no cerrará el E. No se crean 28 raíces por el mero hecho de enumerar 28 huecos.

## 6. Disposición individual de los 26 identificadores

Leyenda no excluyente: **H** fallo histórico conservado; **V** contrato vigente cubierto independientemente en el alcance indicado; **E** evidencia no recuperada; **S** decisión científica pendiente. V parcial nunca significa que todo el método esté cubierto. «V pendiente» no cuenta como aprobado.

Los IDs se transcriben literalmente de B2.5/final/comparison.json. Todos conservan `resolved=false`: 24 figuraban literalmente en el log B2.5; dos estaban representados por expansiones de pilotos M03/M17. Los 26 enlaces originales permanecen, sin otro resultado de ejecución en esta entrega.

| Nº / identificador original exacto | Método/punto y causa | Disposición documental coexistente | Pendiente |
|---|---|---|---|
| 1. `test_demography.DemographyEquivalenceTests.test_reference_matches_current_matlab_files_when_available (file='main_BD_ParamRev2016_2040.m.txt')` | M01.a/W1; comentarios MATLAB | H; V limitada de integridad y CP1, sin validación matemática inferida | D-MAT01 aprobada documentalmente. Equivalencia M1 solo si la necesita un componente pendiente. |
| 2. `test_initial_conditions_reorganization.InitialConditionsReorganizationTests.test_all_associated_comments_preserved_verbatim` | M02.a; siete comentarios ausentes | H; anotación CP1 aprobada, no equivalente al multiconjunto; S calendario/normalización | No restaurar cadenas ni reformular contador para aprobarlo. |
| 3. `test_initial_conditions_reorganization.InitialConditionsReorganizationTests.test_all_model_files_unchanged` | M03.a; modelos frente a etapa anterior | H + E; V parcial Tr6/Tr8 y S, sin cobertura total; S revisiones | A3 no resuelve el método. Conservar piloto/22 comparaciones. |
| 4. `test_initial_conditions_reorganization.InitialConditionsReorganizationTests.test_historical_manifests_preserved_and_new_source_hashes` | M04.a/b/c; libro python/new_python | H + E; integridad B0/2A independiente disponible; S para C | Conservar 33 conflictos python y constructor central adicional, sin aprobar libro completo. |
| 5. `test_projections.ProjectionEquivalenceTests.test_earlier_module_hashes_and_matlab_references_remain_unchanged (module='demography.py')` | M05.e/G3 demography; E01 | H + E; V parcial de CI/fórmulas; S si se adoptan entradas científicas | Validación de demografía actual por dominio, sin reemplazar esperado. |
| 6. `test_projections.ProjectionEquivalenceTests.test_earlier_module_hashes_and_matlab_references_remain_unchanged (module='__init__.py')` | M05.e/G3 parameters init; E02 | H + E; API evaluable, sin fuente histórica completa | No inferir A de AST actual documental. |
| 7. `test_projections.ProjectionEquivalenceTests.test_earlier_module_hashes_and_matlab_references_remain_unchanged (module='transmission.py')` | M05.e/G3 transmission; E03 | H + E; V parcial datos/CI; S por pertinencia epidemiológica | Separar entradas actuales de recuperación del endpoint. |
| 8. `test_projections.ProjectionEquivalenceTests.test_earlier_module_hashes_and_matlab_references_remain_unchanged (module='progression.py')` | M05.e/G3 progression; E04 | H + E; V parcial alias/CI; S según formulación | No intercambiar etapa postraslado y before de M17. |
| 9. `test_projections.ProjectionEquivalenceTests.test_earlier_module_hashes_and_matlab_references_remain_unchanged (module='waning.py')` | M05.e/G3 waning; E05 | H + E + S; V/S parcial MAT/Decimal por versión | Conservar ajustes distintos; no igualar K almacenada/reajustada ni aprobar C. |
| 10. `test_projections.ProjectionEquivalenceTests.test_earlier_module_hashes_and_matlab_references_remain_unchanged` | M05.g/W1; MATLAB documental como nº1 | H; V limitada de integridad/CP1, no equivalencia matemática | Conservar guarda y origen propios; no ampliar excepción W1. |
| 11. `test_tr0.Tr0Tests.test_reference_and_existing_module_integrity` | M06.e/G y a–d; integridad Tr0 | H + E; V completa pendiente de inventario Tr0, evidencia previa parcial | No extender las 49 referencias a Tr0. |
| 12. `test_tr0_diagnostics.Tr0DiagnosticsTests.test_original_sources_and_existing_modules_unchanged` | M07.a/G y b–d; diagnósticos/dependencias | H + E; V/S parcial de fixtures, no validez universal de R0 | Contrato matemático y versión propios para R0; no sustituirlo por hash. |
| 13. `test_tr0_main.Tr0MainTests.test_all_previous_sources_and_packaging_unchanged` | M08.a/G y b–d; fuentes/empaquetado | H + E; V pendiente build/metadatos actuales | After pyproject perdido y contrato M08.b separado; diagnóstico técnico. |
| 14. `test_tr0_plotting.Tr0PlottingTests.test_all_previous_python_and_matlab_sources_unchanged` | M09.a/G y b–d; figuras/dependencias | H + E; V parcial de API/contenido, no fuente completa | Validar datos, unidades y exportaciones Python. |
| 15. `test_tr6.Tr6Tests.test_source_snapshot` | M10.b/G y a; Tr6 | H + E + S; V de regresiones/contratos Tr6/Tr8 en alcance | No certificar toda migración; revisar C3 y formulaciones. |
| 16. `test_tr8.Tr8Tests.test_source_snapshot` | M11.b/G y a; Tr8 | H + E + S; V reducción Tr6/Vm/regresiones en alcance | Conservar políticas CI y revisar calendario, sin equivalencia universal MATLAB. |
| 17. `test_utils.UtilitiesTests.test_coverage_exact_function_and_import_compatibility` | M12.b; AST con docstring | H; V: 20 contratos F M12 coincidentes —alias, 9 resultados, 9 tipos y firma— | AST original sigue discrepante; F no cubre módulo completo. |
| 18. `test_utils.UtilitiesTests.test_hash_lineage_sources_and_all_utility_files` | M13.a/G y b–d; módulos/pyproject | H + E; V parcial funciones, build pendiente | G1 false y G2/G3 bloqueadas se conservan; no crear E29 o registro retrospectivo. |
| 19. `test_utils.UtilitiesTests.test_rounding_original_function_and_alias` | M14.b; AST redondeo | H; V: alias real M14.a independiente coincidente; numerics aparte | No excluir docstring ni inferir recuperación E08. |
| 20. `test_waning.WaningEquivalenceTests.test_current_matlab_sources_match_snapshots_when_available (file='CaidaDeAnticuerpos.m')` | M15.a; cambio ejecutable HPV18 | H + S; H de captura y anotación CP1, sin ejecución de trabajo certificada | Asesor sobre umbral; verificación aislada si necesaria, no copiar error MATLAB. |
| 21. `test_waning.WaningEquivalenceTests.test_snapshot_integrity_and_earlier_modules_unchanged (module='demography.py')` | M16.g/G3 demography; E01 compartido | H + E; V parcial; S si se adopta ciencia/entradas | Conservar origen waning y dominio de cuatro módulos, no fusionar con nº5. |
| 22. `test_waning.WaningEquivalenceTests.test_snapshot_integrity_and_earlier_modules_unchanged (module='__init__.py')` | M16.g/G3 parameters init; E02 | H + E; API actual no recupera contenido | Conservar ambos IDs y etapas. |
| 23. `test_waning.WaningEquivalenceTests.test_snapshot_integrity_and_earlier_modules_unchanged (module='transmission.py')` | M16.g/G3 transmission; E03 | H + E; V parcial; S en entradas epidemiológicas | Conservar origen waning, sin sustitución por otro hash. |
| 24. `test_waning.WaningEquivalenceTests.test_snapshot_integrity_and_earlier_modules_unchanged (module='progression.py')` | M16.g/G3 progression; E04 | H + E; V parcial alias/CI; S según formulación | No confundir con audit_before de M17. |
| 25. `test_waning_recalculation.WaningRecalculationTests.test_other_production_modules_are_unchanged` | M17.a; otra etapa, 27 diferencias | H + E contextual en varias fuentes; V parcial; S por subdelta | Conservar piloto, 38 comparaciones y siete exclusiones. Before 0c2398… distinto de E04. |
| 26. `test_waning_scientific_corrections.WaningScientificCorrectionsTests.test_epidemiological_equations_and_initial_conditions_unchanged` | M18.a; CI Tr0 primero y otras siete expectativas | H + E + S; V parcial R6/contratos actuales, no ocho fuentes recuperadas | Validar por modelo; no actualizar CI o ecuaciones para satisfacer hashes. |

H permanece en las 26 filas; E/V/S no son categorías disjuntas ni 26 defectos científicos. El archivo/manifiesto/etapa/esperado de cada punto y sus guardas se conservan en B1.1/2D.2B/PEI. No se declara resuelto un método por cobertura parcial o por aprobar una aclaración.

## 7. Revisión de CP3–CP7

| Bloque | Recomendación para cierre histórico | Trabajo que conserva pertinencia | Condición |
|---|---|---|---|
| **CP3: reformulación de tests documentales** | No necesaria para cerrar investigación; proponer cierre documental de la actividad de cambiar originales | Reutilizar F21, B0 y notas aprobadas; controles actuales adicionales solo para un contrato útil | No excluir docstrings ni modificar originales para obtener verde. Nuevas pruebas requieren autorización. |
| **CP4: comentarios de producción** | Opcional, prescindible para cierre; CP1 conserva la información | Trasladar etiquetas/claridad a mantenimiento Python posterior | Edición de fuentes y gestión de deriva requieren autorización separada; no resolver calendarios mediante comentarios. |
| **CP5: C científicos y HPV18** | No cerrable científicamente por administración | Trasladar C1–C3, umbrales/HPV18 y supuestos a expedientes por componente | Revisión con asesor y autorización específica; MATLAB solo cuando sea necesario para formulación pendiente equivalente. |
| **CP6: raíces independientes para E** | No crear 28 referencias automáticamente ni simular continuidad | Adoptar por componente los contratos actuales que falten, reutilizando evidencia válida | Versión/alcance aprobados y ciencia cuando corresponda; E permanece aun con referencia nueva. |
| **CP7: reorganizar 18 métodos** | No es obligatorio transformarlos para cerrar auditoría; proponer cierre documental de esa expectativa | Presentación separada y mapa histórico→contratos actuales, sin borrar métodos/resultados | Aprobación de ejecución/reporting antes de implementar; no filtros ocultos ni cambio de run_tests.py en esta etapa. |

«Cerrar» aquí se refiere a una actividad del plan o expediente, **no al resultado aprobado/fallido de una prueba**. Ninguno de estos bloques se implementa ahora.

## 8. Criterios para finalizar la migración por componente

Cada expediente debe fijar modelo, componente, versión científica, entradas/salidas, unidades, estados, ecuaciones, calendario y alcance poblacional. Debe separar tres ejes:

1. **Equivalencia de implementación:** Python realiza la formulación declarada. Cuando se afirme equivalencia MATLAB, identificar versión y alinear datos/método/CI/tolerancias. Si MATLAB no es un oráculo adecuado, usar especificación matemática y evidencia independiente, explicando por qué. No ajustar tolerancias para ocultar discrepancias.
2. **Modificaciones posteriores:** identificar M2 respecto de la etapa migrada y validar contratos revisados en Python. Lo desconocido continúa M3; no exigir igualdad con MATLAB de otra formulación.
3. **Validación científica:** justificar hipótesis, parámetros, datos, unidades, incertidumbre y uso epidemiológico. Equivalencia de código o corrección matemática no equivale a validación epidemiológica.

Estados propuestos combinables: pendiente de implementación; implementado sin equivalencia demostrada; equivalencia demostrada en alcance; versión Python revisada validada en alcance; validación científica pendiente/aprobada para uso declarado. No son etiquetas nuevas asignadas a modelos en esta entrega.

| Modelo/componente | Criterio de implementación/migración | Validación Python y límites |
|---|---|---|
| **Tr0: CI/parámetros** | Orden Sf,Vf,If,Rf,Cf,Sm,Vm,Im,Rm; escala por sexo; parámetros de referencia 2022 frente a CI centrales; selección explícita | Casos alternativos, unidades, conteos y datos ausentes. No forzar lesiones o vacunación CI de Tr4/6/8. E13/E15/E28 no recuperados. |
| **Tr0: ecuaciones e integración** | Transferencias y fórmulas independientes; especificar determinista/Euler–Maruyama, ruido, duración, paso y orden RNG | Soluciones analíticas/alta precisión, refinamiento y convergencia apropiada, semillas/incrementos y no efectos globales. Repetir ruido no valida distribución ni toda ciencia. |
| **Tr0: R0, diagnósticos, figuras/CLI** | Definición matemática de R0 y acumulados, unidades y correspondencia de resultados | Referencia independiente de diagnósticos y contratos de exportación/API. Figuras correctas no certifican R0 ni pertinencia epidemiológica. |
| **Tr4: CI/adaptador/ecuaciones** | Ocho estados, lesión/CC, egresos directos, beta y entradas anuales; separar original y revisiones | Contratos propios, fronteras, casos degenerados y datos. No heredar validación solo por parecerse a Tr6/Tr8. |
| **Tr4: modos/integración** | Fórmulas de ingresos/egresos por modo, parámetros de subpasos y discontinuidades | Balances, totales no unitarios, positividad en rango aprobado, refinamiento/error. No renormalización silenciosa. |
| **Tr6: CI/adaptador/ecuaciones** | Ocho estados, omega, egreso CC/muC, progresión/regresión y selección grupo/matriz | Contratos S y referencias actuales acotadas; revisar C3 y supuestos. E25–E27 no recuperados por pasar regresiones. |
| **Tr6: tres modos/integración** | `original` conserva ecuaciones; `constant_population` y `constant_population_differentiated` usan sus egresos/compensaciones documentadas; RK4 usa estado actual | Pasos 0.1/0.05/0.025 y escenarios de línea base no cubren todo grupo/umbral/beta/horizonte. Verificar errores, no solo igualdad con implementación congelada. |
| **Tr8: CI/Vm/vacunación** | Nueve estados; Vm incluido en Nm y ecuación completa: vacunación, infección, waning, egreso; políticas CI existentes | Reducción a Tr6 con k_m=0, Vm(0)=0 y parámetros equivalentes en tres modos. Caso activo: flujos/calendario explícitos, sin elegir científicamente 2024/2025. |
| **Tr8: modos/integración** | Balance por sexo con Vm y totales efectivos; original no exige constancia | Positividad/finitud/convergencia y referencias por casos. Conservar N(0) no impone N(0)=1. No certificar todas las políticas por un caso con Vm inicial cero. |
| **Compartidos** | Datos/procedencia; K mensual vs omega anual; matrices/calendarios; API y configuración | MAT/Decimal/álgebra según versión, fuentes epidemiológicas y cobertura por función/módulo. F21 no cubre módulos completos. Empaquetado requiere pruebas técnicas propias. |

### Puerta para declarar un componente migrado

Debe existir una decisión identificable con especificación, versiones, casos, criterios de aceptación, evidencia independiente, resultados y límites. Debe indicar qué comprobaciones de migración dejan de ser necesarias para desarrollo posterior. El usuario aprueba el alcance técnico y se incorpora revisión con asesor para decisiones científicas pertinentes. CP1 documental no satisface por sí sola esa puerta.

Si falta continuidad antigua pero se demuestra una formulación explícita en Python, puede declararse **versión Python validada con continuidad histórica no reconstruida**, sin llamarla equivalencia MATLAB recuperada. Para un componente pendiente de la misma formulación, una comparación MATLAB necesaria se programa acotadamente con autorización; no se convierte en dependencia perpetua.

Las **49 regresiones Tr6/Tr8** certifican reproducción de esa matriz de escenarios respecto de su línea base en el entorno certificado. No acreditan toda la migración, ciencia clínica/epidemiológica, Tr0/Tr4/R0, otros grupos/umbrales, cualquier horizonte ni algoritmos estocásticos. La integridad del ZIP tampoco prueba que el código vigente fue ejecutado; las regresiones actuales deben usar src/hpv, no las fuentes congeladas.

## 9. Asuntos pendientes: asesor y verificaciones técnicas

| Asunto | Revisión científica con asesor | Prueba técnica independiente pertinente, si se autoriza |
|---|---|---|
| **C1: data/provenance.py** | Confirmar descripciones de procedencia/selección de versión científica; el par completo no está formalmente aprobado | Coherencia de campos, referencias, serialización y versiones. No decide ciencia por sí sola. |
| **C2: data/recalculate.py** | Fuente K ajustada/histórica, interpretación de curva/ajuste/umbral | Curvas/ajustes contra referencias independientes de misma versión; unidades, meses, origen y cruces. |
| **C3: tr6/parameters.py** | Justificación de J_d/muC, beta/calendario y alcance de deltas | Conteo de términos una vez, balances, unidades y adaptación anual; no cambiar fórmula para igualar hash. |
| **MATLAB HPV18** | Umbral/representación y versión que corresponde al estudio | Ejecución aislada o verificación independiente cuando sea necesaria para componente equivalente pendiente; autorización y destino nuevo, sin sobrescribir snapshot. |
| **Calendario masculino 2024/2025** | Diferenciar nota histórica, escenario programado y calendario epidemiológico del estudio | Verificar tasas antes/después de fecha configurada. El test no decide el año científico. |
| **Normalización y CI** | Escala por sexo, población de referencia y adecuación de políticas/entradas | Orden, sumas, no negatividad, conteos, totales no unitarios y políticas sin recortes. Etiquetas discordantes no cambian valores. |
| **Prevalencias y bibliografía** | Verificar R520/R521/R522/R523 y demás fuentes, representatividad HPV16/15–49, incertidumbre y pertinencia | Procedencia, unidades y transformaciones; distinguir tasa/probabilidad. No acredita la validez de una publicación. |
| **pyproject.toml/G1** | No requiere asesor científico para diagnosticar instalación; consultar si la futura corrección afecta cálculos/interpretación | Build/instalación/extras/metadatos en entorno aislado. After perdido y G1 ausente siguen históricos; no deducir TOML antiguo de METADATA. |

El diagnóstico CP2 de pyproject separa: before exacto disponible, after esperado no recuperado, G1 inexistente y metadata local sin extra `reconstruction` que sí declara el TOML actual. Es un hallazgo técnico, **no fallo operativo confirmado ni descartado**. No se reinstala ni construye nada aquí.

Se conservan todos los pendientes científicos expresamente; trasladarlos a validación Python no los cierra ni exige continuar la búsqueda local E.

## 10. Plan posterior breve y controlado

| Paso propuesto | Riesgo / alcance | Verificación y aceptación | Autorización |
|---|---|---|---|
| **T1: cierre histórico con reservas** | Documento suplementario; bajo riesgo si distingue cierre de actividad y de resultados | CP2 concluido, CP1 aprobado, 28 E y 26 IDs pendientes, A/C/E conservados, tareas científicas/técnicas transferidas | Usuario para emitir cierre formal; este plan no lo declara ya aprobado. |
| **T2: inventario por componente** | Confundir evidencia parcial con cobertura completa | Mapa formulación/versión/contrato/caso/referencia, M1/M2/M3 y ciencia separadas. Reutilizar H/F/S/49 existentes y enumerar huecos | Usuario para artefactos o pruebas nuevas; asesor donde se adopta ciencia. |
| **T3: empaquetado vigente** | Generar artefactos o cambiar entorno accidentalmente | Diagnóstico en entorno aislado, metadatos/extras/build medidos, instalación vigente preservada; no convertir resultado actual en after perdido | Autorización técnica previa; propuesta de corrección posterior a evidencia. |
| **T4: presentación de tres conjuntos** | Ocultar fallos mediante discovery/filtros o conteos | Métodos/expectativas intactos, ejecución completa accesible, reporte agregado honesto, 26/55/609 presentes y bloqueados no aprobados | Usuario aprueba comandos, configuración y reglas antes de implementar. |
| **T5: cierre por componente y desarrollo Python** | Adoptar formulación o datos sin revisión | Puerta de sección 8; M1 justificados, M2 validados, M3 declarados; comparaciones MATLAB solo necesarias | Usuario y asesor según tema; ejecución, referencias o ciencia requieren alcance autorizado. |

No se propone repetir búsquedas locales, transformar los 18 métodos a subTest ni optimizar simulaciones como requisito de cierre. Una propiedad vigente puede validarse sin recuperar un hash perdido, manteniendo la limitación histórica.

Cada ejecución futura deberá registrar resultados reales, no reutilizar los conteos B2.5 como si fueran nuevos. Para cambios solo documentales basta revisión y preservación de bytes; para técnica/ciencia deben fijarse negativos, criterios numéricos y regresiones apropiados antes de generar referencias. No ampliar tolerancias para aprobar ni imponer una suite global verde como sustituto de evidencia.

Reversión futura: conservar decisiones, bytes previos de archivos autorizados y hashes; revocación suplementaria en vez de reescribir el expediente. No borrar B2, C0, CP1/CP2 ni revertir ciencia solo para satisfacer un esperado de otra formulación.

## 11. Integridad y límite de esta entrega

Solo se leyeron documentos/JSON y archivos para verificar preservación; no se ejecutaron suites, simulaciones, evaluadores PEI o MATLAB, ni se importaron modelos o construyeron paquetes.

Se conservó en memoria un inventario SHA-256 de **1 373 archivos anteriores** bajo src, tests, docs, examples, results y archivos de la raíz, excluyendo .venv y bytecode. La comparación antes/después confirmó **cero modificaciones y cero eliminaciones**; única adición: `docs/historical_audit_transition_2026-11-05/informe.md`. Incluye B2.1–B2.5, C0, CP1 y su aprobación, CP2, producción, pruebas, manifiestos, snapshots y línea base. Se comprobó además la presencia literal de los 26 IDs originales, las 28 filas E y la existencia de todos los enlaces locales del informe. No se creó un manifiesto auxiliar. Esta incorporación del resultado y la precisión de los nombres de modos solo editan el informe nuevo. El alcance es delimitado, no una auditoría universal del disco.

La dirección del usuario queda registrada. El cierre formal y cualquier reorganización ejecutable siguen pendientes de autorización. Esta entrega termina antes de implementar CP3–CP7 o cualquier corrección, sin alterar los 18 métodos, sus 26 IDs, A=3/C=3/E=28 ni los contratos científicos.

