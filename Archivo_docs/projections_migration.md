> Actualización: la API Python utiliza incidence_f e incidence_m. Los nombres beta_f y beta_m de las fórmulas y bases MATLAB se conservan como correspondencia histórica. No cambian valores ni operaciones. En los ejemplos anteriores de la API, sustituir esas claves por incidence_f e incidence_m.

# Proyecciones: reproducción numérica de la carpeta 9

## Fuente y alcance

Fuente: Matlab/9 - Parametrización Revisada/main_BD_ParamRev2016_2040.m,
bloque PROYECCIÓN 2024-2040 y concatenación de series completas.
Se utiliza el snapshot íntegro y las bases de tests/fixtures/demography,
con sus hashes, sin regenerar MATLAB. El manifiesto de auditoría adicional
tests/fixtures/projections/manifest.json registra los módulos anteriores.
No se modifica ninguno de ellos ni se integran modelos EDO.

## Separación de datos, configuración y resultados

- Las observaciones originales permanecen en transmission y progression.
- historical_parameters() recoge los parámetros históricos calculados de
  2016–2023: beta_f, beta_m, PL, PH y PrC. No son conteos crudos observados.
- original_logistic_parameters(history) devuelve baseline, K, r, t0 y factor
  de saturación para cada serie, separados de sus valores proyectados.
- logistic_projection(years, parameters) implementa la ecuación literal.
- calculate_projections() devuelve historical, parameters, projected,
  years y los campos pf/pm concatenados, con nombres MATLAB.
- historical contiene ocho años; projected, 17 años; pf/pm, 25 años.
- Todos los arrays históricos son copias: no se escriben en los módulos previos.
- No hay lectura de .mat ni escritura de archivos durante el cálculo.

## Fórmula y parámetros originales

~~~text
y0 = histórico[2023]
K = factor * max(histórico 2016–2023)
y(año) = y0 + (K-y0)/(1+exp(-r*(año-t0)))
~~~

| Serie | Factor sobre máximo histórico | r [año^-1] | t0 [año calendario] |
|---|---:|---:|---:|
| beta_f | 1.5 | 0.35 | 2028 |
| beta_m | 1.5 | 0.35 | 2028 |
| PL | 1.2 | 0.20 | 2028 |
| PH | 1.2 | 0.20 | 2028 |
| PrC | 1.2 | 0.15 | 2028 |

K y y0 conservan la interpretación año^-1 de cada parámetro del original.
r tiene unidades año^-1 y multiplica diferencias de años calendario.
K de proyección es un límite de saturación, no el K de decaimiento de anticuerpos.

Supuestos conservados del código:
- Transmisión puede aproximarse hasta 1.5 veces el máximo histórico.
- Progresiones hasta 1.2 veces su máximo histórico.
- La transmisión tiene transición más rápida; las progresiones, más gradual.
- t0=2028 es un valor de prueba del original, no un parámetro ajustado aquí.
- La pregunta del original sobre relación entre K y casos no reportados se
  conserva como duda; no se introduce corrección por subregistro.

## Concatenación y transición 2023–2024

~~~text
pf.beta_f = [beta.f histórico; proyec.beta_f]
pm.beta_m = [beta.m histórico; proyec.beta_m]
pf.PL = [prog.PL histórico; proyec.PL]
pf.PH = [prog.PH histórico; proyec.PH]
pf.PrC = [prog.PrC histórico; proyec.PrC]
~~~

Se preservan exactamente los primeros ocho valores. La representación Python
es un array 1-D de 25 elementos, con los años 2016–2040.

y0 es un término base, no una condición impuesta en 2023 ni 2024 a la logística.
La componente logística ya es positiva en 2024 y las cinco series presentan
un salto frente a 2023. No se resta el valor logístico inicial, no se reescala,
no se añade un punto puente y no se aplica suavizado.
En 2028 la proyección alcanza (y0+K)/2; no necesariamente K/2.

## Discrepancias documentadas, sin corregir

1. El salto 2023–2024 es parte de la fórmula original. Se conserva y cuantifica.
2. No hay ajuste estadístico ni intervalos de incertidumbre de K/r/t0 en el
   bloque original. No se presentan las proyecciones como observaciones.
3. Las progresiones son cocientes efectivos que pueden superar 1. No se recortan
   a probabilidades ni se alteran al proyectarlas.
4. Se conservan todos los máximos históricos, incluidos los que ocurren en 2016
   o durante la pandemia. No se excluyen datos para definir K.
5. No se sustituye beta por el ajuste diagnóstico Tr0 documentado previamente.
6. No se redondean las series de simulación. La tabla MATLAB con round(...,2)
   está comentada: se conserva como fuente, no se introduce en los cálculos.
7. Pequeñas diferencias de coma flotante con MATLAB/Decimal se evalúan con
   tolerancias explícitas; no se sustituyen resultados por valores de referencia.

## Referencias independientes y pruebas

Se comparan los 125 valores de cinco series completas con BD_Rev_2016a2040.mat.
Los 85 valores futuros también se comparan con Decimal de 80 dígitos,
utilizando constantes leídas de la fuente y los históricos de la base MATLAB.
Esa referencia no llama a logistic_projection ni a calculate_projections.
Los 40 históricos se comparan exactamente, incluidos los de módulos previos.

Las pruebas cubren todos los parámetros, años, concatenación, transición,
punto medio, ausencia de mutación, acceso a archivos bloqueado y recálculo
desde entradas modificadas. Tolerancias: rtol=1e-13, atol=1e-15.
No se ejecutó MATLAB para generar referencias nuevas.

## Uso

~~~powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
~~~

Con el paquete instalado o src en PYTHONPATH:

~~~python
from hpv.parameters.projections import calculate_projections

result = calculate_projections()
print(result.historical.years)            # 2016–2023
print(result.parameters["beta_f"])        # y0, K, r, t0, factor
print(result.projected.values["beta_f"])  # 17 valores, 2024–2040
print(result.years, result.pf["beta_f"])   # 25 valores, 2016–2040
~~~

La configuración explícita opcional permite comprobar dependencias de cálculo;
el resultado original usa siempre original_logistic_parameters().
No hay integración ni simulación de los modelos de transmisión.
