# Tr4 — Estado de resultados de calibración conjunta y validación temporal

Fecha: 9 de noviembre de 2026. Estado: fase 2A preparada; primer experimento pendiente de una decisión científica sobre transmisión masculina.

Este archivo registra el avance solicitado sin presentar resultados que todavía no existen. El contrato detallado está en el [protocolo](tr4_joint_calibration_protocol.md).

## 1. Preparación completada

- Entrenamiento: 2016–2021, con 23 observaciones femeninas; CC 2016 ausente y excluido.
- Validación: 2022–2023, ocho observaciones, fuera del objetivo y la selección de parámetros.
- Núcleo candidato: `(If0,L0,H0,beta_f,PL,PH,PrC)`, con estimación por bloques y comprobación conjunta propuestas.
- CI bibliográficas tratadas como referencias inciertas; no negatividad y balances explícitos.
- Vacunación `quinquenio_15_19`, demografía diferenciada, LSODA y observación por flujos anuales; sin cambios de ecuaciones.
- Rechazo de betas/progresiones derivadas de todo SICAM y de parámetros históricos calibrados con los años reservados como semillas del nuevo ajuste.
- Cierres propuestos en 2021 durante entrenamiento y en 2023 al final de validación, sin proyecciones 2024.
- Auditoría de dependencia demográfica y propuesta de promedios CC restringidos a 2017–2021.

Se verificaron por aritmética las escalas calculadas exclusivamente con entrenamiento:

| Indicador | Observaciones | Media de entrenamiento, casos |
|---|---:|---:|
| HPV femenino | 6 | 17903.833333333332 |
| LSIL | 6 | 25783.833333333332 |
| HSIL | 6 | 3803.1666666666665 |
| CC | 5 | 2797.2 |

Estas cifras son resúmenes de los datos, no errores de ajuste ni estimaciones epidemiológicas. La CI bibliográfica completa también se comprobó: suma femenina=1, suma masculina=1 y estados no negativos.

## 2. Ejecución y resultados disponibles

| Fase | Estado | Resultado real |
|---|---|---|
| 2A — Protocolo | Preparado; decisión masculina pendiente | Partición, objetivo, restricciones, entradas, pruebas futuras y presupuesto documentados |
| 2B — Implementación | No iniciada en esta ejecución | No se creó un calibrador nuevo ni se ejecutaron sus pruebas |
| 2C — Primer experimento | No ejecutado | No hay parámetros ajustados, convergencia o función objetivo optimizada |
| 2D — Validación | No ejecutada | No hay predicciones nuevas, RMSE, MAE ni selección basada en 2022–2023 |
| 2E — Interpretación de un ajuste | Pendiente | No puede concluirse todavía si el núcleo sigue razonablemente los años reservados |

No se ejecutaron mínimos cuadrados, máxima verosimilitud, MCMC, integraciones de Tr4 ni sensibilidad. No hay nuevos artefactos de calibración ni gráficas comparativas que puedan interpretarse como resultados del experimento.

## 3. Decisión necesaria para continuar

El núcleo de siete parámetros necesita un contexto para beta_m. El valor histórico procede de incidencia masculina sintética; las soluciones archivadas utilizaron también los años ahora reservados. Ninguno proporciona una referencia masculina independiente para el nuevo diseño.

El protocolo presenta tres alternativas concretas: una fuente externa compatible con Tr4; un escenario exploratorio transportado explícitamente de HITCH con beta_m=0.432 año⁻¹; o ampliar el conjunto candidato para estimar beta_m y examinar su compensación. El transporte de HITCH no se ha adoptado como supuesto: requiere aceptar expresamente la correspondencia entre una tasa entre parejas agrupada por sexos y el coeficiente poblacional de Tr4. [Malagón et al., 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8012224/).

La ejecución se detiene en este punto siguiendo la instrucción de consultar decisiones científicas indispensables antes de optimizar. La siguiente etapa utilizará únicamente el tratamiento masculino que se acuerde, conservará el presupuesto acotado y evaluará validación después de congelar la selección basada en entrenamiento.

No se modificaron las ecuaciones, los parámetros centrales, los datos SICAM, MATLAB, Tr6, Tr8 ni calibraciones anteriores.
