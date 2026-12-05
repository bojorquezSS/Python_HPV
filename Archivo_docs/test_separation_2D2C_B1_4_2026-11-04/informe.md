# B1.4: evaluación conjunta y estrategia de extensión

Fecha: 04/11/2026, America/Hermosillo. Etapa exclusivamente de análisis. Único archivo nuevo: este informe. No se implementa M18 ni se modifican pruebas, adaptadores o referencias.

## 1. Recomendación

**Recomiendo la alternativa 3: mantener los 16 métodos históricos restantes y completar su visibilidad mediante comprobaciones independientes adicionales.** Conservar los pilotos M03/M17 y sus adaptadores separados, sin ampliarlos ni migrarlos ahora. Una infraestructura común de transformación solo se justificaría si posteriormente se decide que es necesario modificar más métodos originales.

Los pilotos demuestran preservación de contratos para dos bucles SHA sencillos: 60 comparaciones reales, de las cuales 12 coinciden y 48 difieren. No demuestran que el mismo procedimiento preserve las guardas, las dependencias o los contratos funcionales de los otros 16 métodos. Estos reúnen **53 puntos y 549 descriptores**, incluidos casos que no pueden reducirse a introducir `subTest`.

M18 es sencillo como comparación aislada, pero añadir un tercer adaptador aumentaría una cadena de infraestructura que ya obligó a modificar una comprobación de M03 al incorporar M17. Sus ocho diferencias ya son visibles en el diagnóstico independiente. **No recomiendo M18 como tercer piloto sobre el método original en este momento.** Sí es un dominio pequeño y verificable para evaluar el futuro informe independiente, reutilizando lo existente antes de añadir otra batería.

Esta recomendación no revierte los pilotos ni modifica el tratamiento de los fallos. El último resultado archivado sigue siendo: **494 métodos, 476 aprobados, 18 métodos fallidos, 72 registros de fallo, cero errores y cero omisiones**.

## 2. Evidencia examinada y verificaciones de esta etapa

Se revisaron:

- [Plan por aserción 2D.2B](../test_separation_2D2B_2026-11-03/informe.md) y [comparison.json de 2D.1](../test_separation_2D1_2026-11-03/comparison.json).
- [B1.1: mapa de 55 puntos](../test_separation_2D2C_B1_1_2026-11-04/informe.md) y [609 descriptores y diagnóstico](../test_separation_2D2C_B1_1_2026-11-04/mapping_diagnostics.json).
- B1.2: [informe](../test_separation_2D2C_B1_2_2026-11-04/informe.md), [ejecución M03](../test_separation_2D2C_B1_2_2026-11-04/pilot_execution.json), [resultados](../test_separation_2D2C_B1_2_2026-11-04/results.json), siete logs y registro `tests/fixtures/assertion_revisions/m03_b1_2/revision.v1.json`.
- B1.3: [informe](../test_separation_2D2C_B1_3_2026-11-04/informe.md), [ejecución M17](../test_separation_2D2C_B1_3_2026-11-04/pilot_execution.json), [resultados](../test_separation_2D2C_B1_3_2026-11-04/results.json), nueve logs y registro `tests/fixtures/assertion_revisions/m17_b1_3/revision.v1.json`.
- Código actual de los cinco módulos de infraestructura solicitados, sus respaldos y las definiciones de los 18 métodos históricos.

### Qué se comprobó ahora, sin ejecutar pruebas

1. Reconstrucción del catálogo mediante sus lectores existentes: los 609 descriptores coinciden con B1.1; las verificaciones estáticas de fuentes, aserciones y versiones no presentan problemas.
2. Comprobación de los respaldos y transformaciones exactas de ambos pilotos: archivo completo, definición, AST y manifiesto. Las 22/38 expectativas siguen vinculadas a sus instancias originales.
3. Relectura de los registros de ejecución y contraste de sus 22/38 llamadas, subpruebas, operandos e identificadores con los registros de revisión. Relectura de las 60 fuentes actuales: sus SHA coinciden con los observados en esas ejecuciones archivadas.
4. Contraste de los resúmenes de los 16 logs de B1.2/B1.3 con sus JSON: cantidades, duraciones de unittest e identificadores fallidos coinciden.
5. Comprobación de los 26 identificadores originales en el mapa B1.3: son únicos, permanecen representados y ninguno está marcado como resuelto.
6. Verificación AST de los otros 16 métodos frente a sus definiciones archivadas; comprobación de las extensiones exactas de soporte y de la prueba de infraestructura M03.
7. Inspección estática de importaciones y hooks de clase; dos sondas en memoria sobre APIs de validación, descritas en la sección 5.
8. Lectura independiente del manifiesto M18 y de sus ocho fuentes actuales, sin ejecutar el método.

Estas operaciones usan lectura, SHA, JSON y AST. No llaman a `execute_pilot`, no importan módulos `hpv` y no ejecutan simulaciones. **No se ejecutaron una suite nueva, los pilotos ni sus pruebas en B1.4.** Las cifras de unittest citadas proceden de sus logs archivados, no de una ejecución nueva. No se encontró una divergencia que justificara repetir la suite completa.

## 3. Auditoría conjunta de los pilotos

