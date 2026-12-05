# B2.4: complementos funcionales independientes F

Fecha: 04/11/2026. Implementación aditiva conforme a [PEI-1](../test_separation_2D2C_B2_1_2026-11-04/informe.md), [B2.2](../test_separation_2D2C_B2_2_2026-11-04/informe.md) y [B2.3](../test_separation_2D2C_B2_3_2026-11-04/informe.md). El alcance se limita a las 21 instancias F de M12 y M14. No se implementa B2.5 ni se modifica el diagnóstico anterior.

## 1. Revisión anterior a la implementación

Se leyeron los dos métodos de `tests/test_utils.py`, sus auxiliares de extracción y los descriptores archivados B1.1. También se revisaron las pruebas actuales que mencionan los mismos operadores. La búsqueda estática de identidad, tipos y firma sitúa sus proposiciones exactas en ese archivo; no se equipara una prueba general de entradas inválidas o redondeo Decimal con estas proposiciones específicas.

| Punto | Operación original | Cobertura existente y motivo del complemento |
|---|---|---|
| M12.a | `self.assertIs(old, coverage_to_rate)`; `old` es la reexportación actual de `hpv.models.tr0.vaccination` | Ya está antes del AST en el método original. El complemento añade observación independiente PEI y procedencia; no afirma que esa aserción nunca se ejecutó |
| M12.c | `assert_array_equal(coverage_to_rate(values,duration), old_function(values,duration))`, sin kwargs adicionales | Existen las nueve combinaciones, pero se sitúan después del AST documental fallido; necesitan observación independiente de ese bloqueo |
| M12.d | `self.assertEqual(type(coverage_to_rate(...)), type(old_function(...)))` | Nueve comparaciones sobre objetos de tipo reales, también después del AST |
| M12.e | `self.assertEqual(inspect.signature(coverage_to_rate), inspect.signature(old_function))` | Comparación exacta de objetos `Signature`, después del AST y del bucle |
| M14.a | `self.assertIs(_matlab_round, matlab_round)` | Ya precede al AST en el original. Se observa independientemente la identidad de alias, sin ejecutar una función histórica de redondeo |

Los AST M12.b y M14.b no son parte de los 21 contratos F. Conservan sus docstrings y siguen siendo comprobaciones distintas. El éxito funcional no reformula esas expectativas. Las pruebas existentes de errores de cobertura, empates de redondeo, formas y no mutación aportan cobertura adicional, pero no sustituyen por sí solas estas 21 proposiciones y argumentos.

Antes de crear archivos se inventariaron 1 143 archivos anteriores y se verificó R4. No se sustituyó la referencia por una función actual.

## 2. R4 y aislamiento de la función histórica

Manifiesto: `tests/fixtures/utils/manifest.json`, sección `python/src/hpv/models/tr0/vaccination.py`. Respaldo: `tests/fixtures/utils/python_before/src/hpv/models/tr0/vaccination.py`.

- SHA-256 esperado y observado: `d5d68bf2beccf177dd04d2ef17fdd57b875ac87c7db433194e0cc9757e96baf0`.
- Tamaño observado: **1 426 bytes**. Es un dato de procedencia de esta lectura; no se añade como expectativa al manifiesto.
- Se comprueba el manifiesto mediante la referencia anclada de B2.3 y se exige además que ruta/hash R4 correspondan exactamente al par anterior.
- El hash del archivo completo se verifica **antes** de extraer o compilar. Un archivo distinto no se considera un nuevo R4, aunque sus resultados parezcan correctos.

La extracción selecciona exactamente una definición superior `coverage_to_rate`. Se compila únicamente `ast.Module(body=[esa_función], type_ignores=[])`, con `dont_inherit=True`, conservando cuerpo, anotación `float`, valor predeterminado y docstring. No se ejecutan imports, constantes, dataclass ni `vaccination_scenario` del archivo histórico.

Se valida una lista explícita de nodos, nombres y accesos NumPy requeridos por esa función; se rechazan decoradores, imports, funciones anidadas, dependencias globales adicionales y asignaciones extrañas. El namespace solo contiene `np`, `__builtins__` limitado a `float`/`ValueError`, `__name__` y la función definida. No se registra en `sys.modules`. Esta es una extracción acotada de bytes ya verificados, no un sandbox general para ejecutar Python arbitrario.

El nombre `_pei1_r4_isolated` identifica el namespace, no un módulo importado. Se verifica que definir la función no cambie el conjunto de módulos cargados. Los casos sintéticos de aislamiento y fallo de función son pruebas negativas explícitas; no se incorporan como referencias históricas alternativas.

