> Actualización: la API Python utiliza incidence_f e incidence_m. Los nombres beta_f y beta_m de las fórmulas y bases MATLAB se conservan como correspondencia histórica. No cambian valores ni operaciones. En los ejemplos anteriores de la API, sustituir esas claves por incidence_f e incidence_m.

# Transmisión: primera entrega

## Alcance

Únicamente transmisión histórica 2016–2023, recuperación, prevalencias iniciales
de infección y eficacia vacunal originales. No se implementan progresión,
waning, modelos EDO ni proyección logística.
Las betas tienen ocho elementos. Los 17 valores proyectados 2024–2040 de la
base MATLAB no se copian, calculan ni presentan como observaciones.

Fuente: 9 - Parametrización Revisada/main_BD_ParamRev2016_2040.m.
Referencias y comentarios íntegros: snapshot en tests/fixtures/demography.
Se reutilizan su manifest SHA-256 y sus bases .mat, sin regenerarlas.

## Separación de datos

| Componente | API | Contenido |
|---|---|---|
| Observaciones | original_observations() | Poblaciones SICAM y casos femeninos, 2016–2023 |
| Estimaciones masculinas | result.estimated | factor_HPV_m y casos_HPV_m |
| Parámetros históricos | result.pf / pm | Betas, recuperación y prevalencias iniciales |
| Incidencia de presentación | result.tasa | Casos/100 000/año, sin redondear |
| Vacuna | result.pV | eV = 0.93, adimensional |
| Proyecciones | Fuera de esta entrega | Pendientes de projections.py |

## Operaciones originales

1. tasa.HPV_f = casos_HPV_f / Pob_F * 100000.
2. factor_HPV_m = mean([1.2, 1.5]).
3. casos_HPV_m = casos_HPV_f * factor_HPV_m.
4. tasa.HPV_m = casos_HPV_m / Pob_M * 100000.
5. beta.f = tasa.HPV_f / 100000; beta.m = tasa.HPV_m / 100000.

Se conserva el orden multiplicar/dividir por la escala, sin simplificarlo.
No se ajusta beta por susceptibles, prevalencia, genotipo o subregistro.
Se conserva el supuesto: los casos reportados representan los casos
considerados existentes para estimar parámetros.

Recuperación [año⁻¹]: gammaf=0.72; gammam=1.36; gammamR=1.63; gammamL=1.17.
Prevalencias iniciales: CI_If=0.024 y CI_Im=0.05.
El cálculo no crea los demás compartimentos ni una condición inicial completa.

## Referencias conservadas

- Casos femeninos: 2016, R344 y 341; 2017–2023, R442.
- CI_If: HPV16, 2.4 %, IC 95 % 2.1–2.8, R521.
- CI_Im: 5.0 %, IC 95 % 4.0–7.0, R523 - Mundial.
- eV: 2vHPV, eficacia 0.93; no se añade referencia ausente.
- No se reconstruyen fichas bibliográficas que el código no aporta.

## Discrepancias conceptuales conservadas

- Beta procede de incidencia poblacional; no se cambia su interpretación para
  conectarla a una fuerza de infección. La calibración pertenece a otra etapa.
- Los casos masculinos son estimados, no observaciones independientes.
- Las poblaciones SICAM difieren de las demográficas. Se mantienen los
  denominadores originales de cada cálculo.
- Las condiciones iniciales se acotan a HPV16; el alcance por genotipo de los
  casos notificados no queda acreditado por el código. No se corrige.
- Se preserva el descenso de casos de 2020, sin suavizado ni imputación.
- El original no exporta los intermediarios SICAM/tasa a BD_Rev_2016a2040.mat.
  Por tanto, la comparación directa con .mat cubre betas y constantes; los
  intermediarios se verifican con aritmética racional independiente.
- El salto de la proyección 2023–2024 se registró anteriormente. No se evalúa ni
  modifica aquí porque no se ha implementado la proyección.

## Pruebas

~~~powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
~~~

Se comparan los 16 valores históricos de beta y siete constantes con los .mat.
A2 aporta seis comparaciones adicionales. Se verifican los 24 conteos de entrada
contra la fuente y todos los intermediarios; se prueba que cambiar los conteos
recalcula las salidas con acceso a archivos bloqueado.

Las tasas usan rtol=1e-13, atol=1e-15. Los conteos se comparan exactamente.
La integridad de las referencias se comprueba en la suite demográfica compartida,
incluida la correspondencia con los originales actuales cuando están disponibles.

## Uso

Con src en PYTHONPATH o el paquete instalado:

~~~python
from hpv.parameters.transmission import calculate_transmission

result = calculate_transmission()
print(result.years)                      # Sólo 2016–2023
print(result.pf["beta_f"])               # Ocho estimaciones, año^-1
print(result.estimated.casos_HPV_m)      # Casos estimados, no observados
~~~
