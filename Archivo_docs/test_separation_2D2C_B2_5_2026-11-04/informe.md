# B2.5: integración y validación final de PEI-1

Fecha: 04/11/2026. Integración exclusivamente diagnóstica conforme a B2.1–B2.4 y al plan 2D.2B. No se corrige código científico, no se reformulan pruebas históricas ni se aprueban cambios documentales o científicos anteriores.

## 1. Versiones y alcance

Se revisaron [B2.1](../test_separation_2D2C_B2_1_2026-11-04/informe.md), [B2.2](../test_separation_2D2C_B2_2_2026-11-04/informe.md), [B2.3](../test_separation_2D2C_B2_3_2026-11-04/informe.md), [B2.4](../test_separation_2D2C_B2_4_2026-11-04/informe.md) y [2D.2B](../test_separation_2D2B_2026-11-03/informe.md). El comando nuevo fija ocho anclas de versión: esos cinco informes y los tres módulos B2.2/B2.3/B2.4. Los hashes de las fuentes B2.3/B2.4 también se contrastan con los registrados en `results_delivery.json` y `results.json` de sus respectivas etapas.

El catálogo procede del B1.1 archivado, convertido y validado por B2.2 con la huella canónica ya utilizada por B2.3. Los argumentos, manifiestos, etapas, filtros, exclusiones y enlaces se conservan. La ancla de código B2.2 registrada en el comando identifica los bytes leídos al iniciar B2.5; no se inventa una aprobación criptográfica retroactiva ni un snapshot anterior de ese módulo. Su compatibilidad se verifica mediante sus 35 pruebas existentes y la identidad del catálogo.

El alcance del código de salida es **evidencia independiente H/T+F sobre los 609 descriptores declarados**. No es una certificación global de la ciencia, de continuidad histórica o de la suite completa. Los contratos S, las pruebas del mecanismo y los métodos históricos tienen ejecuciones y resultados separados.

## 2. Archivos nuevos

- `tests/pei1_diagnostic.py`: integración por identidad y comando aislado con política 0/1/2.
- `tests/test_pei1_integration.py`: 28 pruebas positivas y negativas de integración/política.
- Esta carpeta documental: `validate.py`, `regressions.py`, este informe y dos juegos de cinco logs y cuatro JSON de resultados: el ejercicio inicial y el cierre en `final/`.

Los logs son `integration_tests.log`, `compatibility_125.log`, `full_suite.log`, `regressions_49.log` y `pei_diagnostic.log`. Los JSON son `regression_results.json`, `pei_diagnostic.json`, `comparison.json` y `results.json`. El juego definitivo se encuentra en `final/`; el juego inicial permanece intacto en esta carpeta. Son 23 archivos nuevos en total, sin modificar ninguno anterior a B2.5.

`regressions.py` no añade nuevos casos científicos ni referencias: selecciona exactamente los 49 métodos existentes `CurrentBaselineTests.test_regression_*`, los ejecuta en un proceso limpio y registra las métricas del proveedor actual. `validate.py` conserva salidas completas y verifica inventarios. Todos los archivos de resultados se crean con apertura exclusiva; no se sobrescriben registros anteriores.

## 3. Integración sin sustitución de observaciones

La unión se valida por multiconjunto de identidades, antes de construir índices. Una observación faltante, duplicada, de otro punto o con vínculo histórico alterado no se acepta. Se validan también las obligaciones G1–G3/W1 y sus multiplicidades, las aprobaciones y las atribuciones de ejecución original.

| Nivel | Contenido conservado |
|---|---|
| Catálogo | 18 métodos, 55 puntos, 609 identidades PEI únicas y 26 identificadores históricos |
| Capa H/T | Las 609 observaciones B2.3, incluidas las 21 que indican F pendiente de ese bloque |
| Capa F | Las 21 observaciones B2.4, con su identidad propia de observación y la misma identidad de instancia |
| Vista efectiva | Una fila por cada una de las 609 instancias. Selecciona F solo para las 21 proposiciones F; conserva referencias a ambas observaciones |
| Obligaciones internas | G1–G3/W1 separadas, sin sumarlas a los 55 puntos ni crear otras instancias |
| Mapa histórico | 26 enlaces con instancias y observaciones relacionadas, todos `resolved=false` |