| Aspecto | M03 | M17 |
|---|---|---|
| Punto conservado | M03.a | M17.a |
| Dominio | 22 modelos de `before_python_sha256` en R1 | 45 entradas W61 menos siete excepciones, 38 aplicables |
| Ejecución archivada observada | 22 subpruebas y 22 llamadas a `assertEqual` | 38 subpruebas y 38 llamadas a `assertEqual` |
| Resultados | Una coincidencia y 21 diferencias | Once coincidencias y 27 diferencias |
| Comparación independiente | Coincide por ruta/resultado con B1.1 | Coincide por ruta/resultado con B1.1 |
| Ejecución aislada adicional archivada | Un método, 21 fallos de subprueba | Un método, 27 fallos de subprueba |
| Fuente original completa SHA-256 | `4ac77e9ce3b2f65db201c84d9f433f4034bb1c738041ff6e29afeb9acd0c5ab1` | `f940ef54ed59cbd801cb544f8afbe6f59e8070f30e987d13289e9003acc3118b` |
| Fuente piloto completa SHA-256 | `852bc447f286391e2b08434242666ed5cd0bb92fbca3d9a879facda2ff781423` | `10b1488b7cc82056f1dd47d7f0744bb9397b512c952205e49278a3b51d54c8cb` |
| Protección | Reconstrucción de una única envoltura `subTest`, igualdad del archivo completo, definición y AST | Misma protección, más literal de siete excepciones y dominio 45→38 |
| Conclusión | Contrato de comparación preservado para este piloto | Contrato de comparación y exclusiones preservado para este piloto |

### Las siete exclusiones M17

Se mantienen exactamente:

- `src/hpv/parameters/waning.py`.
- `src/hpv/data/inputs.py`.
- `src/hpv/data/recalculate.py`.
- `src/hpv/data/provenance.py`.
- `src/hpv/visualization/antibodies.py`.
- `src/hpv/models/tr6/parameters.py`.
- `src/hpv/models/tr8/parameters.py`.

Están presentes en el inventario de 45 entradas, pero no producen lectura ni igualdad M17. Los negativos archivados incluyen manifiestos temporales con esas siete fuentes ausentes: las 38 aplicables continúan. No se añadió el constructor central ni progression. Que el código original las denomine `allowed` no constituye aprobación de cualquier revisión posterior de esas fuentes.

### Protección e identidad histórica

Las copias originales son evidencia independiente; no son una nueva versión autorizada de los modelos. Los adaptadores exigen la fuente piloto completa exacta y pueden recuperar los bytes originales en memoria. No emplean la nueva línea base numérica como alternativa a un hash histórico.

Los 60 descriptores de los pilotos permanecen dentro de los 609 originales. Los otros 549 no se borraron. En B1.3 los 72 fallos se distribuyen en 21 subpruebas M03, 27 M17 y otros 24 registros originales. El mapa conserva los **26 identificadores lógicos iniciales** mediante relaciones 1→21 y 1→27 para los pilotos; no conserva artificialmente el mismo conjunto de identificadores brutos parametrizados.

La evidencia archivada acredita ejecuciones reales de estos dos bucles, además de diagnósticos. No acredita que los demás métodos hayan alcanzado todas sus instancias. Tampoco convierte las 48 diferencias de los pilotos en defectos científicos independientes.

## 4. Mapa de dependencias acumuladas

```mermaid
flowchart TD
    T03["test_m03_pilot"] --> H["historical_assertion_support"]
    T03 --> A03["m03_pilot_support"]
    T03 -. "verificación local del soporte" .-> A17["m17_pilot_support"]
    T17["test_m17_pilot"] --> H
    T17 --> A03
    T17 --> A17
    H -. "import local por archivo" .-> A03
    H -. "import local por archivo" .-> A17
    A17 -->|"digest y ObservedResult"| A03
    A03 --> R03["registro M03 y respaldos"]
    A17 --> R17["registro M17 y respaldos B1.2"]
    A17 -. "lee endpoint B1.2" .-> R03
    A03 -. "solo al ejecutar piloto" .-> L03["método histórico M03"]
    A17 -. "solo al ejecutar piloto" .-> L17["método histórico M17"]
```

Las flechas hacia registros representan lecturas de datos; las otras son importaciones o llamadas. No son todas dependencias de importación al cargar el módulo.

| Relación | Evidencia de código | Implicación |
|---|---|---|
| H→adaptadores | Imports locales en `static_problems`, por dos rutas exactas | El lector del mapa depende ahora de reconocer revisiones de sus propias fuentes de prueba |
| M17→M03 | Importa `digest` y `ObservedResult` de M03 | La infraestructura compartida tiene un propietario específico de un piloto |
| Prueba M03→M17 | Import local de `verified_previous_support` | Añadir M17 creó una dependencia nueva en una prueba anterior |
| M17→registro M03 | Comprueba que su respaldo del soporte tenga el SHA B1.2 guardado en M03 | Protege el endpoint previo, pero añade una cadena de validación entre pilotos |
| M17→prueba M03 preservada | Verifica la extensión exacta de la comprobación de infraestructura | No basta con revertir únicamente el método M17 |
| Ejecutores→módulos históricos | Import dinámico y parche temporal de ROOT/FIXTURE y de la igualdad de la instancia | Requieren aislamiento y respeto por el ciclo de vida de unittest |

**No se detectó un ciclo de importación activo ni recursión de validación en estas rutas.** M03 no importa H ni M17; el import M17→M03 termina. Los imports locales de H se producen después de cargar el módulo. Sí existen dependencias de datos y mantenimiento en sentido inverso —se valida el archivo que contiene al lector— que hacen costosa una nueva extensión.

Los dos pilotos no tienen `setUp`, `tearDown`, `setUpClass` ni `tearDownClass` propios. En cambio, M01, M05, M06, M07, M09, M10, M11, M15 y M16 pertenecen a clases con `setUpClass`. Sus ejecutores no se pueden generalizar suponiendo que `case.run(result)` reproduzca también el protocolo de fixtures de una `TestSuite`.

