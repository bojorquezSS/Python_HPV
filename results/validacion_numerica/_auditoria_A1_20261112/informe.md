# Informe A1: catálogo y protección

Estado: A1 completada; A2 no iniciada. Fecha: 12 de noviembre de 2026, America/Hermosillo.

Se creó únicamente el [catálogo de validación numérica](../README.md), sus índices compartido/retrospectivo y la evidencia propia A1. No se reorganizaron docs ni examples. No se movió, duplicó ni modificó ningún resultado original; tampoco se crearon enlaces simbólicos, accesos directos o nuevas ejecuciones científicas.

## Integridad de entrada

`preflight.json` verifica el inventario A0 completo de 3 617 archivos, las 22 evidencias del manifiesto A0, las 34 del cierre de etapa 6, los 3 981 archivos protegidos y las identidades activa (335 fuentes), histórica (140 fuentes archivadas más 104 canónicas) y recuperada (cinco revisiones). Las once fuentes F/G se contrastan con sus bytes históricos preservados, hashes activos y contratos originales; un hash aislado no se usa como sustituto de la fuente.

## Catálogo y protección

Los tres README ofrecen enlaces relativos a las ubicaciones reales de 30 archivos: veinte sueltos y diez dentro del paquete retrospectivo (nueve NPZ y summary). `catalog.json` conserva ruta histórica, índice consumidor, enlace, tamaño y SHA-256 por archivo. Los tres emplazamientos protegidos por `test_migration_artifacts_are_not_relocated` permanecen sin cambios. Ninguno de los otros 18 archivos se trasladó.

## Revisión individual y consumidores

`individual_review.json` revisa por separado los 18 archivos, con consumidores efectivos, referencias documentales y de manifiestos, ubicación propuesta, hashes, riesgo y condiciones. `references.csv` conserva archivo/línea de las referencias verificadas en A0, distinguiendo evidencia congelada de coincidencias candidatas por basename. El análisis se reutiliza después de comprobar los hashes del snapshot; no se rehízo la clasificación completa.

Además de los enlaces documentales de las migraciones, hay lectores reales construidos dinámicamente: `docs/code_reorganization_stage6_20261111/finalize.py` y `docs/remaining_organization_A0_20261112/close_audit.py` leen inventarios congelados y aplican `ROOT / p` y SHA-256. Los 18 archivos están cubiertos por esos inventarios. El validador solve_ivp escribe directamente `results/solve_ivp_lsoda_validation.json`; se registra como escritor, no como un lector de producción. Los otros validadores también tienen escrituras en evidencia protegida; no se ejecutó ninguno.

Por tanto, **ninguno de los 18 archivos es un traslado directo demostrado**. La ausencia de un import no elimina contratos de ubicación. Las referencias de `docs/lsoda_migration.md` incluyen también `results/lsoda_*`; hay que conservar el patrón de consulta y no solo enlaces individuales. El JSON de clasificación solve_ivp se relaciona con su log completo y con `docs/lsoda_closure_2026-11-05/classification_77.md`. Los hashes internos de `lsoda_current_sources.json` son una revisión antigua: no deben actualizarse al código activo.

## Grupos concretos propuestos para A2

| Grupo | Archivos | Descripción |
|---|---:|---|
| A2-1 | 8 | Logs LSODA y RK4 |
| A2-2 | 3 | Logs solve_ivp |
| A2-3 | 4 | Logs retrospectivos |
| A2-4 | 1 | JSON de comparación solve_ivp |
| A2-5 | 1 | Clasificación histórica de pruebas solve_ivp |
| A2-6 | 1 | Identidad de fuentes de migración |

Los destinos archivo por archivo y sus referencias están en `A2_groups.csv/.json`. Las rutas destino son propuestas; no se han creado carpetas de ejecuciones ni movido resultados. Los tres emplazamientos bloqueados quedan excluidos de esos grupos.

Para autorizar cualquier grupo deben preservarse bytes/tamaño y trazabilidad de ruta, sin modificar inventarios ni verificadores congelados. Una equivalencia externa solo funciona si el consumidor la aplica; no arregla `ROOT / p`, `exists()` ni los hashes de inventarios originales. Sin copias, symlinks o cambios a esos verificadores, un traslado físico en el workspace no preserva todavía esos procedimientos. Se recomienda continuar con catálogo si no se demuestra antes una reproducción aislada del layout original y una vía compatible de verificación histórica, sin regeneración científica. A1 no implementa ese mecanismo ni lo da por probado.

## Comprobaciones y límites

El finalizador congelado de etapa 6 también exige un conjunto exacto de archivos en results/. Esa condición describe el snapshot de cierre: la adición autorizada de este catálogo amplía ese conjunto sin cambiar los originales. No debe repetirse el finalizador de cierre como verificador del workspace ampliado. Para comprobar las identidades se usa verify_identity.py y para la protección de originales, los hashes y ubicaciones registrados en preflight.json y verification.json. Este límite debe distinguirse de una alteración científica o de la identidad activa, que no ocurrió.

`verification.json` registra todos los enlaces relativos comprobados, 30 originales referenciados y la comprobación posterior de archivos, tamaños y ubicaciones. `manifest.json` registra todos los archivos nuevos, incluidos los índices, con sus hashes. Se verificó que `resolve_result_path()` y `bind_tr4_result_references()` conservan exactamente sus bytes, mediante la identidad activa y el snapshot protegido.

No hubo simulaciones, calibraciones, optimización, semillas ni suite científica. Se reutiliza la certificación íntegra de etapa 6; no se presenta como una repetición A1 de F1/G o de las 49 referencias. Las rutas dinámicas registradas justifican la cautela; el análisis estático no prueba ausencia absoluta de otros consumidores. No se modificaron las expectativas de pruebas ni las APIs. Se detiene A1 y se requiere nueva autorización para A2.
