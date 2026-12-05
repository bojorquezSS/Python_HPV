# Progresión: migración fiel de la carpeta 9

## Fuente y alcance

Fuente principal: Matlab/9 - Parametrización Revisada/main_BD_ParamRev2016_2040.m.
Se reutilizan el snapshot íntegro, las bases de referencia y el manifest SHA-256
de tests/fixtures/demography. La suite detecta cambios en los originales actuales
cuando están accesibles. No se ejecutó MATLAB ni se regeneraron sus resultados.

Sólo se implementa progresión histórica 2016–2023 y condiciones iniciales de 2016.
Las tasas proyectadas 2024–2040 permanecen fuera de esta entrega. No se crean
waning.py ni projections.py. Los módulos demography.py y transmission.py no cambian.

## Separación de responsabilidades

| Datos o cálculo MATLAB | API Python | Unidades/eje |
|---|---|---|
| SICAM.Pob_F, casos_HPV_f | original_observations(), reutiliza datos de transmission | Personas/casos, 2016–2023 |
| SICAM.casos_LSIL, casos_HSIL | original_observations() | Casos nuevos, 2016–2023 |
| SICAM.casos_CC | original_observations() | Casos nuevos observados, 2017–2023 |
| SICAM.tasa_CC_2016 | observed.tasa_CC_2016 | Incidencia conocida: 6.08/100 000/año |
| SICAM.casos_CC_2016 y completo | result.reconstructed | Conteo reconstruido y serie combinada |
| prog.PL, prog.PH, prog.PrC | result.pf["PL"/"PH"/"PrC"] | Ocho cocientes, interpretados como año⁻¹ |
| pf.rL, pf.rH | result.pf | Regresión año⁻¹, R451 |
| tasa.CC | result.tasa["CC"] | Casos/100 000/año, sin redondeo adicional |
| CI de 2016 | calculate_initial_conditions() | Fracciones poblacionales, separadas de tasas |
| Compartimento, CI, CI_100mil | initial.Compartimento / CI / CI_100mil | Orden y presentación originales |
| A2_2022_pf.PrC | extract_a2_2022(result) | PrC de 2022; único campo de progresión exportado |

Los datos de HPV/población compartidos proceden de la misma fuente que transmission.
Se devuelven copias independientes; los cálculos no leen archivos ni alteran entradas.

## Fórmulas originales conservadas

~~~text
PL = casos_LSIL / casos_HPV_f
PH = casos_HSIL / casos_LSIL
casos_CC_2016 = round(6.08 * Pob_F[2016] / 100000)
casos_CC_completo = [casos_CC_2016; casos_CC_2017_2023]
tasa.CC = casos_CC_completo / Pob_F * 100000
PrC = casos_CC_completo / casos_HSIL
rL = 0.32
rH = 0.22
~~~

El redondeo reproduce MATLAB: al más próximo y empates alejándose de cero.
No se redondean ni recortan los cocientes PL/PH/PrC.

## Condiciones iniciales originales

Se mantienen las operaciones y el orden de las restas:

~~~text
CI_L = 0.119 * 0.05280
CI_H = 0.312 * 0.00230
CI_C = (0.530 * 60) / 100000
CI_Sf = N0F - CI_Vf - CI_If - CI_L - CI_H - CI_C
CI_Sm = N0M - CI_Vm - CI_Im
~~~

- CI_L: HPV16 en LSIL, 11.9 % (IC 95 % 10.2–13.7), R521;
  LSIL general 5.28 %, R522.
- CI_H: HPV16 en HSIL, 31.2 % (IC 95 % 25.7–37.2), R521;
  HSIL general 0.23 %, R522.
- CI_C: HPV16 en CC, 53 % (IC 95 % 51–55), R521;
  prevalencia general 60/100 000, R520.
- N0F/N0M y CI_Vf/CI_Vm se reciben de demography sin modificarlos.
- CI_If/CI_Im se reciben de transmission: 0.024 (R521) y 0.05 (R523 - Mundial).
- Vacunación inicial femenina: cohorte de 15 años por cobertura de 83 %,
  R521; masculina cero, según demography.
- Se preservan los assert de suma por sexo con tolerancia estricta < 1e-6.
- Orden: Sf, Vf, If, L, H, C, Sm, Vm, Im.
- CI_100mil = round(CI * 100000, 2). Las CI de cálculo quedan sin redondear.

La tabla inicial es la de la carpeta 9, no las CI diferentes del modelo Tr0.
Se conserva el texto completo del original, incluso su comentario aparentemente
incongruente «Prevalencia masculina: 5.0 %» bajo lesiones cervicales, en el snapshot.

## Discrepancias y límites conservados

1. Los cocientes de conteos son adimensionales; su uso como tasas anuales es una
   hipótesis explícita del original, no una calibración por tiempo-persona.
2. PL supera 1 en varios años y PrC lo supera en 2020. No se tratan como
   probabilidades ni se recortan a [0,1].
3. No hay conteo observado de cáncer para 2016: los 1 374 casos se reconstruyen.
   Su incidencia recalculada no es exactamente 6.08 debido al redondeo.
4. Las CI son prevalencias de HPV16; los casos notificados no acreditan en el
   script el mismo alcance por genotipo. No se aplica ajuste alguno.
5. Los denominadores SICAM no se reemplazan por los demográficos.
6. Se conserva el descenso de casos de 2020 sin suavizado ni imputación.
7. A2 recibe PrC (HSIL→CC), aunque Tr0 lo usa posteriormente desde infección.
   La discrepancia entre modelos se registra; no se modifica PrC ni se migra Tr0.
8. rL/rH se conservan con sus nombres MATLAB: LSIL→I y HSIL→LSIL.
9. Los .mat no guardan los intermediarios SICAM/tasa ni CI_100mil por separado.
   La comparación directa cubre las tasas, regresiones, nueve CI y PrC A2.
   Reconstrucción, incidencia y presentación se verifican por procedimientos
   independientes, y la reconstrucción se contrasta además con PrC de MATLAB.

No se implementa ninguna transformación de beta. Su diseño futuro y las
ecuaciones diagnósticas de main_A2.m están en tr0_beta_adjustment.md.

## Pruebas y uso

~~~powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
~~~

~~~python
from hpv.parameters.progression import (
    original_observations, calculate_progression,
    calculate_initial_conditions, extract_a2_2022,
)

observed = original_observations()
parameters = calculate_progression(observed)
initial = calculate_initial_conditions()
print(parameters.pf["PL"])                     # 2016–2023
print(parameters.reconstructed.casos_CC_2016)  # 1374, no observado
print(extract_a2_2022(parameters))             # Sólo PrC
print(initial.Compartimento, initial.CI)
~~~

Para el ejemplo, instalar el paquete o añadir src a PYTHONPATH.
Tolerancias de parámetros: rtol=1e-13, atol=1e-15. Conteos: comparación exacta.
La validación numérica no valida hipótesis epidemiológicas.