## 5. Riesgos concretos y alcance de la protección

| Riesgo | Situación actual | Consecuencia para una extensión |
|---|---|---|
| Acoplamiento de validaciones | El soporte pasó de `f358…` a `69e073…` y a `a30007…`; M17 necesitó versionar la prueba de soporte M03 | Un tercer reconocimiento puede invalidar la cadena exacta vigente y las pruebas de ambos pilotos |
| Transformaciones incompatibles | M03 protege todo `test_initial_conditions_reorganization.py`, donde también residen M02 y M04 | Editar M02/M04 hace fallar la transformación M03 aunque el cambio nuevo sea legítimo; requiere una revisión compuesta explícita |
| Otros archivos y referencias compartidos | M12/M13/M14 comparten módulo y M15/M16 otro; M01/M05 comparten el fixture demográfico, pero están en archivos distintos | Distinguir acoplamiento de fuente de acoplamiento de datos; un SHA de archivo no representa una sola definición |
| Multiplicación de adaptadores | Cada piloto incorpora extracción, transformación, registro, observación y comparación propios | Duplicar ese patrón 16 veces multiplica invariantes y pruebas cruzadas; dos éxitos no justifican esa escala |
| Dueño de utilidades compartidas | M17 reutiliza `ObservedResult` desde M03 | Cambiar el observador M03 puede alterar el registro M17; una eventual utilidad neutral exige migración aprobada |
| Reversión no local | M17 añadió una dependencia a su módulo desde una prueba M03 | Revertir solo el método o borrar primero el adaptador puede dejar errores de importación; la reversión debe ser transaccional |
| Estado anterior frente a versión activa | `verified_previous_support` acepta también el soporte B1.2 idéntico | Esa función prueba continuidad hacia un endpoint válido, no por sí sola que esté activa la versión B1.3; la prueba M17 exige además el SHA actual exacto |
| APIs usadas fuera de su composición | `compare_execution` construye diccionarios por ruta; la comprobación exhaustiva reside en `validate_instances` | Un consumidor que omita la validación previa puede perder multiplicidad y creer que comprobó un catálogo válido |
| Origen del catálogo | Parte de la descripción se lee de una matriz Markdown y de `comparison.json` | Las fuentes/expresiones están verificadas, pero una futura infraestructura debe versionar también los campos semánticos y no confiar solo en contar filas |
| Observación concurrente | Los ejecutores parchean globals de módulos durante su llamada | Es apropiado en su uso serial actual; no debe ejecutarse en paralelo dentro del mismo intérprete sin aislamiento |
| Confundir un diagnóstico con ejecución original | B1.1 evalúa proposiciones independientemente y no importa contratos F | Mostrar `coincide` no prueba que el método original alcanzara esa aserción; deben conservarse ambos orígenes |

### Sonda de multiplicidad realizada en B1.4

Se pasó en memoria a cada `compare_execution` un registro de ejecución archivado válido y un catálogo con **una copia adicional idéntica** de una instancia: 23 en M03 y 39 en M17. Ambos comparadores devolvieron `problems=[]`, porque el diccionario conserva una entrada por ruta. Para los mismos catálogos, `validate_instances` rechazó la entrada adicional.

No se modificó ningún registro ni se ejecutaron métodos. **Esto no demuestra una aceptación indebida por la batería compuesta actual**, cuyas pruebas verifican la cardinalidad, unicidad y contrato por separado. Sí demuestra que el comparador de ejecución no es un validador autónomo del catálogo. Una infraestructura futura debe comprobar multiplicidad antes de formar diccionarios y probar también duplicaciones adicionales, no solo sustituciones de una ruta por otra.

La sonda del soporte anterior confirmó asimismo su aceptación intencional como endpoint previo. No se interpreta como aprobación de una versión actual distinta. No se corrige ninguna de estas APIs en esta etapa.

## 6. Los 16 métodos restantes

Los grupos siguientes son **no excluyentes**. La intención de proteger ecuaciones mediante un hash sigue siendo T; no es validación científica S por sí misma.

| Familia | Métodos relevantes | Límite del patrón de los pilotos |
|---|---|---|
| SHA directo | M04, M06–M11 en algunos puntos, M15, M16, M18 | A veces combina capturas, workspace y otras revisiones; no basta mover una igualdad |
| Filtros | M18; condiciones de M05/M06/M13/M16 | Deben conservarse el predicado exacto y las ramas no aplicables |
| Múltiples aserciones | M04–M14 y M16 | Capturar un fallo y continuar puede hacer ejecutable una operación antes bloqueada |
| Comentarios y AST | M02, M12, M14 | Subdividir un multiconjunto o excluir docstrings puede cambiar el contrato |
| Aristas entre manifiestos | M05, M06, M16 | El hash que llega al helper depende de relaciones previas verificadas |
| G1–G3 | M05–M11, M13, M16 | G1/G2 fallidos bloquean G2/G3; el retorno por identidad directa no ejecuta esas obligaciones |
| W1 | M01, M05, M13 | Conserva su par SkipTest exacto, sin extenderlo a otras diferencias |
| Guardas MATLAB colectivas | M01, M05.g, M15 | Pasar a disponibilidad por archivo cambia qué comprueba el método original |
| Contratos F | M12, M14 | Alias, firma, tipos y nueve combinaciones no se sustituyen por hashes |
| Intención científica | M07, M10, M11, M15, M18; dependencias centrales | La ciencia se valida por pruebas numéricas/algebraicas aparte, no aceptando otro SHA |

