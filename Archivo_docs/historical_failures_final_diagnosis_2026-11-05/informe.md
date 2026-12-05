# Diagnóstico final de los fallos históricos y su relación con el Python actual

Fecha: **05/11/2026**, America/Hermosillo. Revisión exclusivamente diagnóstica de evidencia archivada. Único archivo creado: este informe. No se ejecutan pruebas, simulaciones, evaluadores ni MATLAB, y no se modifica ningún resultado.

## 1. Alcance corregido y respuesta principal

Se toma como antecedente del proyecto que **la auditoría de migración MATLAB–Python ya fue realizada y aceptada**, según la aclaración expresa del usuario. Esta revisión no la reabre, no evalúa otra vez su aceptación y no propone revalidar toda la migración. Las formulaciones anteriores de documentos de transición se conservan como registros fechados; no se utilizan para ampliar esta actividad más allá del diagnóstico autorizado.

**Los 26 fallos conocidos no aportan, por sí mismos, evidencia de un defecto funcional actual en las ecuaciones, simulaciones, diagnósticos o presentación de Tr0.** Sus condiciones fallidas son identidad de archivos, comentarios o AST que incluyen documentación. En B2.5 existen pruebas de funcionamiento Tr0 aprobadas, separadas de estos métodos de integridad.

Esta conclusión no afirma que todos los deltas estén explicados o sean inofensivos: **28 contenidos históricos siguen sin recuperarse**, y algunos métodos recorren cambios científicos/documentales de distintas etapas. No es posible certificar todo el delta de un archivo perdido. Deben conservarse esas reservas sin convertirlas automáticamente en un error actual ni exigir revertir producción.

Hay un asunto técnico vigente separado: **desalineación entre pyproject.toml y los metadatos instalados respecto del extra reconstruction**, documentada en CP2. Merece atención técnica acotada cuando se autorice; no demuestra un defecto matemático de Tr0 y no fue la condición inicial de sus cuatro fallos originales. G1 ausente es un hueco de trazabilidad, no una instalación fallida demostrada.

## 2. Fuentes y método de revisión

Se consultaron únicamente resultados, mensajes y fuentes de aserciones ya archivados:

- [B2.5: informe](../test_separation_2D2C_B2_5_2026-11-04/informe.md), [resultados finales con passed_ids](../test_separation_2D2C_B2_5_2026-11-04/final/results.json), [26 IDs y mensajes originales](../test_separation_2D2C_B2_5_2026-11-04/final/comparison.json), [observaciones independientes PEI](../test_separation_2D2C_B2_5_2026-11-04/final/pei_diagnostic.json).
- [B1.1: cuerpos originales y puntos archivados](../test_separation_2D2C_B1_1_2026-11-04/mapping_diagnostics.json) y [matriz 2D.2B](../test_separation_2D2B_2026-11-03/informe.md).
- [C0](../historical_correction_plan_2026-11-04/informe.md), [CP1](../historical_correction_CP1_2026-11-04/informe.md), [aprobación documental CP1](../historical_correction_CP1_approval_2026-11-05/informe.md), [CP2](../historical_correction_CP2_investigation_2026-11-05/informe.md), [cierre T1](../historical_audit_closure_T1_2026-11-05/informe.md).

Para cada ID se separa: proposición original, condición que falló, dependencia histórica MATLAB/Python, cobertura funcional observada, documentación del cambio y disposición. No se leyó ni ejecutó código MATLAB para compararlo de nuevo con Python. No se repitió recuperación, AST, validación numérica o prueba alguna. Los hashes de mensajes se transcriben como evidencia histórica, no se vuelven a usar como una prueba de funcionalidad.

La referencia de ejecución es **B2.5 final**: 596 métodos, 578 aprobados, 18 métodos históricos fallidos, 72 registros brutos, cero errores y omisiones. Los 26 identificadores se conservaron: 24 literalmente y dos mediante las expansiones ya autorizadas M03/M17. No se generan resultados de ejecución posteriores.

## 3. Qué demuestran las pruebas originales, y qué no

La revisión de los 18 cuerpos originales archivados muestra:

- **M01/M15:** comparan hashes de archivos MATLAB de trabajo con capturas anteriores; no ejecutan ecuaciones ni comparan trayectorias MATLAB–Python.
- **M02:** exige inclusión literal de un multiconjunto de comentarios.
- **M03/M04/M17/M18:** comparan hashes de Python contra etapas específicas; M04 también protege manifiestos antiguos y su nuevo constructor central.
- **M05/M06/M07/M08/M09/M10/M11/M13/M16:** combinan integridad de referencias, hashes Python, aristas registradas y, según el método, fuentes MATLAB de trabajo. Un primer hash Python puede impedir alcanzar el resto.
- **M12/M14:** contienen alias y/o comportamiento funcional, pero su condición fallida es el AST con docstring, no un resultado numérico distinto. M12 falla antes de alcanzar sus nueve resultados, nueve tipos y firma; esas proposiciones se evaluaron independientemente en B2.4/B2.5.