M14.a compara dos alias actuales. No requiere compilar ni ejecutar `_matlab_round` de un archivo histórico. Por ello una ausencia de R4 bloquea 19 contratos dependientes —valores, tipos y firma—, pero permite observar las dos identidades actuales.

## 3. Producción y procedencia

Los imports normales de producción se verifican antes y después de cargar las utilidades. Se rechaza cualquier módulo `hpv` ya cargado cuyo archivo, `__spec__.origin` o ruta de paquete resuelta se encuentre fuera de `src/hpv` o sea inconsistente.

| Función / alias | Origen requerido |
|---|---|
| Conversión común | `src/hpv/utils/vaccination.py::coverage_to_rate` |
| Alias público de conversión | `hpv.utils.coverage_to_rate`, reexportado desde la utilidad anterior |
| Alias compatible de Tr0 | `src/hpv/models/tr0/vaccination.py::coverage_to_rate` |
| Redondeo común/público | `src/hpv/utils/numerics.py::matlab_round`, exportado por `hpv.utils` |
| Alias compatible de progresión | `src/hpv/parameters/progression.py::_matlab_round` |

Se contrastan los archivos exactos de los cinco módulos importados, las rutas de código de las funciones y, para las funciones comunes, sus namespaces globales frente al módulo de origen. Los alias también deben proceder de código bajo `src/hpv`. Un módulo externo no se borra ni se reemplaza para simular un import correcto: se informa el bloqueo. No se importa ni extrae `source_snapshot.zip`.

## 4. Implementación y observaciones

Se crea `tests/test_historical_functional_complements.py`. Contiene la extracción y validación acotadas, `load_historical`, `load_current`, el comparador de objetos, `evaluate_functional` y sus pruebas. Mantener estos auxiliares junto al complemento evita otro adaptador general o un cambio en B2.2/B2.3.

`evaluate_functional` valida 55/609/26 mediante el núcleo existente y selecciona exactamente 1+9+9+1+1 descriptores. No combina sus resultados con los 609 de H/T ni modifica sus estados archivados; esa integración queda para B2.5.

Cada instancia registra ID PEI, ID B1.1, método/punto/ancla, manifiesto/etapa, argumentos originales, operador, fuentes actuales e histórica, estado independiente, booleano y excepción, si existe. `execution_origin=independiente` y `original_execution.status=no_observada` impiden atribuir la observación a una ejecución original. Se conservan los vínculos a los identificadores históricos sin declararlos resueltos.

Las decisiones se toman sobre objetos reales: `assertIs`, `assert_array_equal` sin opciones añadidas y `assertEqual` para tipos/firmas. Solo **después** se serializan los resultados. Las etiquetas de tipos y el texto de firmas en JSON son presentaciones, marcadas como tales; nunca se utilizan para decidir igualdad. Los arreglos se describen con dtype, forma y valores tipados. La entrada escalar/lista/lista anidada y las duraciones originales no se convierten ni se normalizan fuera de las funciones.

Los contratos de valores y de tipos realizan llamadas nuevas independientes, igual que las dos aserciones originales; no se reutiliza el resultado de valores como sustituto de una llamada del contrato de tipo. No se añaden tolerancias ni se ejecutan simulaciones HPV.

## 5. Resultado de las 21 instancias

Entradas: E0=`0.48`; E1=`[0,0.48,0.7,0.9]`; E2=`[[0,0.2],[0.4,0.9]]`. Las duraciones `0.5`, `1` y `2` mantienen sus tipos originales (`float`, `int`, `int`). Los IDs PEI y B1.1 completos se conservan, sin abreviarlos ni deduplicarlos, en `functional_observations.json`.

