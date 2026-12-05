# Tr4 — Etapa 2A: diagnóstico de estimabilidad de CI de 2016

Fecha: 5 de noviembre de 2026. Diagnóstico local condicionado; no se ejecutó optimización de CI ni de betas. Referencia metodológica: [auditoría de Etapa 2](tr4_least_squares_stage2_methodological_audit.md).

## Configuración y procedencia

Tr4 completo: `(Sf,Vf,If,L,H,Cf,Sm,Im)`. Se integra `t=0..8` (2016 hasta inicio de 2024), mediante `solve_ivp(method='LSODA')`, con `demography_mode='constant_population_differentiated'` explícito. Ocho estados epidemiológicos y cinco acumuladores auxiliares reiniciados anualmente. `rtol=1e-9`, `atol=1e-12`, paso máximo 0.05 años. No se recortan ni renormalizan estados.

Los constructores centrales originales cargan una sola vez demografía, transmisión, progresión y CI en memoria; se omite `recalculate`, que incluye ajuste de anticuerpos. Esto materializa las mismas tasas históricas existentes, sin reestimarlas, alterar sus fórmulas ni reconstruirlas dinámicamente desde candidatos. Las series PL/PH/PrC quedan copiadas y fijas en toda la ejecución. Se preservan recuperación, regresiones, egresos y eficacia. No se accede al backend retrospectivo.

Las tasas A_f/A_m originales se guardan como referencia; la política diferenciada calcula los ingresos efectivos dentro de las ecuaciones: `Af_eff=df*(Nf-Cf)+d*Cf`, `Am_eff=dm*Nm`.

## CI provisionales

| CI | Valor |
|---|---|
| Vf0 | 0.0277755957422 |
| If0 | 0.024 |
| L0 | 0.0062832 |
| H0 | 0.0007176 |
| Cf0 | 0.000318 |
| Im0 | 0.05 |

`Sf0=0.940905604258`, `Sm0=0.95`, obtenidos exclusivamente por balance. Las seis CI son finitas, no negativas, y ambas poblaciones iniciales suman 1. Son referencias bibliográficas y aproximaciones transportadas a 2016; no seis mediciones mexicanas independientes validadas.

## Betas condicionantes

| Etiqueta | beta_f | beta_m |
|---|---|---|
| anchor2016 | 0.0256361223688 | 0.0601442096311 |
| half_anchor | 0.0128180611844 | 0.0300721048155 |
| double_anchor | 0.0512722447377 | 0.120288419262 |
| unit_exploratory | 1 | 1 |

`anchor2016` se obtiene una sola vez con incidencias de 2016 y las CI centrales: `beta_f=inc_f/((Sf0+(1-eV)*Vf0)*Im0)`, `beta_m=inc_m/(Sm0*(If0+L0+H0))`. No es una calibración de trayectoria ni evidencia independiente. Su componente masculino hereda el factor 1.35. `half_anchor`, `double_anchor` y `(1,1)` son perturbaciones numéricas exploratorias, no intervalos epidemiológicos. La última pareja explora un régimen de transmisión mucho mayor y no deriva de las betas retrospectivas. Cada pareja permanece constante al perturbar CI.

## Vacunación y cierre de 2023

| Año | Cobertura femenina | k_f (año⁻¹) |
|---|---|---|
| 2016 | 0.9836 | 4.11047394 |
| 2017 | 0.9921 | 4.84089252 |
| 2018 | 0.9884 | 4.45675018 |
| 2019 | 0.9700 | 3.5065579 |
| 2020 | 0.1122 | 0.119008787 |
| 2021 | 0.0045 | 0.00451015548 |
| 2022 | 0.4801 | 0.654118794 |
| 2023 | 0.5775 | 0.861565832 |

Se conserva `eV=0.93` y `k_f=-log(1-c)` del calendario histórico. Se fija k_f al año del segmento, incluido su extremo derecho durante la evaluación del integrador; al reiniciar el siguiente segmento se selecciona la cobertura nueva. Esto representa `[y,y+1)` sin que evaluaciones numéricas en el extremo introduzcan exposición al siguiente calendario. Los parámetros no vacunales interpolan linealmente hasta t=7 y después se evalúan en t=7 durante todo `[7,8]`. La serie local contiene únicamente 2016–2023. Una prueba añade un nodo 2024 con valor 9999 y verifica igualdad exacta de las incidencias. Los defaults globales permanecen intactos.

## Modelo de observación y datos disponibles

