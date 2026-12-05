# Base centralizada en memoria

## Estructura definitiva

- src/hpv/data/schema.py: InputDataset, Metadata y YearParameters.
- inputs.py: original_dataset(), entradas independientes tomadas de los módulos.
- provenance.py: catálogo de metadatos y discrepancias originales preservadas.
- calculated.py: CalculatedDataset y at_year().
- recalculate.py: recálculo completo, sin caché, archivos de resultados ni MATLAB.
- model_parameters.py: contenedor reservado; no implementa calibraciones.
- __init__.py: interfaz pública.
- tests/test_centralized_data.py: equivalencia, escenarios, metadatos y extracción.
- tests/fixtures/centralized/module_changes.json: hashes antes/después de ampliar
  las interfaces existentes. No reemplaza las referencias MATLAB originales.

Los cinco módulos de parameters/ siguen siendo los responsables de las ecuaciones.
Sus argumentos opcionales permiten variar constantes y configuraciones; los valores
predeterminados y el orden de operaciones permanecen. inputs.py toma esos valores
desde las firmas de las funciones, evitando una segunda tabla de constantes.
Las funciones logísticas existentes siguen calculando baseline y K desde cada
histórico actual; la base no guarda una copia fija de estos resultados.

## Separación de entradas

InputDataset.original_data contiene:
- demography: series de población y defunciones originales. Incluye proyecciones
  suministradas por MATLAB; no se presentan todos los años como observados.
- sicam: poblaciones y casos HPV. Única entrada compartida con progresión.
- lesions: LSIL, HSIL y CC observado; CC de 2016 permanece fuera.
- antibodies: GTM, ICL e ICH originales.
- fit_titers: datos del ajuste, separados de la tabla de mediciones.

InputDataset.constants contiene constantes bibliográficas y supuestos:
demografía/GLOBOCAN, cobertura y ancho de cohorte, recuperación, estimación
masculina, prevalencias iniciales, regresiones, incidencia de reconstrucción,
K históricas y umbrales absolutos originales.

InputDataset.configurations contiene ejes temporales, tiempos de medición/ajuste,
umbrales relativos, variantes low/high, tiempos de curvas, factores y velocidades
logísticas y puntos medios. La estructura temporal epidemiológica sigue siendo
2016–2040, 2016–2023 y 2017–2023 según cada entrada. Los módulos validan esos
ejes; esta etapa no permite extender automáticamente el horizonte.

original_dataset() crea copias nuevas cada vez, sin leer .mat ni otros archivos.
Modificar una instancia nunca cambia las entradas predeterminadas de los módulos
ni las referencias de prueba.

## Metadatos y unidades

metadata usa rutas como:
- original_data.sicam.casos_HPV_f
- original_data.antibodies.GTM.A16
- constants.legacy_K_monthly.A16
- configurations.waning.alpha

Cada entrada incluye nombre/expresión MATLAB, archivo fuente, unidades, años
cuando constan, clasificación, notas y referencias indicadas en el código.
Las mediciones y los datos del ajuste incluyen sus tiempos relativos en meses,
no años calendario inventados. Las referencias R# se conservan como identificadores;
no se han validado las fuentes bibliográficas. Un año no identificado se deja vacío.

Las unidades son etiquetas de trazabilidad, no un sistema de conversión automática:
- Conteos poblacionales: persons; defunciones: deaths/year; casos: cases/year.
- Cantidades normalizadas y prevalencias: adimensionales.
- Incidencias normalizadas, mortalidad y tasas: year^-1, siguiendo MATLAB.
- Tasas de presentación: cases/100000/year.
- PL, PH y PrC: cocientes de conteos usados como tasas anuales según el original.
- Anticuerpos y umbrales: EU/mL.
- K de anticuerpos: month^-1; t*: month o year; omega: month^-1 o year^-1.
- Parámetros logísticos: factor adimensional, velocidad year^-1, punto medio
  calendar_year; baseline y K logísticos llevan las unidades de su serie.

Las tasas anuales de omega se calculan multiplicando las mensuales por 12;
los tiempos anuales se obtienen dividiendo por 12, sin reinterpretarlos.
No se permite cambiar una etiqueta de unidad a otra sin conversión explícita.
Las series numéricas y sus metadatos no constituyen validación epidemiológica.

## Dependencias y recálculo

recalculate(inputs) hace una copia de las entradas actuales y recalcula todo:
1. Demografía a partir de poblaciones, defunciones y constantes actuales.
2. Incidencia a partir de SICAM; estimación masculina con los factores actuales.
3. Progresión con SICAM compartido y lesiones actuales; reconstrucción de CC.
4. Condiciones iniciales usando demografía, prevalencias y constantes actuales.
5. Ajuste de anticuerpos desde fit_titers y fit_times.
6. t*, omega, variantes y matrices desde el ajuste y los umbrales actuales.
7. Curvas históricas desde mediciones y K históricas; variante lineal aparte.
8. Históricos calculados y proyecciones desde configuración logística actual.

