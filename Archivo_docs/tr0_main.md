# Programa principal reproducible de Tr0

## Ejecución desde Visual Studio Code

Abra la terminal PowerShell en la raíz de Python_HPV.
Si aún no existe un entorno virtual, créelo una sola vez:
~~~powershell
py -m venv .venv
~~~

Active el entorno e instale el proyecto como paquete editable:
~~~powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[plotting,test]"
python -m hpv.models.tr0.main
~~~

La instalación editable resuelve la estructura src/. main.py no contiene
modificaciones de sys.path, PYTHONPATH ni rutas absolutas de importación.
Se verificó el comando como módulo desde la raíz y desde un directorio ajeno
al proyecto. No necesita MATLAB ni lee archivos .mat para generar resultados.

Si prefiere ejecutar sin activar el entorno:
~~~powershell
.\.venv\Scripts\python.exe -m hpv.models.tr0.main
~~~

Para consultar las opciones:
~~~powershell
python -m hpv.models.tr0.main --help
~~~

Matplotlib pertenece al extra plotting. El extra test incluye las dependencias
de las pruebas, entre ellas SciPy para leer las referencias MATLAB. El programa
principal sólo necesita NumPy para cálculo/exportación numérica; --no-figures
permite ejecutarlo sin Matplotlib.

## Configuración de referencia

Predeterminados:
- Datos originales, recalculados mediante hpv.data.
- Año de parametrización: 2022, constante durante la trayectoria.
- Escenario: 0, cobertura 0/0.
- Política beta: matlab_reproduction, usando incidencias normalizadas como beta
  para reproducir el principal MATLAB actual.
- Modo both: referencia determinista y una trayectoria estocástica.
- Sigma determinista: 0; sigma estocástica: valor original 0.0003.
- Paso: 0.1 años; intervalo transcurrido: [0,25]; 250 actualizaciones/251 muestras.
- Periodo para convertir cobertura a tasa: 1 año.
- Semilla efectiva NumPy: 123 si no se indican incrementos externos.
- Figuras: PNG, PDF y SVG, 160 dpi para las muestras rasterizadas.
- Carpeta predeterminada: results/Tr0/run_<fechaUTC>_<identificador único>.

El modo both combina las responsabilidades del principal con una referencia
determinista adicional. Las figuras principales usan la primera trayectoria
estocástica cuando existe, como la naturaleza del principal MATLAB; la figura
de incidencia utiliza la determinista si está disponible.

No se presupone identidad de la realización aleatoria con MATLAB, que no fija
una semilla activa en main_A2.m. Son las mismas fórmulas/configuración, con un
generador NumPy explícito y registrado. No se modificaron ecuaciones ni supuestos.

## Años disponibles y restricción explícita

La base general tiene años 2016–2040. El programa consulta at_year(year), pero
el constructor de parámetros y la convención inicial de Tr0 están validados
únicamente para 2022. Por ello --year 2023, aunque sea válido en la base general,
se rechaza con un mensaje explícito. Un año fuera de la base también se rechaza.

No se reutilizan silenciosamente valores 2022 bajo otra etiqueta, ni se construye
un nuevo adaptador anual en main.py. Otro año requerirá una correspondencia
autorizada y validada en una etapa posterior.

Los 25 años simulados son tiempo transcurrido; no se solicitan parámetros
anuales hasta 2047 ni se extrapola la base centralizada más allá de 2040.

## Ejemplos de configuración

Referencia reproducible en una carpeta nueva:
~~~powershell
python -m hpv.models.tr0.main --seed 123 --output-dir results/Tr0/referencia
~~~

Caso determinista con beta calculada Tr0 y escenario 4 (48/20):
~~~powershell
python -m hpv.models.tr0.main --mode deterministic --scenario 4 --beta-mode tr0_calculated --output-dir results/Tr0/beta_case4
~~~

Análisis de 100 trayectorias, con la sigma 0.1 utilizada en el script de análisis:
~~~powershell
python -m hpv.models.tr0.main --mode both --trajectories 100 --sigma 0.1 --seed 123 --scenario 0 --output-dir results/Tr0/ensemble
~~~

