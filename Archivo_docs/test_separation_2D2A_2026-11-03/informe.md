# Etapa 2D.2A: corrección controlada de codificación

Fecha: 03/11/2026. Se elimina el error de infraestructura mediante una entrada de ejecución de pruebas con UTF-8 heredado. **No se modifica ningún archivo existente**, ninguna aserción ni la CLI. La suite completa mantiene los mismos 26 registros históricos, en 18 métodos, y pasa de un error a cero errores.

## 1. Causa confirmada

Prueba: `test_antibody_comparison.AntibodyComparisonTests.test_cli_overlay_implies_compare_and_prints_table`.

En `tests/test_antibody_comparison.py:159–160` se inicia:

```python
subprocess.run([sys.executable, "-B", "-m", "hpv.visualization.antibodies", ...],
               cwd=ROOT, capture_output=True, text=True, timeout=60)
```

La ejecución 2D.1 iniciaba el padre con `-X utf8`, de modo que `text=True` esperaba UTF-8 al leer sus pipes. El hijo no recibía ese argumento ni un entorno UTF-8 heredable: su stdout era CP1252. El byte `0xf3` produjo un `UnicodeDecodeError` en `_readerthread`; `result.stdout` quedó `None` y la aserción posterior produjo un TypeError. Las aserciones de retorno y contenido no estaban equivocadas; emisor y lector discrepaban en su protocolo de texto.

La CLI utiliza la salida estándar configurada por Python. Sus cadenas y su código no se cambian. La evidencia anterior y el control aislado se conservan en [2D.1](../test_separation_2D1_2026-11-03/informe.md) y sus `encoding_probes.json`/logs.

## 2. Alternativas evaluadas

| Alternativa | Ventaja | Riesgo / decisión |
|---|---|---|
| Configurar `PYTHONUTF8=1` al ejecutar las pruebas | Hace coherente el modo UTF-8 del padre y de los hijos Python que heredan su entorno; no cambia la CLI ni las pruebas | Elegida como convención de ejecución local al proyecto, mediante lanzador nuevo; no se configura globalmente en Windows o en la consola |
| Forzar UTF-8 en stdout de la CLI y en cada captura | Protocolo explícito en ambos extremos | Exigiría cambiar CLI y capturas existentes; forzar solo el emisor podría romper lectores CP1252 y forzar solo el lector reproduce el error. Más invasiva para el comportamiento público |
| Corregir únicamente el subprocess de anticuerpos | Alcance de código reducido | Exigiría modificar una prueba histórica y dejaría otras capturas de texto expuestas a la misma incompatibilidad. No elegida |

Se añade además `PYTHONIOENCODING=utf-8` **solo al entorno hijo de pruebas** para que un valor heredado incompatible de esta variable no contradiga el modo UTF-8. No se aplican `errors='ignore'`, reemplazos de bytes, cambios de cadenas esperadas ni parches globales de `subprocess`, locale o streams.

## 3. Corrección aplicada

Se crea [run_tests.py](../../run_tests.py), un lanzador de biblioteca estándar:

- Copia el entorno, sin modificar `os.environ` del invocador.
- Establece `PYTHONUTF8=1` y `PYTHONIOENCODING=utf-8` en el proceso de pruebas; los subprocesos Python los heredan.
- Ejecuta el mismo intérprete con `-B -X utf8 -m unittest` desde la raíz del proyecto.
- Añade `src` y `tests` al PYTHONPATH de ese proceso para usar producción actual y permitir nombres de módulos de pruebas directos, conservando el PYTHONPATH previo después de esas rutas.
- Sin argumentos descubre **todos** los `test*.py` de `tests`, con verbosidad 2 y sin failfast. Si se pasan argumentos, los entrega a unittest sin transformar aserciones ni resultados.
- Propaga el código de salida de unittest: la suite completa continúa devolviendo **1** por los fallos históricos.

Comando recomendado para la suite completa:

```powershell
.venv/Scripts/python.exe -B run_tests.py
```

SHA-256 del lanzador nuevo: `65c8d96914e902900c15f0700f7bfd43709f54ea258332ba1adce133fab36d18`. Este es un registro de la implementación entregada, no un hash histórico actualizado ni una aprobación científica.

No fue necesario editar un archivo previo. Por tanto, no hay contenido anterior modificado que deba respaldarse: se confirmó que `run_tests.py` no existía antes de crearlo y se registraron los hashes de los 1 046 archivos anteriores para comprobar su preservación. No se cambiaron los ejecutores documentales de 2D.1 ni las herramientas de 2A/2B/2C.

La convención se limita a la ejecución por este lanzador. Una invocación manual que vuelva a iniciar únicamente el padre con `-X utf8`, sin herencia coherente para el hijo, todavía puede reproducir la incompatibilidad. No se afirma haber cambiado todas las invocaciones posibles de la CLI ni el entorno permanente del usuario.

## 4. Otros usos de subprocess revisados

Se localizaron diez llamadas en las pruebas activas; nueve adicionales a la afectada. Todas inician Python y capturan texto sin `encoding` explícito. No se encontraron invocaciones adicionales en producción o ejemplos con ese patrón.

