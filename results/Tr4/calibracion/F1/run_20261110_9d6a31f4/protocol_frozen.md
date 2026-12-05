# Tr4 — Contrato previo de F1/F2

## Alcance autorizado

La única ampliación científica respecto de E consiste en b3 y b4: los catorce parámetros son `(If0,L0,H0,beta_f1,beta_m1,a2,a3,a4,PL1,PH1,PrC1,b2,b3,b4)`. Los cuatro bloques de beta conservan exactamente E y sus coeficientes continúan estimables. Las tres progresiones comparten el factor 1 en 2016–2018, b2 en 2019, b3 en 2020–2021 y b4 en 2022–2023. Los factores de transmisión y progresión son independientes respecto al bloque inicial, nunca acumulativos.

F1 conserva If0/L0/H0 no negativos con balance femenino. F2 conserva exclusivamente 0.021≤If0≤0.028 como escenario condicionado a la interpretación autorizada de R521; su equivalencia documental sigue pendiente. No hay límites epidemiológicos adicionales a L0/H0 ni residuos/priores/penalizaciones de prevalencia. Vf0=0, Cf0 e Im0 centrales condicionados; susceptibles por balance. Las fuentes centrales no se modifican.

Se mantienen las 31 observaciones SICAM 2016–2023, sin CC 2016 ni datos masculinos sintéticos; los denominadores Pob_F, escalas, pesos 1/0.3/1.5, máscara, pérdida lineal y J_bal. Todos los años se ajustan: no hay validación independiente. Ningún factor se interpreta automáticamente como cambio biológico.

## Inicios congelados

Seis inicios por variante, cuyos valores completos se guardan antes de las pruebas y búsquedas:

1. Principal: óptimo archivado E1 para F1 y E2 para F2, con b3=b4=b2. Incluye exactamente sus CI y doce parámetros físicos.
2. Tasas del óptimo E correspondiente, CI centrales exactas y b3=b4=b2.
3. Semilla central/númerica histórica de E correspondiente, con b3=b4=b2=1.
4. CI centrales y tasas del E correspondiente, con b3=0.5·b2 y b4=1.5·b2 como inicialización numérica; ambos factores siguen libres.
5. Semilla alternativa de CI pequeñas de E correspondiente, con b3=0.8 y b4=1.2.
6. Semilla alternativa de CI grandes de E correspondiente, con b3=b4=b2.

Las CI centrales se leen mediante calculate_initial_conditions(coverage=0.): If0=0.024, L0=0.0062832 y H0=0.0007176. Las semillas alternativas F2 heredan los If0 factibles ya predefinidos en E2; no se recortan estados después del ajuste. No se usan resultados F1 para inicializar F2 ni se cambian semillas tras observar resultados.

## Presupuesto fijado antes de ejecutar

Por variante: seis inicios, bloques CI/tasas/conjunto de dimensiones 3/11/14 y máximos nfev 10/15/80; hasta 1500 integraciones por inicio, 9000 en total y 1800 segundos de búsqueda. Reserva separada de 180 integraciones y 90 segundos para pruebas focalizadas, verificaciones estrictas y un único Jacobiano local 31×14. Las trayectorias reales de preflight se cargan íntegramente a F1; F2 no las repite. Pruebas con un mapa analítico mock no integran ecuaciones y se registran separadas.

Se cuentan las trayectorias completas o intentadas, incluidas diferencias finitas y fallos. Se registran también nfev/njev, causas de terminación, óptimos de cada inicio y trayectorias finales verificadas. Los límites no se amplían después de resultados. Los presupuestos diagnósticos se escriben en finally para conservar reloj y contador incluso ante un fallo posterior.

Se preservan simplex secuencial para CI, log1p para tasas/factores y escalas de E, extendidas con escala unitaria a b3/b4. TRF, pérdida lineal, diferencias finitas 2e-5×max(coordenada,escala), ftol=xtol=1e-7, gtol=1e-6. En F2 el intervalo de If0 se convierte a su primera coordenada simplex; las otras trece conservan los dominios de no negatividad/balance. No se añaden cotas arbitrarias de tasas.

## Integración y comprobaciones previas

Se reutilizan las ocho derivadas originales, LSODA rtol=1e-9/atol=1e-12 y paso máximo 0.2 años; comprobación estricta 1e-11/1e-14 y cuadratura independiente de flujos. Se conservan quinquenio_15_19 desde 2016, constant_population_differentiated, eficacia, recuperación/regresión, mortalidad y calendarios/cierres de E. El proveedor se fija al año integrado hasta su extremo final, para no contaminar bloques. Los ocho estados continúan; únicamente se reinician los cuatro acumuladores anuales.

Antes de optimizar se comprueban: dimensión catorce, restricciones F1/F2, semillas, beta idéntica a E, factores de progresión independientes y cambios exactos en 2019/2020/2022, aplicación a ecuaciones y flujos, equivalencia y reproducción archivada de E1/E2 cuando b3=b4=b2, mismos 31 residuos y objetivo, continuidad, balances, positividad, Vf0 cero, vacunación activa, acumuladores, precisión y cachés separados. El Jacobiano local se prueba con un mapa analítico sin ODE para verificar dimensión, columnas y restricciones factibles.

## Selección y comparación

Cada variante selecciona entre candidatos admisibles y estrictamente verificados, con preferencia por convergencia del bloque conjunto; menor J_bal estricto dentro de esa categoría y orden de semillas para empates. Si ninguna converge, se informa el mejor candidato admisible como provisional. J_raw/J_uniform se registran sin seleccionar por ellos. No se selecciona por cercanía a prevalencias o un año específico ni se afirma aceptación científica por reducción de J.

E1/E2 se copian y verifican por hashes sin reajuste. Se registra la equivalencia antes del ajuste y J_F−J_E después; si el candidato F tiene peor pérdida, se identifica como limitación de búsqueda/selección local, pues la familia contiene a E. No se afirma inferioridad estructural de F por un mínimo local. Se conservan los candidatos y se revisan restricciones activas, múltiples mínimos, CI–progresiones, beta_f–beta_m y factores temporales. Un único Jacobiano local por variante no prueba identificación ni proporciona intervalos. No hay perfiles, MCMC o sensibilidad amplia.

## Entregables y detención

Informe docs/tr4_four_progression_blocks_experiment_F_results.md y directorio nuevo results/tr4_four_progression_blocks_experiment_F. Trece figuras: incidencias E1/F1/E2/F2, cambios interanuales, cuatro acumuladores, ocho estados, fuerzas, betas, progresiones, probabilidades con riesgos competitivos por año/bloque, vacunación/susceptibles efectivos y CI frente a referencias centrales. Se incluyen tablas de catorce parámetros, ocho CI, semillas, errores por año/indicador/periodo, riesgos, presupuestos, fuentes, precisión y preservación.

No se modifica E1/E2/D/B, las ecuaciones, SICAM, prevalencias, calendarios, MATLAB, Tr6 o Tr8. No se añaden bloques, restricciones de lesiones ni observación/detección. No se integra antes de 2016. El trabajo se detiene después de F1/F2 y la comparación científica.