sigma=0.1 es una selección explícita de ese ejemplo; no sustituye al 0.0003
predeterminado del principal. Con una sola trayectoria no se calculan percentiles;
con dos o más se usa el diagnóstico de ensemble ya implementado.
Con --mode stochastic no se ejecuta automáticamente una referencia determinista:
se exportan estadísticas numéricas si N>=2, pero no la figura que exige esa referencia.

Sólo resultados numéricos:
~~~powershell
python -m hpv.models.tr0.main --no-figures --output-dir results/Tr0/numeros
~~~

Exportación gráfica configurable:
~~~powershell
python -m hpv.models.tr0.main --formats png svg --dpi 300 --output-dir results/Tr0/png_svg
~~~

Los siete escenarios se seleccionan con --scenario 0 a 6. --target-years permite
seleccionar el periodo de conversión de cobertura; su fórmula sigue en utils.
--step y --duration se delegan al integrador existente; la duración debe ser un
múltiplo positivo del paso. Todos los cambios de configuración quedan registrados.

## Reproducción mediante incrementos brownianos

Siempre se exportan los dW realmente usados en brownian_increments.npz:
- deterministic: vector de incrementos de la llamada determinista o vacío.
- stochastic: matriz (trayectorias,pasos), o vacía si no hay llamadas estocásticas.

Los incrementos ya incluyen sqrt(step). Nunca se escalan otra vez.
El generador consume primero la llamada determinista en el modo both, como el
orden del script de análisis. El modo stochastic empieza directamente con sus
trayectorias; la misma semilla en modos diferentes no promete los mismos caminos.

Para repetir una ejecución de una trayectoria, manteniendo parámetros y opciones:
~~~powershell
python -m hpv.models.tr0.main --brownian-increments results/Tr0/referencia/brownian_increments.npz --output-dir results/Tr0/reproduccion
~~~

Para repetir un ensemble hay que conservar también --trajectories, --sigma,
escenario, política beta, paso y duración de la ejecución original.
--seed y --brownian-increments son mutuamente excluyentes.
La semilla no se utiliza cuando se suministran incrementos externos.

También se acepta .npy:
- modo deterministic: vector de pasos;
- modo stochastic: vector para una trayectoria o matriz (trayectorias,pasos);
- modo both: matriz/vector estocástico; la referencia determinista recibe ceros
  explícitos, pues sigma=0, y esto queda visible en la exportación.
Para repetir exactamente los dW de AMBAS llamadas se recomienda el archivo .npz
exportado. La forma/longitud se verifica y los archivos se abren sin pickle.

La igualdad exacta de trayectorias, incrementos y estadísticas al repetir el
archivo exportado está comprobada por pruebas de integración.
Se registran semilla efectiva, generador, estados RNG inicial/final, orden de
llamadas y SHA-256 del archivo externo cuando corresponde.

## Salidas y protección frente a sobrescrituras

Cada ejecución reserva un directorio NUEVO con mkdir(exist_ok=False).
Una ruta indicada por --output-dir debe no existir, aunque esté vacía.
No hay opción --force y no se elimina ni sobrescribe un resultado anterior.

~~~text
run_.../
├── configuration.json
├── summary.json
├── manifest.json
├── brownian_increments.npz
├── trajectories.npz
├── deterministic/
│   ├── trajectory.csv
│   ├── parameters.json
│   ├── diagnostics.json
│   ├── cancer_incidence.csv
│   └── annual_cancer_cases.csv
├── stochastic/
│   ├── path_0001/...
│   └── path_0002/...
├── ensemble_statistics.json       # Sólo con N>=2
├── ensemble_statistics.csv        # Sólo con N>=2
└── figures/                       # Ausente con --no-figures
~~~

Cada rol exporta sus parámetros efectivos; no se confunde sigma=0 de la
referencia con sigma estocástica. configuration.json incluye año, escenario,
coberturas/tasas, política beta, condiciones iniciales, normalización, sigma,
paso, intervalo efectivo, semilla/incrementos y parámetros generales seleccionados.

