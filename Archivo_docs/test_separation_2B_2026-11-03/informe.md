# Etapa 2B: trazabilidad de revisiones

Fecha: 03/11/2026. Implementación aditiva sobre el recolector de la etapa 2A. Las clasificaciones describen evidencia; no constituyen autorización retrospectiva, validación científica nueva ni resolución de los fallos originales.

## 1. Archivos y alcance

Se crean únicamente:

1. `tests/source_revision_traceability.py`: clasificador de evidencia, recopilación de trazabilidad y CLI JSON de lectura.
2. `tests/test_source_revision_traceability.py`: ocho pruebas temporales y tres comprobaciones del conjunto real.
3. `docs/test_separation_2B_2026-11-03/informe.md`: este informe.

Se reutiliza `tests/integrity_catalog.py` sin modificarlo. Tampoco se modifican pruebas anteriores, `tests/source_lineage.py`, producción, parámetros, CI, ecuaciones, referencias MATLAB, snapshots, libros de hashes ni el directorio de la línea base actual. No se añaden dependencias ni copias de las fuentes históricas recuperadas.

La clasificación A–E se aplica exclusivamente al tramo completo hash postraslado esperado → contenido actual de los 33 conflictos documentados, más el constructor central de `new_python`. Las demás expectativas del recolector se mantienen como registros de origen; no se les asigna por extensión la categoría de otra etapa del mismo archivo.

## 2. Modelo de evidencia

Cada resultado conserva íntegramente el registro del recolector: ruta, manifiesto, sección, etapa, hash esperado y hash observado, tamaño y discrepancias. Su identificador es la tupla serializada `(manifest, section, stage, path, expected_sha256)`. La ruta sola no identifica una revisión.

La evidencia adicional enumera ruta de la fuente anterior, disponibilidad del candidato y de la versión exacta (`historical_candidate_available`, `exact_historical_version_available`), hash recalculado, comparación ejecutable y documentos con hash y pasaje requerido. La categoría no depende de que el archivo se llame `__init__.py`, de que su versión actual sea vacía ni de que haya pasado una simulación.

| Categoría | Criterio aplicado | Resultado en este alcance |
|---|---|---|
| A | Copia histórica exacta y AST ejecutable igual tras excluir únicamente comentarios/docstrings | 3 |
| B | Reorganización autorizada demostrada para todo el tramo | 0; no se dispone de esa demostración completa |
| C | Copia histórica exacta, diferencia ejecutable y documentación verificada vinculada al par exacto de hashes | 3 |
| D | Modificación no autorizada demostrada | 0; la falta de aprobación acreditada no demuestra por sí sola D |
| E | No se recuperó el contenido exacto del hash esperado en las ubicaciones de evidencia evaluadas | 28: 27 del conjunto de 33 y el constructor central adicional |

En los **33** conflictos originales: A=3, B=0, C=3, D=0, E=27. En los **34** tramos evaluados: A=3, B=0, C=3, D=0, E=28.

El motor no asigna B/D automáticamente: no se suministró en esta etapa una prueba completa de traslado ni una determinación formal de no autorización. Las notas de un manifiesto y el silencio de una aprobación no sustituyen esa evidencia. Si se recuperan ambas fuentes pero no hay evidencia suficiente para A/C, devuelve categoría nula con estado `pending`, no E ni una aprobación inventada. Así no se confunde «fuente recuperada, interpretación pendiente» con «fuente esperada no recuperada».

Todos los tramos conservan `authorization=not_established` y `full_historical_chain=not_established`. La categoría A demuestra el carácter documental del delta de esas dos fuentes, no toda su historia previa. C demuestra que existe un cambio científico documentado sobre fuentes exactas; no acredita formalmente que cada cambio del tramo completo haya sido aprobado ni realiza una nueva auditoría matemática de todo su contenido.

La comparación AST no ejecuta ni importa las fuentes históricas. Mantiene nombres, constantes y cadenas usadas por operaciones; solo retira el docstring inicial de módulos, funciones y clases, además de los comentarios que AST ya excluye. No demuestra identidad de introspección (`__doc__`) ni igualdad literal de comentarios.

## 3. Evidencias recuperadas

Las seis copias siguientes siguen disponibles y se comprueba que su SHA-256 coincide exactamente con el esperado por el recolector. Una copia ausente o de hash distinto deja la revisión en E y hace fallar la comprobación del conjunto conocido; no se omite la prueba ni se sustituye por la línea base.

