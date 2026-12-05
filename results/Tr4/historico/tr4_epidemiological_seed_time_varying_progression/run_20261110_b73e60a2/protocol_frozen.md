# Tr4 D: CI libres con semillas epidemiológicas y progresiones temporales

Fecha: 10 de noviembre de 2026. Ejecución única autorizada por la investigadora; contrato declarado antes de pruebas y búsqueda.

Se mantienen Tr4 de ocho estados, Vf0=0, Cf0=0.000318 e Im0=0.05 externos; Sf0 y Sm0 por balance. If0/L0/H0 son libres y sus semillas principales se recuperan de la función central con cobertura inicial cero: 0.024, 0.0062832 y 0.0007176. Ninguna de estas tres prevalencias se incorpora como dato, penalización o cota. No se conserva su cercanía al punto de partida como criterio de selección.

El vector libre es `(If0,L0,H0,beta_f1,beta_m1,a2,PL1,PH1,PrC1,b2)`; en los artefactos PL/PH/PrC designan las tasas del primer bloque. Antes de 2019 se aplican tasas de bloque 1; desde su inicio las betas se multiplican por a2 y las tres progresiones por un único b2. Las regresiones y recuperaciones no cambian. La parametrización y las rutinas M3 se reutilizan sin editar el módulo histórico ni llamar a su ejecución archivada.

Se preservan 31 observaciones femeninas de 2016–2023, CC 2016 ausente, escalas M1-B, Pob_F, pesos 1.0/0.3/1.5 y J_bal. La incidencia es la integral de los cuatro flujos originales, no cambios netos de estados. Todos los años participan en el ajuste descriptivo; no existe validación temporal independiente. No se añaden residuos ni parámetros de observación.

## Seis inicios físicos reproducibles

| Inicio | CI If0/L0/H0 | Otras siete coordenadas |
|---|---|---|
| epidemiological_primary | Valores centrales completos | Seis tasas/factor de C (CI fijas) y b2=1 |
| epidemiological_numeric | Valores centrales completos | Tasas de la semilla numérica original M1 `(0.1,1,1,0.1,0.1,0.05)` y b2=1 |
| epidemiological_M1B_rates | Valores centrales completos | Tasas del M1 con Vf0=0 (B) y b2=1 |
| alternative_small_CI | 0.1 veces los tres valores centrales | Tasas de independent_1 del common_configuration original y b2=0.8 |
| alternative_half_CI | 0.5 veces los valores centrales | Tasas de independent_2 y b2=1.2 |
| alternative_large_CI_M3_rates | 1.5 veces los valores centrales | Las siete tasas/factores del M3 histórico, sin copiar sus CI |

Estos factores son elecciones numéricas de inicialización; no intervalos epidemiológicos ni restricciones. Todas las CI de partida derivan de la fuente central y los primeros tres inicios usan exactamente sus valores. Las tasas previas son semillas admisibles, no valores fijados. El archivo execution_contract.json guarda los diez valores de cada inicio antes de ejecutar, con fuentes y huellas.

## Presupuesto y controles

- Seis inicios; bloques CI de hasta 10 evaluaciones, tasas/factores de hasta 15 y conjunto de hasta 80. Dimensiones 3/7/10.
- Límites M3 compatibles con diez parámetros: hasta 1100 integraciones completas por inicio, 6600 globales y 1320 segundos de búsqueda. Fallos cuentan; nfev no equivale a integraciones cuando se calcula Jacobiano.
- Reserva de hasta 120 integraciones y 60 segundos de comprobación, incluyendo pruebas, verificación estricta y un Jacobiano local de diez parámetros. No perfiles, MCMC ni sensibilidad amplia.
- Transformaciones originales M3: simplex femenino con masa 1−Vf0−Cf0 y log1p para tasas/factores; no negatividad sin techos clínicos inventados. El cero pertenece al dominio.
- least_squares/trf, pérdida lineal, escalas y diferencias finitas originales, ftol=xtol=1e-7 y gtol=1e-6. LSODA rtol=1e-9/atol=1e-12, paso máximo 0.2 años; controles estrictos a 1e-11/1e-14 y cuadratura independiente.
- Selección M3: candidatos admisibles y estrictamente verificados; preferencia por convergencia conjunta, después menor J_bal y orden inicial para desempatar. Sin convergencia se etiqueta provisional; no se selecciona por proximidad a semillas. Aceptación numérica no implica aceptación epidemiológica.

Los ocho estados permanecen continuos, incluidos 2019 y 2022; sólo se reinician acumuladores anuales. Se conservan vacunación quinquenio_15_19 desde 2016, demografía constant_population_differentiated, eficacia, parámetros bibliográficos y cierres de 2021/2023. t=8 corresponde sólo al cierre de 2023. No se calcula ninguna historia anterior.

Se comparan referencias congeladas A (M1-B, Vf positivo), B (M1, Vf cero y CI libres), C (M1, CI fijas y Vf cero) y el nuevo D. No se reajustan A/B/C ni el M3 histórico utilizado como fuente numérica. D añade b2 respecto de B, mientras D frente a C cambia además la condición libre/fija de las CI; esas comparaciones no identifican por sí solas un efecto biológico de progresión.

Las pruebas previas bloquearán optimización y verificarán fuente central, semilla principal, diez coordenadas, libertad de CI, conservación/positividad, salto simultáneo de betas/progresiones en derivadas y acumuladores exactamente en 2019, identidad M1 si b2=1, continuidad, residuos, calendarios e integrales. Los logs y resultados anteriores se preservan mediante huellas. Se detendrá el trabajo al terminar D y su comparación científica.