Por tanto, **ninguno de estos 26 mensajes corresponde a una comparación numérica fallida MATLAB–Python**. Esto identifica el tipo de fallo observado; no declara legítima toda diferencia ejecutable que pueda existir tras un hash distinto.

Los helpers G1–G3 no prueban funcionamiento: verifican que haya registro, que el argumento histórico esté declarado y que el hash actual coincida con el endpoint registrado. Un G3 fallido dice «cambió después del endpoint», no «la ecuación está mal». Una arista que falta no debe fabricarse para hacer pasar una aserción.

## 4. Evidencia existente de funcionamiento actual, sin repetirla

Las claves siguientes resumen resultados archivados usados en la tabla de los 26 IDs. «Actual» se refiere a la implementación evaluada en B2.5 y al alcance allí definido; este informe no simula una nueva ejecución. Las etapas documentales posteriores registran preservación de producción.

| Clave | Evidencia aprobada en B2.5 | Qué permite afirmar / límite |
|---|---|---|
| **F0** | 15 métodos de `test_tr0.Tr0Tests` aprobados, aparte del método de integridad fallido | Derivadas, CI, parámetros, escenarios, propagación de entradas y simulación determinista/estocástica en casos documentados funcionan conforme a sus referencias. No recupera contenido histórico completo. |
| **FD** | 14 métodos de `test_tr0_diagnostics.Tr0DiagnosticsTests` aprobados | R0/DFE, flujos de cáncer, muertes, cuadratura, estadísticas y entradas en el alcance probado. No atribuir fallo de R0 a un hash. Hay además tres métodos GeneralMetrics aprobados, contados separadamente. |
| **FM** | 10 métodos de `test_tr0_main.Tr0MainTests` aprobados | Controlador, CLI, escenarios, repetición con semilla/incrementos, exportaciones y rechazos en ese entorno. No certifica build/instalación limpia ni extras actualizados. |
| **FP** | 16 métodos de `test_tr0_plotting.Tr0PlottingTests` aprobados | Datos de figuras, escalas, escenarios, exportaciones y ausencia de recomputación/efectos laterales según pruebas. No es identidad de fuentes. |
| **FCI** | Pruebas de reorganización aprobadas: alias únicos, conteos/anchura de cohorte, propagación, regresión no afectada e integridad de referencia | Coherencia de CI/interfaz en sus casos; no acredita todo el delta E13/E28. |
| **FDEM/PROJ** | Pruebas de parámetros femeninos/masculinos, entradas, presentación; valores y proyecciones/Decimal aprobadas | Valores y contratos de esos casos coherentes; no reconstruye endpoints postraslado ni prueba pertinencia epidemiológica universal. |
| **FW** | Pruebas de ajuste, protección, curvas, calendarios, matrices corregidas y referencias MAT/Decimal por versión aprobadas | Operaciones Python de anticuerpos verificadas en el alcance archivado; no certifica el script MATLAB HPV18 posterior ni la aprobación científica de la etapa. |
| **FU** | 21 contratos F independientes M12/M14 coincidentes; además pruebas de errores de cobertura, redondeo/empates, formas/tipos y no mutación aprobadas | Alias real, 9 resultados, 9 tipos y firma de cobertura; alias de redondeo. La función no acredita el módulo entero. |
| **F68** | 49 regresiones Tr6/Tr8 exactas y contratos científicos focalizados aprobados | Tres modos/casos documentados, equivalencia reducida y Vm en su alcance. No se usan para validar Tr0 ni toda la migración. |
| **H/T** | Recolector 2A, evidencia B0 y evaluación PEI de las expectativas | Distingue integridad de snapshots, fuente actual, discrepancia y bloqueo. Aprobar el mecanismo no equivale a aprobar cada discrepancia. |

Los **55 métodos** F0+FD+FM+FP aprobados son evidencia directa sobre áreas Tr0, distinta de las cuatro aserciones históricas de integridad. Los tres GeneralMetrics son adicionales, no parte de esos 55.

Ejemplos de IDs aprobados consultados, sin ejecutarlos de nuevo:

- **F0:** `test_tr0.Tr0Tests.test_all_nine_derivatives_against_source_decimal_nonzero_vaccinated`.
- **F0:** `test_tr0.Tr0Tests.test_initial_conditions_all_matlab_fields_and_order`.
- **F0:** `test_tr0.Tr0Tests.test_deterministic_all_cases_both_modes_full_decimal_reference`.
- **F0:** `test_tr0.Tr0Tests.test_stochastic_explicit_increments_full_decimal_reference`.
- **FD:** `test_tr0_diagnostics.Tr0DiagnosticsTests.test_dfe_and_r0_all_scenarios_and_beta_modes_source_decimal`.
- **FD:** `test_tr0_diagnostics.Tr0DiagnosticsTests.test_death_quadrature_independent_if_and_sign_preserved`.
- **FD:** `test_tr0_diagnostics.Tr0DiagnosticsTests.test_r0_and_deaths_against_saved_matlab`.
- **FM:** `test_tr0_main.Tr0MainTests.test_controller_matches_existing_pipeline_and_reference_parameters`.
- **FM:** `test_tr0_main.Tr0MainTests.test_cli_ensemble_graphs_replay_and_rejection`.
- **FM:** `test_tr0_main.Tr0MainTests.test_same_seed_and_archive_replay_are_bitwise_reproducible`.
- **FP:** `test_tr0_plotting.Tr0PlottingTests.test_main_infected_are_levels_per_100k_not_incidence`.
- **FP:** `test_tr0_plotting.Tr0PlottingTests.test_all_figure_types_export_png_pdf_svg`.
- **FP:** `test_tr0_plotting.Tr0PlottingTests.test_plotting_no_recomputation_mutation_io_rng_or_global_style_changes`.

