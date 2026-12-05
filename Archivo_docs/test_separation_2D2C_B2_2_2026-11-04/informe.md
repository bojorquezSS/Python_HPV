# B2.2: identidades y validador PEI-1

Fecha: 04/11/2026, America/Hermosillo. Implementación exclusivamente aditiva del núcleo autorizado en la sección 11 de [B2.1](../test_separation_2D2C_B2_1_2026-11-04/informe.md).

## 1. Resultado

Se crearon un núcleo con biblioteca estándar y su batería de pruebas. La conversión de metadatos archivados conserva **55 puntos, 609 descriptores con 609 identidades PEI distintas, 18 métodos y 26 identificadores históricos**. No importa evaluadores, adaptadores ni modelos y no abre las fuentes descritas por esos metadatos.

La validación final aprobó **35 pruebas nuevas y 51 comprobaciones de compatibilidad**, sin fallos, errores ni omisiones. Los 1 115 archivos anteriores inventariados permanecen intactos.

No se implementaron B2.3, B2.4 o B2.5. No se integró la política de salida 0/1/2. No se ejecutaron la suite general ni las 49 simulaciones: no hubo cambios en producción, integradores o contratos numéricos que justificaran repetirlas en este bloque de datos.

## 2. Archivos creados

Código nuevo:

1. `tests/historical_evidence_protocol.py`: núcleo PEI-1, sin acceso al sistema de archivos ni imports de componentes del proyecto.
2. `tests/test_historical_evidence_protocol.py`: 35 métodos de prueba sobre datos archivados, estructuras sintéticas y archivos temporales.

Documentación y registro reproducible, todos dentro de `docs/test_separation_2D2C_B2_2_2026-11-04/`:

3. `validate.py`.
4. `protocol_tests.log`.
5. `compatibility_51.log`.
6. `results.json`.
7. `protocol_tests_verified.log`.
8. `compatibility_51_verified.log`.
9. `results_verified.json`.
10. `protocol_tests_final.log`.
11. `compatibility_51_final.log`.
12. `results_final.json`.
13. Este `informe.md`.

Los primeros registros corresponden a verificaciones de desarrollo aprobadas; se conservaron sin sobrescribirlos. **La evidencia de la versión final es `results_final.json` y los dos logs con sufijo `_final`.** No se crearon fixtures, manifiestos históricos, copias numéricas ni otro catálogo permanente de expectativas.

Cada nueva definición `def` lleva inmediatamente antes un comentario breve en español: 25 en el núcleo, 39 en el módulo de pruebas —incluidos sus 35 tests— y una en el registrador de validación.

## 3. Frontera del núcleo y API

| API | Responsabilidad | Qué no hace |
|---|---|---|
| `canonical_bytes` | Validar valores JSON y producir bytes canónicos | No convierte objetos arbitrarios mediante repr/str ni lee archivos |
| `loads_document`, `decode_documents` | Decodificar documentos recibidos y acumular errores por documento | No abre manifiestos ni decide cuáles deben existir |
| `typed_value` | Representar tipos y valores de manera estable | No ejecuta funciones o comparaciones científicas |
| `from_b11` | Convertir objetos de catálogo/comparación ya cargados, con sus enlaces originales | No importa B1.1 ni ejecuta sus evaluadores; no vuelve a recorrer producción |
| `validate_descriptor` | Comprobar forma, campos, tipos, contratos declarados y expectativas literales | No acredita que el contenido declarado coincida con una fuente externa |
| `identity_payload`, `instance_id` | Identificar la expectativa, sin incluir resultados actuales | No sustituye hashes históricos ni IDs B1.1 |
| `obligation_id`, `observation_id` | Identificar obligaciones e intentos dentro de ejecuciones | No ejecuta G/W ni genera resultados |
| `validate_observation` | Validar estados y su coherencia estructural | No determina la verdad de una comparación ni autentica su evidencia |
| `validate_catalog` | Verificar multiplicidad, enlaces, dependencias, cobertura y compatibilidad contra referencia | No aprueba un cambio de contrato ni evalúa el grafo |
| `ProtocolError` | Exponer incidencias estructuradas y deterministas | No introduce omisiones o resultados favorables |