Hay dos capas y 630 observaciones de descriptor, pero **609 instancias**, no 630. El campo `counts.observation_layers=630` cuenta esas observaciones distribuidas en las capas. La integración no cambia la razón `functional_contract_pending_B2.4` en el registro H/T archivado: selecciona la observación F como efectiva y deja intacto el antecedente.

Los resultados efectivos distinguen 314 coincidencias, 260 diferencias y 35 ramas no aplicables; estas últimas no son aprobaciones. Las 21 instancias F quedan evaluadas sin duplicación. Las obligaciones internas mantienen su procedencia, sus retornos directos y los bloqueos; sus resultados no se suman a las diferencias de descriptor como supuestos defectos adicionales.

| Alcance efectivo | Coinciden | Difieren | No ejecutadas |
|---|---:|---:|---:|
| H/T, excluidos los 21 marcadores F | 293 | 260 | 35 ramas no aplicables |
| F | 21 | 0 | 0 |
| Total de 609 instancias | 314 | 260 | 35 |

Las 585 obligaciones internas mantienen 385 coincidencias, 165 diferencias, 33 no ejecutadas por retorno G directo y dos bloqueadas por G1 falsa. La política enumera 699 nodos verdaderos, 427 falsos o bloqueados por falsedad y 68 condicionales: son instancias más obligaciones, **no** 1 194 defectos ni otros tantos descriptores. Los 427 incluyen las 260 diferencias de descriptor, 165 obligaciones falsas y los dos bloqueos derivados de falsedad. No hay nodos de cobertura desconocida en esta ejecución.

La clasificación contextual conserva exactamente los 34 pares auditados —A=3, C=3, E=28—, no solo sus totales. Una sustitución de ruta manteniendo los mismos contadores también es rechazada. Ni A ni C implican aprobación formal; los E siguen sin contenido histórico esperado recuperado. La raíz Tr6/Tr8 conserva `historical_continuity_claim=false`.

Cada invocación nueva del comando genera un `diagnostic_run_id` único mediante UUID y delimita sus observaciones con namespaces `:HT` y `:F`. H/T recibe ese identificador por su parámetro ya existente. La API F anterior utiliza un nombre predeterminado: el comando adapta una **copia de su resultado fresco**, cambiando únicamente los identificadores de observación/ejecución y conservando la identidad nativa como `producer_default_identity`. No cambia booleanos, operandos, excepciones ni procedencia. Ese dato identifica el nombre predeterminado de la API, no afirma que se haya reutilizado una ejecución archivada. Los registros B2.3/B2.4 no se modifican; las identidades de expectativa permanecen iguales entre ejecuciones distintas.

## 4. Política de salida y significado del comando

Comando nuevo:

```powershell
.venv/Scripts/python.exe -B -X utf8 tests/pei1_diagnostic.py --output RUTA_NUEVA.json
```

La carpeta de salida debe existir y el archivo debe ser nuevo. Sin `--output`, el comando muestra un resumen; con él, guarda también el diagnóstico completo. No lee un JSON externo como si fuera evidencia confiable ni cambia `run_tests.py`, unittest, CI o los comandos anteriores.

| Código | Regla aplicada de B2.1 §9.4 |
|---|---|
| 0 | Alcance requerido completo y satisfecho; las ramas legítimamente no aplicables quedan visibles como condicionales |
| 1 | Comparaciones falsas o llamadas no satisfechas, sin evidencia requerida desconocida que impida interpretar ese alcance |
| 2 | Protocolo inválido, cobertura desconocida/incompleta, fuentes requeridas ausentes, errores de ejecución/infraestructura o imposibilidad de guardar la salida solicitada |