No hay actualización implícita al editar un array: debe llamarse recalculate()
para obtener un resultado nuevo. El resultado anterior permanece independiente.
CalculatedDataset.inputs conserva la copia exacta utilizada, incluyendo procedencia;
los tiempos de sus metadatos se sincronizan con los tiempos actuales.
Si se suministran datos de otra procedencia, el usuario debe actualizar su metadata
mediante dataclasses.replace; la procedencia no puede inferirse de los números.

Las mediciones y los datos del ajuste no se sincronizan automáticamente, pues
son ramas diferentes en MATLAB. Cambiar GTM modifica las curvas/umbrales medidos;
cambiar fit_titers modifica K ajustadas, t* y omega.
Las K históricas no se sustituyen por K ajustadas.

## Extracción por año

at_year(year) devuelve pf, pm y pV con parámetros generales del año solicitado:
series demográficas y series históricas/proyectadas, más constantes y omega.
Acepta enteros de 2016 a 2040; rechaza años fuera del rango, booleanos y decimales.
No estima estados epidemiológicos. Las condiciones iniciales sólo se adjuntan
por separado para 2016, en initial_conditions; nunca se presentan como CI de 2022.

Se mantienen los nombres generales N0F/N0M y d, en lugar de los alias específicos
A2 N0f/N0m y dC. La correspondencia numérica de los 22 campos A2 de 2022 se prueba.
incidence_f/incidence_m corresponden a beta_f/beta_m de la base MATLAB.
No hay beta de transmisión en los parámetros generales.

## Ejemplos

~~~python
from dataclasses import replace
from hpv.data import original_dataset, recalculate

inputs = original_dataset()
baseline = recalculate(inputs)
year2022 = baseline.at_year(2022)
print(year2022.pf["incidence_f"])
print(year2022.pm["incidence_m"])

scenario = original_dataset()
scenario.original_data["sicam"]["casos_HPV_f"] *= 2
updated = recalculate(scenario)
print(updated.at_year(2030).pf["incidence_f"])

scenario.constants["demography_assumptions"]["coverage"] = 0.70
updated = recalculate(scenario)
print(updated.initial_conditions.pf["CI_Vf"])

# Procedencia de datos de escenario: no se infiere automáticamente.
key = "original_data.sicam.casos_HPV_f"
scenario.metadata[key] = replace(
    scenario.metadata[key], source="Escenario hipotético: doble de casos"
)

print(updated.metadata["waning.omega_annual.A16"].units)  # year^-1
print(updated.fit.K_monthly["A16"])   # K ajustada
print(updated.inputs.constants["legacy_K_monthly"]["A16"])  # K histórica
~~~

Con el conjunto original, las incidencias de 2022 son
0.0005841459125157296 y 0.0008465516389037722.

## Discrepancias preservadas y límites

- K históricas distintas de las ocho K ajustadas.
- C16: 17861 en mediciones frente a 17891 en el ajuste; 61 frente a 60 meses.
- Referencias cruzadas de genotipo en dos celdas de matrices omega.
- Desplazamientos temporales originales y saltos logísticos 2023–2024.
- Variante lineal independiente: conserva su pico fijo en 7 meses del original.
- Vectores NumPy 1-D frente a filas/columnas MATLAB.
- Las unidades declaradas siguen el original; no implican revisión de su interpretación.

No se implementaron modelos epidemiológicos, calibración ni estimación de beta.
ModelParameters está vacío hasta implementar un modelo concreto.

## Verificación

Comando:
~~~powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -q
~~~

La base central se coteja con los 41 campos y 460 valores de la base MATLAB,
además de los 22 escalares A2 y todos los años de las cinco series proyectadas.
La suite conserva los contrastes de los ocho grupos de anticuerpos, sus variantes
y referencias independientes Decimal. Se prueban independencia, ausencia de lectura
de resultados, propagación de cambios, metadatos, unidades y años inválidos.

Error absoluto máximo conjunto de la configuración original: 1.1102230246251565e-16,
en omega anual. Las demás salidas de la comparación conjunta coinciden exactamente.
Los archivos MATLAB originales no se modificaron ni se ejecutaron.

Resultado final: 70 pruebas aprobadas, sin omisiones. El auxiliar r=3/t_peak
permanece implementado únicamente en waning.py; el coordinador no duplica fórmulas.