CSV de trayectoria: niveles normalizados de los nueve compartimentos, Nf y Nm.
CSV de incidencia: flujo normalizado/año y por 100000 mujeres iniciales/año.
CSV anual: casos integrados por 100000 mujeres iniciales en [j,j+1].
NPZ: arrays float completos, para evitar depender de conversiones de texto.

Los diagnósticos conservan los nombres/fórmulas originales, incluidos R0 con dM
y el indicador integral((dc-dF)*If). No se aplica una corrección epidemiológica.

manifest.json se escribe al final con status=complete, versiones del entorno,
hashes de todos los archivos exportados y del código Python ejecutado.
Una falla intermedia deja un directorio incompleto, sin manifiesto de éxito y
con FAILED.json cuando es posible. No se borra ese directorio automáticamente:
revíselo y utilice una ruta nueva al reintentar.

El contenido numérico es reproducible; las fechas, identificadores de carpeta y
metadatos de renderización PDF pueden variar. Los JSON no finitos se representan
con cadenas NaN/Infinity y los complejos con real/imag, de forma explícita.

## Responsabilidades del coordinador

- run(config): base original → recálculo general → constructor Tr0 → integrador
  → diagnósticos/estadísticas existentes. No exporta ni crea figuras.
- make_figures(run): delega en plotting.py sobre resultados ya calculados.
- export_run(run,output_dir): serialización, reserva de directorio y utilidades
  compartidas de exportación de figuras.
- main(argv): argumentos, coordinación y resumen de terminal.

No se duplicaron fórmulas de cobertura, beta, ecuaciones, integrales ni percentiles.
Las importaciones no simulan, escriben o importan Matplotlib. No se modificaron
los módulos validados ni pyproject.toml; sólo se instaló el proyecto editable en
el entorno virtual para ejecutar el paquete.

## Muestra integral generada

Para generar una nueva muestra desde la raíz, sin sobrescribir la conservada:
~~~powershell
python -m hpv.models.tr0.main --trajectories 3 --seed 123 --output-dir results/Tr0/muestra_principal_nueva
~~~

Año 2022, escenario 0, política matlab_reproduction, modo both, sigma estocástica
0.0003, paso 0.1 y duración 25. La muestra contiene resultados numéricos para una
referencia determinista y tres trayectorias estocásticas, más las figuras en los
tres formatos.

Consultar:
- results/Tr0/muestra_principal/configuration.json: configuración completa.
- results/Tr0/muestra_principal/summary.json: resultados principales de cada trayectoria.
- results/Tr0/muestra_principal/manifest.json: estado completo, versiones y hashes.
- results/Tr0/muestra_principal/figures/reference_both_populations.png.
- results/Tr0/muestra_principal/figures/stochastic_analysis.png.

No es una reproducción de los números aleatorios del .mat MATLAB. Sí utiliza la
configuración epidemiológica original y permite repetir la realización NumPy
con los incrementos archivados.

## Validación

148 pruebas aprobadas, sin omisiones: las 137 anteriores y 11 nuevas.
Comando:
~~~powershell
python -B -m unittest discover -s tests -q
~~~

Pruebas de extremo a extremo:
- llamada instalada python -m hpv.models.tr0.main sin argumentos desde otro
  directorio, sin PYTHONPATH ni modificación de sys.path;
- salida numérica y PNG/PDF/SVG, incluidos ensemble e incidencia;
- igualdad con las funciones existentes, semilla y orden de llamadas;
- igualdad bit a bit al repetir el archivo de incrementos;
- siete escenarios, ambas políticas y propagación de configuración;
- restricciones de año y formas incorrectas de incrementos;
- unidades, dimensiones, hashes y ausencia de sobrescritura;
- identificación de exportaciones incompletas;
- importación y cálculo sin Matplotlib ni efectos sobre el RNG global;
- integridad de los originales MATLAB y de todos los módulos anteriores.

Se mantiene la limitación previa: sin una exportación MATLAB de dW y del ensemble
correspondiente, no hay equivalencia estocástica directa con su realización guardada.
Este programa no inicia revisiones matemáticas ni migra otro modelo.