Los nombres que mencionan referencias MATLAB o Decimal identifican pruebas ya ejecutadas; **no son una propuesta de repetir la auditoría aceptada**. Tampoco se abre una nueva revisión matemática de R0 por el nombre de un test que conserva una convención original.

## 5. Diagnóstico individual de los 26 identificadores

Los IDs se transcriben literalmente de B2.5. «MATLAB» distingue presencia en el método y causa efectiva; «Python histórico» distingue hashes, AST y texto. **En ninguna fila hay un defecto funcional actual demostrado por la condición de fallo**, pero algunas conservan incertidumbre por falta de fuente o decisiones científicas.

Disposiciones: **HD**, diferencia histórica documentada que puede conservarse sin editar producción; **HR**, comparación histórica con reserva de evidencia insuficiente; **T**, asunto técnico vigente adicional; **S**, asunto científico/documental aún abierto que no es un bug demostrado. Todas conservan el identificador pendiente y el resultado original. HD no significa prueba resuelta.

| Nº / identificador original | Qué comprueba y condición conocida del fallo | Relación MATLAB | Relación Python histórico | Funcionamiento actual / evidencia de defecto | Cambio documentado y disposición |
|---|---|---|---|---|---|
| 1. `test_demography.DemographyEquivalenceTests.test_reference_matches_current_matlab_files_when_available (file='main_BD_ParamRev2016_2040.m.txt')` | M01.a/W1: identidad del script demográfico de trabajo con captura; hash 721f50… frente a 9fbf82…. | **Sí, MATLAB contra captura MATLAB**; no comparación numérica con Python. | No es un hash de producción Python. | FDEM/PROJ aprobadas. **No** defecto funcional Python demostrado. | CP1 D-MAT01 demuestra cuatro deltas de comentarios y aprobación documental. **HD**: conservar; no corregir cálculo ni volver a comparar. |
| 2. `test_initial_conditions_reorganization.InitialConditionsReorganizationTests.test_all_associated_comments_preserved_verbatim` | M02.a: old−new de comentarios debe estar vacío; faltan siete literales. | No; las frases citan datos históricos, no ejecutan MATLAB. | **Sí: texto COMMENT** de tres before frente a parámetros/CI actuales. | FCI aprobada; pérdida literal no demuestra cambio numérico. | CP1 D-C01–07 preservadas/aprobadas documentalmente. **HD**, con **S** sobre significado de calendario/normalización. No restaurar comentarios para aprobar. |
| 3. `test_initial_conditions_reorganization.InitialConditionsReorganizationTests.test_all_model_files_unchanged` | M03.a: hashes de todos los modelos frente a etapa R1; primer fallo original tr0/init e82c69… frente a 27a5fd…. Piloto: 21 diferencias/22 comparaciones. | No en este método. | **Sí: hashes de modelos completos**. | A3 sin código ejecutable en ambas versiones; F0/FD/FM/FP y F68 apoyan funcionamiento acotado. No defecto demostrado; resto del delta no íntegramente conocido. | A3 documental probado; C/E y otras etapas mezcladas en el bucle. **HD para A3; HR para método completo**. No llamar error Tr0 a un docstring ni aprobar los demás archivos. |
| 4. `test_initial_conditions_reorganization.InitialConditionsReorganizationTests.test_historical_manifests_preserved_and_new_source_hashes` | M04.a–c: manifiestos intactos, endpoints python y new_python; falla demography e96b76… frente a 837381…. | Manifiestos/capturas pueden incluir MATLAB; **no causa numérica MATLAB**. | **Sí: libro R1**; 33 conflictos python y constructor central adicional. | H/T y FCI/FDEM/PROJ aprobadas; no demuestran continuidad completa ni defecto funcional. | A/C y revisiones parciales documentadas; E28 y otros endpoints no recuperados. **HR**; conservar libro/estados, sin cambiar producción. |
| 5. `test_projections.ProjectionEquivalenceTests.test_earlier_module_hashes_and_matlab_references_remain_unchanged (module='demography.py')` | M05.e/G3 [demography]: cadena de etapas y endpoint postraslado; e96b76… != 837381…. | El método tiene bloque MATLAB posterior, **no causa de este ID**. | **Sí, E01** de demography. | FDEM/PROJ y FCI aprobadas. No evidencia de error funcional en este mensaje. | Traslado y resultados parciales documentados; todo el delta E01 no conocido. **HR**; no revertir demografía ni asumir edición solo textual. |
| 6. `test_projections.ProjectionEquivalenceTests.test_earlier_module_hashes_and_matlab_references_remain_unchanged (module='__init__.py')` | M05.e/G3 [parameters init]: endpoint ecbd28… != 76fdfa…. | Bloque MATLAB en método; no causa de esta subprueba. | **Sí, E02** de parameters/init, no init de Tr0. | Actual documental; no prueba qué contenía la versión perdida. No defecto ejecutable demostrado. | Contenido esperado no recuperado: **evidencia insuficiente** para A. **HR** sin cambios de código; no confundir con A3. |
| 7. `test_projections.ProjectionEquivalenceTests.test_earlier_module_hashes_and_matlab_references_remain_unchanged (module='transmission.py')` | M05.e/G3 [transmission]: endpoint 4feb69… != 5dd8b9…. | Bloque MATLAB posterior, no causa de este ID. | **Sí, E03** postraslado. | FDEM/PROJ, FCI y propagación Tr0 aprobadas; ningún fallo numérico aquí. | Traslado documentado parcialmente; delta exacto desconocido. **HR**, sin revertir transmisión. |
| 8. `test_projections.ProjectionEquivalenceTests.test_earlier_module_hashes_and_matlab_references_remain_unchanged (module='progression.py')` | M05.e/G3 [progression]: endpoint 1aa333… != c1654e…. | Bloque MATLAB posterior, no causa de este ID. | **Sí, E04**, diferente del before de M17. | Alias/FCI y casos Tr0 aprobados; no prueba error de progresión. | Reorganización/alias documentados, archivo exacto ausente. **HR**; no intercambiar etapas. |
| 9. `test_projections.ProjectionEquivalenceTests.test_earlier_module_hashes_and_matlab_references_remain_unchanged (module='waning.py')` | M05.e/G3 [waning]: c80227… != 135f02…. | El método incluye MATLAB después; **este fallo es Python**. | **Sí, E05** de una etapa de parámetros. | FW aprobada por versiones. No defecto de ajuste demostrado por SHA. | Cambios month61, C16, matrices y K conocidos en etapas; delta íntegro E05 no recuperado. **HR + S**; no restaurar ajuste antiguo ni dar C por aprobado. |
| 10. `test_projections.ProjectionEquivalenceTests.test_earlier_module_hashes_and_matlab_references_remain_unchanged` | M05.g/W1: hash MATLAB 721f50… != 9fbf82… tras los módulos. | **Sí: trabajo MATLAB vs snapshot**, mismo par que nº1. | No en la condición efectiva; los otros cinco fallos son filas distintas. | FDEM/PROJ aprobadas; no fallo funcional Python. | D-MAT01 documentado. **HD**; conservar ID y guarda propios, sin extender W1. |
| 11. `test_tr0.Tr0Tests.test_reference_and_existing_module_integrity` | M06.e/G: integridad de referencias y dependencias Tr0; se detiene en demography e96b76… != 837381…. | Sí en otras aserciones del método; **no causa del fallo**. | **Sí, dependencia E01**; no derivada ni trayectoria Tr0. | **F0: 15 métodos aprobados**. No evidencia de defecto actual Tr0 en este fallo. | Cadenas incompletas y cambios documentados parcialmente. **HR** de integridad; no corregir ecuaciones Tr0. |
| 12. `test_tr0_diagnostics.Tr0DiagnosticsTests.test_original_sources_and_existing_modules_unchanged` | M07.a/G: fuentes anteriores/nuevas y referencias de diagnostics; primer fallo en demography. | Sí en bloque posterior; no causa conocida. | **Sí, dependencia central** y versiones de otros módulos. | **FD: 14 métodos aprobados**, R0/muertes/estadísticas en alcance. No error de R0 demostrado. | Cambio central parcial y E; método no certifica todo su bucle. **HR**. No abrir nueva auditoría de R0 por este hash. |
| 13. `test_tr0_main.Tr0MainTests.test_all_previous_sources_and_packaging_unchanged` | M08.a/G: fuentes, empaquetado, MATLAB y nuevos módulos; primer fallo original en demography. | Bloque MATLAB posterior; no causa del ID original. | **Sí**, fuentes anteriores; además M08.b usa hash pyproject de otra etapa. | **FM: 10 aprobados**, CLI/controlador/exportaciones. No fallo de ejecución Tr0. Build/instalación limpia no acreditados por FM. | **HR** del fallo inicial. **T adicional**: CP2 detecta metadatos desalineados; atender técnicamente de forma acotada, no reconstruir libro ni revertir Tr0. |
| 14. `test_tr0_plotting.Tr0PlottingTests.test_all_previous_python_and_matlab_sources_unchanged` | M09.a/G: fuentes plotting/dependencias y MATLAB; primer fallo en demography. | Sí en otras aserciones; no causa del ID. | **Sí**, hashes de dependencias/entregas. | **FP: 16 aprobados**, datos, escalas y exportación. No evidencia de figura incorrecta por este fallo. | Fuentes E y etapas conocidas parcialmente. **HR** de integridad; no cambiar figuras o datos para recuperar hash. |
| 15. `test_tr6.Tr6Tests.test_source_snapshot` | M10.b/G: snapshot Tr6 y dependencias; fallo original en demography. | Sí, hashes trabajo/captura al inicio; no causa del fallo reportado. | **Sí**, dependencia central y revisiones Tr6. | F68/S y pruebas focalizadas aprobadas. No defecto de trayectoria demostrado; no se usan para certificar Tr0. | C3 y modos posteriores documentados; quedan E. **HR + S** por decisiones científicas, sin corrección automática. |
| 16. `test_tr8.Tr8Tests.test_source_snapshot` | M11.b/G: snapshot Tr8/dependencias; primer fallo en demography. | Sí en bloque de hashes MATLAB; no causa reportada. | **Sí**, versiones centrales/otros módulos. | F68/Vm/reducción en escenarios archivados aprobados. Ningún bug actual inferido de este hash. | Revisiones parciales documentadas; E y calendario/CI pendientes. **HR + S**, no exigir igualdad de versiones científicas distintas. |
| 17. `test_utils.UtilitiesTests.test_coverage_exact_function_and_import_compatibility` | M12.b: AST exacto de coverage_to_rate; diferencia incluye docstring. Alias se comprueba antes; resultados/tipos/firma después quedan sin alcanzar en el original. | No: la referencia ejecutable es **Python R4**, aunque derive de una migración histórica. | **Sí, AST con documentación**, no hash de función actual. | **FU: 20 contratos M12 coincidentes**, más errores de cobertura aprobados. No fallo de cálculo, alias, tipos o firma demostrado. | Docstring identificado, algoritmo comparado en evidencia previa. **HD**: conservar AST fallido; no excluir docs para hacerlo pasar. |
| 18. `test_utils.UtilitiesTests.test_hash_lineage_sources_and_all_utility_files` | M13.a/G: hashes utilidades/before y MATLAB; primer fallo en wrapper Tr0 vaccination 654e2a… != 440e11…. | Sí en bloque posterior; no causa original. | **Sí, E14 del wrapper**; R4 disponible d5d68b… es otra versión. G1 pyproject adicional. | FU y F0 cubren función/casos, no wrapper completo. No bug funcional demostrado; módulos esperados no recuperados. | Extracción/alias documentados parcialmente; **HR**. **T adicional** de empaquetado y hueco G1; G2/G3 bloqueadas, no aprobadas. |
| 19. `test_utils.UtilitiesTests.test_rounding_original_function_and_alias` | M14.b: AST de _matlab_round frente a matlab_round tras renombre explícito; documentación diferente. Alias se comprueba antes. | No: función previa **Python R4**. | **Sí, AST exacto con docstring**. | FU: alias real coincidente; tests de redondeo, Decimal/empates y forma/no mutación aprobados. No defecto numérico demostrado. | Delta documental conocido; **HD** sin cambiar comparador, algoritmo o tolerancias. E08 del módulo completo sigue aparte. |
| 20. `test_waning.WaningEquivalenceTests.test_current_matlab_sources_match_snapshots_when_available (file='CaidaDeAnticuerpos.m')` | M15.a: identidad del archivo MATLAB CaidaDeAnticuerpos; f64d7b… != c51249…. | **Sí: script MATLAB trabajo vs captura**; no ejecución ni comparación numérica Python. | No en la condición fallida. | FW Python aprobada en alcance; no acredita script MATLAB de trabajo. No defecto Python demostrado. | CP1 D-MAT02: alpha→alpha1 y cuatro llamadas activas, **ejecutable, no documental**. Conservar diferencia histórica + **S**; no revertir Python ni afirmar que HPV18 está científicamente aprobado. |
| 21. `test_waning.WaningEquivalenceTests.test_snapshot_integrity_and_earlier_modules_unchanged (module='demography.py')` | M16.g/G3 [demography]: snapshot/bytes y cadena de cuatro módulos; falla E01. | Capturas MATLAB en parte H; **no causa de este ID**, ni nueva comparación entre lenguajes. | **Sí, E01**, mismo endpoint que nº5 con origen distinto. | FDEM/PROJ y FCI aprobadas; no fallo funcional. | Cambio parcial documentado, delta completo desconocido. **HR**, conservando ambos IDs. |
| 22. `test_waning.WaningEquivalenceTests.test_snapshot_integrity_and_earlier_modules_unchanged (module='__init__.py')` | M16.g/G3 [parameters init]: ecbd28… != 76fdfa…. | Capturas en el método; no causa de esta subprueba. | **Sí, E02**, mismo archivo que nº6, no Tr0/init. | Sin defecto ejecutable demostrado; original no recuperado. | **Evidencia insuficiente** para clasificar documental todo el delta. **HR**, sin nuevo barrido local. |
| 23. `test_waning.WaningEquivalenceTests.test_snapshot_integrity_and_earlier_modules_unchanged (module='transmission.py')` | M16.g/G3 [transmission]: 4feb69… != 5dd8b9…. | Capturas en el método; no causa del ID. | **Sí, E03**, origen waning separado de proyecciones. | FCI/FDEM/PROJ y propagación Tr0 aprobadas, no error funcional señalado. | Traslado parcial documentado; endpoint perdido. **HR**, sin revertir código. |
| 24. `test_waning.WaningEquivalenceTests.test_snapshot_integrity_and_earlier_modules_unchanged (module='progression.py')` | M16.g/G3 [progression]: 1aa333… != c1654e…. | Capturas en el método; no causa del ID. | **Sí, E04**, no hash before de M17. | FCI/alias y pruebas actuales aprobadas; no defecto funcional del mensaje. | Archivo completo no recuperado; **HR**, manteniendo etapas y originales. |
| 25. `test_waning_recalculation.WaningRecalculationTests.test_other_production_modules_are_unchanged` | M17.a: todos los archivos no excluidos deben igualar audit_before; progression 1aa333… != 0c2398…. Piloto: 27 diferencias/38. | No en esta aserción: usa inventario **Python**. | **Sí**, otro before; siete exclusiones intactas. | Evidencia funcional por dominios F0/FD/FM/FP/FCI/FU/FW/F68, no todos los deltas. Ningún bug concreto demostrado por este método. | Cambios parciales conocidos; falta explicación exacta de varios tramos. **HR + S según subdelta**. No llamar E04 a otro hash ni aprobar todo M17. |
| 26. `test_waning_scientific_corrections.WaningScientificCorrectionsTests.test_epidemiological_equations_and_initial_conditions_unchanged` | M18.a: hashes de ocho CI/ecuaciones; primero CI Tr0 c3e15f… != 40cf99…. | No en el cuerpo filtrado; el audit tiene procedencia histórica científica. | **Sí, E13** de CI Tr0 y otros archivos/etapas del bucle. | F0 CI/derivadas/simulaciones y FCI aprobadas; no valor CI incorrecto demostrado. **No** identidad del constructor perdida. | CI/fórmulas/regresión documentadas; contenido esperado no recuperado. **HR**; no cambiar CI. Revisiones científicas de otros archivos siguen separadas. |

