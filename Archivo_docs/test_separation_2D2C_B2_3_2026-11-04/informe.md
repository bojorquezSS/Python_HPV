# B2.3: evaluación independiente de evidencia histórica H/T

Fecha: 04/11/2026. Implementación exclusivamente aditiva de PEI-1. Se conserva el núcleo B2.2 sin cambios. No se implementan B2.4, B2.5, nuevos pilotos ni una política de salida global 0/1/2.

## 1. Alcance y referencias

Se utilizaron [PEI-1 B2.1](../test_separation_2D2C_B2_1_2026-11-04/informe.md), [B2.2](../test_separation_2D2C_B2_2_2026-11-04/informe.md), [B1.4](../test_separation_2D2C_B1_4_2026-11-04/informe.md), [2D.2B](../test_separation_2D2B_2026-11-03/informe.md), el catálogo archivado B1.1 y sus enlaces a `comparison.json`. La clasificación contextual procede de la segunda auditoría; no se vuelve a clasificar cada diferencia de hashes.

La capa nueva lee bytes, manifiestos, comentarios y AST. No importa modelos HPV ni ejecuta Python histórico, funciones históricas o MATLAB. Los comparadores AST conservan docstrings. La única normalización de nombre es la que ya exige M14: `_matlab_round` → `matlab_round` en el árbol anterior. No se modifica ningún comparador existente.

## 2. Archivos creados

- `tests/historical_visibility_support.py`: referencia explícita, lector de solo lectura y evaluador H/T.
- `tests/test_historical_visibility_support.py`: 25 pruebas del mecanismo y su cobertura real.
- Esta carpeta documental: `validate.py`, este informe, logs y resultados nuevos enumerados en la sección 6.

No se crean fixtures ni nuevas referencias numéricas. Las 20 anclas `REFERENCE_PINS` identifican los documentos de entrada del diagnóstico B2.3; no reemplazan los hashes históricos dentro de ellos ni constituyen una aprobación científica. No se modifica ningún archivo anterior.

## 3. API y frontera de confianza

| API | Contrato |
|---|---|
| `load_reference(root)` | Comprueba 20 anclas de lectura, convierte el catálogo archivado con `protocol.from_b11` y verifica la huella canónica B2.2. Carga el contexto de los 34 pares auditados |
| `Reference(catalog, manifests, contexts, pins)` | Recibe una referencia explícita; valida su estructura y conserva copias. En pruebas temporales la referencia sintética se declara expresamente, sin sustituir la referencia predeterminada |
| `evaluate_catalog(candidate, reference, root, run_id)` | Valida contra una referencia independiente antes de construir índices o leer objetivos. Conserva multiplicidad, puntos y vínculos; recorre dependencias y devuelve datos, sin política CLI |
| `Reader` | Lectura por ejecución, caché de bytes exclusivamente en memoria y procedencia de existencia, bytes, SHA, ruta resuelta y errores |
| `Evaluator` | Estado local de visita; también valida su candidato al construirse y rechaza descriptores modificados después de validar |

La huella canónica del catálogo es `450ab407c82f25d80413aeafe946ad73ca7272cca344daa7a8981e07cafac4ed`, igual a B2.2. El candidato no se utiliza como su propia referencia. Una entrada ausente, duplicada o sustituida se rechaza antes de leer fuentes.

Las anclas predeterminadas requieren los documentos archivados exactos. Si no pueden cargarse, se rechaza la construcción de esa referencia: no se finge un catálogo vacío ni un diagnóstico completo. Una referencia ya cargada permite informar por instancia un manifiesto operativo posteriormente ausente, inválido o alterado, continuando los demás dominios. Admitir otro esquema o revisar estas anclas requiere una revisión expresa; no existe actualización automática.

Cada resultado conserva identidad PEI y B1.1, método/punto, manifiesto, segmentos de sección, ruta, etapa, esperado tipado, procedencia de operandos, dependencias, vínculos originales, observación y obligaciones internas. Todas las observaciones se validan con el núcleo PEI-1 existente.

`execution_origin=independiente` y `original_execution.status=no_observada` son explícitos. Los errores de aserción son de la comparación independiente mediante la operación `unittest` correspondiente, no tracebacks de un método histórico. El campo de traceback queda vacío; no se inventa una ejecución original. Los eventos de lectura asociados a obligaciones son procedencia compartida de la evaluación del padre, no evidencia de que una obligación bloqueada haya leído o ejecutado su aserción.

## 4. Operaciones, dependencias y condiciones

