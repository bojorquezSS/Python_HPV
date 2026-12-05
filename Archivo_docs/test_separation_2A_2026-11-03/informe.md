# Etapa 2A: integridad histórica

Fecha: 03/11/2026. Implementación aditiva del [plan de separación](../test_separation_plan_2026-11-03/informe.md). No se modificaron producción, pruebas anteriores, `tests/source_lineage.py`, manifiestos históricos ni la línea base Tr6/Tr8.

## 1. Archivos nuevos

1. `tests/integrity_catalog.py`: recolector y CLI de lectura, sin dependencias externas ni importación de modelos.
2. `tests/test_integrity_catalog.py`: diez pruebas sobre referencias temporales.
3. `tests/test_historical_snapshot_integrity.py`: dos pruebas sobre las referencias reales y la cobertura de los conflictos documentados.
4. `docs/test_separation_2A_2026-11-03/informe.md`: este informe.

No se crearon fixtures, manifiestos de expectativas, copias de referencias ni archivos de resultados nuevos. Los resultados detallados se pueden obtener por la CLI en JSON sin escribir en el proyecto.

## 2. Funcionamiento y clasificación

Cada expectativa conserva `manifest`, `section`, `stage`, `path`, `kind`, SHA-256 y tamaño esperados y obtenidos, estado e incidencias. Se comprueba el hash aunque falle el tamaño. Los archivos ausentes, ilegibles, hashes mal formados, tamaños inválidos y JSON inválidos quedan registrados y no interrumpen las demás comprobaciones.

Las clases son:

- `historical`: archivos archivados y manifiestos cuya expectativa está declarada; su discrepancia es un fallo de integridad de esa referencia.
- `current_source`: fuentes Python/MATLAB y empaquetado actuales comparados con etapas históricas. Una diferencia indica trazabilidad por revisar; no demuestra un error científico ni autoriza una modificación.
- `manifest`: manifiesto ausente, ilegible o JSON inválido. Impide verificar sus propias entradas, pero no los demás manifiestos.

Los estados son `passed`, `discrepancy` y `unverified`. Una referencia declarada sin tamaño ni hash queda `unverified`, no aprobada; las ausencias declaradas siempre son discrepancias. El recolector mantiene todas las expectativas, incluso antes/después y múltiples hashes históricos para una misma ruta. No toma automáticamente el hash más reciente como sustituto del antiguo.

La lectura cubre secciones `python` y `new_python`, `historical_sha256`, inventarios before/after, `files`, `outputs`, capturas MATLAB, hashes de manifiestos históricos y referencias a otros manifiestos. Las rutas de capturas previas de las tres revisiones con copias before se reconocen mediante convenciones explícitas documentadas en el código: la comprobación no desaparece si luego falta la copia. Las entradas `before_snapshot` también son obligatorias cuando están declaradas.

Los campos SHA-256 no reconocidos se enumeran como cobertura parcial y hacen fallar la comprobación de cobertura. Ocho hashes de firmas canónicas AST se identifican como `nonfile_digest_fields`: no son hashes de archivos y no se presentan como verificados por este recolector.

El orden de manifiestos y registros es determinista. Se evitan aserciones internas para controlar el recorrido; el resultado completo se forma antes de que la prueba formule su aserción agregada. Se puede evaluar un subconjunto mediante `collect(root, manifests=...)`; el inventario de archivos sin expectativa se interpreta siempre respecto de la selección efectuada.

## 3. Pruebas ejecutadas

Entorno: intérprete `.venv/Scripts/python.exe` del proyecto. No se instalaron dependencias. Se utilizó `-B` para no crear bytecode.

```powershell
.venv/Scripts/python.exe -B -X utf8 -m unittest discover -s tests -p test_integrity_catalog.py -v
.venv/Scripts/python.exe -B -X utf8 -m unittest discover -s tests -p test_historical_snapshot_integrity.py -v
```

| Grupo | Métodos | Resultado final |
|---|---:|---|
| Recolector sobre temporales | 10 | 10 aprobados; cero fallos, errores u omisiones |
| Integridad histórica y cobertura de conflictos reales | 2 | 2 aprobados; cero fallos, errores u omisiones |

Las pruebas temporales cubren: dos hashes erróneos en una misma revisión junto a un ausente y un correcto; JSON inválido seguido de otro manifiesto; dos expectativas distintas de la misma ruta; errores simultáneos de tamaño/hash; ambas secciones del linaje; referencia sin expectativas verificables; hash inválido y manifiesto ausente; determinismo ante reordenación/duplicación de manifiestos de entrada; metadatos narrativos y campos SHA desconocidos; y desaparición de una copia before conocida. También se comprueba que el manifiesto temporal no sea reescrito.