Se integran simultáneamente `q_f=beta_f*(Im/Nm)*(Sf+(1-eV)*Vf)`, `q_m=beta_m*((If+L+H)/Nf)*Sm`, `q_L=PL*If`, `q_H=PH*L`, `q_C=PrC*H`. La infección residual de vacunadas está incluida y probada. Son eventos acumulados anuales, distintos de stocks y de derivadas netas.

Las integrales normalizadas se comparan descriptivamente con `casos/denominador_SICAM_anual`; multiplicar por 100000 produce incidencias por 100000, y por el denominador anual produce casos equivalentes del modelo. N=1 no implica una población absoluta constante igual al denominador SICAM. No se utiliza CONAPO para convertir los eventos.

| Año | HPV f registrado | HPV m derivado | LSIL registrado | HSIL registrado | CC | Pob F | Pob M |
|---|---|---|---|---|---|---|---|
| 2016 | 27319.0 | 36880.65 | 10798.0 | 4317.0 | 1374.0 | 22604760 | 20821319 |
| 2017 | 22360.0 | 30186.000000000004 | 35321.0 | 4052.0 | 2544.0 | 22906326 | 21118686 |
| 2018 | 18316.0 | 24726.600000000002 | 32592.0 | 3865.0 | 3043.0 | 23203138 | 21439364 |
| 2019 | 22393.0 | 30230.550000000003 | 34019.0 | 4609.0 | 3203.0 | 23485575 | 21772805 |
| 2020 | 6686.0 | 9026.1 | 15929.0 | 2231.0 | 2246.0 | 23738279 | 22027835 |
| 2021 | 10349.0 | 13971.150000000001 | 26044.0 | 3745.0 | 2950.0 | 23957350 | 22239878 |
| 2022 | 14118.0 | 19059.300000000003 | 32140.0 | 5015.0 | 3979.0 | 24168619 | 22514043 |
| 2023 | 15900.0 | 21465.0 | 33705.0 | 5325.0 | 4133.0 | 24380849 | 22773100 |

CC 2016 es reconstruido, los otros CC están registrados. Análisis principal: 31 celdas femeninas registradas; contraste: 32 al añadir CC 2016. No se presume independencia estadística entre registros. HPV masculino es 1.35 veces los conteos femeninos, dividido por su propio denominador. Solo se examina como restricción separada `(casos_m_sim-1.35*casos_f_sim)/casos_m_derivado`, sin agregar filas al rango femenino.

## Escenarios Vf0 y Cf0

| Escenario | Factor Vf0 | Factor Cf0 |
|---|---|---|
| central | 1.0 | 1.0 |
| Vf_half | 0.5 | 1.0 |
| Vf_double | 2.0 | 1.0 |
| Cf_half | 1.0 | 0.5 |
| Cf_double | 1.0 | 2.0 |
| both_half | 0.5 | 0.5 |
| both_double | 2.0 | 2.0 |

Factores 0.5 y 2, individualmente y conjuntamente, exploran incertidumbre amplia de referencias aproximadas. Son perturbaciones numéricas, no intervalos de confianza ni límites respaldados epidemiológicamente. Se mantienen If0/L0/H0/Im0 y se recalcula Sf0 por balance. Todos los candidatos son admisibles. `scenario_contrasts.csv` conserva diferencias absolutas y relativas respecto al escenario central de cada pareja.

## Sensibilidades y escalas

Diferencias centrales con `h_j=0.001*CI_j`; contraste con 0.0005 y 0.002 en las cuatro parejas centrales. Para cada perturbación se recalculan susceptibles y se integra hasta t=8. Se guarda `J=d(incidencia anual)/dCI` (sensibilidad absoluta), `J*CI/incidencia_simulada` (elasticidad relativa), y `B=J*CI/incidencia_observada` (cambio relativo a la escala del objetivo para perturbación relativa unitaria de CI). Estas escalas son descriptivas y no pesos de precisión ni una función objetivo.

Normas de columnas de B sobre las 31 celdas registradas:

| Betas | Vf0 | If0 | L0 | H0 | Cf0 | Im0 |
|---|---|---|---|---|---|---|
| anchor2016 | 0.0093496 | 30.842 | 11.336 | 1.6544 | 0.00012683 | 0.40307 |
| half_anchor | 0.0046575 | 30.842 | 11.336 | 1.6544 | 6.3062e-05 | 0.20159 |
| double_anchor | 0.018842 | 30.85 | 11.339 | 1.6545 | 0.00025655 | 0.80584 |
| unit_exploratory | 0.44318 | 33.961 | 12.356 | 1.6888 | 0.0065154 | 16.688 |

