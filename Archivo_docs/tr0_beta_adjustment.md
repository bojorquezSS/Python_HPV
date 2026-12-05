# Ajuste diagnóstico de beta para Tr0: documentación, sin implementación

Los coeficientes originales de carpeta 9 y transmission.py se conservan.
Esta nota describe exclusivamente la transformación ya escrita en main_A2.m.
No hay función ejecutable, stub ni sustitución de parámetros en esta entrega.

## Procedencia

G:\Mi unidad\4 - Simulación\Matlab\2 - A2_267-Mex\B2 - Parametrización revisada\main_A2.m

SHA-256 inspeccionado: 97a6999409e05e7e7890c525a739cd9dc84a34b014a2888704fb783ef3361db4

El bloque calcula betaF_revisada y betaM_revisada y los imprime. No los asigna
a param.beta_f ni param.beta_m antes de simular.

## Condiciones iniciales de ese bloque

| Variable | Valor original |
|---|---:|
| N0F, N0M | 1, 1 |
| V0F, V0M | 0, 0 |
| I0F, I0M | 0.024, 0.05 |
| R0F, R0M | 0, 0 |
| C0F | (0.530 * 60) / 100000 = 0.00031800000000000003 |
| S0F | N0F - V0F - I0F - R0F - C0F = 0.97568199999999994 |
| S0M | N0M - I0M - V0M - R0M = 0.94999999999999996 |

Referencias del original: I0F, R521; I0M, R523 - Mundial;
C0F, proporción HPV16 R521 y prevalencia general R520.
Estas CI pertenecen a Tr0: no incluyen LSIL/HSIL, usan vacunación inicial
nula y no deben sustituirse silenciosamente por las CI de la carpeta 9.

## Ecuaciones conservadas

~~~matlab
betaF_actual = param.beta_f;
betaM_actual = param.beta_m;

% Coeficientes revisados para las ecuaciones de Tr0
betaF_revisada = betaF_actual / ...
    (X0.S0F * (X0.I0M/X0.N0M));

betaM_revisada = betaM_actual / ...
    (X0.S0M * (X0.I0F/X0.N0F));
~~~

Denominador femenino: S0F * (I0M/N0M) = 0.048784099999999997.
Denominador masculino: S0M * (I0F/N0F) = 0.022800000000000001.

| Coeficiente de 2022 | Original carpeta 9 | Diagnóstico ajustado para Tr0 |
|---|---:|---:|
| beta_f | 0.00058414591251572964 | 0.011974104524132447 |
| beta_m | 0.00084655163890377219 | 0.037129457846656673 |

Todos tienen la interpretación año^-1 del original; los denominadores son
factores poblacionales adimensionales en la representación normalizada de Tr0.
Esta descripción no atribuye validación epidemiológica a la transformación.

## Función independiente prevista para la futura migración Tr0

Ubicación propuesta: hpv.models.tr0. Nombre propuesto: adjust_beta_for_tr0.
Interfaz prevista (sólo diseño, todavía no existe):

~~~text
adjust_beta_for_tr0(beta_f, beta_m, *, S0F, I0M, N0M, S0M, I0F, N0F)
    -> (beta_f_adjusted, beta_m_adjusted)
~~~

La futura función recibirá explícitamente los coeficientes y las condiciones
necesarias. Devolverá valores separados sin mutar los parámetros originales.
No inferirá los denominadores desde las CI de la carpeta 9 ni reemplazará
transmission.py. Su implementación y pruebas quedan para autorización posterior.