| Archivo actual | Fuente exacta anterior | Categoría y diferencia |
|---|---|---|
| `src/hpv/data/inputs.py` | `tests/fixtures/waning_month61/before_python/data/inputs.py` | A: comentarios/docstrings; AST ejecutable igual |
| `src/hpv/data/__init__.py` | `C:/Users/bojor/AppData/Roaming/Code/User/History/-3874ec08/h1ae.py` | A: importaciones y exportaciones ejecutables iguales |
| `src/hpv/models/tr0/__init__.py` | `C:/Users/bojor/AppData/Roaming/Code/User/History/17d4fb9b/t1Yk.py` | A: documentación; AST ejecutable vacío en ambas versiones |
| `src/hpv/data/provenance.py` | `tests/fixtures/waning_month61/before_python/data/provenance.py` | C: metadatos de procedencia científica de K, calendario y correcciones; no calcula directamente las trayectorias |
| `src/hpv/data/recalculate.py` | `tests/fixtures/waning_month61/before_python/data/recalculate.py` | C: selección operativa de K ajustada en lugar de K histórica para curvas |
| `src/hpv/models/tr6/parameters.py` | `tests/fixtures/waning_scientific_20261028/before/python/models/tr6/parameters.py` | C: J_d incluye muC mediante pf.d, beta calculada, calendario y metadatos |

Para C se verifican contenido y pasajes de `docs/waning_month61.md`, `docs/waning_scientific_corrections.md` y `docs/tr6_formulation.md`, según el archivo. El par esperado/actual queda vinculado a los hashes ya documentados en la segunda auditoría. Un cambio posterior de fuente, documento o pasaje no hereda automáticamente la clasificación actual.

La documentación de Tr6 y anticuerpos conserva párrafos de etapas diferentes, como advirtió la segunda auditoría. Se usan pasajes específicos y el par de fuentes exactas, no una presunción de que todo el documento sea una especificación actual homogénea. Las afirmaciones documentales de autorización se conservan como contexto; el sistema no las convierte en una decisión formal nueva.

## 4. Los 33 conflictos y el constructor adicional

Todos proceden de `tests/fixtures/initial_conditions_reorganization/source_lineage.json`. Las primeras 33 filas corresponden a `python/<ruta>/after_sha256`, etapa `after`; la última a `new_python/<ruta>`, etapa `new`. Los hashes completos se conservan en cada `expectation` de la salida JSON y en el libro original, sin reemplazarlos por abreviaturas o hashes de otra etapa.

| Ruta relativa a `src/hpv/` | Categoría | Evidencia o límite del tramo completo |
|---|---|---|
| `parameters/demography.py` | E | R1/R6 acreditan etapas y resultados parciales; falta fuente postraslado exacta |
| `parameters/__init__.py` | E | La versión actual documental no permite reconstruir el contenido esperado |
| `parameters/transmission.py` | E | Traslado identificado en otra etapa; fuente exacta esperada ausente |
| `parameters/progression.py` | E | Alias/CI verificables no recuperan el archivo de ese hash |
| `parameters/waning.py` | E | Revisiones científicas conocidas de otras etapas; no se reconstruye este tramo completo |
| `parameters/projections.py` | E | Datos/regresión disponibles, no la fuente exacta esperada |
| `data/inputs.py` | A | Copia exacta y comparación ejecutable |
| `data/provenance.py` | C | Copia exacta y metadatos científicos documentados |
| `data/recalculate.py` | C | Copia exacta y cambio de selección K documentado |
| `data/__init__.py` | A | Copia exacta del historial del editor y comparación ejecutable |
| `utils/vaccination.py` | E | Evidencia funcional parcial no equivale al archivo completo esperado |
| `utils/numerics.py` | E | Función histórica contrastable, pero falta el módulo exacto esperado |
| `utils/colors.py` | E | Falta fuente exacta esperada |
| `utils/plotting.py` | E | Falta fuente exacta esperada |
| `utils/__init__.py` | E | Falta fuente exacta esperada, incluidas las exportaciones de esa etapa |
| `utils/metrics.py` | E | Falta fuente exacta esperada |
| `models/tr0/__init__.py` | A | Copia exacta del historial del editor, solo documentación |
| `models/tr0/initial_conditions.py` | E | Regresión de CI no recupera el contenido del hash esperado |
| `models/tr0/vaccination.py` | E | Función previa disponible; wrapper postextracción completo no recuperado |
| `models/tr0/parameters.py` | E | Falta fuente exacta de esa etapa |
| `models/tr0/equations.py` | E | Falta fuente exacta de esa etapa |
| `models/tr0/simulation.py` | E | Falta fuente exacta de esa etapa |
| `models/tr0/diagnostics.py` | E | Falta fuente exacta; no se valida R0 en esta etapa |
| `models/tr0/plotting.py` | E | Falta fuente exacta de esa etapa |
| `models/tr0/main.py` | E | Falta fuente exacta de esa etapa |
| `models/tr4/__init__.py` | E | Falta fuente exacta; no inferir un cambio exclusivamente documental |
| `models/tr4/parameters.py` | E | Fórmulas/referencias parciales no completan la cadena |
| `models/tr4/initial_conditions.py` | E | CI verificadas previamente; fuente exacta esperada ausente |
| `models/tr4/equations.py` | E | Revisiones demográficas posteriores documentadas, tramo previo incompleto |
| `models/tr6/parameters.py` | C | Copia exacta y cambio científico documentado, no equivalencia documental |
| `models/tr6/initial_conditions.py` | E | CI verificadas previamente; fuente exacta esperada ausente |
| `models/tr6/equations.py` | E | Revisiones demográficas posteriores documentadas, tramo completo no recuperado |
| `models/tr6/__init__.py` | E | Falta fuente exacta de esa etapa |
| **Adicional:** `parameters/initial_conditions.py` | E | Constructor central de `new_python`; hash esperado no recuperado |

