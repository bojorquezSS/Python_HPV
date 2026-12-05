# Python_HPV

Modelación matemática del virus del papiloma humano (VPH/HPV) y del cáncer
cervical (CC) en Python. Contiene la migración de modelos de MATLAB, su
parametrización, simulaciones, calibraciones y resultados de investigación.

Los modelos Tr0, Tr4, Tr6 y Tr8 estudian distintas formulaciones de transmisión,
vacunación y pérdida de protección. El proyecto incluye los candidatos
seleccionados F1 y G de Tr4 y sus referencias científicas.

## Requisitos

- Python 3.10 o posterior, según `pyproject.toml`.
- Git para clonar y sincronizar el repositorio.
- NumPy y SciPy para los cálculos; Matplotlib para las figuras.
- Pytest para las pruebas que lo utilizan.

Los comandos siguientes utilizan PowerShell y se ejecutan desde la raíz del
repositorio. El entorno local utilizado para comprobar el ejemplo fue Python
3.13.16; la compatibilidad con todas las versiones admitidas no se ha verificado
en esta comprobación.

## Instalación

Para una copia nueva:

```powershell
git clone https://github.com/bojorquezSS/Python_HPV.git
cd Python_HPV
```

Desde la carpeta del proyecto, crear el entorno e instalar el paquete:

```powershell
python --version
python -m venv .venv
$pythonHPV = '.\.venv\Scripts\python.exe'
& $pythonHPV -m pip install -e '.[plotting,test]' pytest
$env:PYTHONUTF8 = '1'
```

`$pythonHPV` y la variable de codificación se definen de nuevo en cada terminal.
Se utiliza directamente el ejecutable del entorno, sin activar un script de
PowerShell. La instalación editable permite importar `hpv` desde los ejecutores
del repositorio. Pytest se instala explícitamente porque todavía no aparece
en el extra `test` de `pyproject.toml`.

## Primer ejemplo: simulación determinista Tr4

Este ejemplo utiliza el escenario histórico hasta 2023 y una cobertura de
vacunación del 0 % desde 2024. Selecciona demografía original, población de vacunación de
15–19 años y la formulación predeterminada `weighted_coverage`. Ejecuta la
simulación de 2016–2040; no realiza una nueva calibración.

```powershell
$env:MPLBACKEND = 'Agg'
$marcaREADME = Get-Date -Format 'yyyyMMdd_HHmmss_fff'
$salidaREADME = "results/Tr4/simulaciones/inicio_$marcaREADME"
& $pythonHPV -B examples/tr4_deterministic.py --demography-mode original --vaccination-population quinquenio_15_19 --output $salidaREADME
Get-ChildItem -LiteralPath $salidaREADME
```

Se generan:

- `states_dt_0.1.csv`, `states_dt_0.05.csv` y `states_dt_0.025.csv`: trayectorias
  calculadas con tres mallas de salida.
- `parameters.csv` y `effective_demography.csv`: tasas y demografía utilizadas.
- `validation.json`: configuración, comprobaciones y diferencias entre mallas.
- Figuras de compartimentos, poblaciones, transmisión y vacunación en PNG y SVG.

La integración usa LSODA. Los estados se ordenan como
`(Sf, Vf, If, L, H, Cf, Sm, Im)`. La carpeta de salida debe estar vacía o no
existir; el identificador temporal permite conservar ejecuciones anteriores.

Para ejecutar los demás modelos, consultar la
[guía de simulaciones](examples/README). También incluye las instrucciones para
F1 y G sin recalibrar sus parámetros.

## Pruebas

Comprobaciones centradas en la simulación Tr4:

```powershell
& $pythonHPV -B -m pytest tests/test_tr4_simulation.py -q
```

Selección más amplia de ecuaciones y simulación:

```powershell
& $pythonHPV -B -m pytest tests/test_tr4.py tests/test_tr4_simulation.py -q
```

**Incidencia conocida:** al comprobar esta segunda selección se obtuvieron
31 pruebas aprobadas y una fallida, además de 9 subpruebas aprobadas.
`Tr4Tests.test_shared_vaccination_fixed_and_custom` solicita `target_years=2`,
mientras que el adaptador anual actual exige `T=1 year`. Es una discrepancia
entre la prueba histórica y el contrato actual que debe revisarse por separado.

`run_tests.py` es otro ejecutor disponible, basado en `unittest`; no equivale
automáticamente a ejecutar todos los casos de Pytest. La
[guía de pruebas](tests/README) organiza las comprobaciones por tema y explica
las limitaciones de las referencias históricas.

## Organización

| Ruta | Contenido |
|---|---|
| `src/hpv/` | Modelos, parámetros, métodos numéricos y calibraciones. |
| `examples/` | Ejecutores de simulaciones, calibración y visualización. |
| `tests/` | Pruebas y datos de referencia. |
| `docs/` | Documentación científica y metodológica vigente. |
| `results/` | Datos calculados, informes y figuras, organizados por modelo. |
| `Archivo_docs/` | Documentación histórica y evidencias técnicas. |
| `Archivo_examples/` | Ejecutores históricos preservados. |
| `audits/` | Herramientas y documentación de auditoría. |

La [documentación científica](docs/README.md) describe las formulaciones,
la migración y las decisiones metodológicas.

## Reproducción de resultados y relación con Julia

Este repositorio se relaciona con
[Julia_ControlOptimo](https://github.com/bojorquezSS/Julia_ControlOptimo), que
implementa la dinámica Tr4 y experimentos de control óptimo. Para trabajar con
ambos, clonar los dos repositorios como carpetas hermanas:

```text
carpeta_de_trabajo/
├── Python_HPV/
└── Julia_ControlOptimo/
```

Los datos y manifiestos históricos pueden contener rutas absolutas, huellas de
archivos y dependencias de resultados anteriores. Mantener estas carpetas juntas
no sustituye la comprobación de esas referencias cuando se cambia de equipo.
El primer ejemplo de este README utiliza las entradas centrales de Python y no
necesita clonar Julia.

Para identificar una ejecución, conservar su configuración y el commit de cada
repositorio que intervino. `pyproject.toml` declara intervalos de versiones;
por sí solo no fija exactamente todas las dependencias de un experimento.
Las copias de auditoría y temporales excluidas por `.gitignore` no forman parte
de la descarga desde GitHub.

La [guía de sincronización](SINCRONIZACION.txt) explica cómo guardar cambios
locales y sincronizarlos con GitHub.