### Inventario cuantitativo

`P` = puntos estáticos; `I` = descriptores; `A` = ramas aplicables según catálogo. Los descriptores de ramas falsas permanecen registrados. No se suman G1–G3/W1 otra vez como puntos independientes.

| Método | P | I | A | Desglose de instancias por punto |
|---|---:|---:|---:|---|
| M01 | 1 | 3 | 3 | a=3 |
| M02 | 1 | 1 | 1 | a=1, comparación agregada de comentarios |
| M04 | 3 | 51 | 51 | a=12, b=38, c=1 |
| M05 | 7 | 31 | 20 | a–e=5 cada uno; f=3, g=3 |
| M06 | 5 | 83 | 72 | a–c=19 cada uno; d=13, e=13 |
| M07 | 4 | 66 | 66 | a=26, b=2, c=19, d=19 |
| M08 | 4 | 50 | 50 | a=29, b=1, c=19, d=1 |
| M09 | 4 | 68 | 68 | a=28, b=2, c=19, d=19 |
| M10 | 2 | 42 | 42 | a=8, b=34 |
| M11 | 2 | 46 | 46 | a=8, b=38 |
| M12 | 5 | 21 | 21 | a=1, b=1, c=9, d=9, e=1 |
| M13 | 4 | 30 | 25 | a=9, b=9, c=6, d=6 |
| M14 | 2 | 2 | 2 | a=1, b=1 |
| M15 | 1 | 3 | 3 | a=3 |
| M16 | 7 | 44 | 36 | a=12, b=12, c–g=4 cada uno |
| M18 | 1 | 8 | 8 | a=8 |
| **Total restante** | **53** | **549** | **514** | Más los dos puntos y 60 instancias de M03/M17 = 55/609 |

En el diagnóstico B1.1, estos 549 descriptores contienen 281 coincidencias, 212 diferencias y 56 no ejecutados. Los últimos son 35 ramas no aplicables y 21 contratos F que el diagnóstico no ejecuta. **No equivalen a 56 aserciones bloqueadas en la suite original**: por ejemplo, los alias de M12/M14 preceden al AST y pueden haberse ejecutado aunque el lector independiente los marque como no ejecutados.

### Condiciones, bloqueos y decisiones por método

En la columna de decisiones, «infraestructura» permite preservar visibilidad, no reformular expectativas. Las decisiones documentales/científicas solo son necesarias para alterar su contrato o aceptar revisiones; no son permiso para aprobar una diferencia durante el diagnóstico.