Durante el desarrollo, la primera ejecución real detectó que un audit_after usa `matlab` como texto narrativo, no inventario. Se corrigió el manejo de ese formato exclusivamente en el archivo nuevo. Los resultados anteriores corresponden a la versión final, después de esa adaptación.

Además se ejecutaron dos recopilaciones reales y dos procesos CLI:

```powershell
.venv/Scripts/python.exe -B tests/integrity_catalog.py --scope historical
.venv/Scripts/python.exe -B tests/integrity_catalog.py --scope all
```

Las cuatro salidas JSON coincidieron exactamente como estructuras. La primera CLI devolvió código **0**, porque las expectativas históricas declaradas y la cobertura de campos SHA están satisfechas. La segunda devolvió código **1**, porque incluye las discrepancias de fuentes actuales. Ambas salidas contienen también las limitaciones y los archivos sin expectativas: código 0 de `historical` no certifica esos archivos ni la continuidad científica del proyecto. No se escribieron esas salidas en un archivo ni se usó el código 1 para interrumpir el inventario.

No se ejecutaron la suite general, simulaciones ni MATLAB. No se afirma un resultado nuevo para las pruebas anteriores ni se filtran los 26 fallos originales.

## 4. Cantidades y conflictos

Se evaluaron **871 expectativas de archivo** de **24 manifiestos/inventarios**:

| Clasificación | Cantidad | Interpretación |
|---|---:|---|
| Históricas coincidentes | 272 | 109 rutas archivadas únicas; algunas tienen varias expectativas |
| Fallos de integridad en expectativas históricas declaradas | 0 | No se encontró corrupción ni ausencia en esas entradas |
| Fuentes actuales coincidentes con una expectativa de etapa | 113 | No implica validar todas las etapas de ese archivo |
| Discrepancias de fuentes actuales frente a etapas históricas | 486 | Afectan 49 rutas distintas; no son 486 defectos independientes |
| Archivos archivados sin expectativa de bytes/tamaño en el conjunto analizado | 18 | Estado explícito `unverified`, enumerado en sección 6 |
| Campos SHA-256 de archivo sin adaptador | 0 | Ocho firmas AST están excluidas explícitamente por no ser hashes de archivo |

Las 486 discrepancias tienen hash diferente; diez incluyen también tamaño diferente. No hay ausencias ni errores de lectura entre esas referencias actuales en este entorno. Las expectativas anteriores y posteriores se conservan deliberadamente: es normal que un mismo archivo actual no coincida con todas sus versiones pasadas. Estas cantidades son una recopilación de identidad por etapa, no una evaluación automática de autorización o de validez científica.

En `tests/fixtures/initial_conditions_reorganization/source_lineage.json` se detectaron exactamente los **33 conflictos** de `python/*/after_sha256` y el conflicto adicional de `new_python` para `src/hpv/parameters/initial_conditions.py`. La prueba compara el conjunto de 33 rutas con la tabla de la segunda auditoría, además de verificar el constructor adicional y su clasificación como fuente actual. No se limita a comprobar la primera aserción ni a contar sin contrastar las rutas.

Que esta prueba del recolector pase significa que el conjunto documentado fue informado correctamente; **no significa que se aprobaron esos 34 tramos**. Si el conjunto cambia, la comprobación diagnóstica pedirá revisar esa diferencia; no actualizará la auditoría ni las expectativas. No asigna automáticamente A–E ni interpreta una nota de un manifiesto como autorización completa.

## 5. Cobertura por manifiesto

Las rutas siguientes son relativas a `tests/fixtures/`. La cantidad incluye expectativas de snapshots y de fuentes actuales, así como copias before identificadas; no representa necesariamente archivos distintos.

| Manifiesto / inventario | Expectativas |
|---|---:|
| `centralized/module_changes.json` | 12 |
| `constant_population/source_lineage.json` | 6 |
| `constant_population_differentiated/source_lineage.json` | 6 |
| `demography/manifest.json` | 6 |
| `incidence_rename/manifest.json` | 4 |
| `initial_conditions_reorganization/manifest.json` | 49 |
| `initial_conditions_reorganization/source_lineage.json` | 145 |
| `projections/manifest.json` | 7 |
| `tr0/manifest.json` | 51 |
| `tr0_diagnostics/manifest.json` | 28 |
| `tr0_main/manifest.json` | 31 |
| `tr0_plotting/manifest.json` | 30 |
| `tr4/manifest.json` | 2 |
| `tr6/manifest.json` | 42 |
| `tr8/manifest.json` | 46 |
| `utils/manifest.json` | 29 |
| `waning/manifest.json` | 30 |
| `waning_month61/audit_after.json` | 45 |
| `waning_month61/audit_before.json` | 126 |
| `waning_month61/manifest.json` | 14 |
| `waning_scientific_20261028/audit_after.json` | 0 |
| `waning_scientific_20261028/audit_before.json` | 145 |
| `waning_scientific_20261028/manifest.json` | 11 |
| `waning_scientific_20261028/sources_manifest.json` | 6 |