| Instancia | Entrada / duración | Resultado observado |
|---|---|---|
| M12.a | Alias Tr0 / público | Coincide, identidad `is` verdadera |
| M12.c, E0/0.5 | Escalar, 0.5 | Coincide, arreglo de forma `()` |
| M12.c, E0/1 | Escalar, 1 | Coincide, arreglo de forma `()` |
| M12.c, E0/2 | Escalar, 2 | Coincide, arreglo de forma `()` |
| M12.c, E1/0.5 | Lista, 0.5 | Coincide, forma `(4,)` |
| M12.c, E1/1 | Lista, 1 | Coincide, forma `(4,)` |
| M12.c, E1/2 | Lista, 2 | Coincide, forma `(4,)` |
| M12.c, E2/0.5 | Lista anidada, 0.5 | Coincide, forma `(2,2)` |
| M12.c, E2/1 | Lista anidada, 1 | Coincide, forma `(2,2)` |
| M12.c, E2/2 | Lista anidada, 2 | Coincide, forma `(2,2)` |
| M12.d, E0/0.5 | Escalar, 0.5 | Coinciden los tipos reales `numpy.ndarray` |
| M12.d, E0/1 | Escalar, 1 | Coinciden los tipos reales `numpy.ndarray` |
| M12.d, E0/2 | Escalar, 2 | Coinciden los tipos reales `numpy.ndarray` |
| M12.d, E1/0.5 | Lista, 0.5 | Coinciden los tipos reales `numpy.ndarray` |
| M12.d, E1/1 | Lista, 1 | Coinciden los tipos reales `numpy.ndarray` |
| M12.d, E1/2 | Lista, 2 | Coinciden los tipos reales `numpy.ndarray` |
| M12.d, E2/0.5 | Lista anidada, 0.5 | Coinciden los tipos reales `numpy.ndarray` |
| M12.d, E2/1 | Lista anidada, 1 | Coinciden los tipos reales `numpy.ndarray` |
| M12.d, E2/2 | Lista anidada, 2 | Coinciden los tipos reales `numpy.ndarray` |
| M12.e | Objetos `inspect.Signature` | Coinciden: `(coverage, target_years: float = 1.0)` |
| M14.a | Alias `_matlab_round` / público | Coincide, identidad `is` verdadera |

Los nueve resultados de conversión tienen dtype `float64` en el entorno registrado. Las formas y valores de ambos lados se guardan en las observaciones. **21 evaluados, 21 coincidentes, cero diferencias, cero bloqueados y cero pendientes F en este alcance.** Esto no certifica equivalencia universal para entradas diferentes ni resuelve los AST históricos.

## 6. Casos de aceptación y negativos

| Caso | Comprobación ejecutada |
|---|---|
| A20 | Alias de conversión verdadero mientras los AST anteriores/actuales difieren por documentación; se conserva el docstring histórico y no se reformula el comparador |
| A21 | Se verifica el multiconjunto exacto de las nueve parejas de valores/duración y se observan nueve resultados y nueve tipos, además de los dos alias y la firma |
| A22, tipos | Dos clases distintas con módulo/nombre iguales tienen etiquetas serializadas iguales; la comparación de objetos las rechaza |
| A22, firmas | Dos `Signature` con anotaciones de tipo distintas pero presentación textual idéntica son rechazadas por igualdad de objetos |
| A23, R4 alterado | Se añade contenido a una copia temporal: hash incorrecto, 19 dependencias bloqueadas y ninguna compilación. Los dos alias actuales siguen siendo evaluables |
| A23, R4 ausente | Archivo temporal inexistente: 19 bloqueos con excepción y sin aprobación/skip |
| A23, import incorrecto | Módulo sintético bajo `hpv` con origen externo: 21 bloqueos, sin borrarlo ni sustituirlo para obtener un resultado favorable |
| Función ausente | Fuente sintética sin `coverage_to_rate`: bloqueo explícito antes de ejecutar el cuerpo de módulo |
| Función fallida | Función sintética aislada que lanza `ValueError`: observación `error_ejecucion`, booleano nulo y excepción independiente preservada |
| Aislamiento | Un `raise` a nivel de módulo sintético no se ejecuta; se define solo la función seleccionada y `sys.modules` permanece sin namespace histórico |
| Diferencia funcional | Arreglos diferentes y alias distintos son rechazados; detectar esa falsedad hace aprobar el test negativo, no el contrato falso |

Los datos sintéticos no se firman ni se registran como R4. La API de producción siempre exige el hash histórico fijo antes de compilar. No se aceptan hashes alternativos, referencias actuales como sustitutos, skip, xfail ni listas de discrepancias aprobadas.

## 7. Validación y archivos documentales

Se ejecutaron primero las pruebas nuevas. El registrador conserva una ejecución nueva completa, seguida de la compatibilidad solicitada:

```powershell
.venv/Scripts/python.exe -B -X utf8 docs/test_separation_2D2C_B2_4_2026-11-04/validate.py
```

Comandos registrados:

```powershell
.venv/Scripts/python.exe -B run_tests.py test_historical_functional_complements -v
.venv/Scripts/python.exe -B run_tests.py test_historical_visibility_support test_historical_evidence_protocol test_assertion_mapping test_documentary_evidence test_integrity_catalog test_historical_snapshot_integrity test_source_revision_traceability -v
```