| Método y contrato | Condiciones y bloqueos que deben conservarse | Evidencia disponible, riesgo y decisión |
|---|---|---|
| **M01**, `test_demography::test_reference_matches_current_matlab_files_when_available` | Guarda colectiva de tres fuentes; ausencia de una provoca SkipTest del método. Tres llamadas W; W1 puede no ejecutarse por el par especial. | Capturas/MAT demográficos y delta documental identificado. Complejidad alta por guarda pese a un solo punto. Visibilidad: infraestructura; sustituir identidad de workspace por relación documental requiere D-MAT. No valida fórmulas demográficas. |
| **M02**, reorganización: `test_all_associated_comments_preserved_verbatim` | Un multiconjunto agregado: comentarios de tres before frente a tres módulos actuales más CI central. Siete pérdidas literales; no son siete aserciones originales. | Before R1 disponible. Complejidad media, documental. Conservar el agregado y añadir detalle por token; no reemplazarlo por siete comprobaciones distintas. Restauración o criterio semántico requieren decisión documental por cadena. Comparte archivo protegido por M03. |
| **M04**, reorganización: `test_historical_manifests_preserved_and_new_source_hashes` | Tres bucles: 12 manifiestos históricos, 38 `python.after`, un `new_python`. El primer fallo de python oculta el resto y el constructor central. | H/T separables; 33 conflictos más el adicional, con A/C/E conocidos. Media por dominios y alta por compartir archivo con M03. Visibilidad por infraestructura; aceptar endpoints exige decisiones A/C o tratamiento E. E28 no se fusiona con E01–E27. |
| **M05**, proyecciones: `test_earlier_module_hashes_and_matlab_references_remain_unchanged` | Cinco módulos. Aristas REN→CENTRAL→U condicionadas antes de G; una arista falsa bloquea el digest derivado. Después, tres snapshots y tres W con guarda colectiva. Un subTest exterior por módulo no garantiza alcanzar todas sus obligaciones. | Manifiestos de cada etapa y referencias numéricas disponibles; varias fuentes exactas siguen E. Muy alta. Registrar operandos de cada arista, saltos legítimos y bloqueos; no adoptar un after por nombre. D-MAT y decisiones científicas de waning separadas. |
| **M06**, Tr0: `test_reference_and_existing_module_integrity` | 19 snapshots, 19 `is_file`, 19 SHA de fuentes, 13 posibles aristas U y 13 G. Una ausencia impide leer el SHA; el fallo inicial G oculta dependencias posteriores. | Fixture Tr0/U y referencias numéricas; no lo cubre la raíz actual Tr6/Tr8. Alta. No seguir leyendo una fuente ausente como si el fallo de `is_file` se hubiera aprobado. Contratos actuales Tr0 aparte; aceptación de revisiones E/documentales pendiente. |
| **M07**, diagnósticos Tr0: `test_original_sources_and_existing_modules_unchanged` | 26 G de unchanged, dos de new, luego 19 copias y 19 fuentes MATLAB. Un G temprano oculta secciones posteriores. | Manifiestos diagnostics/Tr0; trazabilidad parcial E. Alta. `new_python` es de esta revisión, no el constructor R1. Un SHA distinto no demuestra error en R0; reformular su protección científica requiere contratos propios, no solo subpruebas. |
| **M08**, main Tr0: `test_all_previous_sources_and_packaging_unchanged` | 29 G, SHA de pyproject, 19 fuentes MATLAB y un G nuevo, en secuencia. Fuentes ausentes no tienen guarda de omisión. | Manifiesto main y etapas de empaquetado. Alta. El primer G bloquea checks posteriores en la ejecución original. El empaquetado necesita una decisión de versión/API si se cambia el contrato de identidad; no es una decisión clínica. |
| **M09**, plotting Tr0: `test_all_previous_python_and_matlab_sources_unchanged` | 28 G unchanged, dos new, 19 capturas y 19 fuentes de trabajo. Primeros fallos ocultan H/T posteriores. | Fixtures plotting/Tr0; pruebas de figuras actuales son complementarias. Alta. Una figura correcta no recupera una fuente E ni acredita identidad MATLAB. Separar dominios sin conceder equivalencia por compartir nombre. |
| **M10**, Tr6: `test_source_snapshot` | Ocho comparaciones MATLAB: cuatro pares vivo/copia, y 34 G. Un fallo en el primer subdominio puede ocultar su copia y el resto; no existe guarda colectiva. | Capturas Tr6, C de parámetros y modos posteriores, raíz actual Tr6/Tr8 independiente. Alta. H de copia y T de workspace son instancias distintas. Aprobar ciencia actual no acepta hashes anteriores ni resuelve E. |
| **M11**, Tr8: `test_source_snapshot` | Igual estructura de cuatro pares MATLAB; 38 G. Mantener disponibilidad, orden y bloqueos. | Capturas Tr8 y raíz actual con Vm/políticas CI; continuidad histórica incompleta. Alta. La reducción Tr8→Tr6 no sustituye identidad con MATLAB ni permite normalizar CI. Decisiones científicas solo si cambia ese contrato. |
| **M12**, utilidades: `test_coverage_exact_function_and_import_compatibility` | Alias antes del AST. El AST con docstring falla y bloquea nueve comparaciones de valores, nueve de tipos y la firma. El diagnóstico no ejecuta esos F, incluido el alias. | Función R4 y argumentos exactos disponibles. Alta por mezcla T/F. Añadir F independiente conserva las nueve combinaciones y sus tipos; no necesita excluir el docstring del contrato histórico. Excluirlo requiere D-AST1. |
| **M13**, utilidades: `test_hash_lineage_sources_and_all_utility_files` | Nueve G; nueve descriptores before, de los cuales cinco no aplican por `before_sha256=None`; seis snapshots y seis W. Primeros G ocultan el resto. | U y libros posteriores; fuentes exactas parciales. Muy alta. En pyproject G1 no encuentra registro, bloqueando G2/G3. No añadirlo al libro ni aprobar esos bloqueos. Esos resultados no crean otra fuente E del conjunto de 28. |
| **M14**, utilidades: `test_rounding_original_function_and_alias` | Alias y después AST; se normaliza solo el nombre de la función original. No hay aserciones posteriores al AST dentro de este método. | Función R4, Decimal y pruebas numéricas aparte. Media-alta documental/F. La igualdad de alias no se deduce de Decimal; conservar docstring en la aserción histórica hasta D-AST2. Comparte archivo con M12/M13. |
| **M15**, waning: `test_current_matlab_sources_match_snapshots_when_available` | Guarda colectiva de tres fuentes, luego SHA directos con subtests por archivo. No usa W ni su excepción. | Snapshot científico y MATLAB posterior HPV18 diferente en código ejecutable. Alta pese a un punto. No aplicar el criterio documental demográfico a `protect.alpha`→`alpha1` y activación de gráficas. Nueva referencia/aceptación requiere decisión científica y ejecución MATLAB aislada autorizada. |
| **M16**, waning: `test_snapshot_integrity_and_earlier_modules_unchanged` | Doce tamaños y doce SHA; si falla tamaño, el SHA siguiente no se alcanza en ese subtest. Cuatro módulos con REN/CENTRAL/U y G, dominio distinto de proyecciones. | Snapshots W0 y aristas disponibles; varias fuentes esperadas E. Muy alta. Distinguir dependencia de control de disponibilidad de bytes: un lector independiente puede calcular ambos, pero no afirmar que el original lo hizo. Referencias de anticuerpos por etapa, sin actualizar esperados. |
| **M18**, correcciones científicas: `test_epidemiological_equations_and_initial_conditions_unchanged` | Filtro exacto de modelos y dos sufijos; ocho SHA directos. Primer fallo CI Tr0 oculta el resto en la ejecución original. Sin G/W ni guarda MATLAB. | Manifiesto WSCI y hashes exactos; seis coinciden con tramos E conocidos y dos Tr8 están fuera de ese conjunto. Baja complejidad local, costo acumulado de infraestructura alto. Visibilidad no requiere aceptar ciencia; interpretar/reformular la identidad sí exige decisiones históricas/científicas. Se evalúa en la sección 7. |

Ninguno de estos 18 métodos verifica directamente un balance demográfico o una ecuación epidemiológica mediante su fórmula: esa cobertura S está en otras pruebas. Los contratos F de M12/M14 sí ejecutan o describen comportamiento; por eso tampoco se pueden tratar todos los puntos como hashes.