### Precisión sobre cambios documentados y cambios legítimos

Documentado no significa automáticamente autorizado científicamente. A=3 tiene ambos endpoints exactos y comparación documental ya realizada; C=3 documenta cambios científicos; E=28 no dispone del contenido esperado completo. Ni C ni E se reclasifican aquí. Las revisiones conocidas explican parte de las diferencias, no necesariamente todas las de un bucle.

Los nº1/10, nº2 y nº17/19 tienen una causa documental específica demostrada. El primer conflicto original del nº3 también es A3; **el método completo nº3 contiene otros 20 conflictos**, por lo que no se declara entero «solo documentación». El nº20 es una diferencia ejecutable de MATLAB, con reserva científica. En los demás casos se conoce que falla identidad de versión, pero **no hay evidencia suficiente para describir íntegramente el delta de las fuentes E**. Esa reserva permanece visible.

## 6. Tr0: errores funcionales frente a inclusión en inventarios históricos

### 6.1 Cuatro métodos propios, una condición histórica compartida

Los nº11–14 pertenecen a módulos de prueba Tr0, diagnostics, main y plotting. **Los cuatro fallan primero en `src/hpv/parameters/demography.py`**, por igualdad con un endpoint registrado de otra etapa. No comparan en ese punto una derivada, R0, muerte, exportación o dato de figura incorrectos.

