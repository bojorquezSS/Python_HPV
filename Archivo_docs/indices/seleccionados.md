# Calibraciones seleccionadas F1/G

[Entrada principal](../README.md) · [Catálogo de navegación](catalogo.json)

F1 y G son metodologías seleccionadas y candidatos descriptivos de Tr4. No constituyen parametrizaciones epidemiológicas definitivas ni validación independiente: las 31 observaciones comparables pertenecen al ajuste. Los comparadores no convierten estos protocolos en documentos descartables.

Diseño futuro: [Reutilización futura de estrategias: evaluación previa a los movimientos](../code_reorganization_stage3_20261111/reutilizacion_Tr6_Tr8.md). **Las calibraciones F1/G de Tr6/Tr8 todavía no están implementadas.** No se transfieren automáticamente los catorce parámetros de Tr4 ni se crea una capa strategies/.

## Parámetros y entradas actuales

Las fuentes siguientes son de consulta y permanecen dentro de sus paquetes completos, con comparadores y figuras. G sigue reutilizando el motor F; no hay un motor numérico duplicado en estos índices.

- [F1: catorce parámetros archivados](../../results/Tr4/calibracion/F1/run_20261110_9d6a31f4/F1/selected_solution.json)
- [G: catorce parámetros archivados](../../results/Tr4/calibracion/G/run_20261110_G01/G/selected_solution.json)

Las cuatro entradas temporales siguen siendo fuentes únicas en el paquete histórico reorganizado:

- [common_configuration.json](../../results/Tr4/historico/tr4_temporal_weighted_calibration/run_20261109_76b69df2/common_configuration.json)
- [observations_all_fit.csv](../../results/Tr4/historico/tr4_temporal_weighted_calibration/run_20261109_76b69df2/observations_all_fit.csv)
- [scales.csv](../../results/Tr4/historico/tr4_temporal_weighted_calibration/run_20261109_76b69df2/scales.csv)
- [external_input_nodes.csv](../../results/Tr4/historico/tr4_temporal_weighted_calibration/run_20261109_76b69df2/external_input_nodes.csv)

Reproducción sin recalibración: [Simulaciones seleccionadas de Tr4: F1 y G](../tr4_selected_simulation.md); ambas CLI se documentan en [Guía del código vigente de Python_HPV](../code_reorganization_stage6_20261111/guia_uso.md). Los resultados futuros de simulación seleccionada usan figures/ dentro de su ejecución; estas páginas no generan resultados.

## Documentos

| Documento | Modelo o ámbito | Función | Estado y contexto temporal |
|---|---|---|---|
| [Guía del código vigente de Python_HPV](../code_reorganization_stage6_20261111/guia_uso.md) | Compartido / ciencia, validación o mantenimiento | Guía técnica/de ejecución | guia_operativa_vigente; Paquete/revisión 2026-11-11 |
| [Tr4 — Contrato previo de F1/F2](../tr4_four_progression_blocks_experiment_F_protocol.md) | Tr4 | Metodología y contrato previo | Seleccionado Tr4; candidato descriptivo, no parametrización epidemiológica definitiva; Tr4, observaciones 2016–2023; contrato/resultados y cierre de etapa 6 (2026-11-11) |
| [Tr4 — Experimento F: progresiones en cuatro bloques](../tr4_four_progression_blocks_experiment_F_results.md) | Tr4 | Informe científico de resultados de su revisión | Seleccionado Tr4; candidato descriptivo, no parametrización epidemiológica definitiva; Tr4, observaciones 2016–2023; contrato/resultados y cierre de etapa 6 (2026-11-11) |
| [Tr4 — Experimento G: compatibilidad epidemiológica conjunta de condiciones iniciales](../tr4_joint_epidemiological_CI_experiment_G_protocol.md) | Tr4 | Metodología y contrato previo | Seleccionado Tr4; candidato descriptivo, no parametrización epidemiológica definitiva; Tr4, observaciones 2016–2023; contrato/resultados y cierre de etapa 6 (2026-11-11) |
| [Tr4 — Experimento G: compatibilidad conjunta de condiciones iniciales](../tr4_joint_epidemiological_CI_experiment_G_results.md) | Tr4 | Informe científico de resultados de su revisión | Seleccionado Tr4; candidato descriptivo, no parametrización epidemiológica definitiva; Tr4, observaciones 2016–2023; contrato/resultados y cierre de etapa 6 (2026-11-11) |
| [Simulaciones seleccionadas de Tr4: F1 y G](../tr4_selected_simulation.md) | Tr4 | Guía de reproducción sin recalibración | Seleccionado Tr4; candidato descriptivo, no parametrización epidemiológica definitiva; Tr4, observaciones 2016–2023; contrato/resultados y cierre de etapa 6 (2026-11-11) |
| [Reutilización futura de estrategias: evaluación previa a los movimientos](../code_reorganization_stage3_20261111/reutilizacion_Tr6_Tr8.md) | Tr4, Tr6, Tr8 | Diseño futuro, sin implementación | diseno_futuro_vigente; Paquete/revisión 2026-11-11 |
| [Tr4 — Comparación visual y cuantitativa de E2 y F2](../tr4_E2_F2_trajectory_comparison.md) | Tr4 | Documento científico/técnico de su revisión | comparador_seleccionado_de_revision_previa; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Tr4 — Diagnóstico E2–F2 frente a SICAM: informe completado](../tr4_E2_F2_trajectory_comparison_completed.md) | Tr4 | Documento científico/técnico de su revisión | comparador_seleccionado_de_revision_previa; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |

## Aclaraciones editoriales de B0

Estas notas pertenecen a este índice nuevo. La fuente original conserva íntegros su texto, cronología y huella.

- [Tr4 — Contrato previo de F1/F2](../tr4_four_progression_blocks_experiment_F_protocol.md): Conserva destino de resultados anterior a reorganización; índice nuevo debe señalar paquete completo F1 y resolutor vigente, manteniendo bytes del contrato.
- [Tr4 — Experimento G: compatibilidad epidemiológica conjunta de condiciones iniciales](../tr4_joint_epidemiological_CI_experiment_G_protocol.md): El protocolo conserva lenguaje previo de aprobación pendiente; enlazar resultados G y cierre etapa 6 para indicar selección ya completada sin reescribir el contrato previo.
- [Simulaciones seleccionadas de Tr4: F1 y G](../tr4_selected_simulation.md): Complementar con la nueva CLI calibrations.tr4.selected.selected_simulation y la guía etapa 6; no confundir protocolo de ajuste con reproducción archivada.

## Rutas antiguas: destinos actuales verificados

Los enlaces históricos dentro de los documentos no se editaron. Markdown no aplica resolve_result_path(); aquí se enlaza directamente la ubicación física actual. Para una referencia de directorio se muestra una entrada existente del paquete, no una copia ni una equivalencia de archivo inventada.

<details>
<summary>Tr4 — Comparación visual y cuantitativa de E2 y F2 — 9 referencias</summary>

Fuente: [Tr4 — Comparación visual y cuantitativa de E2 y F2](../tr4_E2_F2_trajectory_comparison.md).

| Referencia antigua (texto conservado) | Destino actual |
|---|---|
| `../results/tr4_E2_F2_trajectory_comparison/figures/HPV_f_E2_F2_SICAM.png` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/figures/HPV_f_E2_F2_SICAM.png](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/figures/HPV_f_E2_F2_SICAM.png) |
| `../results/tr4_E2_F2_trajectory_comparison/figures/LSIL_E2_F2_SICAM.png` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/figures/LSIL_E2_F2_SICAM.png](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/figures/LSIL_E2_F2_SICAM.png) |
| `../results/tr4_E2_F2_trajectory_comparison/figures/HSIL_E2_F2_SICAM.png` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/figures/HSIL_E2_F2_SICAM.png](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/figures/HSIL_E2_F2_SICAM.png) |
| `../results/tr4_E2_F2_trajectory_comparison/figures/CC_E2_F2_SICAM.png` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/figures/CC_E2_F2_SICAM.png](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/figures/CC_E2_F2_SICAM.png) |
| `../results/tr4_E2_F2_trajectory_comparison/figures/four_indicators_E2_F2_SICAM.png` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/figures/four_indicators_E2_F2_SICAM.png](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/figures/four_indicators_E2_F2_SICAM.png) |
| `../results/tr4_E2_F2_trajectory_comparison/figures/normalized_shape_E2_F2_SICAM.png` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/figures/normalized_shape_E2_F2_SICAM.png](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/figures/normalized_shape_E2_F2_SICAM.png) |
| `results/tr4_four_transmission_blocks_experiment_E/run_20261110_4f29c8d6/E2` | [results/Tr4/historico/tr4_four_transmission_blocks_experiment_E/run_20261110_4f29c8d6/E2/accumulation_endpoint_checks.csv](../../results/Tr4/historico/tr4_four_transmission_blocks_experiment_E/run_20261110_4f29c8d6/E2/accumulation_endpoint_checks.csv) |
| `results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/F2` | [results/Tr4/calibracion/F1/run_20261110_9d6a31f4/F2/accumulation_endpoint_checks.csv](../../results/Tr4/calibracion/F1/run_20261110_9d6a31f4/F2/accumulation_endpoint_checks.csv) |
| `results/tr4_E2_F2_trajectory_comparison` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/annual_level_errors.csv](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/annual_level_errors.csv) |