El núcleo importa únicamente `collections`, `copy`, `hashlib`, `json`, `math` y `re`. Un proceso limpio verificó que su import no carga `historical_assertion_support`, recolectores, adaptadores M03/M17, NumPy ni módulos `hpv`.

El registrador de validación es una herramienta de pruebas separada. Su retorno normal de éxito/fallo de validación no implementa la política PEI 0/1/2. El núcleo carece de CLI, `main`, evaluadores, política de salida y funciones de ejecución de pilotos.

## 4. Serialización canónica fijada para PEI-1

### 4.1 Bytes JSON

Se usan bytes UTF-8 del JSON con:

- `ensure_ascii=True`: caracteres no ASCII escapados, sin BOM de salida.
- `sort_keys=True`: claves de objetos en orden léxico.
- Separadores `,` y `:`, sin espacios.
- Listas en su orden declarado.
- Sin normalización Unicode, rutas o mayúsculas.
- Rechazo de valores no finitos, claves no textuales, tipos no JSON, Unicode sustituto aislado, ciclos y profundidad JSON excesiva —límite 128 de contenedores activos—.

Vector fijado y probado:

```text
Entrada: {"z": true, "a": "ñ"}
Bytes:   {"a":"\u00f1","z":true}
```

El decoder recibe str o bytes UTF-8; para bytes admite BOM UTF-8 inicial. Rechaza JSON inválido, claves repetidas antes de construir el diccionario, NaN/Infinity y desbordamientos como `1e999`. `decode_documents` continúa con los demás documentos válidos. El reconocimiento del esquema PEI se realiza después, por los validadores correspondientes; un JSON sintácticamente válido no es automáticamente un catálogo válido.

### 4.2 Valores tipados

Los parámetros y valores esperados usan etiquetas para null, bool, int, float, str, list y dict. Los enteros se codifican como texto decimal canónico; los float finitos como `float.hex()`. Se preservan el tipo, el signo del cero y la estructura. Los diccionarios tipados usan pares de clave/valor ordenados y sin claves repetidas.

Vector fijado para `[1, 1.0, -0.0]`:

```json
{"type":"list","value":[{"type":"int","value":"1"},{"type":"float","value":"0x1.0000000000000p+0"},{"type":"float","value":"-0x0.0p+0"}]}
```

Las pruebas distinguen `True`, `1`, `1.0`, `0.0` y `-0.0`, y dos cadenas Unicode visualmente equivalentes con composición diferente. No se serializan objetos de tipo o firmas como si su nombre textual demostrara igualdad. La comparación real de esos objetos pertenece a B2.4.

## 5. Identidades y correspondencia histórica

### 5.1 Instancias

El prefijo es `pei1:instance:` seguido del SHA-256 de los bytes canónicos del contenido semántico. Se incluyen:

- Versión, método, punto y ancla original.
- Manifiesto, segmentos de sección, clave, dominio/localizador y etapa.
- Operador y expresión original, esperado o referencia/derivación y parámetros tipados.
- Orígenes de operandos, condiciones y dependencias declaradas.

No se incluyen observaciones, duración, aprobación, categoría A/C/E, orden de presentación o ruta resuelta del equipo. Los campos descriptivos de compatibilidad se preservan, pero no se usan para convertir un resultado actual en otra expectativa.

Los IDs B1.1 se conservan literalmente en `legacy_instance_id`. No se reescribe `id` dentro de los registros archivados. Un cambio de esperado, etapa, caso o manifiesto cambia el candidato PEI y se detecta contra la referencia como instancia histórica ausente más instancia inesperada.

Se preserva el texto de las rutas, incluidos separadores y mayúsculas. Los segmentos de sección mantienen como una sola clave los nombres de archivo con `/`: por ejemplo, `python_before` y `src/hpv/models/tr0/initial_conditions.py`. La conversión descompone las etiquetas conocidas, pero **no comprueba que esos localizadores resuelvan campos físicos**. Sus referencias se marcan como metadatos archivados no desreferenciados; resolverlas será trabajo de B2.3.

### 5.2 Obligaciones y observaciones

Una obligación se identifica como el ID de su instancia seguido de `/G1`, `/G2`, `/G3` o `/W1`, limitado a las obligaciones declaradas del operador. No crea un punto nuevo.

