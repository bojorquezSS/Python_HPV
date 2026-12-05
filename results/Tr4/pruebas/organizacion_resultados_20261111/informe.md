# Reorganizaci?n de resultados de Tr4 ? 11 de noviembre de 2026

Se trasladaron **25 directorios y 1.890 archivos**, reutilizando la clasificaci?n de las auditor?as anteriores. Todos conservan tama?o, contenido y SHA-256. No se separaron comparadores, figuras ni configuraciones. No se movi? ni archiv? c?digo de src/, examples/ o tests/, ni se reorganiz? documentaci?n general o archivos de migraci?n.

## Estructura final

```text
results/Tr4/
  calibracion/
    F1/run_20261110_9d6a31f4/
      F1/  F2/  reference_E1/  reference_E2/  figures/
      ...CSV, JSON, contratos y dem?s archivos originales
    G/run_20261110_G01/
      G/  F1/  F2/  E2/  figures/
      ...CSV, JSON, contratos y dem?s archivos originales
  pruebas/
    ...diagn?sticos, sensibilidad, validaci?n y auditor?a de esta fase
  historico/
    ...calibraciones y experimentos cerrados completos
  simulaciones/
    F1/<ejecucion>/figures/
    G/<ejecucion>/figures/
  retrospectivo/
    ...reservado para futuras reconstrucciones
```

Las reconstrucciones retrospectivas ya cerradas se conservaron en historico/retrospective_reconstruction/. No se gener? ninguna reconstrucci?n nueva. Las simulaciones previas, sus figuras y sus manifiestos permanecen intactos.

## Inventario de movimientos

| Categor?a | Ruta anterior | Ruta nueva | Archivos |
|---|---|---|---:|
| pruebas | `results/tr4_stage2_initial_conditions/` | `results/Tr4/pruebas/tr4_stage2_initial_conditions/` | 13 |
| pruebas | `results/tr4_stage2_discrepancy/` | `results/Tr4/pruebas/tr4_stage2_discrepancy/` | 20 |
| pruebas | `results/tr4_constant_progression_audit/` | `results/Tr4/pruebas/tr4_constant_progression_audit/` | 3 |
| pruebas | `results/tr4_vaccination_scientific_audit/` | `results/Tr4/pruebas/tr4_vaccination_scientific_audit/` | 12 |
| pruebas | `results/tr4_vaccination_quinquennial_study/` | `results/Tr4/pruebas/tr4_vaccination_quinquennial_study/` | 8 |
| pruebas | `results/tr4_vaccination_population_selector/` | `results/Tr4/pruebas/tr4_vaccination_population_selector/` | 13 |
| pruebas | `results/tr4_epidemiological_plausibility/` | `results/Tr4/pruebas/tr4_epidemiological_plausibility/` | 24 |
| pruebas | `results/tr4_initial_conditions_progression_compatibility/` | `results/Tr4/pruebas/tr4_initial_conditions_progression_compatibility/` | 10 |
| pruebas | `docs/tr4_figures/` | `results/Tr4/pruebas/validacion_modelo/` | 14 |
| historico | `results/retrospective_reconstruction/` | `results/Tr4/historico/retrospective_reconstruction/` | 98 |
| historico | `results/tr4_stage2_pl_calibration/` | `results/Tr4/historico/tr4_stage2_pl_calibration/` | 19 |
| historico | `results/tr4_stage2_joint_least_squares/` | `results/Tr4/historico/tr4_stage2_joint_least_squares/` | 32 |
| historico | `results/tr4_stage2_constrained_calibration/` | `results/Tr4/historico/tr4_stage2_constrained_calibration/` | 54 |
| historico | `results/tr4_constant_progression_calibration/` | `results/Tr4/historico/tr4_constant_progression_calibration/` | 54 |
| historico | `results/tr4_joint_calibration/` | `results/Tr4/historico/tr4_joint_calibration/` | 145 |
| historico | `results/tr4_time_varying_beta/` | `results/Tr4/historico/tr4_time_varying_beta/` | 63 |
| historico | `results/tr4_temporal_weighted_calibration/` | `results/Tr4/historico/tr4_temporal_weighted_calibration/` | 92 |
| historico | `results/tr4_time_varying_progression/` | `results/Tr4/historico/tr4_time_varying_progression/` | 86 |
| historico | `results/tr4_zero_initial_vaccination/` | `results/Tr4/historico/tr4_zero_initial_vaccination/` | 92 |
| historico | `results/tr4_fixed_epidemiological_initial_conditions/` | `results/Tr4/historico/tr4_fixed_epidemiological_initial_conditions/` | 120 |
| historico | `results/tr4_epidemiological_seed_time_varying_progression/` | `results/Tr4/historico/tr4_epidemiological_seed_time_varying_progression/` | 164 |
| historico | `results/tr4_four_transmission_blocks_experiment_E/` | `results/Tr4/historico/tr4_four_transmission_blocks_experiment_E/` | 261 |
| historico | `results/tr4_E2_F2_trajectory_comparison/` | `results/Tr4/historico/tr4_E2_F2_trajectory_comparison/` | 29 |
| calibracion | `results/tr4_four_progression_blocks_experiment_F/` | `results/Tr4/calibracion/F1/` | 257 |
| calibracion | `results/tr4_joint_epidemiological_CI_experiment_G/` | `results/Tr4/calibracion/G/` | 207 |

