# Tr4: reconstrucción retrospectiva mediante mínimos cuadrados

Ejercicio computacional condicionado, no reconstrucción epidemiológica validada.

## Objetivo y reproducción

Reconstruir una trayectoria provisional desde 2006 y comparar eventos de 2016 con objetivos centrales.
Desde la raíz: `python examples/tr4_retrospective_least_squares.py --all-horizons`.
Dependencias opcionales: `pip install -e ".[reconstruction]"`.
Resultados de esta ejecución: [results/retrospective_reconstruction/run_20261030T210541_027655Z](../results/retrospective_reconstruction/run_20261030T210541_027655Z/).
Recuperación sin ajuste: `hpv.retrospective_reconstruction.load(ruta_del_horizonte)`.

## Ecuaciones y observación

Se utilizan las derivadas existentes de Tr4, insertando Vf=0 y seleccionando
Sf, If, L, H, Cf, Sm, Im. No se duplican ni modifican las ecuaciones.
Las fuerzas de infección son λf=beta_f Im/Nm y λm=beta_m (If+L+H)/Nf.
Los cinco flujos son (λf Sf, λm Sm, PL If, PH L, PrC H).
Cinco acumuladores se integran junto a los estados con RK4. Los casos son
`escala * (acumulador(2017)-acumulador(2016))`, nunca los stocks ni sus diferencias netas.
Los acumuladores almacenados comienzan en el inicio histórico; las gráficas anuales restan su valor de 2016.

Escalas fijas SICAM de 2016: [22604760.0, 20821319.0, 22604760.0, 22604760.0, 22604760.0] personas, en orden HPV_f, HPV_m, LSIL, HSIL, CC.
Es una convención operativa: no hay divisiones adicionales por población ni renormalización.
Los ingresos demográficos centrales se calcularon con denominadores anuales distintos;
esta elección no prueba una equivalencia exacta con conteos demográficos absolutos.
Las CI centrales utilizan prevalencias HPV16 y los registros SICAM no confirman aquí
la misma atribución por genotipo, detección o población. No se confirmó esa correspondencia;
el ajuste es únicamente un ejercicio condicionado a ella. Los flujos cuentan eventos,
que pueden no equivaler a primeros diagnósticos o personas únicas.

## Supuestos e inicialización

Horizonte principal: 2006–2016, extendido hasta 2017 para observación.
Condición inicial sintética: (0.999, 0.001, 0.0, 0.0, 0.0, 0.999, 0.001); totales iniciales femenino=masculino=1.
Se supone infección inicial del 0.1% por sexo y lesiones/CC inicialmente nulos.
Esta semilla representa un inicio de escenario, no el comienzo conocido de la epidemia.
No se usaron las CI provisionales de 2016 como datos de 2006.
Los totales posteriores evolucionan con los balances del modelo y no se fuerzan a uno.
Para comparar horizontes se mantiene la misma semilla relativa en cada año inicial.

Políticas histórica y de observación: constantes de 2016; no se extrapola `at_time`.
Vacunación anterior a 2016: cero. Durante 2016–2017: cero solo como supuesto
demostrativo pendiente de aprobación. La configuración distingue ambos periodos.
La política observada de vacunación requiere posteriormente un backend con estados vacunados;
por ahora se rechaza explícitamente, no se simula incorrectamente en siete estados.
La referencia de mortalidad de CC incorpora información posterior a 2016:
extenderla hacia atrás también es un supuesto.

## Mínimos cuadrados

Solo se ajustan beta_f y beta_m; no se recalculan desde las CI.
Para HPV_f, LSIL, HSIL y CC: r_j=sqrt(w_j)(calculado_j-objetivo_j)/objetivo_j.
Para HPV_m: r_m=sqrt(w_m)(calculado_m-factor*calculado_f)/objetivo_m.
Se minimiza J=sum(r_j²); SciPy informa cost=J/2.
Pesos: (1.0, 0.25, 1.0, 1.0, 0.5); son decisiones de confianza, no precisiones estadísticas conocidas.
El objetivo masculino se deriva del factor central 1.35; CC se reconstruye
desde la tasa central de 6.08 por 100000 y el redondeo central existente.
PL, PH y PrC proceden de cocientes de esos mismos conteos: esto no es validación independiente.

| Parámetro | Inicio | Límite inferior | Límite superior | Ajustado (año⁻¹) |
|---|---:|---:|---:|---:|
| beta_f | 1.0 | 1e-06 | 10.0 | 0.7147663609 |
| beta_m | 1.0 | 1e-06 | 10.0 | 1.022122685 |

Parámetros restantes fijos; tasas en año⁻¹, ingresos en cantidades normalizadas/año y eV adimensional:

| Parámetro | Valor |
|---|---:|
| A_f | 0.03346457318 |
| A_m | 0.03615862149 |
| J_d | 0.1290797684 |
| J_df | 0.02343726855 |
| J_dm | 0.0247634165 |
| PL | 0.3952560489 |
| PH | 0.3997962586 |
| PrC | 0.318276581 |
| gamma_f | 0.72 |
| gamma_m | 1.36 |
| r_I | 0.32 |
| r_L | 0.22 |
| eV | 0.93 |
| k_f | 0 |

## Resultados del optimizador

Éxito numérico: True; estado 2; mensaje: `ftol` termination condition is satisfied.
Evaluaciones informadas por SciPy: nfev=16, njev=15; las diferencias finitas
pueden requerir llamadas adicionales. Máximo nfev=150.
Tolerancias ftol=1e-09, xtol=1e-09, gtol=1e-09.
J=0.4473863776; cost=0.2236931888; optimalidad=6.92551e-06.
Residuos ponderados: [-0.31327656985682817, 0.13572159162675443, -0.3157375173282841, 0.03938760162996743, 0.47914742508376923].
Máscara de límites activos: [0, 0].
Evaluaciones inválidas registradas: 0.
Un candidato inválido recibe penalización finita; un inicio o resultado final inválido produce error.
No se recortan estados negativos: se rechazan también las etapas RK4 negativas.

