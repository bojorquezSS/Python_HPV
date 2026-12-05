# Cierre A2: organización lógica de results/

Fecha: 12 de noviembre de 2026, America/Hermosillo. **Organización temática terminada; cero movimientos físicos.** B0 no iniciada.

Se conserva íntegra la fase A1. El [catálogo principal](../README.md) mantiene sus ámbitos [compartida](../compartida/README.md) y [retrospectivo Tr4](../retrospectivo_tr4/README.md). Sus enlaces relativos permiten consultar los 30 archivos originales en sus ubicaciones físicas: veinte archivos sueltos y un paquete retrospectivo con nueve NPZ y summary.json. No hay copias científicas, symlinks ni accesos directos.

## Decisión definitiva sobre los seis grupos

| Grupo | Archivos | Decisión y dependencia |
|---|---:|---|
| A2-1 — Logs LSODA y RK4 | 8 | Conservados por compatibilidad histórica. Resolver consultas de docs/lsoda_migration.md, su patrón results/lsoda_*, y verificadores congelados que leen hashes por ruta antigua. |
| A2-2 — Logs solve_ivp | 3 | Conservados por compatibilidad histórica. Conservar referencias de docs/solve_ivp_lsoda_validation.md y docs/lsoda_closure_2026-11-05/classification_77.md; probar lectura de revisión histórica. |
| A2-3 — Logs retrospectivos | 4 | Conservados por compatibilidad histórica. Mantener enlace de docs/retrospective_lsoda_migration.md al log final; nunca trasladar ni dividir el directorio de nueve NPZ y summary. |
| A2-4 — JSON de comparación solve_ivp | 1 | Conservados por compatibilidad histórica. docs/validate_solve_ivp_lsoda.py escribe esta ruta directamente; docs/solve_ivp_lsoda_validation.md la enlaza. Compatibilidad de lectura y protección contra regeneración, sin ejecutar el validador. |
| A2-5 — Clasificación histórica de pruebas solve_ivp | 1 | Conservados por compatibilidad histórica. Preservar concordancia con solve_ivp_full_tests.txt y classification_77.md, multiconjunto de fallos y referencias de inventarios; no sustituir la línea base actual de 91 eventos. |
| A2-6 — Identidad de fuentes de migración | 1 | Conservados por compatibilidad histórica. Conservar bytes y hashes internos de la revisión anterior; no regenerar contra fuentes activas. Mantener las referencias y el verificador histórico de rutas originales. |

Todos los grupos quedan **conservados por compatibilidad histórica**. Sus destinos físicos propuestos en A1 dejan de ser traslados pendientes; A1 permanece como evidencia de la propuesta anterior y esta decisión de cierre la sustituye exclusivamente en ese punto. [group_dispositions.json](group_dispositions.json) registra cada uno de los 18 archivos con ubicación conservada, hash, tamaño, consumidores y referencias a manifiestos.

Los verificadores congelados de etapa 6/A0 leen rutas desde inventarios y aplican ROOT / ruta. Las referencias documentales incluyen enlaces individuales y patrones results/lsoda_*. El JSON de comparación solve_ivp tiene un escritor con ruta directa; su herramienta no se ejecutó. La clasificación de fallos y la identidad de fuentes conservan revisiones históricas, sin actualizar hashes internos ni equipararlas con la línea base actual. Mantener las ubicaciones evita modificar lectores, inventarios, documentos o expectativas.

Además, results/lsoda_validation.json, results/odeint_interface_baseline.npz y results/retrospective_lsoda_validation/ siguen físicamente protegidos por test_migration_artifacts_are_not_relocated. El directorio retrospectivo se mantiene íntegro, no se reparte entre ejecuciones ni se mueve a Tr4/retrospectivo/.

## Los veinte archivos que permanecen en la raíz

- `results/lsoda_current_sources.json`
- `results/lsoda_differentiated_tests.txt`
- `results/lsoda_final_focused.txt`
- `results/lsoda_full_tests.txt`
- `results/lsoda_initial_tests.txt`
- `results/lsoda_scientific_tests.txt`
- `results/lsoda_tests.txt`
- `results/lsoda_tr0_tests.txt`
- `results/lsoda_validation.json`
- `results/odeint_interface_baseline.npz`
- `results/retrospective_lsoda_comparison_run.txt`
- `results/retrospective_lsoda_final_tests.txt`
- `results/retrospective_lsoda_focused_tests.txt`
- `results/retrospective_lsoda_initial_tests.txt`
- `results/rk4_regression_tests.txt`
- `results/solve_ivp_focused_tests.txt`
- `results/solve_ivp_full_tests.txt`
- `results/solve_ivp_initial_focused.txt`
- `results/solve_ivp_lsoda_validation.json`
- `results/solve_ivp_test_classification.json`

## Verificación y alcance

Se comprobaron los 30 originales contra catalog.json: ubicación, existencia, tamaño, SHA-256 y presencia/resolución de su enlace relativo en el índice correspondiente. También se comprobaron los enlaces Markdown de los índices y del informe A1, y las huellas de las 16 evidencias/índices registradas por el manifiesto A1 de entrega. Ese manifiesto se conserva, sin cambiar sus estados históricos ni sobrescribirlo.

Se verificaron las identidades histórica, recuperada y activa de etapa 6 con el verificador existente. No se repitieron la auditoría completa A0/A1, simulaciones, suite, calibraciones, optimizaciones, semillas ni validadores con escrituras. Las comprobaciones previas de las once fuentes F/G, paquetes seleccionados, 49 referencias Tr6/Tr8 y equivalencias de rutas se conservan como evidencia A1; este cierre no modifica esos archivos ni presenta una nueva comprobación numérica.

Los resolutores resolve_result_path() y bind_tr4_result_references() no se modifican, ni se cambian código científico, resultados, contratos, manifiestos congelados o pruebas. Solo se añaden archivos de cierre en esta subcarpeta; docs/ y examples/ permanecen intactos. [verification.json](verification.json) registra las comprobaciones nuevas y [manifest.json](manifest.json) las huellas de esta entrega.
