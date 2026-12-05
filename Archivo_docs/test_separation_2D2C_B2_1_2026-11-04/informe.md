# B2.1: protocolo de evidencia independiente

Fecha: 04/11/2026, America/Hermosillo. Entrega documental. Versión propuesta del protocolo: **PEI-1**. Este documento define contratos para futuras implementaciones; no implementa evaluadores, validadores ni pruebas.

## 1. Alcance y fuentes de autoridad

Se adopta como dirección de trabajo la alternativa 3 de B1.4: conservar los métodos históricos y añadir únicamente las comprobaciones independientes necesarias. M03 y M17 permanecen en sus versiones piloto vigentes. No se añade M18 como piloto ni se amplía la cadena de adaptadores.

Fuentes principales, consultadas sin modificarlas:

| Referencia | Función en el protocolo | SHA-256 del informe consultado |
|---|---|---|
| [2D.2B](../test_separation_2D2B_2026-11-03/informe.md) | Contratos de los 55 puntos, etapas, decisiones documentales/científicas y tramos E | `430b75f3aefafa708e04e59f5823421f40000227b82559b347f61433514e951a` |
| [B1.4](../test_separation_2D2C_B1_4_2026-11-04/informe.md) | Recomendación de visibilidad independiente, riesgos, familias de métodos y aceptación | `cbe552f139b4c30009391928014498801d87cfaad753bfda49d3ef7177da245c` |

Se mantienen como anclas originales [comparison.json](../test_separation_2D1_2026-11-03/comparison.json), [el catálogo B1.1](../test_separation_2D2C_B1_1_2026-11-04/mapping_diagnostics.json), manifiestos existentes y registros de revisión M03/M17. Los hashes anteriores registran la lectura de estas referencias; no sustituyen expectativas históricas ni constituyen firmas de aprobación científica.

El universo vigente contiene **55 puntos estáticos y 609 descriptores**. Los dos pilotos abarcan 2 puntos/60 instancias; los otros 16 métodos, 53/549. Hay 35 descriptores de ramas no aplicables y 21 contratos F que el diagnóstico B1.1 no ejecuta. Las obligaciones G1–G3/W1 están anidadas bajo sus llamadas y no incrementan los 55 puntos.

El último resultado de suite disponible es el archivado en B1.3: **494 métodos, 476 aprobados, 18 métodos fallidos, 72 registros de fallo, cero errores y cero omisiones**. Es una referencia de comparación, no un objetivo numérico que deba imponerse a futuras ejecuciones.

## 2. Principios normativos

En este protocolo, «debe» define una condición de aceptación futura; no indica una funcionalidad ya implementada.

1. Una comprobación conserva su proposición original: operandos, operación, argumentos, filtro, etapa y procedencia. Leer el mismo archivo no demuestra equivalencia.
2. El identificador de una expectativa no depende del valor observado hoy. Un cambio del archivo debe cambiar el resultado, no crear silenciosamente otra comprobación.
3. Se separan identidad, observación, comparación, ejecución, cobertura, trazabilidad y aprobación. Ninguno sustituye a los demás.
4. Una comparación independiente puede evaluar una proposición que el método original no alcanzó. No se presenta por ello como ejecución del método original.
5. Una ausencia, un bloqueo, una omisión original o un contrato no ejecutado nunca se suman a comparaciones aprobadas.
6. Se valida la multiplicidad antes de construir índices por ruta. No se fusionan expectativas de etapas diferentes.
7. Los resultados originales y sus excepciones se conservan. Los estados nuevos son datos suplementarios; no reescriben registros anteriores ni sus identificadores.
8. El alcance H/T es de lectura. No importa ni ejecuta modelos, Python histórico o MATLAB. La cobertura F requiere un bloque expresamente autorizado y verificación de sus fuentes.
9. Los tres A, tres C y 28 E conservan su clasificación y sus límites. No se crea una aprobación retroactiva ni una continuidad desde una fuente perdida.
10. La línea base Tr6/Tr8 es una referencia actual independiente. Sus 49 regresiones no sustituyen hashes ni referencias de otra etapa.

## 3. Esquema de identidad

### 3.1 Entidades y cardinalidades

| Entidad | Identidad propuesta | Invariante |
|---|---|---|
| Método histórico | `method_id` completo, con módulo, clase y método | Se conservan los 18 métodos del inventario original |
| Punto estático | `point_id`, por ejemplo `M18.a`, más ancla original | Hay 55 puntos; los cambios de línea de los pilotos no crean puntos nuevos |
| Instancia | Punto + expectativa + clave/caso + dominio/etapa | Preserva los 609 descriptores y toda multiplicidad legítima |
| Obligación interna | Instancia de llamada + `G1`, `G2`, `G3` o `W1` | No se cuenta como otro punto estático |
| Ejecución de evaluador | `run_id` único con alcance y entorno | Repetir una evaluación produce otra ejecución, no otra expectativa |
| Observación | `run_id` + instancia/obligación + intento | Cada intento conserva su resultado y excepción; no sobrescribe otro |
| Relación histórica | Identificador original + enlaces a puntos/instancias/observaciones | Los 26 IDs lógicos permanecen representados, incluso con subpruebas |