| Indicador | Tipo | Objetivo | Calculado | Error firmado | Error absoluto | Error relativo firmado |
|---|---|---:|---:|---:|---:|---:|
| HPV_f | observado | 27,319.00 | 18,760.60 | -8,558.40 | 8,558.40 | -31.33% |
| HPV_m | derivado | 36,880.65 | 35,337.81 | -1,542.84 | 1,542.84 | -4.18% |
| LSIL | observado | 10,798.00 | 7,388.67 | -3,409.33 | 3,409.33 | -31.57% |
| HSIL | observado | 4,317.00 | 4,487.04 | 170.04 | 170.04 | 3.94% |
| CC | reconstruido | 1,374.00 | 2,305.05 | 931.05 | 931.05 | 67.76% |

Convergencia del optimizador no implica coincidencia de los cinco indicadores.
Los errores elevados permanecen visibles; no se añadieron parámetros para eliminarlos.

![Trayectoria](../results/retrospective_reconstruction/run_20261030T210541_027655Z/horizon_10/trajectory.png)
![Incidencias acumuladas](../results/retrospective_reconstruction/run_20261030T210541_027655Z/horizon_10/incidence_2016.png)
![Comparación](../results/retrospective_reconstruction/run_20261030T210541_027655Z/horizon_10/comparison.png)

## Estado al inicio de 2016

| Estado | Cantidad normalizada |
|---|---:|
| Sf | 1.087219138 |
| If | 0.0008036138762 |
| L | 0.0004824745316 |
| H | 0.0003111965562 |
| Cf | 0.0004036572407 |
| Sm | 1.099796261 |
| Im | 0.001142546691 |

Nf(2016)=1.08922008; Nm(2016)=1.100938808.
Los adaptadores insertan vacunados cero sin cambiar estos totales.

## Verificación y sensibilidad

Paso principal=0.05 años; contraste a paso=0.025 con betas fijas.
Diagnósticos completos: [diagnostics.json](../results/retrospective_reconstruction/run_20261030T210541_027655Z/horizon_10/diagnostics.json).

```json
{
  "minimum_state": 0.0,
  "max_balance_residual": [
    1.0408340855860843e-17,
    8.673617379884035e-18
  ],
  "refinement_max_state_difference": 1.6150636383827077e-11,
  "refinement_case_relative_difference": [
    -2.5083263959288226e-12,
    -1.041067018342842e-12,
    -1.366086647396272e-11,
    -1.5415692915943643e-11,
    1.156785914025729e-10
  ],
  "relative_case_sensitivity_log_beta": [
    [
      2.900628371295149,
      2.6731997633700137
    ],
    [
      3.2947650850729704,
      3.934917452695349
    ],
    [
      2.611273134962881,
      2.384654555537516
    ],
    [
      3.381280759683903,
      3.0370750643772895
    ],
    [
      4.6434777603004935,
      4.088264975028058
    ]
  ],
  "weighted_residual_jacobian_log_beta_singular_values": [
    8.257035300798904,
    0.34340759947377925
  ],
  "conditional_jacobian_rank": 2,
  "conditional_condition_number": 24.04441635377777,
  "interpretation": "Sensibilidad local con CI, horizonte y tasas fijos; no prueba identificabilidad histórica."
}
```

Se compararon además inicios alternativos del optimizador y una semilla epidemiológica
distinta: [sensitivity.json](../results/retrospective_reconstruction/run_20261030T210541_027655Z/sensitivity.json).
Estos análisis son condicionales; un Jacobiano de rango dos no identifica las CI ni la historia.
No se construyen intervalos de confianza a partir de estos pesos arbitrarios.

## Comparación de horizontes

| Años | Inicio | beta_f | beta_m | J | Éxito |
|---:|---:|---:|---:|---:|---|
| 10 | 2006 | 0.7147664 | 1.022123 | 0.4473864 | True |
| 5 | 2011 | 0.787777 | 1.120662 | 0.2306052 | True |
| 15 | 2001 | 0.7194506 | 0.9438574 | 0.5264487 | True |
| 20 | 1996 | 0.7345268 | 0.891244 | 0.5661017 | True |
| 30 | 1986 | 0.765709 | 0.8250943 | 0.6047807 | True |

El menor J no identifica el origen epidemiológico: cambian la duración disponible y
la influencia de una semilla sintética. Los resultados dependen de CI, tasas, pesos y escalas.
La persistencia conserva trayectorias NPZ/CSV, configuración, parámetros, residuos,
objetivos, estado de 2016, versiones, huellas de ecuaciones y copia de entradas centrales.

## Preguntas para el asesor

1. ¿Qué horizonte retrospectivo conviene utilizar y cómo justificarlo?
2. ¿Es aceptable mantener constantes los parámetros de 2016 para años anteriores?
3. ¿Qué información adicional necesitamos para estimar las condiciones iniciales?
4. ¿Debemos ajustar solamente las betas o también las tasas de progresión?
5. ¿Cómo debemos interpretar los cocientes PL, PH y PrC como coeficientes efectivos?
6. ¿Cómo asegurar la correspondencia entre los registros SICAM y la población HPV16 modelada?
7. ¿Qué política de vacunación corresponde al intervalo 2016–2017?
8. ¿Qué criterio utilizar para seleccionar un horizonte si varios producen errores similares?

También deben acordarse las escalas de conteos, ponderaciones y la interpretación
de detecciones frente a eventos del modelo. Las etapas B, C y D quedan fuera del módulo.