</details>

<details>
<summary>Tr4 — Diagnóstico E2–F2 frente a SICAM: informe completado — 25 referencias</summary>

Fuente: [Tr4 — Diagnóstico E2–F2 frente a SICAM: informe completado](../tr4_E2_F2_trajectory_comparison_completed.md).

| Referencia antigua (texto conservado) | Destino actual |
|---|---|
| `../results/tr4_E2_F2_trajectory_comparison/figures/HPV_f_E2_F2_SICAM.png` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/figures/HPV_f_E2_F2_SICAM.png](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/figures/HPV_f_E2_F2_SICAM.png) |
| `../results/tr4_E2_F2_trajectory_comparison/figures/LSIL_E2_F2_SICAM.png` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/figures/LSIL_E2_F2_SICAM.png](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/figures/LSIL_E2_F2_SICAM.png) |
| `../results/tr4_E2_F2_trajectory_comparison/figures/HSIL_E2_F2_SICAM.png` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/figures/HSIL_E2_F2_SICAM.png](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/figures/HSIL_E2_F2_SICAM.png) |
| `../results/tr4_E2_F2_trajectory_comparison/figures/CC_E2_F2_SICAM.png` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/figures/CC_E2_F2_SICAM.png](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/figures/CC_E2_F2_SICAM.png) |
| `../results/tr4_E2_F2_trajectory_comparison/figures/four_indicators_E2_F2_SICAM.png` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/figures/four_indicators_E2_F2_SICAM.png](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/figures/four_indicators_E2_F2_SICAM.png) |
| `../results/tr4_E2_F2_trajectory_comparison/figures/normalized_shape_E2_F2_SICAM.png` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/figures/normalized_shape_E2_F2_SICAM.png](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/figures/normalized_shape_E2_F2_SICAM.png) |
| `results/tr4_E2_F2_trajectory_comparison/artifact_checks.json` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/artifact_checks.json](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/artifact_checks.json) |
| `results/tr4_E2_F2_trajectory_comparison/completion/completion_checks.json` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/completion/completion_checks.json](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/completion/completion_checks.json) |
| `results/tr4_E2_F2_trajectory_comparison/completion/delivery_inventory.csv` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/completion/delivery_inventory.csv](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/completion/delivery_inventory.csv) |
| `results/tr4_E2_F2_trajectory_comparison/annual_level_errors.csv` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/annual_level_errors.csv](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/annual_level_errors.csv) |
| `results/tr4_E2_F2_trajectory_comparison/descriptive_criterion_comparison.csv` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/descriptive_criterion_comparison.csv](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/descriptive_criterion_comparison.csv) |
| `results/tr4_E2_F2_trajectory_comparison/event_comparison.csv` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/event_comparison.csv](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/event_comparison.csv) |
| `results/tr4_E2_F2_trajectory_comparison/event_criterion_comparison.csv` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/event_criterion_comparison.csv](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/event_criterion_comparison.csv) |
| `results/tr4_E2_F2_trajectory_comparison/figure_inventory.csv` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/figure_inventory.csv](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/figure_inventory.csv) |
| `results/tr4_E2_F2_trajectory_comparison/interannual_changes_comparison.csv` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/interannual_changes_comparison.csv](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/interannual_changes_comparison.csv) |
| `results/tr4_E2_F2_trajectory_comparison/interannual_changes_long.csv` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/interannual_changes_long.csv](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/interannual_changes_long.csv) |
| `results/tr4_E2_F2_trajectory_comparison/level_metrics.csv` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/level_metrics.csv](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/level_metrics.csv) |
| `results/tr4_E2_F2_trajectory_comparison/normalized_series.csv` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/normalized_series.csv](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/normalized_series.csv) |
| `results/tr4_E2_F2_trajectory_comparison/normalized_shape_metrics.csv` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/normalized_shape_metrics.csv](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/normalized_shape_metrics.csv) |
| `results/tr4_E2_F2_trajectory_comparison/objective_difference_decomposition.csv` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/objective_difference_decomposition.csv](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/objective_difference_decomposition.csv) |
| `results/tr4_E2_F2_trajectory_comparison/pointwise_level_comparison.csv` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/pointwise_level_comparison.csv](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/pointwise_level_comparison.csv) |
| `results/tr4_E2_F2_trajectory_comparison/pointwise_level_summary.csv` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/pointwise_level_summary.csv](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/pointwise_level_summary.csv) |
| `results/tr4_E2_F2_trajectory_comparison/shape_metrics.csv` | [results/Tr4/historico/tr4_E2_F2_trajectory_comparison/shape_metrics.csv](../../results/Tr4/historico/tr4_E2_F2_trajectory_comparison/shape_metrics.csv) |
| `results/tr4_four_transmission_blocks_experiment_E/run_20261110_4f29c8d6/E2` | [results/Tr4/historico/tr4_four_transmission_blocks_experiment_E/run_20261110_4f29c8d6/E2/accumulation_endpoint_checks.csv](../../results/Tr4/historico/tr4_four_transmission_blocks_experiment_E/run_20261110_4f29c8d6/E2/accumulation_endpoint_checks.csv) |
| `results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/F2` | [results/Tr4/calibracion/F1/run_20261110_9d6a31f4/F2/accumulation_endpoint_checks.csv](../../results/Tr4/calibracion/F1/run_20261110_9d6a31f4/F2/accumulation_endpoint_checks.csv) |