Totales: **pruebas 117**, **historico 1.309**, **calibracion 464**. F conserva 257 archivos y G 207, incluidas las copias originales de sus comparadores. La presencia de F2/E1/E2 como comparadores dentro de estos paquetes no los convierte en candidatos principales seleccionados.

El inventario de paquetes y ejecuciones est? en [final_inventory.json](final_inventory.json). El registro por archivo contiene ruta anterior, nueva, tama?o y SHA-256 previo/posterior: [moves.csv](moves.csv) y [moves.json](moves.json). El [diario f?sico](physical_moves.jsonl) registra cada movimiento sin sobrescritura ni combinaci?n de destinos.

## Figuras y enlaces hist?ricos

Se preservaron todos los sufijos internos y nombres PNG originales. Los paquetes F/G mantienen su figures/ y todos los comparadores en el lugar relativo original. Por confirmaci?n expresa de la investigadora, los paquetes antiguos que nunca tuvieron figures/ conservan sus figuras en sus ubicaciones internas originales. No se cre? ninguna carpeta global de figuras.

Las nuevas simulaciones usan estrictamente simulaciones/<candidato>/<ejecucion>/figures/, junto a sus CSV, JSON y configuraci?n. Los doce PNG nuevos se verificaron y sus hashes constan en los manifiestos de cada ejecuci?n.

Los contratos, configuraciones, par?metros, manifiestos congelados y reportes archivados no se reescribieron. Sus rutas hist?ricas pueden localizarse mediante el [?ndice navegable](indice_rutas.md), [historical_links.json](historical_links.json) y hpv.utils.result_paths.resolve_result_path(). La documentaci?n general sigue sin cambios; para navegar a los archivos trasladados desde enlaces antiguos debe utilizarse el ?ndice o el resolvedor, sin alterar las fuentes documentales.

## Dependencias de F1, G y el ejecutor seleccionado

Los par?metros f?sicos originales siguen en los mismos archivos, ahora bajo:

```text
results/Tr4/calibracion/F1/run_20261110_9d6a31f4/F1/selected_solution.json
results/Tr4/calibracion/G/run_20261110_G01/G/selected_solution.json
```

F reutiliza E y los proveedores compartidos; G reutiliza F. La cadena de preparaci?n conserva las funciones existentes de demograf?a, vacunaci?n, estados y acumuladores. Las referencias E/D/B y M0/M1/M3 se resuelven en sus paquetes hist?ricos correspondientes.

Los cuatro archivos temporales siguen juntos, sin duplicaci?n ni modificaci?n:

```text
results/Tr4/historico/tr4_temporal_weighted_calibration/run_20261109_76b69df2/
  common_configuration.json
  observations_all_fit.csv
  scales.csv
  external_input_nodes.csv
```

Sus rutas anteriores siguen admitidas por el resolvedor. El control de SHA de common_configuration.json y la consistencia de observaciones, denominadores, escalas y nodos externos se mantienen.

Se realizaron adaptaciones exclusivamente de rutas en **28 archivos Python existentes**, sin moverlos ni reclasificarlos. El detalle y sus hashes anteriores/posteriores est?n en [route_edits.json](route_edits.json). Incluyen lectores hist?ricos y expectativas de ubicaci?n de pruebas; no se cambiaron tolerancias, observaciones, cifras de referencia ni hashes congelados.

Las **11 fuentes fijadas por F/G se conservaron byte por byte**, incluidos F, E, G, el integrador M3, ecuaciones, condiciones iniciales, protocolos y pruebas fijadas por sus contratos. Para conservar esas fuentes, bind_tr4_result_references() actualiza ?nicamente un conjunto expl?cito de constantes Path en m?dulos ya cargados. Se invoca en la preparaci?n com?n de entradas y en el ejecutor seleccionado; no reemplaza funciones num?ricas ni arrays.