### 3.2 Descriptor obligatorio de instancia

Los siguientes son campos del esquema propuesto, no un manifiesto nuevo creado en esta entrega.

| Campo | Contenido y validación |
|---|---|
| `protocol_version` | `PEI-1`; versiones desconocidas no se aceptan por inferencia |
| `method_id`, `point_id` | Identificadores originales completos y estables |
| `original_anchor` | Ruta de `comparison.json`, localizador del método/aserción, archivo y línea originales, expresión y hash de fuente ya registrado |
| `legacy_instance_id` | ID B1.1 completo, conservado literalmente cuando exista |
| `manifest_origin` | Manifiesto exacto, etapa declarada y referencia de versión disponible; no se elige automáticamente el más reciente |
| `section_segments` | Lista de claves exactas, sin dividir las barras de un nombre de archivo; por ejemplo `["python_before", "src/hpv/models/tr0/initial_conditions.py"]` |
| `legacy_section` | Sección original del catálogo, preservada para correspondencia |
| `target` | Dominio y localizador declarado: producción actual, snapshot, workspace MATLAB, empaquetado u objeto funcional |
| `declared_path` | Texto original de la ruta o referencia simbólica que la produce. No se corrige ni normaliza automáticamente |
| `revision_stage` | Etapa exacta: before, after, new u otra declarada por esa expectativa; distintas etapas permanecen separadas |
| `case_key`, `parameters` | Clave original y parámetros tipados cuando proceda; forma y duración distinguen los nueve casos de cobertura |
| `comparison_contract` | Operador original y sus opciones, operandos/expresiones, mensaje original y reglas de derivación de valores |
| `expected` | Valor literal o referencia/derivación declarada; incluye tipo. Un SHA, tamaño, AST, multiconjunto, firma y tipo de retorno son expectativas distintas |
| `operand_origins` | Procedencia de ambos operandos; para una arista, ambos manifiestos/secciones y etapas |
| `purposes` | H/T/F/S según la proposición. Un SHA de ecuaciones es T con intención científica, no S por su nombre |
| `conditions`, `dependencies` | Rama original, guarda, requisitos de datos, aristas previas y relación de orden; no un booleano de aprobación |
| `original_order` | Orden original del bucle/caso si se conoce. Se conserva aunque la presentación independiente se ordene por identidad |
| `original_failure_links` | IDs lógicos históricos asociados y tipo de relación; asociación no significa que esa instancia originara el primer fallo visible |

Las claves nuevas no reemplazan `id`, `section`, `stage` o estados ya almacenados en B1.1. Una futura capa de compatibilidad mantendrá ambos formatos y documentará cualquier pérdida de información.

### 3.3 Reglas de localización y expectativa

- Una ruta de producción y una captura son objetivos distintos, aunque compartan basename y esperado. M10/M11 conservan sus dos subdominios MATLAB.
- No se convierte una ruta absoluta externa en relativa ni se cambia de `source` a `workspace_source` por conveniencia: se conserva la expresión usada por cada punto. La ruta resuelta del equipo pertenece a la observación, no sustituye el localizador declarado.
- Para las secciones con nombres de archivo que contienen `/`, `section_segments` evita ambigüedad. Una representación JSON Pointer, si se usa, deberá escapar sus segmentos; no cambia la clave histórica.
- Un hash esperado se conserva como texto literal. No se modifica mayúsculas/minúsculas ni se sustituye por el hash actual. Las reglas de comparación serán las de la aserción original.
- Si no existe una expectativa SHA, no se fabrica. Un contrato de tamaño puede verificarse por tamaño, pero no se presenta como identidad completa de bytes.
- En M13.b, `before_sha256=None` significa que la condición de esa comprobación no aplica. El descriptor se conserva; no se lee una fuente de producción como supuesto snapshot alternativo.
- Si una expectativa se deriva de REN/CENTRAL/U, la identidad conserva la derivación y sus orígenes. El valor calculado en la ejecución se registra aparte y solo se usa tras verificar las aristas necesarias.

### 3.4 Identificador canónico propuesto

La instancia canónica representará una tupla ordenada:

`(versión del protocolo, método, punto, ancla original, manifiesto/sección, clave, dominio/localizador, etapa, operador, esperado/derivación, parámetros tipados)`.

Se propone una serialización JSON canónica, sin espacios y con claves de objetos ordenadas, seguida de SHA-256 con prefijo de versión. Es un **identificador nuevo de metadatos**, no un nuevo hash esperado del archivo. Su especificación exacta y vectores de ejemplo se validarían en B2.2 antes de usarla. Hasta entonces, el ID B1.1 sigue siendo el enlace vigente.