</details>

<details>
<summary>Tr4 — Experimento F: progresiones en cuatro bloques — 14 referencias</summary>

Fuente: [Tr4 — Experimento F: progresiones en cuatro bloques](../tr4_four_progression_blocks_experiment_F_results.md).

| Referencia antigua (texto conservado) | Destino actual |
|---|---|
| `../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/figures/annual_incidence_E1_F1_E2_F2_SICAM.png` | [results/Tr4/calibracion/F1/run_20261110_9d6a31f4/figures/annual_incidence_E1_F1_E2_F2_SICAM.png](../../results/Tr4/calibracion/F1/run_20261110_9d6a31f4/figures/annual_incidence_E1_F1_E2_F2_SICAM.png) |
| `../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/figures/interannual_changes_E1_F1_E2_F2.png` | [results/Tr4/calibracion/F1/run_20261110_9d6a31f4/figures/interannual_changes_E1_F1_E2_F2.png](../../results/Tr4/calibracion/F1/run_20261110_9d6a31f4/figures/interannual_changes_E1_F1_E2_F2.png) |
| `../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/figures/HPV_f_annual_accumulation_E1_F1_E2_F2.png` | [results/Tr4/calibracion/F1/run_20261110_9d6a31f4/figures/HPV_f_annual_accumulation_E1_F1_E2_F2.png](../../results/Tr4/calibracion/F1/run_20261110_9d6a31f4/figures/HPV_f_annual_accumulation_E1_F1_E2_F2.png) |
| `../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/figures/LSIL_annual_accumulation_E1_F1_E2_F2.png` | [results/Tr4/calibracion/F1/run_20261110_9d6a31f4/figures/LSIL_annual_accumulation_E1_F1_E2_F2.png](../../results/Tr4/calibracion/F1/run_20261110_9d6a31f4/figures/LSIL_annual_accumulation_E1_F1_E2_F2.png) |
| `../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/figures/HSIL_annual_accumulation_E1_F1_E2_F2.png` | [results/Tr4/calibracion/F1/run_20261110_9d6a31f4/figures/HSIL_annual_accumulation_E1_F1_E2_F2.png](../../results/Tr4/calibracion/F1/run_20261110_9d6a31f4/figures/HSIL_annual_accumulation_E1_F1_E2_F2.png) |
| `../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/figures/CC_annual_accumulation_E1_F1_E2_F2.png` | [results/Tr4/calibracion/F1/run_20261110_9d6a31f4/figures/CC_annual_accumulation_E1_F1_E2_F2.png](../../results/Tr4/calibracion/F1/run_20261110_9d6a31f4/figures/CC_annual_accumulation_E1_F1_E2_F2.png) |
| `../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/figures/eight_compartments_E1_F1_E2_F2.png` | [results/Tr4/calibracion/F1/run_20261110_9d6a31f4/figures/eight_compartments_E1_F1_E2_F2.png](../../results/Tr4/calibracion/F1/run_20261110_9d6a31f4/figures/eight_compartments_E1_F1_E2_F2.png) |
| `../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/figures/forces_of_infection_E1_F1_E2_F2.png` | [results/Tr4/calibracion/F1/run_20261110_9d6a31f4/figures/forces_of_infection_E1_F1_E2_F2.png](../../results/Tr4/calibracion/F1/run_20261110_9d6a31f4/figures/forces_of_infection_E1_F1_E2_F2.png) |
| `../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/figures/vaccination_effective_susceptibility_E1_F1_E2_F2.png` | [results/Tr4/calibracion/F1/run_20261110_9d6a31f4/figures/vaccination_effective_susceptibility_E1_F1_E2_F2.png](../../results/Tr4/calibracion/F1/run_20261110_9d6a31f4/figures/vaccination_effective_susceptibility_E1_F1_E2_F2.png) |
| `../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/figures/transmission_by_period_E1_F1_E2_F2.png` | [results/Tr4/calibracion/F1/run_20261110_9d6a31f4/figures/transmission_by_period_E1_F1_E2_F2.png](../../results/Tr4/calibracion/F1/run_20261110_9d6a31f4/figures/transmission_by_period_E1_F1_E2_F2.png) |
| `../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/figures/progression_rates_by_period_E1_F1_E2_F2.png` | [results/Tr4/calibracion/F1/run_20261110_9d6a31f4/figures/progression_rates_by_period_E1_F1_E2_F2.png](../../results/Tr4/calibracion/F1/run_20261110_9d6a31f4/figures/progression_rates_by_period_E1_F1_E2_F2.png) |
| `../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/figures/competitive_progression_probabilities_E1_F1_E2_F2.png` | [results/Tr4/calibracion/F1/run_20261110_9d6a31f4/figures/competitive_progression_probabilities_E1_F1_E2_F2.png](../../results/Tr4/calibracion/F1/run_20261110_9d6a31f4/figures/competitive_progression_probabilities_E1_F1_E2_F2.png) |
| `../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/figures/central_seeds_vs_estimated_CI_F1_F2.png` | [results/Tr4/calibracion/F1/run_20261110_9d6a31f4/figures/central_seeds_vs_estimated_CI_F1_F2.png](../../results/Tr4/calibracion/F1/run_20261110_9d6a31f4/figures/central_seeds_vs_estimated_CI_F1_F2.png) |
| `results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4` | [results/Tr4/calibracion/F1/run_20261110_9d6a31f4/source_hashes.json](../../results/Tr4/calibracion/F1/run_20261110_9d6a31f4/source_hashes.json) |