| ID | Qué no debe inferirse del nombre del método | Evidencia archivada relevante | Diagnóstico |
|---|---|---|---|
| 11 / M06 | «Tr0 falla matemáticamente» | F0: 15 métodos aprobados; incluye derivadas, CI y referencias de simulación | Fallo de integridad histórica de dependencia, no defecto Tr0 demostrado. |
| 12 / M07 | «R0/diagnósticos están mal» | FD: 14 aprobados; además 3 GeneralMetrics | No hay fallo de cálculo de R0 o muertes aportado por este ID. |
| 13 / M08 | «La CLI/controlador Tr0 no funciona» | FM: 10 aprobados, incluida CLI y exportaciones | Funcionamiento probado en su entorno; hallazgo de metadatos de paquete es adicional y no invalida retroactivamente estas ejecuciones. |
| 14 / M09 | «Las figuras Tr0 son incorrectas» | FP: 16 aprobados sobre datos/escalas/exportaciones | El hash central no prueba un error de representación. |

No se propone volver a auditar estos cuatro componentes ni repetir sus pruebas. Tampoco se interpreta un detalle de la formulación original de R0 como nuevo error únicamente por estar mencionado en un test: la revisión solicitada se limita a las causas conocidas de los fallos.

### 6.2 Otros IDs que citan archivos Tr0