## 7. Evaluación específica de M18

Se verificó la fuente original exacta, todavía sin piloto:

```python
for name, digest in audit["python_before"].items():
    if name.startswith("src/hpv/models/") and name.endswith(("/equations.py", "/initial_conditions.py")):
        self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(), digest, name)
```

El fragmento muestra su contrato con formato explicativo; la definición exacta permanece en `comparison.json::methods` y el archivo actual. Fuente: `tests/fixtures/waning_scientific_20261028/audit_before.json`, sección `python_before`, etapa `before`. Hay 45 entradas totales; el filtro selecciona ocho y deja fuera 37. No tiene lista de siete excepciones: esa lista pertenece a M17 y no debe trasladarse aquí.

Las ocho fuentes están disponibles. Recalculando únicamente sus SHA se obtienen ocho diferencias, iguales al diagnóstico B1.1:

| Ruta | SHA-256 histórico esperado | SHA-256 actual leído en B1.4 | Contexto de evidencia |
|---|---|---|---|
| `models/tr0/equations.py` | `a9572af21d6daf3d331148dc6b9764f9b7f7579f6fd88eb6d3543748fbb183fc` | `420b014285efc8c144e454e45d7c81a5e4f84e15e7d1fa98b811b0af087e0a58` | E16 |
| `models/tr0/initial_conditions.py` | `40cf992e68ce723edc97f1e15f21da92fee1a5fe5d7669a0d11b4be8d8fd9990` | `c3e15f38b173b9c8fe59082eb72c54e849520af737d0b068eefe71ccaf98f2ab` | E13 |
| `models/tr4/equations.py` | `62f286f7aaee83d902e88ca0331b5f2aba5562e3260e764396bfe7524a534586` | `e6eeb48ab0482372a7bff2b1c6173980c9dba51ae7f9e08e23b343d4577ca0bc` | E24 |
| `models/tr4/initial_conditions.py` | `8ed2721a0dc54447b5035e88aee6b99c6300f08ae307b6c344856e046c861a5f` | `13989d3d702650976d7c843a49564f97ad582c794b519d43254eb50a9cc48658` | E23 |
| `models/tr6/equations.py` | `9719cfd09282313b40c539a7e6c53446c0bab2f97b99183744f9a66cdbb54710` | `1363fdb8734551dea33bd1482ce4787c4146078a08ff11c61c87b70233b14b87` | E26 |
| `models/tr6/initial_conditions.py` | `97777c9d10e58c8ad9fdacf42617c4c6df81e2e295af3490c386f7a7592064c7` | `c482813ef83d96bcfdf6cb7ee9d5bba0815050294b6c5c29d61add922ac88a5f` | E25 |
| `models/tr8/equations.py` | `43d28b4b73ae1d415235fc7e67b6d7e65c0d02997dce2d41935bf7cd8c97b008` | `2346b295593c9bc66088c51663e8d3d51ac3f8f64393f9e7ff2d1c16c22c90e8` | Fuera de E01–E28; no se asigna categoría nueva |
| `models/tr8/initial_conditions.py` | `3ae71e5e71ba734cc789e46cc1f761270c47580651067b8cd8e86b639a845e3a` | `8bbc5f15e610c6cd15c061ade51fdcabbd46868e8bd33c3f2503006a75536180` | Fuera de E01–E28; no se asigna categoría nueva |

Las rutas de la tabla son relativas a `src/hpv/`. No se buscó una recuperación exhaustiva de las versiones Tr8 en esta etapa. Su ausencia del conjunto E de 34 tramos auditados no demuestra que sus fuentes esperadas estén recuperadas o aprobadas.

Comparado con M05/M06/M13/M16, M18 no tiene aristas ni helpers y es localmente mucho más sencillo. Comparado con M02/M14, evita redefinir un criterio documental. Comparado con M01/M15, evita guardas externas. **Hay evidencia suficiente sobre su dominio y para diseñar una envoltura preservadora, pero no una razón suficiente para pagar ahora otra ampliación de la cadena de adaptadores.**

Un piloto nuevo necesitaría registrar M18, modificar H y extender la verificación del soporte que M17 fija exactamente. La cadena M03/M17 tendría que reconocer otra revisión sin reescribir sus registros. La ganancia sería demostrar el recorrido del método original hasta sus ocho instancias, no descubrir diferencias nuevas ni validar ciencia adicional. La alternativa independiente ya calcula esas ocho proposiciones; debe conservar ese origen y no atribuirlo a una ejecución completa de M18.

Por tanto: **no implementar M18 ahora**. Si se exige posteriormente observar ese método original completo, pedir autorización específica y una solución de versionado común revisada antes de sumar otro adaptador. No cambiar ecuaciones ni CI para resolver sus hashes.

## 8. Comparación de las tres alternativas

