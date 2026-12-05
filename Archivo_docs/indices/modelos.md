# Modelos epidemiológicos y parámetros

[Entrada principal](../README.md) · [Catálogo de navegación](catalogo.json)

Referencias de formulación y parametrización. Tr0 se documenta en su entrega original de ecuaciones, ajustes de beta y guía vigente; Tr4/Tr6/Tr8 tienen documentos de formulación propios. Sus ecuaciones y diferencias se conservan.

Referencia operativa: [Guía del código vigente de Python_HPV](../code_reorganization_stage6_20261111/guia_uso.md).

Diseño futuro: [Reutilización futura de estrategias: evaluación previa a los movimientos](../code_reorganization_stage3_20261111/reutilizacion_Tr6_Tr8.md). **Las calibraciones F1/G de Tr6/Tr8 todavía no están implementadas.** No se transfieren automáticamente los catorce parámetros de Tr4 ni se crea una capa strategies/.

Formulación original Tr0: [Primera entrega Tr0: ecuaciones e integración](../tr0_migration.md), con [Ajuste diagnóstico de beta para Tr0: documentación, sin implementación](../tr0_beta_adjustment.md) y guía vigente.

## Documentos

| Documento | Modelo o ámbito | Función | Estado y contexto temporal |
|---|---|---|---|
| [Guía del código vigente de Python_HPV](../code_reorganization_stage6_20261111/guia_uso.md) | Compartido / ciencia, validación o mantenimiento | Guía técnica/de ejecución | guia_operativa_vigente; Paquete/revisión 2026-11-11 |
| [Tr4 — Contrato previo de F1/F2](../tr4_four_progression_blocks_experiment_F_protocol.md) | Tr4 | Metodología y contrato previo | Seleccionado Tr4; candidato descriptivo, no parametrización epidemiológica definitiva; Tr4, observaciones 2016–2023; contrato/resultados y cierre de etapa 6 (2026-11-11) |
| [Tr4 — Experimento F: progresiones en cuatro bloques](../tr4_four_progression_blocks_experiment_F_results.md) | Tr4 | Informe científico de resultados de su revisión | Seleccionado Tr4; candidato descriptivo, no parametrización epidemiológica definitiva; Tr4, observaciones 2016–2023; contrato/resultados y cierre de etapa 6 (2026-11-11) |
| [Tr4 — Experimento G: compatibilidad epidemiológica conjunta de condiciones iniciales](../tr4_joint_epidemiological_CI_experiment_G_protocol.md) | Tr4 | Metodología y contrato previo | Seleccionado Tr4; candidato descriptivo, no parametrización epidemiológica definitiva; Tr4, observaciones 2016–2023; contrato/resultados y cierre de etapa 6 (2026-11-11) |
| [Tr4 — Experimento G: compatibilidad conjunta de condiciones iniciales](../tr4_joint_epidemiological_CI_experiment_G_results.md) | Tr4 | Informe científico de resultados de su revisión | Seleccionado Tr4; candidato descriptivo, no parametrización epidemiológica definitiva; Tr4, observaciones 2016–2023; contrato/resultados y cierre de etapa 6 (2026-11-11) |
| [Figuras de caída de anticuerpos HPV](../antibody_plotting.md) | Anticuerpos | Guía técnica/de ejecución | guia_activa_con_revision_pendiente; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Base centralizada en memoria](../centralized_data.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | cientifica_vigente_con_contexto_de_revision; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Reutilización futura de estrategias: evaluación previa a los movimientos](../code_reorganization_stage3_20261111/reutilizacion_Tr6_Tr8.md) | Tr4, Tr6, Tr8 | Diseño futuro, sin implementación | diseno_futuro_vigente; Paquete/revisión 2026-11-11 |
| [Conservación poblacional simplificada seleccionable: Tr4, Tr6 y Tr8](../constant_population_2026-11-03/informe.md) | Tr4, Tr6, Tr8 | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-03 |
| [Métricas de conservación](../constant_population_differentiated_2026-11-03/conservation_metrics.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-03 |
| [Estados finales y diferencias](../constant_population_differentiated_2026-11-03/final_states.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-03 |
| [Tercer modo demográfico: constant_population_differentiated](../constant_population_differentiated_2026-11-03/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-03 |
| [Revisión final de demography.py](../demography_final_review.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | cientifica_vigente_con_contexto_de_revision; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Migración de demografía: primera entrega](../demography_migration.md) | Compartido / ciencia, validación o mantenimiento | Informe de migración | referencia_historica; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Comparación anual de ingresos y egresos](../demography_review_2026-11-03/annual_comparison.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-03 |
| [Revisión de la parametrización demográfica de Tr4, Tr6 y Tr8](../demography_review_2026-11-03/informe.md) | Tr4, Tr6, Tr8 | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-03 |
| [Traslado de condiciones iniciales centrales (27/10/2026)](../initial_conditions_reorganization.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | referencia_historica; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Migracion determinista a solve_ivp / LSODA - 2026-11-05](../lsoda_migration.md) | Compartido / ciencia, validación o mantenimiento | Informe de migración | referencia_historica; Fechas mencionadas en la fuente (no autoría inferida): 2026-11-05 |
| [Comprobación de fidelidad MATLAB–Python](../migration_fidelity_audit.md) | Compartido / ciencia, validación o mantenimiento | Informe de migración | referencia_historica; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Auditoría de conservación poblacional: Tr4, Tr6 y Tr8](../population_audit_2026-11-02/informe.md) | Tr4, Tr6, Tr8 | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-02 |
| [Progresión: migración fiel de la carpeta 9](../progression_migration.md) | Compartido / ciencia, validación o mantenimiento | Informe de migración | referencia_historica; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Proyecciones: reproducción numérica de la carpeta 9](../projections_migration.md) | Compartido / ciencia, validación o mantenimiento | Informe de migración | referencia_historica; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Tr4 retrospectivo: migracion numerica a LSODA](../retrospective_lsoda_migration.md) | Tr4 | Informe de migración | referencia_historica; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Utilidades compartidas: reorganización autorizada](../shared_utilities.md) | Compartido / ciencia, validación o mantenimiento | Guía técnica/de ejecución | guia_activa_con_revision_pendiente; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Ajuste diagnóstico de beta para Tr0: documentación, sin implementación](../tr0_beta_adjustment.md) | Tr0 | Documento científico/técnico de su revisión | cientifica_vigente_con_contexto_de_revision; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Programa principal reproducible de Tr0](../tr0_main.md) | Tr0 | Guía técnica/de ejecución | guia_activa_con_revision_pendiente; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Muestra integral de Tr0](../tr0_main_sample.md) | Tr0 | Documento científico/técnico de su revisión | guia_activa_con_revision_pendiente; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Primera entrega Tr0: ecuaciones e integración](../tr0_migration.md) | Tr0 | Formulación original y migración Tr0 | referencia_historica; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Visualización Tr0: originales, opcionales y comparaciones](../tr0_plotting.md) | Tr0 | Guía técnica/de ejecución | guia_activa_con_revision_pendiente; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Tr4: entrega de formulación matemática](../tr4_formulation.md) | Tr4 | Formulación matemática y adaptación | cientifica_vigente_con_contexto_de_revision; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Tr4: viabilidad de una reconstrucción anterior a 2016](../tr4_historical_reconstruction_feasibility.md) | Tr4 | Análisis de factibilidad, diseño conceptual | diseno_conceptual_futuro; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Tr6: formulación matemática y adaptación centralizada](../tr6_formulation.md) | Tr6 | Formulación matemática y adaptación | cientifica_vigente_con_contexto_de_revision; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Tr8: formulación matemática y adaptación centralizada](../tr8_formulation.md) | Tr8 | Formulación matemática y adaptación | cientifica_vigente_con_contexto_de_revision; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Transmisión: primera entrega](../transmission_migration.md) | Compartido / ciencia, validación o mantenimiento | Informe de migración | referencia_historica; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Waning: migración fiel de anticuerpos y pérdida efectiva de inmunidad](../waning_migration.md) | Anticuerpos | Informe de migración | referencia_historica; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Corrección operativa de K de anticuerpos HPV — medición final en 61 meses](../waning_month61.md) | Anticuerpos | Documento científico/técnico de su revisión | cientifica_vigente_con_contexto_de_revision; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Correcciones científicas autorizadas de anticuerpos HPV](../waning_scientific_corrections.md) | Anticuerpos | Documento científico/técnico de su revisión | cientifica_vigente_con_contexto_de_revision; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |

## Aclaraciones editoriales de B0

Estas notas pertenecen a este índice nuevo. La fuente original conserva íntegros su texto, cronología y huella.

- [Tr4: entrega de formulación matemática](../tr4_formulation.md): Secciones de simulación describen RK4 de la revisión inicial; añadir una guía complementaria que contraste integrador actual, RK4 opcional y ejemplo central, sin editar ecuaciones ni tolerancias del documento congelado.
- [Tr6: formulación matemática y adaptación centralizada](../tr6_formulation.md): Secciones de simulación describen RK4 de la revisión inicial; añadir una guía complementaria que contraste integrador actual, RK4 opcional y ejemplo central, sin editar ecuaciones ni tolerancias del documento congelado.
- [Tr8: formulación matemática y adaptación centralizada](../tr8_formulation.md): Secciones de simulación describen RK4 de la revisión inicial; añadir una guía complementaria que contraste integrador actual, RK4 opcional y ejemplo central, sin editar ecuaciones ni tolerancias del documento congelado.

## Rutas antiguas: destinos actuales verificados

Los enlaces históricos dentro de los documentos no se editaron. Markdown no aplica resolve_result_path(); aquí se enlaza directamente la ubicación física actual. Para una referencia de directorio se muestra una entrada existente del paquete, no una copia ni una equivalencia de archivo inventada.