| ID(s) | Archivo Tr0 o relación | Qué ocurre realmente |
|---|---|---|
| 3 | `models/tr0/__init__.py` | Cambio solo documental probado A3; el archivo no ejecuta ecuaciones. El bucle incluye otros modelos con reservas distintas. |
| 4 | Entradas Tr0 y constructor central en libro R1 | Protección de identidad de versiones; no ejecución del modelo. Hay contenidos E ausentes. |
| 17 | Alias público de `models/tr0/vaccination.py` hacia utilidad compartida | El alias coincide; falla después el AST con documentación. Los contratos funcionales independientes coinciden. |
| 18 | Wrapper `models/tr0/vaccination.py` | Hash after perdido E14; la función R4 anterior no es ese archivo after. No hay error de conversión demostrado. |
| 25 | Archivos Tr0 dentro de los 38 no excluidos de M17 | Inclusión en un inventario de inmovilidad, no una nueva simulación Tr0. |
| 26 | `models/tr0/initial_conditions.py` | Igualdad de hash con CI de una etapa pasada; no se encontró una CI numéricamente errónea en la evidencia disponible. |

Los parámetros centrales compartidos de nº5–9/21–24 pueden ser utilizados por Tr0, pero la dependencia no transforma sus hashes distintos en 9 defectos científicos Tr0. No se propone cambiar un parámetro porque un inventario de otro módulo lo incluya.