Los archivos documentales nuevos son este informe, `validate.py`, `functional_tests.log`, `compatibility_111.log`, `functional_observations.json` y `results.json`. Junto con el único módulo nuevo de pruebas suman siete archivos; no se crean ni duplican snapshots o referencias numéricas.

| Grupo ejecutado | Pruebas | Aprobadas | Fallos / errores / omisiones | Duración del proceso |
|---|---:|---:|---|---:|
| B2.4, positivos y negativos | 14 | 14 | 0 / 0 / 0 | 8,58 s |
| B2.3 + B2.2 + B1.1 + B0 + 2A/2B | 111 | 111 | 0 / 0 / 0 | 73,76 s |
| Total focalizado | 125 | 125 | 0 / 0 / 0 | 82,34 s |

El diagnóstico repetido y los controles posteriores tardaron 34,67 s. Entorno registrado: Python 3.13.16, NumPy 2.5.4, Windows 11, intérprete `.venv/Scripts/python.exe`. La ejecución preliminar de las 14 pruebas nuevas también aprobó; los logs de la tabla corresponden al registrador reproducible. `mechanism_validation_success=true`, `contracts_all_evaluated=true`, `contracts_all_match=true` y `deterministic=true` se registran como propiedades distintas. No hay excepciones en los 21 contratos reales; las excepciones de los negativos quedan comprobadas por sus pruebas y visibles en el log de métodos.

`results.json` separa `mechanism_validation_success`, los contadores de contratos, `contracts_all_evaluated` y `contracts_all_match`. El retorno del registrador expresa su propia validación de pruebas/integridad; no implementa la política PEI global 0/1/2 ni transforma diferencias históricas en aprobaciones.

No se ejecutaron la suite general, las 49 regresiones, integraciones epidemiológicas o MATLAB. La compatibilidad focalizada no sustituye esas validaciones ni afirma nuevos resultados para los métodos históricos.

## 8. Integridad, límites y reversión

El inventario previo protege 1 143 archivos en `src`, `tests`, `docs`, `examples`, `run_tests.py` y `pyproject.toml`, sin bytecode. El cierre contrasta todos sus SHA-256 y registra las adiciones. También verifica las 1 226 entradas del inventario protegido previo —reconociendo los dos pilotos ya autorizados mediante sus vistas originales exactas— y los 64 archivos de la línea base con su verificador de inventario existente. No se reproducen simulaciones ni se ejecutan fuentes del ZIP para verificar esos bytes.

Resultado: **1 143 archivos anteriores intactos; cero modificados o eliminados**. Las entradas protegidas dan 1 224 coincidencias directas y los dos pilotos reconocidos, sin diferencias adicionales. Los 64 archivos de la línea base se verifican correctamente; no falta ningún comentario obligatorio antes de `def` en los archivos nuevos. El namespace histórico no aparece en `sys.modules`. El listado `additions_at_check` del JSON contiene cinco rutas porque se obtiene antes de escribir el propio `results.json` y antes de crear este informe: esas dos adiciones documentales explican el total final de siete, sin introducir archivos adicionales fuera del alcance.

Las clasificaciones A=3, C=3 y E=28 permanecen como contexto de la auditoría, sin aprobación formal inferida. Ninguno de los 26 identificadores históricos se declara resuelto. No cambian los métodos M01–M18, comparadores AST, docstrings, pilotos, producción, PEI-1/H/T, `run_tests.py`, manifiestos o referencias.

Los hashes y rutas se verifican en el entorno local registrado; no existe una instantánea transaccional del sistema de archivos ni una garantía universal frente a cambios concurrentes externos. La extracción está ligada al R4 exacto y a sus dependencias NumPy actuales, cuya versión se registra; no es autorización para ejecutar otras fuentes históricas. El consumidor usa la referencia anclada y su manifiesto ya cargado por B2.3 de forma exclusivamente lectora, sin ampliar esa API ni modificarla.

Para revertir, preservar los registros y retirar exclusivamente el módulo nuevo y esta carpeta documental. No es necesario restaurar producción ni tocar expectativas anteriores. El registrador crea salidas con apertura exclusiva para impedir sobrescrituras; una repetición requiere una carpeta de registros nueva expresamente elegida, no borrar evidencia anterior automáticamente.

El trabajo se detiene en B2.4. La integración de F con H/T y la política de salida, así como las decisiones documentales/científicas históricas, continúan fuera del alcance autorizado.