La precedencia es 2 → 1 → 0. Los bloqueos se resuelven por sus causas: G1 falsa en un libro válido deja G2/G3 bloqueadas por una falsedad conocida y conserva salida 1; un libro ilegible, una fuente ausente o una dependencia desconocida exige 2. Una guarda MATLAB falsa y el par W excepcional dejan la identidad sin verificar y producen 2. No se extiende el `SkipTest` histórico ni se ejecuta uno para representar una lectura independiente.

El retorno directo G permite obligaciones no ejecutadas, no tres aprobaciones. La razón `original_branch_not_applicable` solo se acepta como condicional si la condición del descriptor está realmente deshabilitada. Un F todavía pendiente en el alcance integrado produce 2. Los ciclos y dependencias desconocidas no se interpretan como satisfacción.

Estas distinciones están expresamente descritas en B2.1; no fue necesario inventar un criterio para resolver una ambigüedad de códigos. Un E contextual no produce por sí solo 2: comparar el SHA de una fuente actual con un SHA histórico conocido no necesita los bytes antiguos; recuperarlos sí es requisito de una auditoría de continuidad, que este comando no certifica. Si un comparador requiere una referencia —por ejemplo R4 para F— y falta, sí corresponde 2. Tampoco se transforma la falta de aprobación científica en aprobación ni en una certificación positiva de ese otro alcance.

El resultado operativo del comando y el éxito de sus tests son propiedades distintas. Los negativos aprueban cuando detectan correctamente una discrepancia o ausencia; el contrato observado conserva su falsedad, bloqueo o error.

El comando real devolvió **1**, con cero errores de protocolo y cero datos requeridos no disponibles. Su ejecución registrada se identifica como `PEI-1:B2.5:c7b411e1fa904872a9e3b7ce7894ef06`; las observaciones H/T y F usan namespaces propios de ese identificador. El código 1 comunica las diferencias conservadas, no una aprobación histórica o científica.

## 5. Validación general y correspondencia histórica

Ejecución reproducible registrada:

```powershell
.venv/Scripts/python.exe -B -X utf8 docs/test_separation_2D2C_B2_5_2026-11-04/validate.py --final
```

Orden: pruebas nuevas, compatibilidad focalizada, suite completa mediante `run_tests.py`, 49 regresiones existentes y comando PEI independiente. La ejecución preliminar de las 24 pruebas iniciales también aprobó; se añadieron dos negativos de preservación de pares auditados y de atribución original en obligaciones internas. El primer ejercicio completo ejecutó esas 26 pruebas; el cierre añade dos comprobaciones de namespaces de ejecución y conservación de operandos y ejecuta los 28 casos definitivos.

Los resultados y tiempos efectivos se conservan en `final/results.json`, con las trazas completas de fallo en `final/full_suite.log`. `final/comparison.json` contrasta los identificadores y mensajes actuales con B1.3 y mantiene 26 enlaces a `comparison.json` de 2D.1. No se usa 494 como conteo de la ejecución actual.

El crecimiento esperado respecto de B1.3 se explica por 35 métodos B2.2, 25 B2.3, 14 B2.4 y 28 B2.5: 102 métodos nuevos. No se añaden 609 métodos unittest ni 21 métodos por cada instancia F; los descriptores y las aserciones expandidas tienen su propio nivel de conteo. La comprobación de aceptación contrasta el incremento con el total realmente informado por unittest.

### Ejercicio inicial preservado y correcciones de infraestructura nueva

El primer ejercicio registró 594 métodos, 576 aprobados, 18 padres fallidos y 72 registros, sin errores u omisiones; sus 49 regresiones aprobaron. El cierre se repite porque se detectaron dos problemas en la infraestructura nueva: los nombres predeterminados de ejecución no bastaban para representar invocaciones distintas del comando, y el análisis de logs capturados como bytes conservaba CRLF donde B1.3 había empleado lectura de texto con LF. Lo segundo produjo diferencias aparentes de mensajes y no detectó las líneas de éxito científico; no fueron fallos nuevos de las aserciones ni de los contratos S.