| Elemento | Tratamiento implementado |
|---|---|
| SHA, tamaño y existencia | Se leen operandos actuales y se comparan con argumentos históricos preservados. `is_file=False` es un predicado completado falso; SHA sin fuente es dato no disponible, no una aprobación |
| Argumentos en manifiestos | Se verifica su vínculo con la referencia. Un operando derecho o un registro histórico reemplazado queda bloqueado como `operand_binding_changed`; no se adopta como nuevo esperado |
| REN/CENTRAL/U | Se leen los lados izquierdos operativos; una arista falsa queda visible y bloquea las derivaciones dependientes. No se usa su `after` como atajo |
| G directo | Hash observado igual al argumento: retorno directo del contrato de llamada; G1–G3 no ejecutadas, sin contarlas como tres aprobaciones |
| G1–G3 | G1 compara disponibilidad del registro; G2 pertenencia al historial exacto; G3 el endpoint registrado. G1/G2 falsas bloquean las obligaciones posteriores. Cambios del historial o endpoint no amplían la lista de aceptaciones |
| W1 | Solo el par exacto preexistente activa la rama excepcional. Se registra `no_ejecutada`, no una omisión realmente ejecutada por el histórico. Un par cercano compara W1; no se extiende la excepción |
| Guardas MATLAB | Se conserva `all(is_file)` sobre el grupo completo. M01/M15 tienen efecto original de método; M05.g de bucle. Fuente ausente y hermanos bloqueados conservan disponibilidad individual. Las capturas siguen en un dominio separado |
| Comentarios M02 | Comparación literal por multiconjuntos. Los tres respaldos previos se verifican con sus hashes antes de tokenizar. No se restauran ni reformulan las siete cadenas faltantes |
| AST M12/M14 | Se comprueban los respaldos previos y se comparan árboles con docstrings y operaciones intactas. No se compilan ni importan las funciones |
| Ramas no aplicables | Se conservan los 35 descriptores, con razón explícita y sin buscar un supuesto respaldo alternativo |
| Contratos F | Las 21 instancias de alias, valores, tipos y firma permanecen `functional_contract_pending_B2.4`; no se ejecutan |

La validación de identidad detecta pérdidas del universo archivado. Esta capa evalúa sus 609 descriptores; no reconstruye automáticamente un catálogo ampliado si se añaden dominios a otros manifiestos. Los registros esperados alterados se informan, y las anclas impiden adoptar silenciosamente manifiestos nuevos como la misma referencia. No se presume que un diagnóstico de este universo cubra futuros puntos nuevos.

## 5. Cobertura y diagnóstico observado

| Concepto | Cantidad |
|---|---:|
| Métodos históricos | 18 |
| Puntos estáticos | 55 |
| Descriptores PEI/B1.1 distintos | 609 |
| Identificadores históricos enlazados, todos `resolved=false` | 26 |
| Comparaciones de descriptor completadas | 553 |
| Coinciden | 293 |
| No coinciden | 260 |
| Ramas originales no aplicables | 35 |
| Contratos F fuera de B2.3 | 21 |

Las llamadas G/W cuentan como contratos de llamada, no como aserciones originales observadas. Sus obligaciones internas se informan aparte; no aumentan los 55 puntos ni los 609 descriptores:

| Obligaciones internas G/W | Cantidad |
|---|---:|
| Completadas, coinciden | 385 |
| Completadas, difieren | 165 |
| No ejecutadas por retorno directo G | 33 |
| Bloqueadas | 2 |
| Total de obligaciones registradas | 585 |

Las dos bloqueadas corresponden a G2/G3 de `pyproject.toml` en M13.a: G1 no encuentra registro en la sección `python` del libro. No se inventa uno desde `new_python`. En esta lectura real no faltaron archivos objetivo, no fallaron guardas MATLAB y no hubo errores de infraestructura del evaluador. Las pruebas temporales sí provocan ausencias, JSON inválido, esquemas incorrectos y bloqueos, conservándolos como resultados no aprobados.

| Piloto / subconjunto | Descriptores | Coinciden | Difieren | Sin ejecutar |
|---|---:|---:|---:|---:|
| M03 | 22 | 1 | 21 | 0 |
| M17 | 38 | 11 | 27 | 0 |
| Otros 16 métodos, 53 puntos | 549 | 281 | 212 | 56 |

Se conservan las siete exclusiones M17 y los dominios distintos de proyecciones/waning. Las 609 categorías brutas de comparación coinciden con B1.1; esta comparación no afirma que ambos evaluadores hayan ejecutado métodos originales ni que todas las posibles modificaciones futuras sean equivalentes.