No entran en esa identidad el hash observado, el resultado, la categoría A/C/E, una decisión, la hora, la duración, la ruta resuelta del equipo o el orden de presentación. Una modificación del esperado genera una instancia candidata distinta y debe detectarse como ausencia de la antigua más incorporación no autorizada de otra; no legitima el reemplazo.

Los parámetros numéricos deberán conservar tipos y estructura. Por ejemplo, las duraciones originales `0.5`, `1`, `2` no se unifican cambiando todos los tipos a float. Valores no serializables o no finitos no se convierten en texto ambiguo para decidir igualdad: se conserva el error de representación y el resultado bruto cuando exista.

## 4. Esquema de observación y procedencia

| Campo | Regla |
|---|---|
| `observation_id`, `run_id`, `instance_id` | Enlace unívoco al descriptor y a su intento |
| `execution_origin` | `metodo_original`, `piloto` o `independiente` |
| `execution` | Estado, causa, requisitos, rama, intento de lectura y secuencia observada |
| `comparison` | Estado, operación, esperado/observado y booleano de la proposición, cuando se haya evaluado |
| `assertion_result` | Booleano o null del assert observado; no se inventa un assert ejecutado en un retorno de helper |
| `raw_exception` | Tipo, mensaje, traceback y evidencia de procedencia; AssertionError y FileNotFoundError se distinguen |
| `source_observations` | Ruta declarada/resuelta, disponibilidad, tamaño y SHA observados cuando se midieron; no son automáticamente expectativas verificadas |
| `original_execution` | Estado conocido/no observado de la comprobación en el método original y evidencia que lo respalda |
| `evidence_refs` | Logs, registros, snapshots y localizadores de observación; un texto de informe no se confunde con un callback de ejecución |
| `traceability_context` | Categoría existente y par exacto al que corresponde, evidencia y límites; fuera del conjunto evaluado se indica `not_assessed` |
| `approval_context` | Estado, alcance y referencia de decisión, separado de la categoría y del resultado. Ausencia de decisión: `not_established` |
| `environment` | Intérprete, versiones pertinentes, origen de imports, plataforma, codificación y configuración de descubrimiento cuando corresponda |

El orden de presentación puede ser canónico. La secuencia real y el orden original se conservan en campos distintos. La comparación determinista de informes excluye metadatos volátiles como hora y duración; no elimina excepciones ni diferencias.

Las observaciones nuevas se agregan en registros fechados. No se reescriben `pilot_execution.json`, logs anteriores ni registros M03/M17. No se reemplaza una excepción archivada por una etiqueta interpretativa.

## 5. Estados de comparación y ejecución

### 5.1 Eje de comparación

| Estado | Significado | Booleano |
|---|---|---|
| `coincide` | La proposición especificada fue evaluada y es verdadera | true, salvo el caso de llamada sin assert, que se describe por su predicado de rama |
| `no_coincide` | La proposición fue evaluada y es falsa | false |
| `no_disponible` | Falta un operando o no puede obtenerse válidamente | null |
| `no_evaluada` | No se intentó la proposición por rama, alcance, omisión original o bloqueo | null |

Se conserva qué predicado se evaluó. En una llamada G puede haberse evaluado `digest == historical` y retornado sin ejecutar G1–G3; no se inventa por ello un `assertion_result=true` para esas tres obligaciones.

### 5.2 Eje de ejecución

| Estado | Significado | Regla |
|---|---|---|
| `completada` | Terminó la evaluación de la proposición o de la rama especificada | Puede terminar en `no_coincide`; no equivale a aprobado |
| `bloqueada` | No puede evaluarse por requisito necesario ausente, desconocido o falso | Se enumeran dependencias y su resultado; no se cuenta como coincidencia |
| `no_ejecutada` | No se ejecutó por rama no aplicable, fuera de alcance o falta de implementación | Motivo obligatorio; no equivale a cobertura realizada |
| `error_ejecucion` | Una ejecución observada lanzó una excepción distinta de AssertionError/SkipTest antes de completar la comparación | Conservar la excepción; no convertirla en otro contrato |
| `error_infraestructura` | Falló el esquema, catálogo, lectura de manifiesto, serialización necesaria, origen de módulos o evaluación del mecanismo | Registrar y continuar con dominios independientes |
| `omision_original` | Se observó el SkipTest exacto del código original | No añadir SkipTest nuevo ni considerarlo comparación aprobada |

AssertionError representa normalmente una comparación completada y falsa; su tipo y mensaje se conservan. Una fuente ausente puede producir `error_ejecucion` con FileNotFoundError en el método original/piloto, o bloquear una lectura independiente. El hecho de ausencia es el mismo; el origen y el comportamiento observado no se sustituyen entre sí.

### 5.3 Combinaciones y compatibilidad