Se corrigieron exclusivamente el comando y registrador nuevos. Los logs crudos conservan sus bytes: solo la copia utilizada para analizar/comparar líneas normaliza CRLF/CR a LF, igual que una lectura de texto universal. No se cambian cadenas esperadas ni el texto lógico de las aserciones. El primer `results.json` permanece con su diagnóstico global negativo; el registro definitivo en `final/` debe consultarse para el cierre. Los dos nuevos tests explican la diferencia de conteo entre ambos ejercicios.

Los registros distinguen: métodos fallidos, fallos individuales/subpruebas, errores, omisiones, éxitos del mecanismo, resultados PEI y regresiones. El registrador no filtra fallos de la suite para obtener un resultado favorable.

### Resultados definitivos observados

| Ejecución | Métodos ejecutados | Aprobados | Métodos fallidos | Registros de fallo | Errores | Omisiones | Duración |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pruebas nuevas B2.5 | 28 | 28 | 0 | 0 | 0 | 0 | 55,76 s |
| Compatibilidad focalizada | 125 | 125 | 0 | 0 | 0 | 0 | 93,91 s |
| Suite completa, sin filtros | **596** | **578** | **18** | **72** | **0** | **0** | 413,00 s |
| Regresiones separadas | 49 | 49 | 0 | 0 | 0 | 0 | 41,89 s |
| Suma de ejecuciones del cierre | 798 | 780 | 18 | 72 | 0 | 0 | 604,56 s |

La suma incluye repeticiones entre grupos; el universo descubierto por la suite es 596, no 798. El comando PEI tardó 33,32 s adicionales y devolvió 1. El resultado del registrador es `validation_matches_expected_diagnosis=true`: certifica que la ejecución coincide con el diagnóstico documentado, **no** que la suite esté verde. Entorno: Python 3.13.16, NumPy 2.5.4, Windows 11 e intérprete `.venv/Scripts/python.exe`; detalles completos en los JSON.

Comparación con B1.3: 494 → 596 métodos y 476 → 578 aprobados; los 102 métodos nuevos explican ambos incrementos. Permanecen los mismos 18 padres y los mismos 72 identificadores brutos de fallo, sin fallos nuevos, fallos desaparecidos ni mensajes de aserción cambiados tras analizar los fines de línea correctamente. No aparecen errores de infraestructura ni omisiones.

De los 26 identificadores originales, 24 siguen presentes literalmente en el resultado bruto y dos —M03 y M17— están representados por sus expansiones ya autorizadas. Los 26 enlaces conservan su padre fallido y `resolved=false`. M03 mantiene 22 comparaciones, una coincidencia y 21 diferencias; M17 mantiene 38, 11 y 27, con sus siete exclusiones. Las 48 diferencias de ambos pilotos más los otros 24 registros explican los 72 actuales.

Los 18 nombres exactos y sus trazas están en `final/results.json` y `final/full_suite.log`. Incluyen las familias de demografía; comentarios/modelos/linaje de reorganización; proyecciones; cuatro métodos Tr0; snapshots Tr6/Tr8; tres métodos de utilidades; y cuatro métodos de anticuerpos/recálculo/correcciones científicas. No se considera resuelto ninguno porque un complemento funcional o científico haya aprobado.

### Ejecución histórica real frente a evidencia independiente

La suite ejecuta los 18 métodos históricos **vigentes**, con sus fuentes intactas: 16 conservan el cuerpo original y M03/M17 son los pilotos previamente autorizados. No se ejecutan de nuevo las copias anteriores protegidas de esos dos métodos. Los resultados unittest son evidencia real de las ejecuciones vigentes; no demuestran que las aserciones posteriores a un fallo temprano se alcanzaran.

Las observaciones independientes siguen con `execution_origin=independiente` y `original_execution.status=no_observada`. No se reescriben basándose en el hecho de que la suite haya ejecutado el método padre. Los 26 identificadores originales se preservan como enlaces: las expansiones de M03/M17 no se presentan como si fueran el mismo identificador bruto anterior ni como si hubieran resuelto aquel fallo.

## 6. Contratos científicos y 49 regresiones