El contexto preserva A=3, C=3 y E=28 para los 34 pares exactos de la auditoría. Cada vínculo indica su alcance auditado y, cuando hay un SHA de fuente observado, si coincide con el endpoint auditado. No se aplica la categoría de un par a otras etapas del mismo archivo. No se infieren B/D ni nuevas categorías E para otros conflictos. Los E continúan con versión histórica no recuperada; los C continúan sin aprobación formal establecida. La línea base actual conserva `historical_continuity_claim=false`; no se usa para recuperar ningún contenido perdido.

## 6. Ejecuciones y registros

Comando de verificación documental final:

```powershell
.venv/Scripts/python.exe -B -X utf8 docs/test_separation_2D2C_B2_3_2026-11-04/validate.py --delivery
```

El registrador ejecuta primero las pruebas nuevas y después estas comprobaciones focalizadas, usando `run_tests.py` sin modificarlo:

```powershell
.venv/Scripts/python.exe -B run_tests.py test_historical_visibility_support -v
.venv/Scripts/python.exe -B run_tests.py test_historical_evidence_protocol test_assertion_mapping test_documentary_evidence test_integrity_catalog test_historical_snapshot_integrity test_source_revision_traceability -v
```

Resultados definitivos y tiempos: véase `results_delivery.json`. Los logs íntegros son `visibility_tests_delivery.log` y `compatibility_86_delivery.log`; `observations_delivery.json` conserva las 609 evaluaciones y sus obligaciones. Ninguna salida anterior se sobrescribe.

| Grupo definitivo | Pruebas | Aprobadas | Fallos / errores / omisiones | Tiempo del proceso |
|---|---:|---:|---|---:|
| B2.3 | 25 | 25 | 0 / 0 / 0 | 48,03 s |
| B2.2 + B1.1 + B0 + 2A/2B | 86 | 86 | 0 / 0 / 0 | 72,18 s |
| Total de pruebas focalizadas | 111 | 111 | 0 / 0 / 0 | 120,20 s |

La fase posterior de diagnóstico repetido y controles de cierre tardó 48,27 s. El registro final declara `validation_success=true`, determinismo e importación aislada verdaderos, cero diferencias de estado frente a B1.1 y ningún comentario obligatorio faltante. Entorno: Python 3.13.16, Windows 11, intérprete `.venv/Scripts/python.exe`; la versión completa se conserva en el JSON.

Se conservan además `visibility_tests.log` y `compatibility_86.log`: corresponden a una versión intermedia con 20 pruebas nuevas aprobadas y 86 de compatibilidad aprobadas. Después el primer registrador se detuvo por buscar `diagnostics` en el JSON archivado, cuya clave es `results`; se corrigió únicamente el registrador nuevo. Otra tentativa dejó `visibility_tests_final.log` incompleto: Windows informó que no encontraba el log al leerlo tras cerrarlo, y una lectura posterior encontró el archivo. No se establece una causa definitiva para esa incidencia de almacenamiento. Se cambió exclusivamente el registrador nuevo para conservar la salida del subproceso en memoria antes de escribirla. Esa tentativa incompleta no cuenta como validación aprobada.

En el desarrollo inicial también se corrigieron dos supuestos del nuevo test: M13.a no contiene los retornos directos G que se pretendían seleccionar y un docstring no necesita contener literalmente la palabra «docstring». Se selecciona ahora un retorno directo real y se verifica el nodo AST que contiene el texto previo. No se cambiaron aserciones históricas ni expectativas para obtener esos resultados.

El intento `--verified` conserva sus dos logs completos, `observations_verified.json` y `results_verified.json`: 25 pruebas nuevas y 86 de compatibilidad aprobaron, y las comparaciones e inventarios fueron correctos. Su condición global fue falsa únicamente porque el comentario de una propiedad estaba antes de `@property`, en vez de inmediatamente antes de `def`. Se movió ese comentario y se reforzaron dos negativos para mutar copias del manifiesto temporal, conservando intacta su referencia de contraste. El registro `--delivery` corresponde a los archivos finales e incluye sus SHA-256; no se presenta el intento anterior como una validación global satisfactoria.

No se ejecutaron la suite completa, las 49 regresiones, modelos ni MATLAB. Las pruebas del mecanismo pueden aprobar detectando correctamente una comparación histórica falsa: sus éxitos no convierten en verdaderas las 260 diferencias.

## 7. Casos de aceptación