Una observación usa el prefijo `pei1:observation:` y el SHA-256 canónico de la tupla `[instancia u obligación, run_id, intento]`. Cambiar ejecución o intento produce otra observación. El núcleo no registra una ejecución real al calcular ese identificador.

### 5.3 Conversión de los datos B1.1

La entrada es el objeto `catalog` de `mapping_diagnostics.json`, más el objeto de `comparison.json`, cargados por el llamador. Se verifica:

- Coincidencia de métodos y registros originales entre ambas fuentes.
- 18 métodos distintos y 26 registros únicos numerados 1–26.
- Correspondencia de los 55 puntos con las expresiones y líneas originales, sin sobrescribir métodos duplicados en un índice.
- Conservación de los 609 registros individuales, incluidos sus campos de contexto y las ramas no aplicables.
- Conservación de condiciones, obligaciones y otros metadatos globales del catálogo. Se rechazan catálogos que ya declaran `catalog_errors` o `static_problems` no vacíos.
- Preservación de las 22 instancias M03, las 38 M17, siete excepciones documentadas, 28 etiquetas E y E28 exclusivamente como `new_python` de M04.c.

`compatibility` conserva los datos originales, sin escribir un archivo que los sustituya. No se usan hashes actuales de producción ni se evalúa si alguna comparación coincide.

Los enlaces a los 26 identificadores se registran como **contextuales al dominio del método**, no como equivalencia de todas sus aserciones ni prueba de cuál causó el primer fallo. Mantienen `resolved=false`.

Los nueve casos M12.c y los nueve M12.d conservan tipos, estructuras y duraciones originales. Los placeholders B1.1 `expected=None` de funciones y el placeholder agregado de comentarios no se convierten en un esperado numérico o en un objeto nulo a comparar: se representan mediante la expresión/referencia original, conservando además su argumento archivado.

`original_order=None` declara que esta conversión no reconstruye el orden de iteración del método desde una lista archivada ya ordenada por ID. La fuente original y los registros permanecen disponibles; no se inventa ese orden ni una ejecución original observada.

## 6. Validación implementada

### 6.1 Descriptores y cobertura

Se rechazan versiones/campos desconocidos, anclas mal formadas, operadores o dominios desconocidos, valores tipados inválidos y referencias estructurales incoherentes. Las expectativas SHA literales aplicables deben contener 64 dígitos hexadecimales sin modificar su texto. Tamaños y expectativas de existencia deben tener sus tipos correctos.

La validación genérica admite universos de prueba pequeños. Para la referencia completa se exige explícitamente `(55, 609, 26)`; `from_b11` impone también sus cardinalidades de origen.

Los conteos de identidades y referencias se hacen **antes** de construir índices que puedan ocultar duplicaciones. Se rechazan tanto una ruta sustituida por un duplicado como una copia idéntica adicional: 23 candidatos M03 o 39 M17 no pasan como 22/38.

Se validan enlaces a puntos, obligaciones y registros históricos. Si se proporciona una referencia, se comparan multiplicidades de IDs y metadatos de puntos, instancias, enlaces y compatibilidad global. Por tanto, cambiar H/T/F/S o retirar un enlace no queda oculto porque el identificador semántico siga igual.

El grafo se valida por referencia, no por ruta. Las dependencias ausentes o cíclicas se informan sin ejecutarlas. El núcleo no decide valores G1–G3/W1 ni convierte una arista en aprobada.

### 6.2 Estados

Se implementan los cuatro estados de comparación y seis de ejecución de PEI-1. Se comprueban las relaciones estructurales: ejecución completada con proposición evaluada, false no confundido con error de infraestructura, booleano null en bloqueos/no evaluadas, motivos obligatorios y referencias de bloqueo.

También se comprueban:

- `assertion_result` real separado del predicado de rama o llamada de helper.
- Un retorno directo puede describirse sin inventar un assert ejecutado.
- Una observación independiente no puede afirmar un SkipTest original ejecutado.
- Los errores de ejecución conservan excepción y no presentan un booleano de igualdad.
- Una afirmación de ejecución original observada necesita referencias de evidencia.
- Una decisión explícita necesita referencia y alcance; `not_established` no se promueve automáticamente.

**El validador verifica datos, no la verdad del relato.** Puede verificar que una observación false/completada es coherente, pero no determina si sus operandos realmente se obtuvieron, si la operación produjo ese booleano o si una decisión existe y autoriza el alcance. Esa comprobación de evidencia corresponde a bloques posteriores.

