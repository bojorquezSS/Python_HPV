# Tr4 — Contrato previo del experimento E

E1 y E2 son dos calibraciones descriptivas de las mismas 31 observaciones SICAM 2016–2023, sin CC 2016, sin datos masculinos sintéticos y sin validación independiente. Se conservan J_bal, escalas, denominadores y pesos 1.0/0.3/1.5, pérdida lineal y los cuatro acumuladores de flujos originales. Ninguna prevalencia aporta residuos o penalizaciones.

## Parámetros y autorización

Orden físico: `(If0,L0,H0,beta_f1,beta_m1,a2,a3,a4,PL1,PH1,PrC1,b2)`; doce parámetros.

Los factores de transmisión respecto a beta_f1 y beta_m1 son 1 en 2016–2018, a2 en 2019, a3 en 2020–2021 y a4 en 2022–2023. Son independientes, no acumulativos. Las progresiones se multiplican por b2 únicamente desde 2019. No se introducen saltos de progresión en 2020 o 2022.

E1 conserva no negatividad y balance, sin restricción epidemiológica adicional de If0. E2 restringe únicamente If0 al intervalo cerrado [0.021,0.028]. La investigadora autorizó expresamente en esta sesión «Sí: autorizar E2 como escenario condicionado a esa interpretación». Se trata de una restricción de escenario para If fuera de L/H, no una región determinista de confianza ni una validación documental de R521. La equivalencia de R521 con ese estado continúa pendiente; tampoco se extrapola su IC como incertidumbre posterior del ajuste.

Se mantienen Vf0=0, Cf0 e Im0 centrales condicionados (aproximadamente 0.000318 y 0.05). Sf0 y Sm0 se calculan por balance. L0 y H0 no reciben restricciones nuevas. Las tres CI centrales se leen de initial_conditions.py y se usan como semillas, sin modificar esa fuente.

## Inicios físicos predefinidos

Seis inicios por variante, congelados en execution_contract.json antes de las pruebas o búsquedas:

1. CI centrales exactas, tasas y a2/b2 de D; a3=a4=a2. Es el inicio principal.
2. CI centrales exactas y tasas numéricas originales; a2=a3=a4=b2=1.
3. CI centrales exactas, tasas de B; a2=a3=a4 de B y b2=1.
4. CI centrales por 0.1, tasas independientes 1 del common_configuration histórico; a3=0.8, a4=1.2 y b2=0.8.
5. CI centrales por 0.5, tasas independientes 2; a3=0.5, a4=1.5 y b2=1.2.
6. CI centrales por 1.5 y tasas/a2/b2 de D; a3=a4=a2.

En E2 las tres primeras semillas siguen usando If0=0.024 y las tres alternativas usan respectivamente If0=0.0215, 0.025 y 0.0275; sus otras once coordenadas son las de E1. Esto se define antes de ver E1 y no se toman sus óptimos como semillas de E2. Los factores de semillas no son cotas científicas ni inferencias sobre transmisión.

## Presupuesto y selección

Por variante: seis inicios; bloques CI/tasas/conjunto de dimensiones 3/9/12 con máximos nfev 10/15/80; hasta 1300 integraciones por inicio, 7800 en total y 1560 segundos de búsqueda. Reserva independiente de hasta 140 integraciones y 60 segundos por variante para pruebas, evaluación estricta y un único Jacobiano local de 31×12. Las trayectorias de preflight se cargan al presupuesto de comprobación E1; E2 comienza con reserva completa. Los límites quedan fijados y no se amplían tras resultados.

Una integración contada corresponde a una trayectoria completa 2016–2023; también se cuentan los intentos fallidos y las perturbaciones del Jacobiano. Se registra nfev separado de integraciones. No se fuerzan nuevas ejecuciones tras agotamiento. Las semillas, candidatos, razones de terminación y parámetros se conservan individualmente.

Se preservan las transformaciones simplex secuencial para CI y log1p para tasas/factores, escalas heredadas y extensión de escala unitaria para a3/a4, least_squares/TRF, pérdida lineal, diferencias finitas 2e-5×max(coordenada,escala), ftol=xtol=1e-7 y gtol=1e-6. En E2 los límites físicos de If se convierten exactamente a límites de su primera coordenada simplex mediante R=1−Vf0−Cf0; las otras once coordenadas conservan sus dominios. No se aplica recorte a una CI después de optimizar.

Selección por variante: admisibilidad y verificación estricta, prioridad a convergencia del bloque conjunto; menor J_bal estricto dentro de esa categoría y orden de semillas para empates. Si no converge ninguna solución, se conserva la mejor admisible como provisional. J_raw y J_uniform son descriptivos. Esta selección numérica no declara aceptación epidemiológica. Se comparan todos los inicios y las restricciones activas; no se escoge por cercanía a semillas o desempeño particular de años.

## Integración y pruebas previas

Ocho ecuaciones originales, LSODA rtol=1e-9/atol=1e-12, max_step=0.2 años; comprobación estricta 1e-11/1e-14 y cuadratura independiente de flujos. Se conservan constant_population_differentiated, quinquenio_15_19 desde 2016, calendarios y cierres históricos. El proveedor se fija al año integrado también al evaluar el extremo final, evitando contaminación del bloque siguiente. Los ocho estados permanecen continuos; sólo se reinician los cuatro acumuladores anuales.

Pruebas focalizadas: lectura central/semillas y balance, doce coordenadas y roundtrip, escenario E2 y pasos factibles, anidamiento exacto de D cuando a3=a4=a2, cambios independientes en 2019/2020/2022, aplicación a ecuaciones y flujos, progresiones sin saltos adicionales, continuidad, no negatividad, Vf0 cero y vacunación activa durante 2016, reinicio anual, cuadraturas, mismos 31 residuos/escalas/pesos y cachés por variante.

## Comparación y límites

B y D se copian con hashes y no se recalibran. En E1/E2 se guardan los doce parámetros, ocho CI, distancias a semillas, métricas globales/anuales/por indicador y periodo, cambios interanuales, estados, fuerzas, cuatro bloques de betas, dos bloques de progresión y probabilidades con riesgos competitivos. Se revisan If0 en frontera, Im y Vf excesivos, beta_f–beta_m, factores temporales–CI–progresiones y distintas soluciones similares. El Jacobiano local no proporciona intervalos ni prueba de identificabilidad; E2 exige además interpretación de frontera.

Se generan trece figuras: incidencias, cambios interanuales, cuatro acumuladores anuales, ocho estados, fuerzas, betas, progresiones, probabilidades con riesgos competitivos, vacunación/susceptibles efectivos y comparación de semillas/CI. SICAM es exclusivamente referencia de total anual en los acumuladores; no se inventan registros mensuales.

No se atribuye un mejor ajuste a cambio biológico de transmisión: puede absorber detección o registro. No se modifican ecuaciones, SICAM, datos centrales, vacunación, recuperación/regresión, MATLAB, Tr6, Tr8 ni archivos anteriores. No hay MCMC, perfiles, sensibilidad amplia ni reconstrucción anterior a 2016. Se detiene el trabajo después de E1/E2 y la comparación.