**Respuesta concreta sobre Tr0:** no hay en estas evidencias un error numérico o funcional confirmado que obligue a corregir ahora sus ecuaciones, condiciones iniciales, integrador, R0, CLI o figuras. Existe incertidumbre sobre identidad completa de fuentes históricas; no es demostración de funcionamiento incorrecto.

## 7. Qué atención adicional está justificada y cuál no

| Hallazgo | Naturaleza demostrada | Acción diagnóstica recomendada, sin implementación |
|---|---|---|
| **Metadata instalada sin reconstruction**, declarado en TOML actual | Desalineación técnica de empaquetado ya observada en CP2; no fallo operativo confirmado | **Atención técnica real y acotada**, si el usuario la autoriza: determinar repercusión sobre instalación/extras y decidir tratamiento. No repetir auditoría de modelos ni cambiar ecuaciones. |
| **G1 pyproject ausente** y after esperado no recuperado | Hueco de trazabilidad. G2/G3 bloqueadas. M08.b además tiene SHA distinto | Conservar como **HR**; no inventar registro ni convertir metadata actual en el TOML antiguo. No necesita corrección de producción para cerrar el diagnóstico histórico. |
| **Etiquetas CI contradictorias** y pasajes que mezclan etapas | Inconsistencias documentales conocidas; operaciones correctas en la evidencia funcional consultada | CP1 ya registra la aclaración aprobada. Pueden permanecer documentadas sin editar código; un futuro arreglo de texto sería una tarea separada, no corrección numérica ni condición de aceptación de Tr0. |
| **C1–C3, HPV18, calendario 2024/2025, normalización, CI, prevalencias y referencias** | Decisiones/interpretaciones pendientes, no defecto funcional probado por los 26 fallos | Mantener la consulta científica correspondiente. Si se identifica después una proposición concreta incorrecta, tratarla por separado con autorización; no reabrir toda la migración por estas reservas. |
| **28 E y otros contenidos de etapas sin fuente exacta** | Evidencia insuficiente para reconstruir deltas completos | Conservar pendientes según T1. Búsqueda local concluida; no repetirla ni exigir nueva validación general. Solo evidencia nueva concreta justificaría otra actuación. |
| **Identidad MATLAB de trabajo/snapshot y AST documental** | Comparaciones históricas con resultado conocido | Conservar diferencias y originales; no revertir Python, excluir docstrings o actualizar esperados para satisfacerlas. |

No se proponen cambios de producción sobre la base exclusiva de estas aserciones. Ninguno de los 26 IDs contiene un fallo aritmético que esta revisión pueda convertir honestamente en una orden de corrección técnica del modelo.

## 8. Hashes de las condiciones originales: transcripción de mensajes

Estos pares se extraen de los mensajes ya conservados en B2.5. **No son hashes recalculados para repetir comparaciones MATLAB–Python ni nuevas expectativas.** Primero figuraba el contenido observado entonces y después el esperado histórico. Las comparaciones AST/comentarios no se reducen a un hash en esta tabla.