Las reorganizaciones y revisiones posteriores tienen evidencia parcial en R1–R6. Eso no basta para B en los E. El módulo de redondeo y el wrapper vacunal tampoco se clasifican A por comprobar una función frente a una etapa más antigua. `progression.py` conserva expectativas distintas, por ejemplo `0c2398…` y `c1654e…`: no se equiparan ni se borra una de ellas.

## 5. Expectativas, agrupación e identificadores originales

Se retienen las **871 expectativas** del recolector de 24 inventarios, con sus diferencias de etapas. La agrupación `shared_expectations` produce 261 grupos de ruta y hash esperado para relacionar causas compartidas, pero conserva en cada grupo los identificadores completos de todas las expectativas, con sección y etapa. No convierte varios hashes de la misma ruta en una sola expectativa.

Los **26 identificadores originales** de `full_tests.json` se copian literalmente a `original_failures`, manteniendo su orden. Cada entrada conserva `resolved=false`, estado `pending_original_review` y enlaces al inventario de origen que corresponda. Esos enlaces pueden cubrir más entradas que la primera aserción fallida y se etiquetan como asociaciones de origen, no como prueba de que todas causaron el fallo original. Los contratos de comentarios/AST se identifican expresamente como tales, sin inventarles una expectativa de hash de archivo entero.

| Registros originales | Estado después de 2B |
|---|---|
| 1 y 10, identidad del MATLAB demográfico de trabajo | Pendiente de decisión documental; no se adapta la comparación histórica |
| 2, siete comentarios literales | Pendiente de decisión documental; no se restauran ni reformulan |
| 3, todos los modelos intactos | Primera fuente documental demostrada; método completo sigue pendiente |
| 4, libro de linaje | 33+1 tramos informados; ninguno aprobado retroactivamente |
| 5–9 y 21–24, módulos centrales en proyecciones/waning | Expectativas y etapas retenidas; E sigue pendiente donde falta fuente exacta |
| 11–14, integridad de Tr0/diagnósticos/main/plotting | Dependencias completas siguen pendientes; no se valida R0 ni se recalculan figuras |
| 15–16, snapshots Tr6/Tr8 | Trazabilidad pendiente; ciencia actual no rellena huecos históricos |
| 17 y 19, comparadores AST de utilidades | Evidencia funcional/documental disponible, sin modificar comparadores anteriores |
| 18, integridad de utilidades | No se aprueba el módulo completo por disponer de una función previa |
| 20, MATLAB HPV18 actual | Pendiente de versionado/validación aislada; no se ejecuta MATLAB aquí |
| 25, otros módulos intactos tras recálculo | Preservada la expectativa de su etapa específica |
| 26, ecuaciones y CI intactas | CI de Tr0 sigue E; no se adapta su valor ni se cierra el resto del bucle |

Esta entrega no vuelve a ejecutar las 26 pruebas para producir un nuevo resultado global. «Pendiente» es su estado de revisión; no es una marca `expectedFailure`, `xfail` o `skip` en la suite.

## 6. Separación de la línea base actual