Los contratos S pertenecen a pruebas independientes existentes, especialmente `test_tr6_tr8_scientific_contracts.py`: balances algebraicos, ingresos desde el estado actual, egreso de CC, inclusión de Vm, totales no unitarios, políticas de CI, subpasos y modo predeterminado. Su ejecución se registra desde la suite general y sus identificadores aprobados se enumeran por separado en `results.json`; no se deducen del éxito de una comparación de hashes.

Las 49 regresiones se ejecutan además en un proceso limpio mediante los métodos existentes. Se comprueban tiempo, estados, CI, parámetros y trayectorias de producción contra las referencias existentes, manteniendo igualdad exacta y sin tolerancias ampliadas. Las métricas por escenario, diferencias máximas, finitud, no negatividad, duración y rutas de los módulos actuales se conservan en `regression_results.json`.

La suite general ya contiene esas 49 pruebas. Su ejecución separada responde a la validación explícita solicitada y permite métricas aisladas; no son 49 métodos nuevos de descubrimiento. Los resultados definitivos están en `final/regression_results.json`. No se implementan optimizaciones de simulaciones ni cachés persistentes. La fuente congelada se verifica por integridad, no se importa como implementación bajo prueba.

Los resultados S y las trayectorias actuales no reconstruyen fuentes E, no aprueban los tres tramos C ni sustituyen referencias MATLAB de épocas distintas. No se cambia la política `matlab_original` de CI para forzar normalización.

Resultado definitivo: **49/49 regresiones aprobadas**, entorno de reproducción certificado, igualdad exacta y diferencia máxima **0,0** en todos los campos comparados. Las rutas registradas corresponden a `src/hpv`; no se ejecutó la implementación congelada.

Los seis métodos S de `ScientificContractsTests` aprobaron dentro de la suite: balances/ingresos/CC, balances de las 49 trayectorias, Vm en el denominador masculino, totales no unitarios y estados RK4, políticas iniciales con Vm positivo y `original` predeterminado en las interfaces públicas. Se enumeran con sus IDs exactos en `final/results.json`. Son un subconjunto de la suite, no seis pruebas adicionales a su total.

## 7. Cobertura de aceptación

| Casos | Evidencia de validación |
|---|---|
| A01–A05 | B2.2: identidad, etapas, multiplicidad y faltantes. B2.5 rechaza F duplicadas/ausentes/reasignadas y H/T ausentes |
| A06–A19 | B2.3: discrepancias simultáneas, SHA/tamaño, G/W, aristas, guardas y ramas. B2.5 prueba su traducción a 0/1/2 sin aprobar bloqueos |
| A20–A23 | B2.4: alias/AST separados, nueve valores y nueve tipos, firmas reales, R4 e imports incorrectos. B2.5 conserva sus 21 identidades y resultados |
| A24/A25 | E y C conservan alcance y aprobación no establecida; incluso los totales correctos no permiten reasignar los pares auditados |
| A26 | Reordenación de capas: vista efectiva, política e identificadores deterministas; se preserva el orden original dentro de cada capa recibida |
| A27 | Dependencias inexistentes/cíclicas producen 2; aristas falsas conocidas conservan bloqueo y salida 1 |
| A28 | Se rechaza atribuir ejecución original al padre u obligación independiente. Suite real en su proceso y comando separado. No se implementa ni certifica replay concurrente de fixtures o globals |
| A29 | Cobertura insuficiente/F pendiente produce 2. Los 21 F actuales se seleccionan sin sustituir ni borrar su antecedente H/T |
| A30 | Pilotos conservados, 609 identidades, siete exclusiones M17 y 26 enlaces sin resolución |

Los tests del comando verifican 0, 1 y 2 con alcances sintéticos explícitos, error al construir la referencia y rechazo de sobrescritura de salida. La ejecución real del comando se registra aparte; los ejemplos sintéticos no son una certificación verde de las fuentes reales.

## 8. Integridad, límites y reversión