| IDs con el mismo par en su mensaje original | SHA observado en el mensaje | SHA esperado en el mensaje |
|---|---|---|
| 1, 10 | `721f50f0456587ba375d22cfa0a47f1a7d697b9a525d2cb1be80cb25631a8c21` | `9fbf82174343751089e2e53b5fab78d06ff39f02e4dc3f7f24f4e3dbc8e86209` |
| 3 | `e82c69de50c5a1de637edbebf20faa21aedc781a1010aaa77085e4ff46f206bf` | `27a5fd460bb8e56e83c4be521e5e4ceb010ddcecfde60066f41948a5e633e7a5` |
| 4, 5, 11, 12, 13, 14, 15, 16, 21 | `e96b76e3c60fc6ab87471792f53c62fd319438d562ac3e857c2f590758db087e` | `837381dcaefd04ea4e42eeff7090578598d22f0b0ad34d176fbeeebee459404d` |
| 6, 22 | `ecbd281febfb5733d012d4de6d908cf6ae39ed47b8fb4cb3173f33f6db7207d4` | `76fdfafc3864124655e6a7a774b524a0cfd18ea34bc7918c2fc3e0d8d5775585` |
| 7, 23 | `4feb6945aae4b448d2f809cf183493411dab531410ea90dba040c01741a8809c` | `5dd8b9f9cc6149c25364bad4756a63dc520be6cb42a7d7aa23af7ade9794ecb5` |
| 8, 24 | `1aa333ee93372dc69b453c9ba027f25c8fe765f9813ba1c7358c400db1070081` | `c1654e46bf01cc9e14da4a69d0e310267207f21dec8f7838cd06cba8a90b5edc` |
| 9 | `c80227f8564644a75ac8c399ba34b2f618aa3586bf913f451899f09a57cc27c3` | `135f02baff9a7c1d210c4d4218b51d944964970c1804a6488244f47a28bbeba6` |
| 18 | `654e2aab5ba19a09ce5b8f936ecad9568c5e4ab6802778f41fcb97dcc314977e` | `440e1106bda854ba51cf598a3e67cdd8f268451d4b7c7421152efc9b981a057f` |
| 20 | `f64d7bc9ff6bd5f9edec12288d29d10980b235e7af25417304a6245eb308a683` | `c51249da78f660026b6cbf4beb918c7e3661487f4c6e86c70bc834c09cd701c8` |
| 25 | `1aa333ee93372dc69b453c9ba027f25c8fe765f9813ba1c7358c400db1070081` | `0c2398cb73addf77ba9ac6536051f70f573e6448d690cae30e4f50ac97fce82e` |
| 26 | `c3e15f38b173b9c8fe59082eb72c54e849520af737d0b068eefe71ccaf98f2ab` | `40cf992e68ce723edc97f1e15f21da92fee1a5fe5d7669a0d11b4be8d8fd9990` |

La coincidencia de un par entre varios IDs identifica una causa compartida; **no elimina ninguno de sus identificadores**. La primera aserción no describe necesariamente todo el método: los pilotos y PEI ya documentan instancias posteriores, y sus estados siguen intactos.

## 9. Preservación y alcance de esta entrega

Únicamente se leyeron informes, JSON de resultados y los cuerpos originales ya archivados. No se ejecutó suite alguna, comparación numérica, validación de migración, simulación, compilación histórica, MATLAB ni evaluador PEI. No se editó producción, prueba, manifiesto, referencia, snapshot o resultado anterior.

Se mantuvo en memoria un inventario SHA-256 de **1 375 archivos anteriores** del proyecto bajo src, tests, docs, examples, results y archivos de raíz, excluyendo .venv y bytecode. La comparación final confirmó **cero modificaciones y cero eliminaciones**; única adición: `docs/historical_failures_final_diagnosis_2026-11-05/informe.md`. El alcance incluye producción, pruebas, manifiestos, snapshots, referencias, resultados B2.5, C0, CP1 y su aprobación, CP2, T1 y la línea base. También se comprobó la presencia literal de los 26 IDs, su correspondencia con 18 métodos, sus estados pendientes archivados y todos los enlaces locales del informe. Esta incorporación del resultado solo edita el documento nuevo. Es un control de archivos delimitado, no una nueva auditoría científica.

Se conserva el cierre T1, los estados de los **26 IDs pendientes**, los 18 métodos, 55 puntos y 609 descriptores, y **A=3, C=3, E=28**. La aclaración del usuario sobre la auditoría de migración aceptada guía este diagnóstico sin reescribir informes anteriores.

## 10. Conclusión concreta

**Atención técnica actual identificada:** la desalineación de empaquetado `reconstruction` merece investigación técnica puntual autorizada. No se ha confirmado un fallo operativo ni un defecto del cálculo Tr0 por ese hallazgo. G1 ausente y el after perdido son reservas de trazabilidad, no una razón para corregir ecuaciones.

**Pueden conservarse sin modificar código como diferencias históricas documentadas:** nº1 y nº10 (comentarios MATLAB), nº2 (siete literales), nº17 y nº19 (AST con docstrings y F coincidente), y el subcaso A3 del nº3. El nº20 se conserva como diferencia ejecutable MATLAB documentada con decisión científica pendiente, no como defecto Python demostrado.

**Los restantes fallos de hashes, y el alcance completo de métodos mixtos como nº3/nº4/nº25/nº26, pueden permanecer como comparaciones históricas pendientes con reserva explícita:** sus causas de identidad se conocen, pero falta evidencia para atribuir todos sus deltas o calificarlos íntegramente como inofensivos. Los 28 E no se resuelven ni se vuelven a buscar localmente por esta decisión.

**No se identifica en los 26 fallos un defecto funcional o numérico confirmado del Python actual que requiera corregir Tr0.** Las pruebas funcionales Tr0 archivadas aportan evidencia favorable en su alcance. Esto permite distinguir sus cuatro fallos de integridad de una avería del modelo, sin repetir la auditoría de migración aceptada ni declarar aprobados los conflictos históricos. Las cuestiones científicas conocidas continúan por separado; no son correcciones autorizadas por este informe.

La revisión se detiene aquí, antes de cualquier actuación técnica o modificación.