## 7. Pruebas y resultados

Entorno registrado: intérprete existente del proyecto, Python 3.13.16, Windows, convención UTF-8 de `run_tests.py` sin modificar. El entorno completo, comandos y tiempos están en [results_final.json](results_final.json).

Comandos focalizados finales:

```powershell
.venv/Scripts/python.exe -B run_tests.py test_historical_evidence_protocol -v
.venv/Scripts/python.exe -B run_tests.py test_assertion_mapping test_documentary_evidence test_integrity_catalog test_historical_snapshot_integrity test_source_revision_traceability -v
```

Registro reproducible de ambos comandos y preservación:

```powershell
.venv/Scripts/python.exe -B -X utf8 docs/test_separation_2D2C_B2_2_2026-11-04/validate.py --final
```

El registrador usa escritura exclusiva de archivos. `--verified` y `--final` seleccionan nombres de resultados nuevos; no son una política de salida PEI ni modifican el alcance de los tests.

| Grupo final | Métodos | Aprobados | Fallos | Errores | Omisiones | Tiempo unittest / proceso |
|---|---:|---:|---:|---:|---:|---|
| Pruebas nuevas PEI-1 | 35 | 35 | 0 | 0 | 0 | 32,810 / 33,758 s |
| Compatibilidad B1.1/B0/2A/2B | 51 | 51 | 0 | 0 | 0 | 28,231 / 29,122 s |

El segundo grupo comprende 19 pruebas B1.1, nueve B0 y 23 de 2A/2B. Ejecuta sus comprobaciones existentes, incluidas lecturas de integridad de fuentes actuales. **No añade un evaluador de producción al núcleo**, no llama a los métodos históricos M03/M17 ni ejecuta ecuaciones o simulaciones.

Durante el desarrollo aprobaron primero 31 pruebas; se añadieron comprobaciones de formas JSON y duplicación de métodos. La primera validación registrada aprobó 34 nuevas/51 de compatibilidad. Después se añadió preservación de metadatos globales y su prueba: 35/51. La última validación conserva ese conteo e incluye endurecimiento de formatos SHA y referencias de evidencia. No se ocultaron fallos ni se tocaron expectativas para hacer pasar los tests.

Las verificaciones finales confirman 609 IDs PEI únicos. El fingerprint canónico de los datos convertidos es:

`450ab407c82f25d80413aeafe946ad73ca7272cca344daa7a8981e07cafac4ed`

Este valor identifica la salida de metadatos de esta validación; **no es un hash esperado nuevo de una fuente científica**. Los vectores e IDs de ejemplo están en `data_compatibility.vectors` del resultado final. No se guardó otro catálogo completo ni se copiaron referencias numéricas.

La suite general y las 49 regresiones no se ejecutaron en B2.2. Se mantiene como antecedente el resultado B1.3 de 494/476 y 72 registros, sin presentarlo como resultado nuevo ni declarar resuelto ninguno de los 26 IDs históricos.

## 8. Casos de aceptación cubiertos

La cobertura se refiere a lo que puede probar un núcleo de datos; no se amplía al comportamiento de un evaluador inexistente.

| Caso B2.1 | Cobertura B2.2 y pruebas representativas | Límite |
|---|---|---|
| A01 | `test_same_path_two_stages_are_distinct`, identidad por manifiesto/etapa/caso | No evalúa archivos de esas etapas |
| A02 | `test_observations_and_approvals_do_not_change_instance_identity` | No acredita mediciones declaradas |
| A03 | `test_expected_hash_substitution_is_not_accepted` | Requiere referencia confiable para distinguir un candidato de la expectativa aceptada |
| A04 | `test_extra_identical_pilot_instances_are_rejected` | Cubre explícitamente duplicados adicionales 23/39 antes del grafo |
| A05 | `test_missing_instance_and_point_are_reported` | Incluye E28 y pérdida de un sitio estático |
| A09 | Decoder con temporales inválidos/duplicados, versiones/campos desconocidos, incidencias acumuladas y problemas de catálogo declarados | La ausencia física de un manifiesto debe ser detectada por el futuro lector B2.3; el núcleo no abre archivos |
| A22 | `test_type_labels_do_not_replace_real_objects`, valores tipados y rechazo de objetos arbitrarios | Parcial: no ejecuta comparación funcional de tipos o firmas; pendiente B2.4 |
| A26 | Vectores canónicos, conversión con puntos/instancias invertidos y entradas intactas | Determinismo de datos válidos; los errores conservan posiciones del documento recibido |
| A27 | `test_missing_dependency_and_cycle` | Valida estructura del grafo, no resultados de G o guardas |
| A28 | Proveniencia desconocida/observada, evidencia obligatoria, pureza de imports y rechazo de omisión original atribuida a independencia | Parcial: no ejecuta TestSuite, fixtures de clase ni parches concurrentes |
| A29 | `test_functional_scope_not_executed_is_explicit` y catálogo completo preservado | Parcial: representa F pendiente; no implementa selección de alcance o resumen de salida |
| A30 | Correspondencia 55/609/26, dominios 22/38, siete exclusiones y etiquetas E preservadas | Solo compatibilidad de datos y comprobaciones existentes; no repite la ejecución real de los pilotos |