| Situación | Comparación | Ejecución | Resumen compatible con B1.1 |
|---|---|---|---|
| Igualdad verdadera/falsa | coincide / no_coincide | completada | coincide / no_coincide |
| `is_file()` devuelve False | no_coincide | completada, causa `source_missing` | fuente_ausente, conservando false |
| SHA no obtenible por archivo ausente | no_disponible | bloqueada o error_ejecucion según origen | fuente_ausente, booleano null |
| G2/G3 requieren G1 válido y G1 falla | no_evaluada | bloqueada | bloqueado_por_dependencia |
| Rama `before_sha256 is not None` falsa | no_evaluada | no_ejecutada | no_ejecutado |
| JSON de manifiesto inválido | no_disponible | error_infraestructura | error_de_infraestructura |
| SkipTest original observado | no_evaluada | omision_original | no_ejecutado, con causa exacta |

La capa de compatibilidad conservará también el estado bruto anterior. No se modifica el formato ni el significado de los archivos B1.1. Combinaciones incoherentes —por ejemplo booleano true con ejecución bloqueada, o `no_coincide` sin operandos ni error explicativo— se rechazarán como problemas de protocolo.

`original_execution` será `no_observada` por defecto cuando no exista evidencia suficiente. Un fallo del método en una línea no prueba el recorrido de todas las instancias anteriores o posteriores. Una inferencia de control de flujo, si se documenta, se etiqueta como inferencia y no como observación directa. Que el alias preceda al AST en M12/M14 no lo vuelve un bloqueo del diagnóstico ni proporciona por sí solo un registro de llamada.

## 6. Dependencias G1–G3 y W1

### 6.1 Tipos de dependencia

Cada dependencia debe identificar origen/destino, tipo y condición:

- **De datos:** un operando depende de una lectura o entrada de manifiesto válida.
- **De arista:** el hash de una etapa siguiente solo es utilizable tras verificar la relación anterior.
- **De guarda/rama:** determina si la obligación aplica.
- **De control original:** un assert anterior impidió alcanzar otro en el código original.

El último tipo no bloquea automáticamente una comparación independiente que dispone de sus operandos. Por ejemplo, un lector puede comprobar SHA y tamaño aunque el tamaño difiera. Debe decir que se trata de dos evaluaciones independientes, no de dos aserciones originales alcanzadas.

Un requisito de datos/arista falso o ausente sí impide evaluar honestamente sus dependientes. No se usa un valor supuesto para continuar ni se provoca un TypeError por acceder a un registro None. Ciclos, dependencias ambiguas o IDs no declarados se informan; no se aprueban por visitar un nodo una vez.

### 6.2 Contrato G

Se conserva el orden lógico del helper existente:

1. Leer la fuente y obtener su SHA. Si falta, registrar ausencia/excepción y dejar las obligaciones dependientes sin evaluación.
2. Evaluar `digest == historical`. Si coincide, registrar `direct_hash_return`. La llamada satisface esa rama, pero G1/G2/G3 quedan **no ejecutadas por retorno directo**, sin tres aprobaciones ficticias.
3. Si no coincide, consultar exclusivamente `LEDGER.python` para la ruta exacta.

| Obligación | Proposición original | Requisito | Si falla |
|---|---|---|---|
| G1 | `record is not None` | Fuente disponible y rama sin identidad directa; libro legible | G1 false; G2 y G3 bloqueadas |
| G2 | `historical in record["historical_sha256"]` | G1 true | G2 false; G3 bloqueada |
| G3 | `digest == record["after_sha256"]` | G1 y G2 true | G3 false; la llamada no satisface el contrato |

Un libro inválido es error de infraestructura, no G1 false. Un registro ausente en un libro válido sí permite evaluar G1 como falso. No se añade pyproject al libro para evitar el bloqueo conocido de M13.a. Tampoco se acepta un hash porque figure en otro registro o en la línea base actual.

Los resultados de llamada y obligaciones se presentan en niveles diferentes. No se suman como si fueran cuatro puntos estáticos ni se duplican fallos brutos de unittest. Un resumen de llamada puede heredar el fracaso de una obligación, conservando el assert concreto que lo produjo.

### 6.3 Aristas anteriores a G

M05, M06 y M16 conservan sus relaciones REN/CENTRAL/U y sus condiciones originales. Deben registrarse ambos operandos de cada relación, manifiesto/sección/etapa de cada lado y hash derivado posterior.

Si una arista no aplica, no se exige una entrada inexistente. Si aplica y no coincide, las evaluaciones que necesitan el hash posterior quedan bloqueadas; no se adopta silenciosamente el after. Los cinco módulos de proyecciones y cuatro de waning siguen siendo dominios distintos.

### 6.4 Contrato W

W lee la **fuente MATLAB de trabajo**, no la captura, y compara su SHA con el histórico mediante W1. Se conserva únicamente la excepción existente para este par:

- Histórico: `9fbf82174343751089e2e53b5fab78d06ff39f02e4dc3f7f24f4e3dbc8e86209`.
- Observado: `4e3ae6b00e1a9f43212e5b6a82299ffb32eccd9580dd84bb9e52e3b03d10c613`.

Cuando se observe ese par exacto en una ejecución del helper, se conserva su SkipTest y W1 no ejecutada. Un lector independiente puede registrar que corresponde a la rama especial, pero no afirmar que ejecutó un SkipTest que no llamó. Ninguno de esos casos aprueba identidad de fuente ni amplía la excepción.