| Caso | Evidencia ejecutable / alcance |
|---|---|
| A06/A07 | Dos diferencias y una coincidencia en temporales dentro del mismo método; operandos y resultados separados |
| A08 | SHA sin fuente bloqueado; `is_file` ausente completado falso, sin skip |
| A09 | JSON inválido, manifiesto ausente y esquema operativo incorrecto; otro dominio continúa. Una referencia raíz inválida se rechaza antes de evaluar |
| A10 | Retorno directo real G; tres obligaciones no ejecutadas |
| A11 | G1 falsa; G2/G3 bloqueadas, sin acceso a None |
| A12 | Histórico sintético fuera de la lista; G2 falsa y G3 bloqueada |
| A13 | Endpoint G3 distinto y mensaje independiente preservado |
| A14 | Negativos REN, CENTRAL y U; no se adopta el after de una arista falsa. Operando derecho reemplazado bloqueado |
| A15 | Predicado excepcional exacto y par cercano con digest controlado en un test temporal. No se fuerza una preimagen SHA ni se ejecuta un SkipTest original; cobertura de la rama, no reproducción de aquella omisión histórica |
| A16 | Guardas colectivas de M01/M15 y M05.g; disponibilidad individual y alcance de método/bucle separados |
| A17 | Fuente de trabajo bloqueada y snapshot verificable, con identidades distintas |
| A18 | Tamaño falso no impide observar el SHA del mismo archivo |
| A19 | Rama before nulo, conservada sin lecturas de sustitución |
| A24 | E y raíz independiente permanecen pendientes. No se vuelven a ejecutar simulaciones; su éxito previo no se emplea para inferir recuperación |
| A25 | C contextual sin autorización; resultado bruto y aprobación separados. No se revalida ni aprueba su justificación científica |
| A30 | Lectura real 22/38, siete exclusiones M17, 55/609 y 26 vínculos sin resolución; inventarios protegen pilotos y respaldos |

También se comprueban determinismo al invertir el orden, rechazo previo de un catálogo incompleto, aislamiento de descriptores contra mutación posterior y conservación del docstring en AST. Las 21 instancias F y A20–A23 permanecen fuera de este bloque. El mecanismo no certifica ejecución original concurrente ni la suite histórica actual: no se ejecutaron aquí.

## 8. Integridad, limitaciones y reversión

El inventario previo de esta entrega contiene 1 128 archivos de `src`, `tests`, `docs`, `examples`, `run_tests.py` y `pyproject.toml`, excluyendo bytecode. La verificación final registra cambios/eliminaciones y adiciones por ruta en `results_delivery.json`. Se verifica además el inventario protegido de 1 226 entradas: los dos pilotos previamente autorizados se reconocen mediante sus vistas originales exactas; no se cambia su inventario. Se comprueban también los 64 archivos de la línea base y sus referencias declaradas mediante la verificación de inventario existente, sin reproducir trayectorias ni ejecutar el ZIP.

Resultado del cierre: los 1 128 archivos anteriores permanecen intactos; cero modificados o eliminados. Del inventario protegido, 1 224 coinciden directamente y dos son los pilotos M03/M17 reconocidos, sin otras diferencias. Los 64 archivos de la línea base aprueban. Se añaden 15 archivos en total: los dos módulos nuevos y 13 archivos en esta carpeta documental. La lista de adiciones del JSON se obtiene antes de escribir ese propio JSON; por ello contiene 14 rutas y debe sumarse `results_delivery.json`, sin interpretarlo como una adición desconocida. La edición final de este informe solo incorpora estas cifras de cierre y no cambia código ni archivos anteriores.

El resultado de importación se comprueba antes de cargar adaptadores para verificar esos inventarios: el evaluador no importa `hpv`, NumPy, los pilotos ni el evaluador B1.1. Los adaptadores se usan después exclusivamente para verificar los bytes de los pilotos ya vigentes. Cada nueva definición `def` tiene inmediatamente antes un comentario en español; el registrador comprueba esa condición.

La protección está delimitada por esos inventarios y el universo PEI; no es una lectura universal de todo el disco. La referencia presupone las 20 anclas documentadas y no valida aprobación histórica por sí misma. La caché de bytes pertenece a una sola evaluación; una nueva llamada vuelve a leer los archivos. No existe un bloqueo transaccional del filesystem: si las fuentes cambian durante la lectura no se promete una instantánea atómica. La comprobación repetida determinista sirve para detectar diferencias observadas, no para garantizar ausencia universal de cambios concurrentes.

Para revertir, retirar únicamente los dos módulos nuevos y esta carpeta documental después de preservar sus registros. No hace falta restaurar ningún método histórico, modificar un piloto ni sustituir un manifiesto. No se incluye una operación automática de borrado.

Permanecen pendientes las decisiones documentales y científicas de A/C/E, los 21 contratos F de B2.4 y la integración/política global de B2.5. No se resuelve, desactiva o reclasifica ninguno de los 26 identificadores originales. El trabajo se detiene en B2.3.