Además se comprueban estados sintéticos vinculados a A07/A08/A10/A24/A25: false completado, errores con excepción, ramas sin assert y separación de aprobación. **No son ejecución de esos escenarios sobre fuentes o modelos reales.** La evaluación de A06–A19 corresponde a B2.3; las funciones de A20–A23 a B2.4. No se declara cobertura de aceptación completa de PEI-1 en esta etapa.

## 9. Integridad y archivos anteriores

Antes de crear los módulos se inventariaron **1 115 archivos anteriores** en `src`, `tests`, `docs`, `examples`, `run_tests.py` y `pyproject.toml`, excluyendo bytecode. La comparación final confirma cero archivos anteriores modificados o eliminados; las únicas adiciones son los 13 archivos enumerados.

También se verificó el inventario protegido histórico de 1 226 archivos: 1 224 conservan sus bytes esperados; los archivos de pruebas de M03/M17 se reconocen por sus transformaciones exactas ya autorizadas en etapas anteriores. No se modificó ese inventario ni se presentó a los pilotos como idénticos a sus fuentes originales.

Los 64 archivos de la línea base Tr6/Tr8 aprobaron su inventario intacto. No se modificaron producción, parámetros, ecuaciones, CI, métodos históricos, pilotos, adaptadores, `tests/source_lineage.py`, recolectores, manifiestos, snapshots, MATLAB ni `run_tests.py`. Los informes 2D.2B, B1.4 y B2.1 permanecen intactos.

El alcance de integridad está delimitado por esos inventarios; no se afirma un barrido universal de todos los archivos del disco.

## 10. Límites y decisiones pendientes

1. **Referencia confiable.** La validación genérica de esquema no autentica un catálogo suministrado. Para comprobar conservación histórica se debe usar la referencia verificada y `expected_counts=(55,609,26)`, no el mismo candidato como su propia autoridad.
2. **Localizadores y orden.** Los localizadores y orígenes de metadatos no se desreferencian, y el orden original no se infiere de una lista B1.1 ordenada por ID. Las expresiones originales se conservan para resolverlos en B2.3.
3. **Observaciones.** Los validadores no ejecutan G/W, no deciden si existe una fuente y no autentican booleanos, callbacks, logs o decisiones declaradas. No convierten datos estructuralmente válidos en evidencia científica aprobada.
4. **F y ciencia.** Los 21 contratos F siguen sin ejecutar por el núcleo. No se compila Python histórico, no se normalizan docstrings ni se producen referencias nuevas. Las categorías A/C/E y las decisiones correspondientes no cambian.
5. **Versionado futuro.** PEI-1 es estricto con campos desconocidos. Una ampliación semántica debe versionarse explícitamente y mantener los enlaces antiguos; no se modifica el esquema silenciosamente para aceptar otros datos.
6. **Bloques posteriores.** B2.3, B2.4 y B2.5 necesitan autorización separada. Quedan pendientes la evaluación independiente H/T, los complementos funcionales, la integración de resultados y la política 0/1/2.

No se encontró una decisión que exigiera alterar contratos existentes: se resolvieron las representaciones dentro de los archivos nuevos. No se modificó un contrato para completar B2.2 ni se evitó un conflicto mediante una excepción sobre fuentes históricas.