| Archivo / línea | Uso | Riesgo relevante |
|---|---|---|
| `tests/test_antibody_comparison.py:159` | CLI overlay | Error confirmado y corregido mediante el entorno |
| `tests/test_antibody_plotting.py:149,154` | Importación y CLI de figuras | Texto o diagnósticos no ASCII; cubierta por las pruebas relacionadas |
| `tests/test_tr0_main.py:31,223` | CLI principal y aislamiento de importación | Mensajes/rutas Unicode; sus copias de entorno preservan la configuración UTF-8 |
| `tests/test_tr0_plotting.py:294` | Subproceso de aislamiento gráfico | Diagnósticos con texto o rutas no ASCII |
| `tests/test_initial_conditions_reorganization.py:187` | Órdenes de importación | Mismo riesgo si falla y emite diagnóstico Unicode |
| `tests/test_utils.py:169` | Importación sin efectos laterales | Copia os.environ y conserva el protocolo |
| `tests/test_vaccination_schedule.py:121` | Consulta de dependencias | Salida normal ASCII, pero posibles errores Unicode |
| `tests/test_demography_differentiated.py:121` | Ayuda de ejemplos | Ayuda y textos de terminal susceptibles de contener acentos |

No se afirma que las nueve llamadas adicionales ya fallaran: comparten el riesgo de configuración y se verificaron en la suite completa. En documentación también existe una captura `text=True` en `docs/baseline_tr6_tr8_2026-11-03/baseline.py:562`; no se modificó ese artefacto congelado. Los probes documentales 2D.1 capturan bytes y preservan intencionalmente el escenario anterior.

La convención no garantiza la codificación de ejecutables no Python o de futuros hijos que reemplacen completamente su entorno. Esos casos requerirían un protocolo explícito del emisor/receptor.

## 5. Validación ejecutada

[validate.py](validate.py) ejecuta los cuatro niveles mediante el lanzador y guarda stdout/stderr completos como bytes UTF-8, sin sobrescribir archivos previos. [results.json](results.json) registra los comandos exactos, tiempos, códigos de salida, mensajes y comparación con `results_verified.json` de 2D.1.

| Validación | Pruebas | Aprobadas | Fallos de aserción | Errores | Omisiones | Tiempo unittest / proceso (s) |
|---|---:|---:|---:|---:|---:|---|
| Prueba aislada original | 1 | 1 | 0 | 0 | 0 | 4,929 / 7,895 |
| Pruebas de anticuerpos (`test_antibody*.py`) | 27 | 27 | 0 | 0 | 0 | 14,796 / 19,013 |
| Etapas 2A/2B/2C | 86 | 86 | 0 | 0 | 0 | 92,105 / 93,784 |
| Suite completa, sin filtros | 440 | 422 | 26 registros en 18 métodos | 0 | 0 | 230,062 / 235,579 |

No se añadieron expected failures ni unexpected successes. Las tres primeras ejecuciones devolvieron 0; la completa devolvió 1. Los logs son [isolated.log](isolated.log), [related_cli.log](related_cli.log), [separation_86.log](separation_86.log) y [full_suite.log](full_suite.log).

La selección de una prueba y de módulos relacionados se usa únicamente para las validaciones focalizadas solicitadas. La cuarta ejecución usa el descubrimiento completo, sin `-k`, exclusiones o failfast, y conserva todos los fallos.

Además se inició un hijo Python **sin** `-X utf8` bajo el entorno configurado. Reportó `utf8_mode=1`, stdout/stderr/preferred=`utf-8`, `PYTHONUTF8=1` y `PYTHONIOENCODING=utf-8`. Se comprobó que el entorno del invocador no se alteró.

No se optimizaron las simulaciones. La duración no es directamente comparable como benchmark con 2D.1, que incluía un observador de llamadas `sys.setprofile`; esta validación no lo utiliza. Las 86 pruebas conservan la validación científica y las 49 referencias de Tr6/Tr8 sin regenerarlas.

## 6. Comparación con 2D.1

| Resultado de la suite completa | 2D.1 | 2D.2A |
|---|---:|---:|
| Métodos ejecutados | 440 | 440 |
| Aprobados | 421 | 422 |
| Métodos fallidos | 18 | 18 |
| Registros históricos de fallo | 26 | 26 |
| Errores | 1 | 0 |
| Omisiones | 0 | 0 |

Desaparece exclusivamente el error:

`test_antibody_comparison.AntibodyComparisonTests.test_cli_overlay_implies_compare_and_prints_table`.

Los 26 identificadores de fallo y sus mensajes completos de AssertionError coinciden exactamente con los de 2D.1. No hay fallos ni errores nuevos y ninguno de esos 26 registros se declara resuelto. El campo `expected_change_only=true` de results.json expresa esta comparación diagnóstica, **no** convierte el código de salida de la suite en aprobado.

## 7. Archivos y preservación

**Archivos existentes modificados: ninguno.** Las adiciones son:

1. `run_tests.py` en la raíz del proyecto.
2. `docs/test_separation_2D2A_2026-11-03/validate.py`.
3. Los cuatro logs de la sección 5.
4. `docs/test_separation_2D2A_2026-11-03/results.json`.
5. `docs/test_separation_2D2A_2026-11-03/informe.md`.

Son ocho archivos nuevos. La comparación final verifica intactos los **1 046 archivos anteriores** de producción, pruebas, ejemplos, documentación y pyproject.toml, excluyendo bytecode. También se contrastan los **1 226 archivos del inventario protegido** y los **64 archivos de la línea base Tr6/Tr8**. El alcance es el de esos inventarios, no todo el disco.

No se modificaron modelos, ecuaciones, CI, parámetros, aserciones, recolectores, referencias MATLAB, snapshots, hashes históricos ni la línea base. No se sustituyeron cadenas esperadas y no se instalaron dependencias. Los 26 fallos y sus decisiones documentales/científicas siguen pendientes.

Queda resuelta la incompatibilidad de codificación para la convención de ejecución entregada y validada. **La etapa 2D.2 completa no se declara resuelta.**