| Alternativa | Seguridad y trazabilidad | Mantenimiento y reversión | Cobertura | Evaluación |
|---|---|---|---|---|
| **1. Continuar con adaptadores específicos** | Muy estricta para cada transformación cerrada; conserva ambos endpoints. Riesgo de interacciones entre archivos/versiones y validaciones cruzadas | Costo creciente ya observado en el segundo piloto. Reversión por conjunto de archivos, no por método aislado | Adecuada para bucles sencillos; requiere diseños particulares para AST, G/W y guardas | No recomendada como estrategia para los otros 16. Mantener congelados los dos existentes |
| **2. Crear un mecanismo común versionado** | Puede centralizar identidades, validación de multiplicidad y cadenas exactas. Un error común o una política de hashes demasiado permisiva amplía el riesgo | Requiere migración aprobada, compatibilidad con registros actuales y pruebas de transformaciones compuestas. La reversión inicial es más amplia | Potencialmente amplia, pero no elimina las diferencias semánticas de cada familia | Diseño contingente si se decide modificar más originales; no implementarlo solo para justificar un tercer piloto |
| **3. Conservar originales y añadir comprobaciones independientes** | Mantiene intactos contratos e IDs originales. Debe distinguir comparación independiente de ejecución original y mostrar todas las diferencias/bloqueos | Menor costo de cambio; reutiliza 2A/B1.1. Se revierte la nueva integración sin restaurar fuentes antiguas; evidencias permanecen | H/T ya ampliamente descriptos; completar F y protocolo de estados. Puede lograr visibilidad completa sin editar todos los métodos | **Recomendada** para el estado actual |

La opción 3 no obliga a crear 16 tests que vuelvan a leer lo mismo. Debe reutilizar el catálogo y las lecturas existentes, añadir únicamente cobertura ausente y presentar resultados por contrato. Tampoco convierte en verde una comparación falsa: un test del mecanismo puede aprobar porque informa correctamente una discrepancia, pero la discrepancia de integridad/trazabilidad permanece fallida o pendiente en su salida propia y en los originales.

La salida del comprobador independiente debe ser no satisfactoria ante diferencias, ausencias o errores de infraestructura y debe enumerar los bloqueos/no ejecutados. El éxito de las pruebas sintéticas del mecanismo se informa por separado; no absorbe esos estados como aprobaciones.

### Si en el futuro se autoriza la opción 2

El núcleo debería ser neutral: identidades, validación de esquema/multiplicidad, lectura de evidencia y evaluación de dependencias, sin importar pilotos ni métodos históricos. Los registros serían raíces y aristas inmutables por archivo/versión, con transformaciones exactas y decisiones explícitas. Los adaptadores actuales se mantendrían como compatibilidad hasta demostrar equivalencia; no se borrarían sus registros ni se sustituirían sus hashes.

No sería un comparador que acepta cualquier SHA visto en un manifiesto. Una revisión documental, una científica documentada, una formalmente aprobada y una raíz actual independiente seguirían siendo cosas distintas. Esta arquitectura es una propuesta condicionada, no parte de la implementación recomendada inmediata.

## 9. Estrategia recomendada y secuencia futura

Todos los nombres y bloques siguientes son propuestas sujetas a autorización. No se crean en B1.4.

| Paso | Alcance propuesto | Archivos potenciales | Aceptación y decisión |
|---|---|---|---|
| 1. Fijar el protocolo de evidencia | Definir origen de ejecución, estado de comparación, control de flujo, etapa y autorización como campos distintos; enlazar 55/609 y 26 IDs | Nuevo documento de protocolo; reutilizar `historical_assertion_support.py` inicialmente sin editarlo | Aprobar el esquema y la correspondencia; ninguna equivalencia se deduce solo de una ruta |
| 2. Consolidar salida independiente | Consumir el diagnóstico existente para H/T; informar todas las discrepancias, ramas falsas y dependencias. Añadir comprobación estricta de multiplicidad antes de mapear por ruta | Nuevos `historical_visibility_support.py` y pruebas de su protocolo, si se justifican; sin adaptar originales | Diferenciar tests del mecanismo de resultados de las fuentes; no ocultar estados no ejecutados con salida aprobada |
| 3. Completar F bloqueada o no ejecutada | Alias, firma, nueve valores y nueve tipos de M12; alias M14. Revisar primero qué pruebas existentes son exactamente equivalentes | Posible `test_historical_functional_complements.py`, no otro adaptador de fuente | Ejecutar argumentos/formas/igualdad exactos; validar fixture antes de compilar solo la función histórica necesaria. AST/documentación originales siguen sin reformularse |
| 4. Revisar por familia | Priorizar H y SHA directos existentes; luego aristas/G; después guardas W/MATLAB, con estados de dependencia. Usar M18 como ejemplo verificable de ocho lecturas ya cubiertas | Inventario e informes suplementarios; no un archivo por cada método por defecto | Registrar límites y cobertura parcial; una fuente ausente no se convierte en omisión aceptada |
| 5. Validar integración y gobernanza | Ejecutar grupos focalizados, 49 regresiones y suite general una vez implementado un cambio aprobado; comparar con B1.3 | Nuevos logs/resultados fechados | No resolver A/C/E ni reescribir esperados. Decisiones documentales y científicas se tramitan aparte |

La opción recomendada puede usar utilidades puras comunes, pero **no implica crear un reformador común de los métodos históricos ni migrar ahora M03/M17**. Las modificaciones a los APIs acumulados, incluso para endurecer una validación, requieren un bloque de implementación explícito y pruebas; no se realizan como efecto secundario de este informe.

### Origen y bloqueos

Se propone distinguir al menos:

- Observación de método original, observación de piloto y comparación independiente.
- Resultado bruto de la proposición y estado de ejecución original conocido/no observado.
- Bloqueo por falta de datos o arista necesaria, frente a no ejecución por flujo anterior.
- Evidencia documental/científica y estado de aprobación, separados de la verdad de la comparación.

Un lector independiente puede calcular el SHA aunque el tamaño previo no coincida. Eso aporta información válida, pero no significa que el método original alcanzara su segunda aserción. Si G1 no encuentra registro, no puede evaluarse G2/G3: deben quedar bloqueadas. Si el workspace colectivo no existe, H de capturas sigue siendo comprobable; la guarda original no se cambia por ello.