`response_by_indicator.csv` identifica para cada CI, escenario y pareja el indicador y año con mayor respuesta. `sensitivities.csv` conserva todas las derivadas, incluso respuestas pequeñas, sin umbral de ocultación.

## Rango, valores singulares y dependencias

La SVD se calcula sobre B, sin normalizar después cada columna a longitud uno: esto conserva la debilidad de parámetros cuya perturbación relativa apenas afecta los objetivos. Para dependencias de forma se usan cosenos entre columnas, no correlaciones de estimadores ni de errores. Rango de máquina: `s_i>s_max*max(filas,columnas)*eps`; además se reporta rango descriptivo con cortes relativos 1e-3, 1e-6 y 1e-9. Ningún corte es un criterio de precisión estadística.

| Betas | CC2016 | s1..s6 | Condición | Rangos 1e-3/1e-6/1e-9 |
|---|---|---|---|---|
| anchor2016 | female_registered | 31.867, 8.0899, 1.2961, 0.21445, 0.00058384, 7.2748e-07 | 4.3804e+07 | [4, 5, 6] |
| anchor2016 | female_plus_CC2016 | 32.181, 9.4695, 3.1785, 0.21446, 0.00058399, 7.275e-07 | 4.4234e+07 | [4, 5, 6] |
| half_anchor | female_registered | 31.865, 8.0898, 1.2961, 0.10726, 0.00029253, 2.0621e-07 | 1.5453e+08 | [4, 5, 6] |
| half_anchor | female_plus_CC2016 | 32.179, 9.4695, 3.1784, 0.10726, 0.00029261, 2.0624e-07 | 1.5603e+08 | [4, 5, 6] |
| double_anchor | female_registered | 31.88, 8.0902, 1.2961, 0.42856, 0.0011627, 2.8031e-06 | 1.1373e+07 | [4, 5, 6] |
| double_anchor | female_plus_CC2016 | 32.194, 9.4698, 3.1787, 0.42857, 0.001163, 2.8035e-06 | 1.1483e+07 | [4, 5, 6] |
| unit_exploratory | female_registered | 38.253, 8.2516, 7.3812, 1.3006, 0.020806, 0.00073968 | 51715 | [4, 6, 6] |
| unit_exploratory | female_plus_CC2016 | 38.518, 9.6374, 7.3873, 3.2004, 0.020826, 0.00073969 | 52073 | [4, 6, 6] |

Todos estos Jacobianos centrales tienen rango de máquina seis; eso no demuestra precisión práctica, identificabilidad estructural ni unicidad global. Los valores singulares pequeños y el condicionamiento deben guiar la selección de CI. El detalle de los 28 escenarios y de ambas máscaras está en `svd.csv` y `diagnostics.json`.

Condición de subconjuntos, con las mismas escalas de filas y columnas:

| Betas | Subconjunto | Condición |
|---|---|---|
| anchor2016 | If_L_H | 24.586 |
| anchor2016 | If_L_H_Im | 148.64 |
| anchor2016 | Vf_If_L_H_Im | 54583 |
| half_anchor | If_L_H | 24.586 |
| half_anchor | If_L_H_Im | 297.16 |
| half_anchor | Vf_If_L_H_Im | 1.0893e+05 |
| double_anchor | If_L_H | 24.592 |
| double_anchor | If_L_H_Im | 74.409 |
| double_anchor | Vf_If_L_H_Im | 27419 |
| unit_exploratory | If_L_H | 27.074 |
| unit_exploratory | If_L_H_Im | 29.41 |
| unit_exploratory | Vf_If_L_H_Im | 1838.8 |

Cosenos de columnas en el escenario central (magnitud cercana a uno indica compensación local):

| Betas | CI 1 | CI 2 | Coseno |
|---|---|---|---|
| anchor2016 | Vf0 | Cf0 | 0.999161 |
| anchor2016 | Vf0 | Im0 | -0.997804 |
| anchor2016 | Cf0 | Im0 | -0.999652 |
| half_anchor | Vf0 | Cf0 | 0.999260 |
| half_anchor | Vf0 | Im0 | -0.997779 |
| half_anchor | Cf0 | Im0 | -0.999593 |
| double_anchor | Vf0 | Cf0 | 0.998930 |
| double_anchor | Vf0 | Im0 | -0.997854 |
| double_anchor | Cf0 | Im0 | -0.999728 |
| unit_exploratory | Vf0 | Cf0 | 0.987760 |
| unit_exploratory | Vf0 | Im0 | -0.998696 |
| unit_exploratory | Cf0 | Im0 | -0.991930 |

