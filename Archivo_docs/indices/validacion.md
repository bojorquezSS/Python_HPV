# Validación numérica y auditorías

[Entrada principal](../README.md) · [Catálogo de navegación](catalogo.json)

Las evidencias tienen fechas y alcances distintos. Las 49 referencias Tr6/Tr8 son contratos de regresión de simulaciones, no calibraciones nuevas. Las antiguas clasificaciones de fallos no sustituyen la línea base de 91 eventos históricos de etapa 6.

Consultar [catálogo numérico](../../results/validacion_numerica/README.md) y [cierre A2 sin traslados](../../results/validacion_numerica/_cierre_A2_20261112/README.md).

Separación de referencias:

- [49 referencias: manifiesto original](../baseline_tr6_tr8_2026-11-03/manifest.json)
- [91 eventos históricos: comparación de etapa 6](../code_reorganization_stage6_20261111/baseline_comparison.json)
- [Clasificación anterior de 77 entradas, contexto solve_ivp](../lsoda_closure_2026-11-05/classification_77.md)

## Documentos

| Documento | Modelo o ámbito | Función | Estado y contexto temporal |
|---|---|---|---|
| [Línea base actual de Tr6 y Tr8](../baseline_tr6_tr8_2026-11-03/informe.md) | Tr6, Tr8 | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-03 |
| [Validaci?n num?rica completa](../constant_population_2026-11-03/validation_summary.md) | Compartido / ciencia, validación o mantenimiento | Auditoría/validación documentada | referencia_historica; Paquete/revisión 2026-11-03 |
| [Resultado de validación: demography.py](../demography_validation.md) | Compartido / ciencia, validación o mantenimiento | Auditoría/validación documentada | referencia_historica; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [T1: cierre documental de la investigación histórica con reservas](../historical_audit_closure_T1_2026-11-05/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-05 |
| [Plan de cierre de auditoría histórica y transición a validación Python](../historical_audit_transition_2026-11-05/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-05 |
| [CP1: evidencia y propuestas de decisiones documentales suplementarias](../historical_correction_CP1_2026-11-04/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-04 |
| [CP1: registro suplementario de aprobaci?n documental](../historical_correction_CP1_approval_2026-11-05/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-05 |
| [CP2: investigación de evidencia histórica y diagnóstico de empaquetado](../historical_correction_CP2_investigation_2026-11-05/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-05 |
| [C0: plan de corrección de conflictos históricos](../historical_correction_plan_2026-11-04/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-04 |
| [Diagnóstico final de los fallos históricos y su relación con el Python actual](../historical_failures_final_diagnosis_2026-11-05/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-05 |
| [Segunda auditoría de integridad y trazabilidad](../integrity_audit_2026-11-03/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-03 |
| [Anexo: origen de las 77 aserciones historicas](../lsoda_closure_2026-11-05/classification_77.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-05 |
| [Cierre de la migracion determinista a LSODA](../lsoda_closure_2026-11-05/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-05 |
| [lsoda_comparison.md](../lsoda_comparison.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | referencia_historica; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Validación de progression.py](../progression_validation.md) | Compartido / ciencia, validación o mantenimiento | Auditoría/validación documentada | referencia_historica; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Validación de projections.py](../projections_validation.md) | Compartido / ciencia, validación o mantenimiento | Auditoría/validación documentada | referencia_historica; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Archivos de la implementación retrospectiva](../retrospective_implementation_files.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | implementacion_historica_preservada; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [retrospective_lsoda_comparison.md](../retrospective_lsoda_comparison.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | referencia_historica; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [solve_ivp_lsoda_comparison.md](../solve_ivp_lsoda_comparison.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | referencia_historica; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Correccion de interfaz LSODA: solve_ivp](../solve_ivp_lsoda_validation.md) | Compartido / ciencia, validación o mantenimiento | Auditoría/validación documentada | referencia_historica; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Etapa 2A: integridad histórica](../test_separation_2A_2026-11-03/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-03 |
| [Etapa 2B: trazabilidad de revisiones](../test_separation_2B_2026-11-03/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-03 |
| [Etapa 2C: regresión de la implementación actual de Tr6 y Tr8](../test_separation_2C_2026-11-03/informe.md) | Tr6, Tr8 | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-03 |
| [Etapa 2D.1: diagnóstico de la suite integrada](../test_separation_2D1_2026-11-03/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-03 |
| [Etapa 2D.2A: corrección controlada de codificación](../test_separation_2D2A_2026-11-03/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-03 |
| [Etapa 2D.2B: propuesta de reorganización por aserción](../test_separation_2D2B_2026-11-03/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-03 |
| [Etapa 2D.2C, bloque B0: preservaci?n de evidencia documental](../test_separation_2D2C_B0_2026-11-03/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-03 |
| [Etapa 2D.2C, bloque B1.1: correspondencia de aserciones hist?ricas](../test_separation_2D2C_B1_1_2026-11-04/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-04 |
| [Etapa 2D.2C, bloque B1.2: piloto de visibilidad hist?rica M03](../test_separation_2D2C_B1_2_2026-11-04/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-04 |
| [Etapa 2D.2C, bloque B1.3: segundo piloto M17](../test_separation_2D2C_B1_3_2026-11-04/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-04 |
| [B1.4: evaluación conjunta y estrategia de extensión](../test_separation_2D2C_B1_4_2026-11-04/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-04 |
| [B2.1: protocolo de evidencia independiente](../test_separation_2D2C_B2_1_2026-11-04/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-04 |
| [B2.2: identidades y validador PEI-1](../test_separation_2D2C_B2_2_2026-11-04/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-04 |
| [B2.3: evaluación independiente de evidencia histórica H/T](../test_separation_2D2C_B2_3_2026-11-04/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-04 |
| [B2.4: complementos funcionales independientes F](../test_separation_2D2C_B2_4_2026-11-04/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-04 |
| [B2.5: integración y validación final de PEI-1](../test_separation_2D2C_B2_5_2026-11-04/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-04 |
| [Plan de separación de pruebas históricas y actuales](../test_separation_plan_2026-11-03/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-03 |
| [Diagnósticos originales de Tr0, sin gráficas](../tr0_diagnostics.md) | Tr0 | Auditoría/validación documentada | referencia_historica; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Tr4 — Comparación visual y cuantitativa de E2 y F2](../tr4_E2_F2_trajectory_comparison.md) | Tr4 | Documento científico/técnico de su revisión | comparador_seleccionado_de_revision_previa; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Tr4 — Diagnóstico E2–F2 frente a SICAM: informe completado](../tr4_E2_F2_trajectory_comparison_completed.md) | Tr4 | Documento científico/técnico de su revisión | comparador_seleccionado_de_revision_previa; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Tr4 — Visualización de casos nuevos acumulados por año](../tr4_annual_accumulation_visualization.md) | Tr4 | Documento científico/técnico de su revisión | validacion_activa_contextual; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Tr4: auditoría de plausibilidad epidemiológica de M1-B y M3](../tr4_epidemiological_plausibility.md) | Tr4 | Documento científico/técnico de su revisión | validacion_activa_contextual; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Tr4: compatibilidad entre condiciones iniciales, progresiones e incidencias SICAM](../tr4_initial_conditions_progression_compatibility.md) | Tr4 | Documento científico/técnico de su revisión | validacion_activa_contextual; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Tr4: reconstrucción retrospectiva mediante mínimos cuadrados](../tr4_retrospective_least_squares.md) | Tr4 | Documento científico/técnico de su revisión | implementacion_historica_preservada; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Tr4 — Selector de población vacunada](../tr4_vaccination_population_selector.md) | Tr4 | Documento científico/técnico de su revisión | validacion_activa_contextual; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Tr4 — Estudio preliminar de vacunación por quinquenio](../tr4_vaccination_quinquennial_study.md) | Tr4 | Documento científico/técnico de su revisión | validacion_activa_contextual; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Tr4 — Auditoría científica y técnica de la vacunación](../tr4_vaccination_scientific_audit.md) | Tr4 | Auditoría/validación documentada | validacion_activa_contextual; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Validación de transmission.py](../transmission_validation.md) | Compartido / ciencia, validación o mantenimiento | Auditoría/validación documentada | referencia_historica; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Validación de waning.py](../waning_validation.md) | Anticuerpos | Auditoría/validación documentada | referencia_historica; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |

## Rutas antiguas: destinos actuales verificados

Los enlaces históricos dentro de los documentos no se editaron. Markdown no aplica resolve_result_path(); aquí se enlaza directamente la ubicación física actual. Para una referencia de directorio se muestra una entrada existente del paquete, no una copia ni una equivalencia de archivo inventada.

<details>
<summary>Tr4 — Visualización de casos nuevos acumulados por año — 16 referencias</summary>

Fuente: [Tr4 — Visualización de casos nuevos acumulados por año](../tr4_annual_accumulation_visualization.md).

| Referencia antigua (texto conservado) | Destino actual |
|---|---|
| `../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/HPV_f_annual_accumulation.png` | [results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/HPV_f_annual_accumulation.png](../../results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/HPV_f_annual_accumulation.png) |
| `../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/HPV_f_annual_accumulation.pdf` | [results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/HPV_f_annual_accumulation.pdf](../../results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/HPV_f_annual_accumulation.pdf) |
| `../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/HPV_f_annual_accumulation.svg` | [results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/HPV_f_annual_accumulation.svg](../../results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/HPV_f_annual_accumulation.svg) |
| `../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/LSIL_annual_accumulation.png` | [results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/LSIL_annual_accumulation.png](../../results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/LSIL_annual_accumulation.png) |
| `../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/LSIL_annual_accumulation.pdf` | [results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/LSIL_annual_accumulation.pdf](../../results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/LSIL_annual_accumulation.pdf) |
| `../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/LSIL_annual_accumulation.svg` | [results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/LSIL_annual_accumulation.svg](../../results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/LSIL_annual_accumulation.svg) |
| `../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/HSIL_annual_accumulation.png` | [results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/HSIL_annual_accumulation.png](../../results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/HSIL_annual_accumulation.png) |
| `../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/HSIL_annual_accumulation.pdf` | [results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/HSIL_annual_accumulation.pdf](../../results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/HSIL_annual_accumulation.pdf) |
| `../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/HSIL_annual_accumulation.svg` | [results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/HSIL_annual_accumulation.svg](../../results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/HSIL_annual_accumulation.svg) |
| `../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/CC_annual_accumulation.png` | [results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/CC_annual_accumulation.png](../../results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/CC_annual_accumulation.png) |
| `../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/CC_annual_accumulation.pdf` | [results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/CC_annual_accumulation.pdf](../../results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/CC_annual_accumulation.pdf) |
| `../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/CC_annual_accumulation.svg` | [results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/CC_annual_accumulation.svg](../../results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/CC_annual_accumulation.svg) |
| `../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/annual_comparison.csv` | [results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/annual_comparison.csv](../../results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/annual_comparison.csv) |
| `../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/annual_cumulative_curves.csv` | [results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/annual_cumulative_curves.csv](../../results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/annual_cumulative_curves.csv) |
| `../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/endpoint_checks.csv` | [results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/endpoint_checks.csv](../../results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/endpoint_checks.csv) |
| `../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/verification.json` | [results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/verification.json](../../results/Tr4/historico/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/verification.json) |

</details>

<details>
<summary>Tr4: auditoría de plausibilidad epidemiológica de M1-B y M3 — 5 referencias</summary>

Fuente: [Tr4: auditoría de plausibilidad epidemiológica de M1-B y M3](../tr4_epidemiological_plausibility.md).

| Referencia antigua (texto conservado) | Destino actual |
|---|---|
| `../results/tr4_epidemiological_plausibility/audit_20261109_34f12ab0/` | [results/Tr4/pruebas/tr4_epidemiological_plausibility/audit_20261109_34f12ab0/summary.json](../../results/Tr4/pruebas/tr4_epidemiological_plausibility/audit_20261109_34f12ab0/summary.json) |
| `../results/tr4_epidemiological_plausibility/audit_20261109_34f12ab0/` | [results/Tr4/pruebas/tr4_epidemiological_plausibility/audit_20261109_34f12ab0/summary.json](../../results/Tr4/pruebas/tr4_epidemiological_plausibility/audit_20261109_34f12ab0/summary.json) |
| `results/tr4_temporal_weighted_calibration/run_20261109_76b69df2/B_temporal/` | [results/Tr4/historico/tr4_temporal_weighted_calibration/run_20261109_76b69df2/B_temporal/accumulation_endpoint_checks.csv](../../results/Tr4/historico/tr4_temporal_weighted_calibration/run_20261109_76b69df2/B_temporal/accumulation_endpoint_checks.csv) |
| `results/tr4_time_varying_progression/run_20261109_5a73c9e1/M3/` | [results/Tr4/historico/tr4_time_varying_progression/run_20261109_5a73c9e1/M3/accumulation_endpoint_checks.csv](../../results/Tr4/historico/tr4_time_varying_progression/run_20261109_5a73c9e1/M3/accumulation_endpoint_checks.csv) |
| `results/tr4_epidemiological_plausibility/audit_20261109_34f12ab0/` | [results/Tr4/pruebas/tr4_epidemiological_plausibility/audit_20261109_34f12ab0/annual_flows.csv](../../results/Tr4/pruebas/tr4_epidemiological_plausibility/audit_20261109_34f12ab0/annual_flows.csv) |

</details>

<details>
<summary>Tr4: compatibilidad entre condiciones iniciales, progresiones e incidencias SICAM — 3 referencias</summary>

Fuente: [Tr4: compatibilidad entre condiciones iniciales, progresiones e incidencias SICAM](../tr4_initial_conditions_progression_compatibility.md).

| Referencia antigua (texto conservado) | Destino actual |
|---|---|
| `../results/tr4_initial_conditions_progression_compatibility/audit_20261110_bb813266/` | [results/Tr4/pruebas/tr4_initial_conditions_progression_compatibility/audit_20261110_bb813266/checks.json](../../results/Tr4/pruebas/tr4_initial_conditions_progression_compatibility/audit_20261110_bb813266/checks.json) |
| `results/tr4_zero_initial_vaccination/run_20261110_72e9b4a6/` | [results/Tr4/historico/tr4_zero_initial_vaccination/run_20261110_72e9b4a6/source_hashes.json](../../results/Tr4/historico/tr4_zero_initial_vaccination/run_20261110_72e9b4a6/source_hashes.json) |
| `results/tr4_initial_conditions_progression_compatibility/audit_20261110_bb813266/` | [results/Tr4/pruebas/tr4_initial_conditions_progression_compatibility/audit_20261110_bb813266/annual_source_decomposition.csv](../../results/Tr4/pruebas/tr4_initial_conditions_progression_compatibility/audit_20261110_bb813266/annual_source_decomposition.csv) |

</details>

<details>
<summary>Tr4 — Selector de población vacunada — 8 referencias</summary>

Fuente: [Tr4 — Selector de población vacunada](../tr4_vaccination_population_selector.md).

| Referencia antigua (texto conservado) | Destino actual |
|---|---|
| `../results/tr4_vaccination_population_selector/validation_20261109/historical_population_policy.json` | [results/Tr4/pruebas/tr4_vaccination_population_selector/validation_20261109/historical_population_policy.json](../../results/Tr4/pruebas/tr4_vaccination_population_selector/validation_20261109/historical_population_policy.json) |
| `../results/tr4_vaccination_population_selector/validation_20261109/vaccination_rates_2016_2040.csv` | [results/Tr4/pruebas/tr4_vaccination_population_selector/validation_20261109/vaccination_rates_2016_2040.csv](../../results/Tr4/pruebas/tr4_vaccination_population_selector/validation_20261109/vaccination_rates_2016_2040.csv) |
| `../results/tr4_vaccination_population_selector/validation_20261109/annual_incidence_comparison.csv` | [results/Tr4/pruebas/tr4_vaccination_population_selector/validation_20261109/annual_incidence_comparison.csv](../../results/Tr4/pruebas/tr4_vaccination_population_selector/validation_20261109/annual_incidence_comparison.csv) |
| `../results/tr4_vaccination_population_selector/validation_20261109/annual_incidence.png` | [results/Tr4/pruebas/tr4_vaccination_population_selector/validation_20261109/annual_incidence.png](../../results/Tr4/pruebas/tr4_vaccination_population_selector/validation_20261109/annual_incidence.png) |
| `../results/tr4_vaccination_population_selector/validation_20261109/comparison_summary.json` | [results/Tr4/pruebas/tr4_vaccination_population_selector/validation_20261109/comparison_summary.json](../../results/Tr4/pruebas/tr4_vaccination_population_selector/validation_20261109/comparison_summary.json) |
| `../results/tr4_vaccination_population_selector/validation_20261109/state_trajectories.png` | [results/Tr4/pruebas/tr4_vaccination_population_selector/validation_20261109/state_trajectories.png](../../results/Tr4/pruebas/tr4_vaccination_population_selector/validation_20261109/state_trajectories.png) |
| `../results/tr4_vaccination_population_selector/validation_20261109/focused_tests.txt` | [results/Tr4/pruebas/tr4_vaccination_population_selector/validation_20261109/focused_tests.txt](../../results/Tr4/pruebas/tr4_vaccination_population_selector/validation_20261109/focused_tests.txt) |
| `../results/tr4_vaccination_population_selector/validation_20261109/preservation_check.json` | [results/Tr4/pruebas/tr4_vaccination_population_selector/validation_20261109/preservation_check.json](../../results/Tr4/pruebas/tr4_vaccination_population_selector/validation_20261109/preservation_check.json) |

</details>

<details>
<summary>Tr4 — Estudio preliminar de vacunación por quinquenio — 4 referencias</summary>

Fuente: [Tr4 — Estudio preliminar de vacunación por quinquenio](../tr4_vaccination_quinquennial_study.md).

| Referencia antigua (texto conservado) | Destino actual |
|---|---|
| `../results/tr4_vaccination_quinquennial_study/study_20261109/annual_quinquennial_comparison.csv` | [results/Tr4/pruebas/tr4_vaccination_quinquennial_study/study_20261109/annual_quinquennial_comparison.csv](../../results/Tr4/pruebas/tr4_vaccination_quinquennial_study/study_20261109/annual_quinquennial_comparison.csv) |
| `../results/tr4_vaccination_quinquennial_study/study_20261109/` | [results/Tr4/pruebas/tr4_vaccination_quinquennial_study/study_20261109/delivery_validation.json](../../results/Tr4/pruebas/tr4_vaccination_quinquennial_study/study_20261109/delivery_validation.json) |
| `../results/tr4_vaccination_quinquennial_study/study_20261109/study_checks.json` | [results/Tr4/pruebas/tr4_vaccination_quinquennial_study/study_20261109/study_checks.json](../../results/Tr4/pruebas/tr4_vaccination_quinquennial_study/study_20261109/study_checks.json) |
| `results/tr4_vaccination_quinquennial_study/study_20261109/` | [results/Tr4/pruebas/tr4_vaccination_quinquennial_study/study_20261109/age_group_inventory.csv](../../results/Tr4/pruebas/tr4_vaccination_quinquennial_study/study_20261109/age_group_inventory.csv) |

</details>

<details>
<summary>Tr4 — Auditoría científica y técnica de la vacunación — 11 referencias</summary>

Fuente: [Tr4 — Auditoría científica y técnica de la vacunación](../tr4_vaccination_scientific_audit.md).

| Referencia antigua (texto conservado) | Destino actual |
|---|---|
| `../results/tr4_vaccination_scientific_audit/audit_20261106/` | [results/Tr4/pruebas/tr4_vaccination_scientific_audit/audit_20261106/audit_checks.json](../../results/Tr4/pruebas/tr4_vaccination_scientific_audit/audit_20261106/audit_checks.json) |
| `../results/tr4_vaccination_scientific_audit/audit_20261106/historical_conversion.csv` | [results/Tr4/pruebas/tr4_vaccination_scientific_audit/audit_20261106/historical_conversion.csv](../../results/Tr4/pruebas/tr4_vaccination_scientific_audit/audit_20261106/historical_conversion.csv) |
| `../results/tr4_vaccination_scientific_audit/audit_20261106/annual_boundaries.csv` | [results/Tr4/pruebas/tr4_vaccination_scientific_audit/audit_20261106/annual_boundaries.csv](../../results/Tr4/pruebas/tr4_vaccination_scientific_audit/audit_20261106/annual_boundaries.csv) |
| `../results/tr4_vaccination_scientific_audit/audit_20261106/candidate_vaccination_summary.csv` | [results/Tr4/pruebas/tr4_vaccination_scientific_audit/audit_20261106/candidate_vaccination_summary.csv](../../results/Tr4/pruebas/tr4_vaccination_scientific_audit/audit_20261106/candidate_vaccination_summary.csv) |
| `../results/tr4_vaccination_scientific_audit/audit_20261106/archived_Vf0_sensitivity.csv` | [results/Tr4/pruebas/tr4_vaccination_scientific_audit/audit_20261106/archived_Vf0_sensitivity.csv](../../results/Tr4/pruebas/tr4_vaccination_scientific_audit/audit_20261106/archived_Vf0_sensitivity.csv) |
| `../results/tr4_vaccination_scientific_audit/audit_20261106/close_J_vaccination_pairs.csv` | [results/Tr4/pruebas/tr4_vaccination_scientific_audit/audit_20261106/close_J_vaccination_pairs.csv](../../results/Tr4/pruebas/tr4_vaccination_scientific_audit/audit_20261106/close_J_vaccination_pairs.csv) |
| `../results/tr4_vaccination_scientific_audit/audit_20261106/saved_vaccination_trajectories.csv` | [results/Tr4/pruebas/tr4_vaccination_scientific_audit/audit_20261106/saved_vaccination_trajectories.csv](../../results/Tr4/pruebas/tr4_vaccination_scientific_audit/audit_20261106/saved_vaccination_trajectories.csv) |
| `../results/tr4_vaccination_scientific_audit/audit_20261106/vaccination_tests.txt` | [results/Tr4/pruebas/tr4_vaccination_scientific_audit/audit_20261106/vaccination_tests.txt](../../results/Tr4/pruebas/tr4_vaccination_scientific_audit/audit_20261106/vaccination_tests.txt) |
| `../results/tr4_vaccination_scientific_audit/audit_20261106/preservation_manifest.json` | [results/Tr4/pruebas/tr4_vaccination_scientific_audit/audit_20261106/preservation_manifest.json](../../results/Tr4/pruebas/tr4_vaccination_scientific_audit/audit_20261106/preservation_manifest.json) |
| `../results/tr4_vaccination_scientific_audit/audit_20261106/audit_checks.json` | [results/Tr4/pruebas/tr4_vaccination_scientific_audit/audit_20261106/audit_checks.json](../../results/Tr4/pruebas/tr4_vaccination_scientific_audit/audit_20261106/audit_checks.json) |
| `../results/tr4_vaccination_scientific_audit/audit_20261106/archived_column_dependencies.csv` | [results/Tr4/pruebas/tr4_vaccination_scientific_audit/audit_20261106/archived_column_dependencies.csv](../../results/Tr4/pruebas/tr4_vaccination_scientific_audit/audit_20261106/archived_column_dependencies.csv) |

</details>


Los fragmentos de línea/anclas y la referencia MATLAB externa identificada en B0 conservan su contexto; no se incorporan enlaces externos no verificados. No se ejecutaron validadores científicos al crear esta navegación.