El audit_after científico es narrativo: se registra como leído, sin inventar expectativas. `reference_manifest` y `matlab_manifest` se siguen sin duplicar el procesamiento de un mismo manifiesto. Los JSON de validación y tablas Decimal no se tratan como manifiestos por nombre; cuando otro inventario declara su hash, sí se verifica su identidad como archivo archivado.

## 6. Referencias no verificables y límites

El resultado incluye `unpinned_files` y `unverified_files`, con ruta, estado y motivo. Para estos 18 archivos no se encontró una expectativa de identidad/tamaño de esa ruta en los manifiestos seleccionados. No se generó ningún hash esperado nuevo para hacerlos pasar.

Fuera del directorio científico:

- `tests/fixtures/constant_population/source_lineage.json`.
- `tests/fixtures/constant_population_differentiated/source_lineage.json`.

Dentro de `tests/fixtures/waning_scientific_20261028/`:

- `audit_after.json` y `audit_before.json`.
- `before/matlab/BD_param.m`, `before/matlab/CaidaDeAnticuerpos.m` y `before/matlab/Decaimiento_D_Anticuerpos.m`.
- `comparison_before_after.json` y `decimal_reference.json`.
- `generate_curves.m`, `generate_reference.m` y `generate_reference_attempt1.m.txt`.
- `manifest.json`, `sources_manifest.json` y `validation.json`.
- `matlab_curves.log`, `matlab_run.log` y `scope_diff.patch`.

La ausencia de un hash archivado en este catálogo no implica que estos archivos carezcan de evidencia en otras auditorías. Los hashes de protección frente a modificaciones durante esta entrega tampoco reconstruyen su versión original. Los ocho hashes AST requieren su comparador semántico específico, fuera del alcance de integridad de bytes de esta etapa.

La búsqueda automática de manifiestos se limita a `tests/fixtures/`, con los nombres de inventario documentados en `discover_manifests`. No abarca todos los archivos JSON del proyecto, historiales VS Code, búsquedas de fuentes perdidas ni la validación de aprobación de revisiones. La línea base Tr6/Tr8 en `docs/` no se importa ni se altera; su comprobación aquí es únicamente de preservación durante la entrega. No se extrae ni ejecuta código histórico ni se recalculan archivos MAT/NPZ.

Si desaparece una referencia histórica declarada, `historical_problems` la conserva y la prueba de integridad falla. Los archivos existentes sin expectativa siguen en el listado de cobertura no verificable y no se cuentan entre las 272 comprobaciones aprobadas. Un manifiesto nuevo con un campo SHA desconocido no consigue una aprobación silenciosa: queda `partial_schema` y requiere adaptar el recolector.

## 7. Preservación de los archivos anteriores

Antes de crear los tres módulos nuevos se calcularon en memoria SHA-256 de **1 019 archivos** en `src`, `tests`, `examples`, `docs` y `pyproject.toml`, excluyendo bytecode. La comparación final verifica que ninguno haya sido modificado o eliminado y que las únicas adiciones sean los cuatro archivos de la sección 1. No se guarda un manifiesto nuevo de expectativas para efectuar esa comprobación.

Se comprueban adicionalmente los 1 226 archivos del inventario protegido de la etapa de línea base (incluye fuentes y MAT/MATLAB externos en su alcance) y el inventario de los 64 archivos de esa línea base. Es una comprobación delimitada por esos inventarios, no una afirmación de haber leído todo el disco. No se crearon bytecodes en la línea base ni en los fixtures.

Los 26 fallos originales siguen sin eliminarse, desactivarse ni marcarse como esperados. No se alteraron las ecuaciones, CI, parámetros, modos demográficos, hashes históricos o reglas del helper anterior. La etapa 2A aporta recopilación exhaustiva dentro del alcance declarado y comprobaciones de snapshots; la resolución documental/científica de la trazabilidad permanece pendiente.