Otro par debe someterse a W1. Si la fuente falta, no se inventa esa rama ni una omisión aceptada. M15 usa SHA directo y no hereda la excepción W.

## 7. Guardas MATLAB y subdominios

| Punto/familia | Regla original | Tratamiento independiente |
|---|---|---|
| M01 | Si no existen todas las fuentes, SkipTest del método | Registrar la guarda colectiva y fuentes ausentes; comprobaciones originales no alcanzadas no se aprueban |
| M05.g | Solo entra al bucle W si existen todas | Si la guarda es falsa, registrar no entrada/bloqueo del grupo, no un SkipTest inventado |
| M15 | Ausencia de alguna fuente produce SkipTest del método | Conservar el alcance colectivo y no aplicar la excepción W |
| M06–M11/M13, según punto | Disponibilidad y lecturas de fuente/captura sin esa misma guarda colectiva | Preservar exactamente el contrato de cada punto; no añadir guardas por analogía |

La guarda se representa por la lista completa de miembros, la expresión original y su resultado. Una fuente presente no convierte en verdadero `all(is_file)` cuando falta otra. Se conserva la disponibilidad individual sin afirmar que el original ejecutó sus igualdades.

Las capturas H se comprueban independientemente del workspace. Un workspace ausente no impide validar un snapshot local existente, ni un snapshot válido demuestra identidad con la fuente de trabajo. M10/M11 mantienen cuatro pares vivo/copia por modelo; no se fusionan sus ocho instancias.

No se ejecuta MATLAB ni se generan MAT. Las diferencias documentales demográficas y las revisiones ejecutables HPV18 siguen bajo decisiones distintas. El protocolo registra sus hechos; no aprueba ninguna versión.

## 8. Cobertura funcional pendiente

Los 21 descriptores F no ejecutados por el diagnóstico B1.1 se distribuyen así:

| Punto | Contrato | Instancias | Requisito para complemento independiente |
|---|---|---:|---|
| M12.a | Alias público `old is coverage_to_rate` | 1 | Imports actuales verificados de `src/hpv`; comparación de objetos real |
| M12.c | `assert_array_equal` contra función histórica verificada | 9 | Tres entradas × tres duraciones originales, sin cambiar opciones de la comparación |
| M12.d | Igualdad de tipos de retorno | 9 | Las mismas nueve combinaciones; comparar tipos reales, no solo nombres o valores |
| M12.e | Igualdad de `inspect.signature` | 1 | Comparar firmas reales, no inferirlas de llamadas exitosas |
| M14.a | Alias `_matlab_round is matlab_round` | 1 | Imports actuales y objeto compartido real |
| **Total** | | **21** | No presupone 21 métodos unittest nuevos |

Entradas originales de M12: `0.48`, `[0, 0.48, 0.7, 0.9]` y `[[0, 0.2], [0.4, 0.9]]`; duraciones `0.5`, `1`, `2`. Se conservan estructuras, tipos de argumentos y nueve combinaciones. No se sustituye `assert_array_equal` por `allclose`, ni se habilitan opciones más estrictas que cambien su contrato.

M12.b y M14.b siguen siendo contratos AST existentes: mantienen docstrings; M14 conserva únicamente la normalización de nombre ya presente. Un complemento F no requiere que esos AST coincidan y no autoriza excluir sus docstrings. Las comparaciones documentales B0 de tres pares A no se generalizan a estas funciones o a módulos E completos.

Antes de cualquier ejecución F futura se debe:

1. Revisar si otra prueba ya proporciona cobertura equivalente de la misma proposición y argumentos; referencias solo contextuales no bastan.
2. Verificar la copia R4 contra su expectativa existente y extraer únicamente la función necesaria. No importar o ejecutar el módulo histórico completo ni usar el código actual como su propio esperado.
3. Comprobar que los imports actuales procedan de `src/hpv`, sin contaminación de `source_snapshot.zip` o módulos históricos en `sys.modules`.
4. Registrar esperado/observado antes de serializarlos. Nombres de tipos, repr de objetos o firmas convertidas a texto son presentación, no sustitutos de la operación original.
5. Mantener identificadores y resultados de los asserts históricos. El complemento independiente tiene su propia observación; no afirma haber desbloqueado M12 dentro del método original.

Las pruebas Decimal, formas, errores y no mutación de utilidades ya existentes no se eliminan. Las 49 regresiones Tr6/Tr8 y los contratos demográficos siguen siendo cobertura actual distinta. No se optimizan ni duplican simulaciones como parte de este protocolo.

## 9. Política de cobertura, resultados y trazabilidad

### 9.1 Contadores separados

Todo informe futuro distinguirá:

- Puntos estáticos, descriptores, obligaciones internas e intentos de ejecución.
- Dominio esperado y observado, ausencias de catálogo, entradas adicionales y duplicadas.
- Ramas aplicables/no aplicables y comprobaciones fuera del alcance elegido.
- Comparaciones completadas verdaderas/falsas, datos no disponibles y no evaluadas.
- Ejecuciones bloqueadas, errores y omisiones originales.
- Tests del mecanismo aprobados/fallidos, resultados de las fuentes y resultados de la suite histórica.

La completitud del catálogo, la completitud de observación y la satisfacción de contratos son propiedades diferentes. Se puede tener un catálogo completo y numerosos fallos de comparación. Un bloque H/T puede estar completamente informado y declarar F pendiente; no anuncia por ello cobertura completa de los 609 descriptores.

Un hash actual diferente no desaparece agrupando causas por archivo. Los resúmenes pueden agrupar para lectura humana, pero conservan todas las identidades y expectativas. El orden de entrada no debe alterar el conjunto de resultados.

### 9.2 Correspondencia con los 26 identificadores

La relación histórica se mantiene como una tabla separada y no cambia los IDs originales. Incluye `original_failure_id`, punto(s), instancia(s), observaciones nuevas, tipo de cobertura —equivalente, parcial o contextual— y `resolved=false` mientras no exista una decisión expresa con evidencia suficiente.

La presentación vigente tiene 21 fallos de subprueba M03, 27 M17 y otros 24 registros: 72 en total. Las futuras salidas independientes no sustituyen esos resultados. Si aparecen otros IDs por comprobaciones adicionales, se explican por origen y contrato, sin exigir artificialmente 72 fallos ni considerarlos automáticamente regresiones científicas.

### 9.3 Evidencia y aprobación

- A significa delta documental demostrado para un par exacto, no identidad de bytes ni aprobación de otros archivos.
- C significa modificación científica documentada; no establece por sí sola aprobación formal.
- E conserva la ausencia del contenido histórico esperado. Ni un AST actual vacío ni una trayectoria correcta recuperan sus bytes.
- Los estados B/D no se infieren de nombres, silencio o notas narrativas.
- Una aprobación de visibilidad de pruebas no es una aprobación de ecuaciones, parámetros o referencias.
- El catálogo de 28 E no se amplía ni reduce automáticamente por otra discrepancia de una etapa distinta.

Las referencias de anticuerpos se conservan por etapa y entradas. El protocolo no mezcla K histórica/ajustada, calendarios, datos C16, matrices de genotipo o umbrales para sustituir esperados. La raíz actual Tr6/Tr8 conserva `historical_continuity_claim=false`.

### 9.4 Estado de salida propuesto

Para un futuro comando independiente, se propone:

| Código | Condición |
|---|---|
| 0 | El alcance declarado se evaluó satisfactoriamente: sin diferencias ni huecos requeridos. Las ramas legítimamente no aplicables permanecen listadas y no se suman a aprobados |
| 1 | Hay comparaciones falsas o contratos de llamada no satisfechos, sin problemas que impidan interpretar el alcance |
| 2 | Hay errores de protocolo/infraestructura, fuentes o referencias requeridas ausentes, cobertura desconocida o evaluación requerida incompleta |

Precedencia propuesta: 2 antes de 1 antes de 0, conservando todos los contadores y fallos. Un bloqueo por una comparación previa falsa se registra con esa causa y no necesita convertirse en un error de infraestructura: la comparación previa ya impide el éxito. Un bloqueo por dependencia ausente/desconocida sí deja cobertura incompleta.

El retorno directo G y las ramas condicionales no aplicables no generan falsos huecos cuando su contrato condicional quedó determinado. La guarda MATLAB falsa o una omisión W dejan la identidad de fuente sin verificar y no producen una certificación satisfactoria global.

Esta política **no cambia** los códigos actuales de los recolectores, helpers o unittest. Su interfaz y uso en CI requieren aprobación en B2.5. Las pruebas sintéticas pueden aprobar al detectar correctamente un fallo; ese éxito se informa separado de la salida no satisfactoria del comprobador sobre fuentes discrepantes. No se añaden skip, xfail o listas de fallos aceptados para obtener verde.

## 10. Casos de aceptación para futuras pruebas

Son casos especificados, no pruebas ejecutadas en B2.1.