Los consumidores hist?ricos que accedan a constantes de referencia antes de preparar entradas pueden llamar expl?citamente a bind_tr4_result_references() despu?s de importar el m?dulo. Las operaciones originales de calibraci?n y generaci?n de reportes comparativos permanecen separadas; no se ejecutaron para esta reorganizaci?n.

## Verificaciones por grupos

Antes y despu?s de cada grupo se comprobaron las dependencias de ambos candidatos, reproduciendo sus simulaciones con optimizaci?n y generaci?n de semillas bloqueadas. Cada directorio tuvo adem?s controles de tama?o/SHA inmediatamente antes y despu?s de su movimiento.

- [Dependencias previas](dependencies_before.json).
- Pruebas: [antes](pre_group_0.json) y [despu?s](post_group_0.json).
- Hist?rico: [antes](pre_group_1.json) y [despu?s](post_group_1.json).
- Calibraci?n: [antes](pre_group_2.json) y [despu?s](post_group_2.json).

Se cotejaron los **3.486 archivos originales inventariados**. La [verificaci?n final](verification_final.json) confirma todos los resultados preservados y las ?nicas revisiones de rutas autorizadas. Ecuaciones, par?metros, datos, documentaci?n general, resultados Tr0/Tr6/Tr8, antibodies y los 80 archivos de simulaciones Tr4 previas permanecen intactos. Los inventarios y referencias previos se conservan en before_files.json, planned_moves.json y references_before.json.

## Reproducciones finales con el ejecutor seleccionado

Ambos comandos terminaron con c?digo cero, sin recalibraci?n y usando las tolerancias estrictas archivadas: LSODA, rtol=1e-11, atol=1e-14 y max_step=0.2.

```powershell
.\.venv\Scripts\python.exe -B -X utf8 -m hpv.models.tr4.selected_simulation --calibration F1
.\.venv\Scripts\python.exe -B -X utf8 -m hpv.models.tr4.selected_simulation --calibration G
```

| Candidato | Ejecuci?n nueva | Diferencia m?xima de estados | Incidencias comparables | Acumulaciones |
|---|---|---:|---:|---:|
| F1 | `results/Tr4/simulaciones/F1/run_20261111T224349_902883Z_3f3e01fb/` | 0 | 0 | 0 |
| G | `results/Tr4/simulaciones/G/run_20261111T224406_997030Z_9e557ee6/` | 0 | 0 | 0 |

Tambi?n coincidieron exactamente los tiempos, calendarios, estados frontera y objetivos. Se verificaron las 801 filas de ocho estados, las 32 predicciones anuales y las 31 observaciones comparables. Cada ejecuci?n incluye verification.json, configuraci?n, par?metros, procedencia, hashes, manifiesto y seis figuras locales.

## Pruebas: fallos nuevos e hist?ricos

Se ejecutaron **217 pruebas**. Los comandos, c?digos de salida y logs est?n en [checks.json](checks.json).

| Grupo | Pruebas | Resultado |
|---|---:|---|
| Tr4, incluidas las nuevas pruebas de traslado y el ejecutor seleccionado | 199 | Todas pasaron. |
| Compatibilidad de rutas de la fase anterior | 5 | Todas pasaron. |
| Modos de demograf?a compartidos | 7 | Persisten tres subcasos hist?ricos en un m?todo. |
| Demograf?a diferenciada compartida | 6 | Persisten seis subcasos hist?ricos en un m?todo. |

**La suite completa sigue teniendo nueve subcasos fallidos hist?ricos, y no se detectaron fallos nuevos.** Sus identificadores coinciden exactamente con docs/results_reorganization_tr0_tr6_tr8_20261111/preexisting_tr4_regression_failures.json. No se omitieron ni relajaron esas aserciones. Se mantuvieron las referencias num?ricas y sus bytes; no se intervino en las discrepancias cient?ficas previas para obtener una suite verde.

## Elementos conservados fuera del traslado

- results/retrospective_lsoda_validation/ y los archivos de migraci?n LSODA/RK4/solve_ivp de la ra?z de results/ permanecen en su ubicaci?n original, por la instrucci?n expresa de no reorganizar migraciones.
- Los paquetes hist?ricos conjuntos de poblaci?n, demograf?a, l?nea base Tr6/Tr8 y separaci?n/integridad de pruebas permanecen en docs/. No se fragmentaron sus referencias compartidas o congeladas.
- No se movieron ni archivaron archivos de src/, examples/ o tests/. Solo se adaptaron referencias de rutas necesarias y se a?adi? una prueba focalizada de traslado.

La reorganizaci?n de resultados Tr4 termina en esta fase; no se inicia la reorganizaci?n del c?digo.