</details>

<details>
<summary>Tr4 — Experimento G: compatibilidad epidemiológica conjunta de condiciones iniciales — 7 referencias</summary>

Fuente: [Tr4 — Experimento G: compatibilidad epidemiológica conjunta de condiciones iniciales](../tr4_joint_epidemiological_CI_experiment_G_protocol.md).

| Referencia antigua (texto conservado) | Destino actual |
|---|---|
| `../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/execution_contract.json` | [results/Tr4/calibracion/F1/run_20261110_9d6a31f4/execution_contract.json](../../results/Tr4/calibracion/F1/run_20261110_9d6a31f4/execution_contract.json) |
| `../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/observations_all_fit.csv` | [results/Tr4/calibracion/F1/run_20261110_9d6a31f4/observations_all_fit.csv](../../results/Tr4/calibracion/F1/run_20261110_9d6a31f4/observations_all_fit.csv) |
| `../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/scales.csv` | [results/Tr4/calibracion/F1/run_20261110_9d6a31f4/scales.csv](../../results/Tr4/calibracion/F1/run_20261110_9d6a31f4/scales.csv) |
| `../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/scientific_and_effective_weights.csv` | [results/Tr4/calibracion/F1/run_20261110_9d6a31f4/scientific_and_effective_weights.csv](../../results/Tr4/calibracion/F1/run_20261110_9d6a31f4/scientific_and_effective_weights.csv) |
| `results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/F1` | [results/Tr4/calibracion/F1/run_20261110_9d6a31f4/F1/accumulation_endpoint_checks.csv](../../results/Tr4/calibracion/F1/run_20261110_9d6a31f4/F1/accumulation_endpoint_checks.csv) |
| `results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/F2` | [results/Tr4/calibracion/F1/run_20261110_9d6a31f4/F2/accumulation_endpoint_checks.csv](../../results/Tr4/calibracion/F1/run_20261110_9d6a31f4/F2/accumulation_endpoint_checks.csv) |
| `results/tr4_four_transmission_blocks_experiment_E/run_20261110_4f29c8d6/E2` | [results/Tr4/historico/tr4_four_transmission_blocks_experiment_E/run_20261110_4f29c8d6/E2/accumulation_endpoint_checks.csv](../../results/Tr4/historico/tr4_four_transmission_blocks_experiment_E/run_20261110_4f29c8d6/E2/accumulation_endpoint_checks.csv) |