## 10. Condiciones verificables de aceptación

| Condición | Evidencia que debería exigirse antes de aceptar una futura implementación |
|---|---|
| Ninguna comparación desaparece | Identidades completas y multiplicidades: 55 puntos/609 descriptores del contrato vigente; 53/549 en los restantes. Detectar pérdidas, duplicados adicionales y etapas sustituidas, no solo cardinalidades |
| Contratos intactos | Mismos operandos, SHA, mensajes, predicados, duraciones/formas, alias y firmas. Preservar siete exclusiones M17 y normalización de nombre ya existente en M14; no excluir docstrings sin decisión |
| Observaciones reales | Registrar argumento esperado/observado y resultado o excepción de cada comprobación ejecutada; conservar el origen. Un catálogo o diagnóstico no sustituye la prueba de recorrido de un método |
| Bloqueos visibles | Estados separados para coincide/no coincide, fuente ausente, dependencia bloqueada, no ejecutado e infraestructura. Ningún bloqueo se suma a aprobados |
| Flujo y fixtures preservados | Verificar ramas verdaderas/falsas y ciclo de vida de unittest cuando se afirme equivalencia de ejecución; no generalizar `case.run` a clases con fixtures sin validación |
| Helpers y guardas intactos | Probar retorno directo G, G1 ausente, G2 falso, G3, par W exacto y guarda colectiva MATLAB. No introducir SkipTest/xfail ni excepciones globales para acomodar discrepancias |
| Identidad histórica conservada | Mantener los 26 IDs lógicos, mapear explícitamente los parametrizados y distinguir cambios de formato de resolución. Conservar 21 IDs M03 y 27 M17 mientras no se autorice otro cambio |
| Sin aprobación accidental | A no equivale a identidad de bytes; C documentado no equivale a aprobación; E sigue pendiente. Una raíz actual no recupera un contenido perdido |
| Resultado general honesto | Comparar IDs y mensajes, y clasificar fallos nuevos frente a exposición de instancias conocidas. No imponer 72 fallos si cambia legítimamente el número de comprobaciones independientes |
| Cobertura numérica/científica | Grupos actuales aprobados, 49 referencias exactas en entorno certificado y contratos científicos vigentes, sin ampliar tolerancias ni reemplazar referencias. Los hashes no sustituyen S |
| Integridad y reversión | Inventario previo, respaldos y cambios exactos; restauración verificable por transacción. Conservar registros/logs al revertir y no retirar originales del descubrimiento |
| Determinismo y aislamiento | Orden estable de instancias y salida; resultados iguales al reordenar entradas. Evitar parches simultáneos de globals o mezclar módulos congelados y actuales |

Las validaciones futuras se ejecutarían con `run_tests.py`, conservando la convención UTF-8 existente. El entorno y los comandos se registrarían entonces. No se anuncian como ejecutados en B1.4.

## 11. Decisiones que requieren autorización

1. Adoptar la alternativa 3 y autorizar el protocolo/las comprobaciones independientes concretas, con su mapa por aserción. Este informe no autoriza nuevos archivos de pruebas.
2. Endurecer `compare_execution` o extraer utilidades neutrales: cambios acotados de infraestructura, conservando API/evidencias o versionando sus diferencias. No hacerlo implícitamente durante otra entrega.
3. Completar los contratos F y, en su caso, ejecutar la función histórica R4 verificada de forma aislada. No reformular por ello sus AST históricos.
4. Si se desea otra modificación de método, autorizarla individualmente y decidir antes cómo versionar el soporte. **M18 no queda autorizado ni recomendado como tercer piloto inmediato.**
5. Cualquier restauración de comentarios, exclusión de docstrings, aceptación de los tres pares A o cambio de relación snapshot/workspace: decisión documental exacta, con evidencia conservada.
6. Cualquier aceptación de los tres C, referencia MATLAB HPV18 nueva o cambio de contrato científico: revisión científica/formal separada; no cambiar ecuaciones para resolver identidad.
7. Recuperar contenido E o establecer raíces independientes con alcance declarado: decisiones por tramo, sin borrar el hueco ni afirmar continuidad recuperada.

No es necesario decidir la resolución documental/científica de todos los fallos para mejorar el informe independiente de visibilidad. Sí es necesario mantenerlos expresamente pendientes.

## 12. Alcance e integridad de esta entrega

Se crea únicamente `docs/test_separation_2D2C_B1_4_2026-11-04/informe.md`. El inventario previo comprende **1 113 archivos** de `src`, `tests`, `docs`, `examples`, `run_tests.py` y `pyproject.toml`, excluyendo bytecode. Se compara al cierre sin editar expectativas; la única adición permitida es este informe.

Se verifica también la integridad de los respaldos y registros de ambos pilotos, del inventario protegido existente y del paquete de línea base. En el inventario histórico de 1 226 archivos, los dos archivos piloto ya vigentes se reconocen por sus transformaciones exactas; no se presentan como idénticos a sus versiones anteriores ni se modifica el inventario para aceptarlos. Los 64 archivos de la línea base se conservan.

No se ejecuta la suite completa ni una batería nueva. No se modifica producción, pruebas, adaptadores, registros de revisión, hashes/manifiestos/snapshots históricos, MATLAB o `run_tests.py`. Las verificaciones nuevas de lectura y las sondas en memoria se describen separadamente de los resultados de ejecución archivados. Los 26 identificadores históricos y las 28 fuentes E permanecen pendientes.
