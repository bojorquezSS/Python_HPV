# Tr4: contrato de ejecución con CI epidemiológicas fijas

Fecha: 10 de noviembre de 2026. Implementación y una calibración de seis parámetros autorizadas por la investigadora. Este contrato se congela antes de pruebas e integración de búsqueda.

Se utilizará `hpv.parameters.initial_conditions.calculate_initial_conditions(coverage=0.)` para recuperar If0, Im0, L0, H0 y Cf0 de los valores epidemiológicos originales y fijar únicamente la vacunación inicial a cero en este experimento. El estado esperado es `(0.9686812,0,0.024,0.0062832,0.0007176,0.000318,0.95,0.05)`, con balances por sexo. No se usarán las CI estimadas de ningún ajuste previo. No se cambian los valores predeterminados centrales ni la vacunación anual.

Los únicos parámetros libres son `(beta_f1,beta_m1,a2,PL,PH,PrC)`. Las betas del bloque 2019–2023 son a2 veces las de 2016–2018; PL/PH/PrC son constantes y se estiman nuevamente. Gamma_f, gamma_m, regresiones, eficacia, demografía y mortalidad conservan el contrato de M1. Las ocho CI son invariables para todos los candidatos, reinicios y diagnósticos.

Se mantienen los 31 conteos femeninos de 2016–2023, CC 2016 ausente, escalas archivadas, pesos 1.0/0.3/1.5, denominadores y J_bal. No se incorporan residuos de prevalencia, incidencia masculina sintética, penalizaciones o detección. J_raw y J_uniform son descriptivos. Todos los años participan en el ajuste, sin validación independiente.

Las ocho ecuaciones, LSODA, quinquenio_15_19, constant_population_differentiated, calendarios y cierres de 2021/2023 se conservan. Los estados continúan sin reinicialización hasta el cierre de 2023 (t=8); sólo los cuatro acumuladores se reinician cada año. La vacunación comienza durante 2016; no hay pulso inicial ni simulación anterior a ese año.

## Semillas físicas, declaradas antes de ejecutar

| Etiqueta | Fuente de las seis coordenadas de tasas/factor |
|---|---|
| reference_A_rates | Óptimo archivado M1-B temporal: sólo beta_f1, beta_m1, a2, PL, PH, PrC |
| reference_B_rates | Óptimo archivado M1 con Vf0=0: sólo esas seis coordenadas |
| numeric_rates_reference | Cola de la semilla bibliographic_CI_numeric_rates del common_configuration.json original: `(0.1,1,1,0.1,0.1,0.05)` |
| independent_1 | Cola de la semilla independiente 1 del mismo archivo |
| independent_2 | Cola de la semilla independiente 2 del mismo archivo |
| independent_3 | Cola de la semilla independiente 3 del mismo archivo |

El archivo de origen es `results/tr4_temporal_weighted_calibration/run_20261109_76b69df2/common_configuration.json`; las fuentes A/B son los directorios históricos identificados en la solicitud. El execution_contract.json nuevo guarda los seis vectores completos antes de las pruebas. Las CI presentes en esos archivos no se copian: se usan exclusivamente sus tasas como inicializaciones numéricas. No se agregan ni seleccionan semillas después de ver errores.

## Procedimiento y presupuesto

- Seis inicios reproducibles, con las mismas transformaciones de tasas de M1: `z=log1p(theta/rate_scales)`; seis coordenadas, sin transformación de CI. No negatividad; no se añaden techos epidemiológicos o tasas mínimas.
- `least_squares(method='trf',loss='linear')`, diferencias progresivas de paso `2e-5*max(abs(z),coordinate_scale)`, ftol=xtol=1e-7 y gtol=1e-6, conservando las escalas de las seis coordenadas de tasas de M1.
- Bloque inicial de tasas: hasta 15 evaluaciones; bloque conjunto de las mismas seis tasas: hasta 80. **No hay bloque de CI**: su límite previo de 10 evaluaciones no se consume ni se reasigna para liberar estados.
- Máximo 1000 integraciones completas de ocho años por inicio; 6000 totales; 1200 segundos globales de búsqueda. Fallos también cuentan. El nfev del optimizador no equivale al número de integraciones cuando se calculan Jacobianos.
- Reserva de hasta 120 integraciones y 60 segundos de comprobación, separada de búsqueda e incluyendo pruebas con trayectorias fijas, reproducciones de ambas referencias, revisión estricta de candidatos y un Jacobiano local de seis tasas. No se perturban CI.
- LSODA durante búsqueda: rtol=1e-9, atol=1e-12 y max_step=0.2 años. Verificación estricta: rtol=1e-11, atol=1e-14 y cuadratura independiente de los cuatro flujos.

La selección conserva la regla M1-B: candidatos admisibles y estrictamente verificados; preferencia por convergencia conjunta, después menor J_bal y orden de semilla para desempatar. Si sólo hay candidatos sin convergencia se identifican como provisionales. No se acepta clínicamente un candidato sólo por esa regla numérica ni se cambian CI después de ver un peor ajuste.

## Comparación y preservación

Referencia A: M1-B temporal con CI libres y Vf inicial positivo. Referencia B: M1 temporal con CI libres y Vf0=0. Se copian sus artefactos con huellas, sin reajustarlos. El nuevo contrato tiene seis parámetros, frente a nueve; la comparación describe el efecto de fijar las CI y permitir reestimación de tasas, no una prueba causal o de razón de verosimilitud.

Se compararán J_bal y su descomposición, errores por indicador/periodo, cambios interanuales, acumulados, tasas y fuerzas, probabilidades con riesgos competitivos, ocho estados, Im máximo/final, Vf y susceptibilidad efectiva. Se incluyen magnitud y dirección; los pesos pandémicos no se interpretan como corrección del subregistro.

Las pruebas focalizadas bloquearán optimización y verificarán fuente central, estado esperado, dimensión seis, CI constantes, objetivo/calendarios, continuidad, balances, positividad, acumuladores, precisión, separación de cachés y reproducción fija de las referencias. Se conservarán fuentes y resultados anteriores mediante SHA-256. No se ejecutarán M3/M4, progresiones variables ni reconstrucción histórica. Los resultados y figuras tendrán un directorio nuevo dentro de `results/tr4_fixed_epidemiological_initial_conditions/`.