</details>

<details>
<summary>Tr4 — Experimento G: compatibilidad conjunta de condiciones iniciales — 14 referencias</summary>

Fuente: [Tr4 — Experimento G: compatibilidad conjunta de condiciones iniciales](../tr4_joint_epidemiological_CI_experiment_G_results.md).

| Referencia antigua (texto conservado) | Destino actual |
|---|---|
| `../results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/figures/annual_incidence_F1_F2_E2_G_SICAM.png` | [results/Tr4/calibracion/G/run_20261110_G01/figures/annual_incidence_F1_F2_E2_G_SICAM.png](../../results/Tr4/calibracion/G/run_20261110_G01/figures/annual_incidence_F1_F2_E2_G_SICAM.png) |
| `../results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/figures/interannual_changes_F1_F2_E2_G.png` | [results/Tr4/calibracion/G/run_20261110_G01/figures/interannual_changes_F1_F2_E2_G.png](../../results/Tr4/calibracion/G/run_20261110_G01/figures/interannual_changes_F1_F2_E2_G.png) |
| `../results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/figures/HPV_f_annual_accumulation_F1_F2_E2_G.png` | [results/Tr4/calibracion/G/run_20261110_G01/figures/HPV_f_annual_accumulation_F1_F2_E2_G.png](../../results/Tr4/calibracion/G/run_20261110_G01/figures/HPV_f_annual_accumulation_F1_F2_E2_G.png) |
| `../results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/figures/LSIL_annual_accumulation_F1_F2_E2_G.png` | [results/Tr4/calibracion/G/run_20261110_G01/figures/LSIL_annual_accumulation_F1_F2_E2_G.png](../../results/Tr4/calibracion/G/run_20261110_G01/figures/LSIL_annual_accumulation_F1_F2_E2_G.png) |
| `../results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/figures/HSIL_annual_accumulation_F1_F2_E2_G.png` | [results/Tr4/calibracion/G/run_20261110_G01/figures/HSIL_annual_accumulation_F1_F2_E2_G.png](../../results/Tr4/calibracion/G/run_20261110_G01/figures/HSIL_annual_accumulation_F1_F2_E2_G.png) |
| `../results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/figures/CC_annual_accumulation_F1_F2_E2_G.png` | [results/Tr4/calibracion/G/run_20261110_G01/figures/CC_annual_accumulation_F1_F2_E2_G.png](../../results/Tr4/calibracion/G/run_20261110_G01/figures/CC_annual_accumulation_F1_F2_E2_G.png) |
| `../results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/figures/eight_compartments_F1_F2_E2_G.png` | [results/Tr4/calibracion/G/run_20261110_G01/figures/eight_compartments_F1_F2_E2_G.png](../../results/Tr4/calibracion/G/run_20261110_G01/figures/eight_compartments_F1_F2_E2_G.png) |
| `../results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/figures/forces_of_infection_F1_F2_E2_G.png` | [results/Tr4/calibracion/G/run_20261110_G01/figures/forces_of_infection_F1_F2_E2_G.png](../../results/Tr4/calibracion/G/run_20261110_G01/figures/forces_of_infection_F1_F2_E2_G.png) |
| `../results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/figures/vaccination_effective_susceptibility_F1_F2_E2_G.png` | [results/Tr4/calibracion/G/run_20261110_G01/figures/vaccination_effective_susceptibility_F1_F2_E2_G.png](../../results/Tr4/calibracion/G/run_20261110_G01/figures/vaccination_effective_susceptibility_F1_F2_E2_G.png) |
| `../results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/figures/transmission_by_period_F1_F2_E2_G.png` | [results/Tr4/calibracion/G/run_20261110_G01/figures/transmission_by_period_F1_F2_E2_G.png](../../results/Tr4/calibracion/G/run_20261110_G01/figures/transmission_by_period_F1_F2_E2_G.png) |
| `../results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/figures/progression_rates_by_period_F1_F2_E2_G.png` | [results/Tr4/calibracion/G/run_20261110_G01/figures/progression_rates_by_period_F1_F2_E2_G.png](../../results/Tr4/calibracion/G/run_20261110_G01/figures/progression_rates_by_period_F1_F2_E2_G.png) |
| `../results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/figures/competitive_progression_probabilities_F1_F2_E2_G.png` | [results/Tr4/calibracion/G/run_20261110_G01/figures/competitive_progression_probabilities_F1_F2_E2_G.png](../../results/Tr4/calibracion/G/run_20261110_G01/figures/competitive_progression_probabilities_F1_F2_E2_G.png) |
| `../results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/figures/initial_conditions_domains_F1_F2_E2_G.png` | [results/Tr4/calibracion/G/run_20261110_G01/figures/initial_conditions_domains_F1_F2_E2_G.png](../../results/Tr4/calibracion/G/run_20261110_G01/figures/initial_conditions_domains_F1_F2_E2_G.png) |
| `results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01` | [results/Tr4/calibracion/G/run_20261110_G01/source_hashes.json](../../results/Tr4/calibracion/G/run_20261110_G01/source_hashes.json) |