## Comprobaciones numéricas

Cada simulación comprueba estados y acumuladores finitos, no negatividad hasta `20*atol=2e-11` y conservación hasta 1e-9 sobre pasos internos y 101 puntos por segmento. No es una prueba analítica de positividad entre puntos. El fallo del integrador, negatividad material o deriva de balance provoca excepción; no se interpreta como incompatibilidad epidemiológica. La discrepancia con registros, por sí sola, tampoco es un fallo numérico.

Máximo error de balance en las 28 trayectorias de escenario: 7.105e-15. Todas integraron hasta t=8 y los acumuladores fueron no negativos. Las trayectorias perturbadas atraviesan las mismas comprobaciones internas.

| Betas | Repetición: máx diferencia | Tolerancias más estrictas: máx cambio relativo |
|---|---|---|
| anchor2016 | 0.0 | 1.4864e-09 |
| half_anchor | 0.0 | 1.1395e-09 |
| double_anchor | 0.0 | 8.8086e-10 |
| unit_exploratory | 0.0 | 6.6842e-10 |

Máximo cambio relativo de norma de columna al variar el paso: 9.7957e-05. El contraste se hace en las cuatro parejas con CI centrales; no certifica estabilidad de cada valor singular diminuto ni de todo punto de un dominio continuo. Las conclusiones de debilidad deben interpretarse a esa resolución.

Pruebas focalizadas: balances e inadmisibilidad; infección residual vacunal; cierre y nodo 2024 contaminado; acumuladores contra flujos constantes independientes; estabilidad de diferencias y ausencia de mutación de parámetros. Las pruebas históricas se conservan.

## Interpretación y recomendación del subconjunto de CI

**El subconjunto recomendado para una futura estimación restringida y condicional es `(If0,L0,H0)`.** Con Vf0/Cf0/Im0 y betas fijados por escenario, su condicionamiento central es 24.59 para el anclaje y 27.07 para la pareja unitaria. Esta evidencia justifica preparar una estimación exploratoria restringida cuando se resuelvan las decisiones epidemiológicas y estadísticas pendientes; no justifica todavía una calibración definitiva ni estimar las seis CI juntas.

- **If0:** respuesta fuerte, especialmente LSIL 2016, y posteriormente HSIL/CC. Su norma escalada es 30.84 en el anclaje. Es la CI mejor expuesta a los flujos de progresión, condicionada a PL fijo.
- **L0:** respuesta fuerte y distinguible de If0, sobre todo HSIL y CC tempranos. Norma 11.34; coseno If0–L0 de 0.6795 en el anclaje: hay dependencia, pero no paralelismo casi completo.
- **H0:** respuesta menor pero útil, principalmente en CC temprano. Norma 1.654 con registros femeninos, excluyendo CC 2016. Añadir CC 2016 reconstruido eleva el tercer valor singular de aproximadamente 1.296 a 3.178, pero no resuelve la debilidad de Vf0/Cf0. La recomendación de H0 se sostiene usando CC registrado de 2017 en adelante.
- **Im0:** señal femenina indirecta muy dependiente de las betas: norma 0.2016–0.8058 alrededor del anclaje y 16.69 con `(1,1)`. Con Vf0/Cf0 fijos, añadir Im0 lleva la condición a 297.2, 148.6 o 74.4 en las parejas próximas al anclaje, frente a 29.41 en la unitaria. Mantenerlo como referencia/escenario externo en el primer ajuste; reconsiderarlo con información masculina independiente o diagnóstico conjunto con las betas. No se cuantificó aquí esa confusión conjunta.
- **Vf0:** señal débil en las parejas de anclaje (normas 0.00466–0.01884), mayor con la unitaria (0.4432). Su columna es casi opuesta a Im0 (coseno alrededor de −0.998) y casi paralela a Cf0. Añadirlo empeora el condicionamiento en varios órdenes. Mantener escenarios externos.
- **Cf0:** señal extremadamente débil: norma 0.0000631–0.0002566 alrededor del anclaje, 0.006515 con `(1,1)`. La dirección singular más débil está dominada por Cf0 (componente absoluta mayor que 0.9998 en los cuatro escenarios centrales). La incidencia de CC mide entrada desde H, no Cf0. No intentar estimar este stock con los objetivos anuales disponibles.