Antes de escribir se inventariaron 1 150 archivos anteriores de `src`, `tests`, `docs`, `examples`, `run_tests.py` y `pyproject.toml`, excluyendo bytecode. El cierre contrasta todos sus SHA-256. Se verifican también las 1 226 entradas protegidas antiguas —reconociendo los dos pilotos vigentes mediante sus vistas originales exactas— y el inventario de 64 archivos de la línea base, sin modificar sus expectativas.

Los resultados de integridad y la lista de adiciones se guardan en `final/results.json`. La lista se obtiene antes de escribir ese propio JSON, que debe sumarse a las adiciones listadas. El informe es también un archivo nuevo de esta entrega, sin inferir cambios en los archivos anteriores.

Resultado del cierre: **los 1 150 archivos anteriores permanecen intactos**, sin modificaciones ni eliminaciones. Las entradas protegidas muestran 1 224 coincidencias directas y los dos pilotos preexistentes reconocidos, sin cambios adicionales. Los 64 archivos de la línea base se verifican correctamente. No faltan comentarios requeridos antes de `def`. Hay 23 adiciones, todas dentro de los destinos de esta entrega; el JSON lista 22 antes de escribirse a sí mismo.

Cada definición nueva `def` tiene inmediatamente antes un comentario en español, comprobado por AST/líneas. No se introducen dependencias, skip, xfail ni correcciones de parámetros. Los lectores y módulos B2.2–B2.4 permanecen sin cambios.

Los límites son los del catálogo y del entorno registrado: no hay lectura universal del disco ni instantánea transaccional de archivos concurrentes; no se recuperan contenidos a partir de hashes. El comando no ejecuta MATLAB ni módulos históricos completos y no decide aprobación científica. La comprobación numérica actual no es una ejecución MATLAB independiente de todas las formulaciones históricas.

Para revertir, conservar los registros y retirar únicamente los dos módulos nuevos y esta carpeta documental. No hace falta restaurar métodos, pilotos, producción o manifiestos. No se añade una operación automática de borrado.

## Diagnóstico y decisiones para la etapa de corrección

| Tipo de decisión | Problema y tratamiento que debe autorizarse por separado |
|---|---|
| Corrección técnica | No queda un error nuevo de infraestructura en el cierre. Los problemas de namespace de ejecución y análisis CRLF se corrigieron exclusivamente en archivos nuevos B2.5 y se verificaron. Queda revisar el contrato histórico de `pyproject.toml`: G1 no encuentra registro en un libro válido y G2/G3 quedan bloqueadas. No agregar automáticamente un hash al libro ni confundir ese contrato con un fallo científico |
| Actualización documental autorizada | Resolver los siete comentarios literales, los tres pares A y los dos contratos AST de utilidades; separar captura y MATLAB de trabajo. Elegir explícitamente restauración contextual, versionado o reformulación, manteniendo la evidencia original |
| Revisión o aprobación científica | Los tres tramos C siguen siendo cambios documentados, sin aprobación formal inferida: `data/provenance.py`, `data/recalculate.py` y `models/tr6/parameters.py`. Mantener referencias de anticuerpos por calendario/datos/genotipo y revisar la versión MATLAB HPV18. No cambiar ecuaciones para igualar hashes |
| Recuperación de evidencia histórica | Los 28 E requieren recuperar bytes exactos o adoptar expresamente una raíz independiente con límites de continuidad. Esto incluye E28 del constructor central; una trayectoria correcta no recupera esas versiones |
| Ningún cambio del comportamiento verificado | Conservar los contratos F coincidentes, las políticas de CI y las formulaciones/escenarios científicos que aprueban sus contratos y regresiones actuales. La diferencia de bytes por sí sola no justifica alterar producción |

La desaparición de un identificador bruto por una futura reorganización tampoco lo resolvería automáticamente. La etapa siguiente debe autorizar cada contrato a reformular y preservar la relación con sus expectativas originales. No es obligatorio modificar los otros métodos para disponer de visibilidad: el diagnóstico independiente ya mantiene las instancias y sus límites.

No se ejecuta ninguna de estas propuestas. Se conservan A=3, C=3, E=28 y los 26 identificadores pendientes. B2.5 termina con este informe para revisión.