</details>

<details>
<summary>Simulaciones seleccionadas de Tr4: F1 y G — 6 referencias</summary>

Fuente: [Simulaciones seleccionadas de Tr4: F1 y G](../tr4_selected_simulation.md).

| Referencia antigua (texto conservado) | Destino actual |
|---|---|
| `results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/F1/selected_solution.json` | [results/Tr4/calibracion/F1/run_20261110_9d6a31f4/F1/selected_solution.json](../../results/Tr4/calibracion/F1/run_20261110_9d6a31f4/F1/selected_solution.json) |
| `results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/G/selected_solution.json` | [results/Tr4/calibracion/G/run_20261110_G01/G/selected_solution.json](../../results/Tr4/calibracion/G/run_20261110_G01/G/selected_solution.json) |
| `results/tr4_temporal_weighted_calibration/run_20261109_76b69df2/common_configuration.json` | [results/Tr4/historico/tr4_temporal_weighted_calibration/run_20261109_76b69df2/common_configuration.json](../../results/Tr4/historico/tr4_temporal_weighted_calibration/run_20261109_76b69df2/common_configuration.json) |
| `results/tr4_temporal_weighted_calibration/run_20261109_76b69df2/observations_all_fit.csv` | [results/Tr4/historico/tr4_temporal_weighted_calibration/run_20261109_76b69df2/observations_all_fit.csv](../../results/Tr4/historico/tr4_temporal_weighted_calibration/run_20261109_76b69df2/observations_all_fit.csv) |
| `results/tr4_temporal_weighted_calibration/run_20261109_76b69df2/scales.csv` | [results/Tr4/historico/tr4_temporal_weighted_calibration/run_20261109_76b69df2/scales.csv](../../results/Tr4/historico/tr4_temporal_weighted_calibration/run_20261109_76b69df2/scales.csv) |
| `results/tr4_temporal_weighted_calibration/run_20261109_76b69df2/external_input_nodes.csv` | [results/Tr4/historico/tr4_temporal_weighted_calibration/run_20261109_76b69df2/external_input_nodes.csv](../../results/Tr4/historico/tr4_temporal_weighted_calibration/run_20261109_76b69df2/external_input_nodes.csv) |

</details>


Los fragmentos de línea/anclas y la referencia MATLAB externa identificada en B0 conservan su contexto; no se incorporan enlaces externos no verificados. No se ejecutaron validadores científicos al crear esta navegación.