La clasificación fuerte de If0/L0/H0 y débil/confundida de Vf0/Cf0 se mantiene en los escenarios explorados. La inclusión de Im0, las magnitudes de sensibilidad y los valores singulares pequeños dependen materialmente de las betas. Es evidencia local, no un resultado para cualquier beta o CI admisible. Las tablas de los 28 escenarios conservan el condicionamiento de cada subconjunto.

| Betas | Condición If0/L0/H0: mínimo entre escenarios | Máximo |
|---|---:|---:|
| anchor2016 | 24.58590 | 24.58595 |
| half_anchor | 24.58581 | 24.58582 |
| double_anchor | 24.59153 | 24.59174 |
| unit_exploratory | 27.04915 | 27.08590 |

Los factores de escenario no aportan nueva información observada. En las 28 combinaciones, el máximo cambio relativo de una predicción anual frente a su central es aproximadamente 2.39%, al duplicar conjuntamente Vf0/Cf0. No debe confundirse estabilidad frente a estos factores con precisión de los stocks.

Existe discrepancia epidemiológica material aun con integración correcta: en el anclaje central, LSIL de 2016 simulado equivale a unos 260220 casos frente a 10798 registrados, y HPV femenino de 2023 a unos 19 frente a 15900. El anclaje instantáneo de 2016 no calibra los eventos de un año completo bajo vacunación intensa. Estas diferencias requieren revisar compatibilidad de referencias, eventos y cobertura antes de interpretar un futuro ajuste como estimación epidemiológica.

## Limitaciones y decisiones pendientes

Los conteos pueden mezclar genotipos, edades, cobertura de tamizaje, subregistro y eventos repetidos; falta confirmar equivalencia con HPV16 y población modelada. Las prevalencias externas pueden solaparse con lesiones. Las coberturas por cohorte no justifican automáticamente tasas sobre todas las susceptibles. PL/PH/PrC reutilizan los mismos conteos objetivo: toda conclusión queda condicionada y no constituye validación independiente. CC incluye particularidades de edad y mortalidad conservadas. No hay errores de observación, covarianzas ni umbral epidemiológico de sensibilidad establecidos. No se construyen intervalos de confianza.

Antes de mínimos cuadrados: confirmar el contrato epidemiológico y la definición de evento; justificar vacunación/eficacia; aprobar las referencias o escenarios externos de Vf0/Cf0/Im0; seleccionar betas condicionantes y cómo propagar su incertidumbre; confirmar el subconjunto libre, restricciones de balance y límites defendibles; acordar escala y errores/pesos de los registros, así como el papel separado de CC reconstruido y del indicador masculino. Debe evaluarse después la confusión conjunta con betas, que este Jacobiano de CI a betas fijas no cuantifica. Se mantienen dos betas constantes como únicas tasas candidatas posteriores. El problema anterior a 2016 y las condiciones de forma en If/Im permanecen separados.

## Reproducción y archivos

Desde la raíz del proyecto, con el entorno del proyecto activo:

```powershell
python -m hpv.models.tr4.stage2_diagnostics --output results/tr4_stage2_initial_conditions/otra_ejecucion
python examples/tr4_stage2_report.py --source results/tr4_stage2_initial_conditions/otra_ejecucion --report docs/otro_informe.md
python -m unittest discover -s tests -p test_tr4_stage2_diagnostics.py
```

Validación ejecutada: las cinco pruebas focalizadas pasaron. También se ejecutó `python -m unittest discover -s tests -p 'test_tr4*.py'`: **37 pruebas correctas**, incluidas las cinco nuevas. Los tres archivos Python nuevos compilan sin errores. `git` no está disponible en este entorno; no se presenta un estado de Git como evidencia de ausencia de cambios ajenos.

Las rutas de salida deben ser nuevas; el procedimiento y las tablas rechazan sobrescrituras. `configuration.json` conserva versiones de Python/NumPy/SciPy, CI, betas, factores de escenarios, series históricas exactas, calendario, escalas y tolerancias. `observations.csv`, `predictions.csv`, `sensitivities.csv`, `svd.csv`, `diagnostics.json`, `numerical_checks.json`, `step_stability.csv` y las cinco tablas complementarias permiten revisar cifras y etiquetas.

Resultados de esta ejecución: [directorio del diagnóstico](../results/tr4_stage2_initial_conditions/diagnostic_20261105/configuration.json). Implementación: [stage2_diagnostics.py](../src/hpv/models/tr4/stage2_diagnostics.py). No se sobrescribieron datos centrales, formulaciones, MATLAB, resultados anteriores ni backend retrospectivo.