| ID | Entrada o escenario | Resultado exigido |
|---|---|---|
| A01 | Mismo punto/ruta en dos manifiestos, etapas o hashes esperados distintos | Dos instancias, sin deduplicación por ruta |
| A02 | Cambia solo el SHA observado | Misma identidad de expectativa; nueva observación y resultado que corresponda |
| A03 | Se sustituye un esperado histórico por uno actual | Detectar pérdida de la expectativa original y candidato adicional, no aprobar reemplazo |
| A04 | Copia adicional idéntica: 23 candidatos M03 o 39 M17 | Rechazo por multiplicidad antes de formar un diccionario |
| A05 | Falta una instancia, incluida E28 de `new_python` | Cobertura incompleta, aun si coincide el resto del catálogo |
| A06 | Dos diferencias y una coincidencia en el mismo método | Registrar las tres; no detenerse tras la primera diferencia |
| A07 | SHA directo coincide/difiere | Operandos exactos y comparación completada true/false, sin A/C interpretativos |
| A08 | Fuente requerida ausente | Hecho de ausencia; booleano false para `is_file` o null para SHA no obtenible; no aprobado ni omisión aceptada |
| A09 | Manifiesto ausente, inválido o esquema desconocido | Infraestructura/alcance incompleto; conservar puntos conocidos y continuar otros dominios, sin fingir cero expectativas |
| A10 | G con SHA actual igual al histórico | Retorno directo identificado; G1–G3 no ejecutadas, sin tres aprobaciones |
| A11 | G sin registro en libro válido | G1 false, G2/G3 bloqueadas; ningún acceso a None ni registro inventado |
| A12 | G con histórico fuera de `historical_sha256` | G2 false; G3 bloqueada, sin aceptar otro histórico |
| A13 | G1/G2 verdaderos, endpoint G3 diferente | G3 false con sus operandos; no aceptar el hash de otra raíz |
| A14 | Arista REN/CENTRAL/U falsa o faltante | No adoptar el after; registrar origen de ambos lados y bloqueo correspondiente |
| A15 | Par W exactamente especial y un par cercano diferente | Solo el primero corresponde al SkipTest original; el otro evalúa W1 |
| A16 | Falta una fuente de una guarda MATLAB colectiva | Guarda falsa y estado de todo el grupo; disponibilidad individual conservada; H de capturas sigue siendo evaluable |
| A17 | Misma fuente MATLAB y su snapshot | Dos objetivos/propósitos distintos, aunque compartan esperado |
| A18 | Tamaño falso y SHA calculable | Se pueden observar ambos independientemente; no afirmar que el original alcanzó su segundo assert |
| A19 | `before_sha256=None` | Rama no aplicable, descriptor conservado, sin leer otra fuente como supuesto before |
| A20 | Alias verdadero pero AST con docstring diferente | Dos resultados distintos; el éxito de F no reformula ni aprueba el AST |
| A21 | M12: tres entradas × tres duraciones | Nueve comparaciones exactas de valores y nueve de tipos, además de alias y firma |
| A22 | Tipo con nombre textual igual pero objeto de tipo distinto, o firma representada ambiguamente | Decidir con los objetos/operación originales; no por la etiqueta serializada |
| A23 | Fixture F alterado o import actual desde fuentes congeladas | Bloqueo/error y origen registrado; no compilar ni usar como producción |
| A24 | E con simulaciones actuales aprobadas | E sigue pendiente; ninguna continuidad histórica inferida |
| A25 | Modificación C documentada sin aprobación formal | Comparación bruta conservada; aprobación `not_established` |
| A26 | Se invierte el orden de entrada | Mismas identidades/resultados, sin perder secuencia observada; cambian solo campos volátiles permitidos |
| A27 | Dependencia cíclica o inexistente | Infraestructura/bloqueo explícito, no aprobación por visita previa |
| A28 | Clases con fixtures o parches de globals concurrentes | No afirmar ejecución original equivalente sin protocolo de TestSuite/aislamiento verificado |
| A29 | Catálogo completo con F fuera de alcance | Completitud de catálogo sí; cobertura global ejecutada no; F pendiente visible |
| A30 | Pilotos vigentes y mapa histórico | Conservar 22/38 instancias, siete excepciones M17 y los 26 IDs originales; ningún fallo se considera resuelto por nueva presentación |

Las implementaciones podrán agrupar varios casos en un método de prueba si conservan visibilidad por caso. La cantidad de tests no sustituye la demostración de estas propiedades.

## 11. Secuencia B2.2–B2.5

La numeración siguiente concreta los pasos de B1.4. Cada bloque necesita autorización de implementación separada. B2.1 no autoriza cambios de código.