<details>
<summary>Auditoría de conservación poblacional: Tr4, Tr6 y Tr8 — 3 referencias</summary>

Fuente: [Auditoría de conservación poblacional: Tr4, Tr6 y Tr8](../population_audit_2026-11-02/informe.md).

| Referencia antigua (texto conservado) | Destino actual |
|---|---|
| `docs/tr6_figures/validation.json` | [results/Tr6/validacion_modelo/validation.json](../../results/Tr6/validacion_modelo/validation.json) |
| `docs/tr8_figures/validation.json` | [results/Tr8/validacion_modelo/validation.json](../../results/Tr8/validacion_modelo/validation.json) |
| `docs/tr8_figures/case_4/validation.json` | [results/Tr8/validacion_modelo/case_4/validation.json](../../results/Tr8/validacion_modelo/case_4/validation.json) |

</details>

<details>
<summary>Tr4: entrega de formulación matemática — 1 referencias</summary>

Fuente: [Tr4: entrega de formulación matemática](../tr4_formulation.md).

| Referencia antigua (texto conservado) | Destino actual |
|---|---|
| `docs/tr4_figures` | [results/Tr4/pruebas/validacion_modelo/validation.json](../../results/Tr4/pruebas/validacion_modelo/validation.json) |

</details>

<details>
<summary>Tr6: formulación matemática y adaptación centralizada — 1 referencias</summary>

Fuente: [Tr6: formulación matemática y adaptación centralizada](../tr6_formulation.md).

| Referencia antigua (texto conservado) | Destino actual |
|---|---|
| `docs/tr6_figures` | [results/Tr6/validacion_modelo/validation.json](../../results/Tr6/validacion_modelo/validation.json) |

</details>

<details>
<summary>Tr8: formulación matemática y adaptación centralizada — 1 referencias</summary>

Fuente: [Tr8: formulación matemática y adaptación centralizada](../tr8_formulation.md).

| Referencia antigua (texto conservado) | Destino actual |
|---|---|
| `docs/tr8_figures` | [results/Tr8/validacion_modelo/validation.json](../../results/Tr8/validacion_modelo/validation.json) |

</details>


Los fragmentos de línea/anclas y la referencia MATLAB externa identificada en B0 conservan su contexto; no se incorporan enlaces externos no verificados. No se ejecutaron validadores científicos al crear esta navegación.
