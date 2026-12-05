# Simulaciones seleccionadas de Tr4: F1 y G

El ejecutor `hpv.models.tr4.selected_simulation` reproduce los parámetros físicos
archivados con el integrador LSODA original. No llama a optimizadores, generación
de semillas ni procedimientos de calibración. No cambia ni traslada fuentes,
referencias o resultados anteriores.

Desde la raíz del proyecto, en PowerShell:

```powershell
.\.venv\Scripts\python.exe -B -X utf8 -m hpv.models.tr4.selected_simulation --calibration F1
.\.venv\Scripts\python.exe -B -X utf8 -m hpv.models.tr4.selected_simulation --calibration G
```

Cada comando crea una carpeta única:

```text
results/Tr4/simulaciones/F1/run_<fecha_UTC>_<identificador>/
results/Tr4/simulaciones/G/run_<fecha_UTC>_<identificador>/
```

Para elegir un nombre, agregar `--output results/Tr4/simulaciones/F1/<nombre_nuevo>`
o su equivalente G. La ruta debe ser relativa al proyecto. Se resuelve respecto
del código del proyecto, independientemente del directorio de trabajo. Se
rechazan rutas absolutas, escapes del proyecto y cualquier destino existente,
incluso vacío. Una ejecución fallida que ya haya creado su carpeta no se reutiliza.

## Referencias originales y dependencias

Los catorce parámetros se leen, por nombre y sin redondeo, de:

```text
results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/F1/selected_solution.json
results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/G/selected_solution.json
```

La preparación actual de entradas también lee estos cuatro archivos:

```text
results/tr4_temporal_weighted_calibration/run_20261109_76b69df2/common_configuration.json
results/tr4_temporal_weighted_calibration/run_20261109_76b69df2/observations_all_fit.csv
results/tr4_temporal_weighted_calibration/run_20261109_76b69df2/scales.csv
results/tr4_temporal_weighted_calibration/run_20261109_76b69df2/external_input_nodes.csv
```

Se conservan en sus ubicaciones originales y no se duplican. El contrato temporal
actual comprueba su consistencia con los datos y proveedores reconstruidos. El
ejecutor registra sus hashes y detecta archivos ausentes antes de crear salidas.
También valida los hashes de fuentes y de selección registrados por F/G.

## Contrato numérico y verificación

Se reutilizan `prepare_inputs()` y `simulate()` del candidato elegido. G reutiliza
el integrador de F. Se mantienen ocho estados, cuatro acumuladores anuales,
continuidad entre segmentos, demografía `constant_population_differentiated`,
vacunación y calendarios originales de 2016–2023, hasta el inicio de 2024.

Se leen y comprueban las tolerancias estrictas archivadas: `rtol=1e-11`,
`atol=1e-14`, `max_step=0.2`; se solicita salida densa y verificación por cuadratura.
No hay extrapolación a años posteriores ni reconstrucción anterior a 2016.

`verification.json` compara las 801 filas de ocho estados, tiempos y calendario,
estados en fronteras anuales, 32 predicciones anuales, las 31 observaciones
comparables, denominadores, máscara observacional, acumulaciones y tres objetivos.
CC 2016 permanece sin observación. Los límites absolutos de reproducción son
`1e-11` en estados y objetivos, `1e-8` casos en predicciones y acumulaciones,
y `1e-12` en tiempos. Las observaciones deben coincidir exactamente.

Estas tolerancias de comparación son distintas de las tolerancias internas de
integración. Una diferencia fuera de los límites produce salida fallida, con
diagnóstico y sin manifiesto de finalización.

## Productos y separación de operaciones

La simulación usa funciones separadas para cargar, simular, verificar y exportar.
Reutiliza `_save_outcome()` de F sin modificarla. Por compatibilidad, su CSV conserva
el valor histórico `phase=descriptive_fit`; `configuration.json` y `manifest.json`
identifican explícitamente la nueva operación como simulación sin recalibración.

Se exportan trayectorias, predicciones anuales, acumulaciones, estados frontera,
condiciones iniciales, parámetros y contribuciones del objetivo. Además se guardan:

- `parameters.json`, `configuration.json` y `numerical_checks.json`.
- `verification.json`, con diferencias máximas y objetivos reproducidos.
- `sources.json`, con rutas relativas y SHA-256 de entradas y módulos HPV cargados.
- `manifest.json`, con hashes de productos y estado de finalización.
- Seis PNG: ocho compartimentos, incidencias frente a SICAM y cuatro figuras de
  acumulaciones anuales, una por indicador.

Las figuras se generan en `selected_simulation_figures.write_figures()` a partir
de las matrices simuladas; esa función no integra ni calibra. No se invocan los
reportes comparativos F/G ni se generan nuevos informes científicos. Sus
generadores originales permanecen separados e intactos.

La configuración registra los proveedores demográficos y de vacunación, estados
condicionantes, observaciones con máscara explícita, parámetros y versiones.
Los hashes de entradas y fuentes se verifican también después de la ejecución.

Pruebas focalizadas:

```powershell
.\.venv\Scripts\python.exe -B -X utf8 run_tests.py discover -s tests -p test_tr4_selected_simulation.py -v
```

La estructura aprobada futura comprende `results/antibodies`, `Tr0`, `Tr6`, `Tr8`
y `results/Tr4/{calibracion/F1,calibracion/G,pruebas,historico,simulaciones,retrospectivo}`.
Este cambio solamente añade el ejecutor y sus salidas en `simulaciones`; no realiza
los traslados previstos para las demás categorías ni clasifica o archiva código.

## Verificación realizada el 11 de noviembre de 2026

Se completaron estas ejecuciones con los comandos anteriores:

```text
results/Tr4/simulaciones/F1/run_20261111T195910_285482Z_dbfae470/
results/Tr4/simulaciones/G/run_20261111T195946_220833Z_6ab53665/
```

En ambos candidatos las diferencias máximas fueron cero para estados, las 32
predicciones, las 31 predicciones comparables, acumulaciones, tiempos, estados
frontera y objetivos. Cada ejecución tiene seis PNG verificados y 19 productos
incluidos en su manifiesto, además del propio manifiesto. Sus hashes y los de las
fuentes/entradas se verificaron nuevamente al finalizar. G se ejecutó desde
`docs/` para comprobar la independencia del directorio de trabajo.

Pasaron 29 pruebas focalizadas: diez del nuevo ejecutor, once originales de F y
ocho originales de G. Las pruebas del nuevo ejecutor bloquean las funciones de
optimización, semillas y calibración durante las reproducciones F1/G. También
comprueban rechazo de destinos existentes, dependencias ausentes, hashes
incorrectos, parámetros inválidos y discrepancias, así como la conservación de
las fuentes y los resultados originales y el registro de ejecuciones fallidas.