| Bloque | Objetivo y posibles archivos nuevos | Verificación y condición de cierre | Fuera de alcance |
|---|---|---|---|
| **B2.2: identidades y validador de protocolo** | Definir estructuras/canonicalización y validar identidad, multiplicidad, estados y enlaces. Posibles `tests/historical_evidence_protocol.py` y `tests/test_historical_evidence_protocol.py`, con temporales | Casos A01–A05, A09, A22, A26–A29; correspondencia 55/609, 26 IDs y etapas. Validar antes de indexar. Sin evaluar producción ni ejecutar históricos | No modificar recolectores, adaptadores, manifiestos ni funciones de comparación existentes |
| **B2.3: evidencia H/T independiente** | Capa nueva sobre lectores/catálogo existentes, por ejemplo `tests/historical_visibility_support.py` y pruebas específicas. Emitir comparaciones, ramas, obligaciones, guardas y cobertura sin editar métodos | Casos A06–A19, A24/A25/A30; equivalencia de operandos, las dos etapas de una ruta, bloqueos G y MATLAB. No atribuir ejecución original a lecturas independientes | No nuevos pilotos, no normalización AST, no aprobaciones A/C/E, no ejecución MATLAB ni Python histórico |
| **B2.4: complementos funcionales pendientes** | Cubrir solo lagunas F verificadas, por ejemplo `tests/test_historical_functional_complements.py`. Reutilizar pruebas existentes cuando su cobertura sea exactamente equivalente | Casos A20–A23; observar las 21 instancias de contratos F con orígenes correctos; mantener los AST históricos intactos. Función R4 aislada solo tras verificar su evidencia | No ejecutar módulos históricos completos, alterar valores/tolerancias, sustituir referencias o retirar pruebas existentes |
| **B2.5: integración e informe global** | Integrar las salidas independientes, mapa de 26 IDs, contadores y política de salida. Nuevos logs/resultados/documentación de uso; usar `run_tests.py` sin modificarlo | Grupos B2.2–B2.4, pilotos vigentes, 19 B1.1, 9 B0, 23 2A/2B, 49 regresiones y suite completa tras cambio autorizado. Comparar con B1.3 sin forzar 72 fallos | No declarar resueltos históricos por aprobar el mecanismo; no modificar CI o contratos científicos sin autorización adicional |

### Dependencias de implementación

- B2.2 será un núcleo de datos/validación con biblioteca estándar, sin importar modelos, pruebas históricas ni adaptadores.
- B2.3 dependerá de B2.2 y de lectores existentes. Estos no deberán depender de la capa nueva, evitando un ciclo. Si reutilizar una API exige modificarla, se presenta antes una propuesta acotada; no se parchea silenciosamente.
- B2.4 dependerá del protocolo y de la evidencia de funciones, no de que un AST documental coincida ni de que H/T estén verdes.
- B2.5 integra resultados separados. No necesita modificar todos los métodos originales ni crear una nueva ejecución de las 49 simulaciones por cada consumidor.

Estos destinos son propuestas, no archivos creados. No se introduce un motor común de transformación de fuentes, no se migra M03/M17 y no se implementa M18.

### Validación y reversión futuras

Cada bloque deberá inventariar antes los archivos existentes, declarar exactamente sus adiciones/cambios autorizados y guardar resultados nuevos sin sobrescribir otros. Primero se validarán sus casos temporales; después sus lectores/referencias y, cuando se implemente integración, los grupos numéricos/científicos y la suite general.

La estrategia preferida es aditiva. Revertir una integración nueva no debe requerir restaurar fuentes de los 18 métodos ni cambiar sus hashes. Se conservarán evidencias y logs y se registrará la decisión inversa. No se retirarán originales del descubrimiento. Cualquier excepción que requiera tocar los adaptadores vigentes queda fuera de estos bloques salvo autorización explícita.

## 12. Decisiones pendientes

1. Aprobar PEI-1 como contrato operativo y sus nombres de campos/estados; aprobar en B2.2 la serialización canónica exacta y los vectores de compatibilidad con IDs B1.1.
2. Autorizar B2.2 y, después, cada bloque B2.3–B2.5 con archivos y pruebas concretos. La autorización actual cubre solo este documento.
3. Confirmar la política propuesta 0/1/2 y su integración de informes en B2.5, sin modificar los comandos existentes ni CI automáticamente.
4. Revisar la cobertura F ya existente antes de añadir complementos; autorizar la ejecución aislada de la función histórica verificada cuando se implemente B2.4.
5. Tratar por separado cualquier endurecimiento de `compare_execution`, extracción de utilidades o cambio de API acumulada. Las limitaciones de multiplicidad documentadas en B1.4 no se corrigen aquí.
6. Mantener pendientes decisiones documentales —comentarios, AST, pares A, relación MATLAB/snapshot— y científicas —tramos C, referencias/versiones—. Este protocolo no las aprueba.
7. Mantener los 28 E y la independencia de la raíz actual. Recuperar fuentes o adoptar otra raíz exige su propia evidencia y alcance; no se usa para hacer desaparecer expectativas anteriores.

## 13. Entrega y control de integridad

Único archivo creado: `docs/test_separation_2D2C_B2_1_2026-11-04/informe.md`. No se recrean ni modifican 2D.2B o B1.4.

Antes de la creación se registraron SHA-256 de **1 114 archivos anteriores** en `src`, `tests`, `docs`, `examples`, `run_tests.py` y `pyproject.toml`, excluyendo bytecode. La verificación final exige cero cambios o eliminaciones y este informe como única adición. Se comprueban también los inventarios protegidos existentes y los 64 archivos de la línea base, reconociendo los dos pilotos ya vigentes por sus transformaciones exactas, sin cambiar las expectativas del inventario.

Las tareas realizadas son consulta documental, definición del protocolo y verificaciones de lectura/integridad. No se implementan evaluadores, validadores o tests; no se ejecutan suites, pilotos, funciones históricas, simulaciones ni MATLAB. Todos los ejemplos, campos y casos de aceptación de este documento son especificaciones para revisión, no resultados nuevos ni referencias regeneradas.