La salida registra `docs/baseline_tr6_tr8_2026-11-03/manifest.json` como `independent_current_reference`, conserva `historical_continuity_claim=false` y declara `continuity_edge_created=false`. No busca ni extrae fuentes históricas del ZIP para justificar categorías A–E.

La disponibilidad de ese manifiesto y su declaración de alcance se leen como contexto. La integridad del paquete completo se comprueba separadamente durante la preservación final de esta entrega. No se ejecutan las 49 simulaciones y no se usan sus resultados para convertir E en A/C ni para recuperar versiones intermedias.

## 7. Pruebas y resultados

```powershell
.venv/Scripts/python.exe -B -X utf8 -m unittest discover -s tests -p test_source_revision_traceability.py -v
```

Resultado: **11 pruebas aprobadas**, cero fallos, errores u omisiones.

Las ocho pruebas temporales verifican A documental, C sin autorización automática incluso si se aporta una bandera `approved`, E por versión ausente, rechazo de candidato de hash distinto, conservación de cadenas ejecutables, rechazo de documentación alterada o vinculada a otro par, etapas separadas con continuación tras discrepancias y determinismo sin mutación de observaciones.

Las tres comprobaciones reales verifican las categorías de los 33+1 tramos frente a fuentes y documentación, la conservación literal de los 26 identificadores y de todas las expectativas/grupos, y la independencia de la línea base actual. Que pasen demuestra que el sistema informa la evidencia y sus pendientes correctamente; no aprueba los cambios.

También se ejecutaron sin modificar las **12 pruebas de la etapa 2A** (`test_integrity_catalog` y `test_historical_snapshot_integrity`): **12 aprobadas**, cero fallos, errores u omisiones. No se ejecuta la suite general ni se afirma haber resuelto ningún fallo anterior.

Para inspeccionar los detalles sin escribir archivos:

```powershell
.venv/Scripts/python.exe -B tests/source_revision_traceability.py
```

La CLI imprime JSON completo y mantiene código de salida **1** mientras haya tramos discrepantes en el alcance evaluado. Las clasificaciones A/C no lo convierten en aprobación. La prueba de determinismo compara dos construcciones reales con una ejecución CLI; no se almacenan salidas nuevas ni se reescriben hashes esperados.

## 8. Comprobaciones no completadas y decisiones pendientes

- No se recuperó ninguna de las 28 fuentes exactas E adicionales a las seis ubicaciones conocidas. Se conserva el resultado de búsqueda anterior; esta etapa verifica esas ubicaciones, no repite una búsqueda exhaustiva de respaldos o historiales.
- No se dispone de demostración completa para asignar B en estos tramos ni de evidencia suficiente para declarar D. No se equipara falta de autorización acreditada con modificación no autorizada demostrada.
- No se acredita aprobación formal individual de todo el delta de ninguno de los 34 pares. Las decisiones documentales/científicas necesarias siguen pendientes.
- No se valida universalmente todo cambio ejecutable de un archivo C ni se establece que sus cambios de metadatos equivalgan a cambios de trayectoria. La comparación de pares exactos y la evidencia documental tienen el alcance descrito.
- No se reconstruyen cadenas completas para las otras etapas de las 871 expectativas. Se conservan, se agrupan y se identifican, sin heredar categorías de otro tramo.
- No se ejecutan MATLAB, R0, simulaciones nuevas ni la suite general. Se mantienen las limitaciones científicas y documentales de la segunda auditoría.
- Dos pruebas dependen de copias exactas del historial local de VS Code. Su procedencia y hashes quedan visibles; no garantizan conservación futura ni acreditan autorización. Si desaparecen, las comprobaciones conocidas fallarán, sin ocultar el problema. Archivarlas durablemente requiere una decisión separada.

## 9. Preservación

Se registraron en memoria los SHA-256 previos de **1 023 archivos** en producción, pruebas, ejemplos, documentación y `pyproject.toml`, excluyendo bytecode. La verificación final contrasta sus hashes y exige que las únicas adiciones sean los tres archivos de la sección 1.

Se comprueban además los 1 226 archivos del inventario protegido de la línea base y los 64 archivos del paquete Tr6/Tr8. No se crean manifiestos nuevos para hacer esta comprobación ni se modifica ningún informe anterior. El alcance es el de esos inventarios, no todo el disco.

Se mantienen íntegros las pruebas históricas, las herramientas de 2A, los libros de linaje, los snapshots, los hashes y la línea base. No se crean aprobaciones retroactivas ni se cambia el estado de los 26 fallos originales.
