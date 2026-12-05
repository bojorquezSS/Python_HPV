# Tr4 — Auditoría previa: calibración con progresiones constantes

Fecha: 5 de noviembre de 2026. Alcance: viabilidad, componentes reutilizables y contrato de implementación. **No se ha implementado ni ejecutado la calibración completa de once parámetros.** Se realizaron únicamente comprobaciones algebraicas sobre funciones existentes, sin integrar trayectorias ni invocar optimizadores. No se consultaron fuentes nuevas.

## 1. Dictamen

La variante es técnicamente viable sin modificar las ocho ecuaciones científicas. `Tr4Parameters` ya acepta PL, PH y PrC instantáneas; el interpolador admite escalares. En el procedimiento de incidencias, el mismo objeto `p` se entrega a las derivadas y a los cinco flujos acumulados. Por tanto, proporcionar las tres constantes en ese objeto aplica la sustitución tanto al egreso/ingreso de compartimentos como al operador de observación.

El evaluador de 2B.2 no es reutilizable sin adaptación: su vector tiene seis parámetros, fija Vf0/Cf0/Im0, usa a_L y contiene Jacobianos y cotas de dimensión seis. La nueva variante necesita un evaluador y una transformación independientes. Las referencias anteriores serán solo semillas exploratorias, nunca observaciones, valores obligatorios o penalizaciones encubiertas.

La viabilidad numérica no demuestra que SICAM identifique los once parámetros. La principal incertidumbre científica es la separación entre stocks iniciales, transmisión y progresión a partir de eventos anuales. No se fijará después una CI para forzar una solución única.

## 2. Parámetros y restricciones matemáticas

Vector propuesto, con orden explícito:

`theta=(Vf0,If0,L0,H0,Cf0,Im0,beta_f,beta_m,PL,PH,PrC)`.

| Grupo | Tratamiento nuevo | Restricción |
|---|---|---|
| Vf0, If0, L0, H0, Cf0 | Cinco CI femeninas libres | No negativas; suma ≤1 |
| Im0 | CI masculina libre | 0≤Im0≤1 |
| Sf0, Sm0 | Derivadas del balance | Sf0=1−Vf0−If0−L0−H0−Cf0; Sm0=1−Im0 |
| beta_f, beta_m | Dos constantes libres | Finitas y ≥0 |
| PL, PH, PrC | Tres constantes libres durante 2016–2023 | Finitas y ≥0, en año⁻¹ |

Las tasas no son probabilidades anuales: no corresponde imponerles un techo de 1. Tampoco se trasladan las cotas anteriores de If0, los multiplicadores de anchor2016 o los techos numéricos 1000/10000 como límites científicos. No se introducen a_L, a_H ni a_C.

Para garantizar el simplex femenino pueden utilizarse cinco proporciones sucesivas `u_i∈[0,1]`: cada stock femenino libre recibe una fracción del remanente y Sf0 es el residuo. Im0 tiene su propia coordenada en [0,1]. No se reserva una fracción fija para Vf0 o Cf0. Las cinco tasas pueden optimizarse directamente en coordenadas no negativas con escalas explícitas, sin una cota superior epidemiológica inventada. El cero permanece admisible; una transformación puramente exponencial lo excluiría y no debe introducirse inadvertidamente.

Los puntos de frontera pueden hacer degenerada la transformación de simplex. El diagnóstico debe distinguir un Jacobiano mal condicionado por coordenadas de falta de información del modelo. No se recortan estados ni se renormalizan trayectorias. Los límites de cómputo y cualquier fallo por tasas extremadamente grandes deben registrarse, sin convertirlos silenciosamente en penalizaciones arbitrarias o cotas clínicas.

## 3. Qué permanece fijo inicialmente

| Entrada o convención | Valor/tratamiento | Justificación de conservarla |
|---|---|---|
| Ecuaciones y compartimentos | Sf,Vf,If,L,H,Cf,Sm,Im | Preservar la estructura autorizada de Tr4 |
| Recuperación | gamma_f=0.72; gamma_m=1.36 año⁻¹ | Aislar el cambio de progresión y CI respecto a las etapas previas |
| Regresiones | r_I=0.32; r_L=0.22 año⁻¹ | No ampliar las tasas libres sin autorización |
| Eficacia | eV=0.93 | Mantener la entrada existente |
| Vacunación | Calendario femenino histórico y k_f por tramo anual | Comparabilidad metodológica; Vf0 sí será libre |
| Egresos | J_df(t), J_dm(t), J_d(t) archivados | Conservar las demás entradas demográficas |
| Demografía | constant_population_differentiated, explícita | Mantener Nf=Nm=1 sin renormalización |
| Tiempo | Inicio de 2016 a inicio de 2024, t=0..8 | Incluir el año completo de 2023 |
| Cierre | Otros parámetros no vacunales en valores de 2023 durante [7,8] | No introducir proyecciones 2024 |
| Integración | LSODA, rtol=1e-9, atol=1e-12, paso máximo 0.05 años | Reutilizar tolerancias validadas; contrastar luego con 1e-11/1e-14 |

«Fijo» describe el alcance del experimento, no una afirmación de certeza epidemiológica. La aplicación de coberturas por cohorte a todo Sf y la equivalencia poblacional con SICAM siguen siendo supuestos pendientes.

Los ingresos efectivos **no son números fijos**: se mantienen las fórmulas existentes `Af_eff=df*(Nf−Cf)+d*Cf` y `Am_eff=dm*Nm`. Al liberar Cf0 cambia su trayectoria y puede cambiar Af_eff, sin estimar una nueva tasa de ingreso. A_f/A_m originales permanecen como referencias archivadas; no sustituyen esos balances efectivos.

Las tres progresiones son transferencias internas. Su sustitución consistente conserva las cancelaciones que dan `Nf'=Nm'=0`. Cambiar a constantes no exige modificar la formulación demográfica.

## 4. Datos, operador y objetivo

Se conservan los **31 residuos relativos**: HPV femenino, LSIL y HSIL en 2016–2023, y CC en 2017–2023. CC 2016 solo podrá mostrarse como referencia reconstruida. El indicador masculino derivado no se incorpora como observación independiente.

Con el mismo `p` en cada evaluación:

| Indicador | Flujo acumulado | Entrada consistente en las ecuaciones |
|---|---|---|
| HPV femenino | beta_f*(Im/Nm)*(Sf+(1−eV)*Vf) | Ingreso a If, incluidas infecciones residuales de vacunadas |
| HPV masculino, auxiliar | beta_m*((If+L+H)/Nf)*Sm | Ingreso a Im; fuera del objetivo |
| LSIL | PL*If | Salida de If y entrada a L |
| HSIL | PH*L | Salida de L y entrada a H |
| CC | PrC*H | Salida de H y entrada a Cf |

Los cinco acumuladores se mantienen auxiliares y se reinician anualmente. Las integrales se multiplican por el denominador SICAM del año y sexo correspondiente; en el objetivo los cuatro indicadores son femeninos. `r=(casos_simulados−casos_registrados)/casos_registrados`, `J=Σr²`. No se añaden términos de prevalencia, restricciones bibliográficas blandas, pérdidas robustas o pesos aprendidos durante el ajuste.

Liberar PL/PH/PrC elimina su uso como cocientes históricos obligatorios de los mismos objetivos. No demuestra que desaparezca toda reutilización de información: otras entradas demográficas conservan su construcción previa y no hay validación externa automática. Las CI anteriores no constituyen observaciones adicionales.

## 5. Componentes que se reutilizan y que deben adaptarse

| Componente existente | Decisión |
|---|---|
| `tr4/equations.py: derivatives` | Reutilizar sin modificar; recibe las tres tasas de `p` |
| `tr4/parameters.py: Tr4Parameters/Tr4ParameterSeries` | Reutilizar estructuras; copia local con PL/PH/PrC escalares y betas constantes |
| `stage2_diagnostics.py: balanced_state` | Reutilizar: admite precisamente Vf0,If0,L0,H0,Cf0,Im0 y calcula susceptibles |
| `stage2_diagnostics.py: simulate/incidence_flows/parameters_at` | Reutilizar integrador de ocho estados y cinco acumuladores, mismo `p` y convenciones temporales |
| `stage2_discrepancy_diagnostics.py: load_frozen` | Reutilizar datos y otras tasas; las CI devueltas solo son semillas, y las progresiones históricas no deben llegar al proveedor nuevo |
| `stage2_joint_least_squares.py: observation_mask` | Reutilizar la selección exacta de 31 registros |
| `stage2_pl_calibration.py: error_metrics` | Reutilizar para comparación por indicador, CC solo en sus siete años registrados |
| Evaluador, encode/decode, Jacobiano, semillas y registros de 2B.2 | Sustituir en un módulo nuevo: contienen fijaciones de CI, a_L, seis columnas y cotas que no corresponden al nuevo problema |
| `tr4/simulation.py: simulate` | No usar directamente como backend del objetivo: exige calendario 2016–2040 y no entrega los cinco acumuladores; sus defaults tampoco son los de esta calibración |

Propuesta de rutas independientes: `src/hpv/models/tr4/constant_progression_calibration.py`, `tests/test_tr4_constant_progression.py`, `results/tr4_constant_progression_calibration/run_<id>/` e informe `docs/tr4_constant_progression_calibration.md`. No existen aún como implementación completa de esta etapa.

## 6. Verificación previa realizada

Se ejecutó [la comprobación algebraica reproducible](../examples/tr4_constant_progression_consistency_audit.py), utilizando funciones existentes y una copia local con tasas escalares **sintéticas**, no estimadas: PL=0.2, PH=0.15, PrC=0.3 año⁻¹. Son puntos de prueba, no semillas obligatorias ni referencias epidemiológicas.

Se comprobaron 10 estados normalizados sintéticos en cinco tiempos, incluidos t=7.5 y t=8. En cada punto se perturbó por separado una progresión y se contrastó su efecto en ambas ecuaciones conectadas y en el flujo de eventos:

- **150 comprobaciones de transferencia consistentes**.
- Error máximo de transferencia en derivadas: 9.37e-17.
- Error máximo de transferencia en flujos observacionales: 1.22e-17.
- Error máximo de balance de derivadas poblacionales: 3.38e-16.
- **429 archivos anteriores con huellas preservadas**.

Esto verifica la compatibilidad de la sustitución con las funciones existentes; no verifica todavía la futura transformación de once parámetros, un optimizador, trayectorias integradas o identificabilidad. No se ejecutó solve_ivp ni mínimos cuadrados en esta auditoría.

Comando, con el entorno activo y una ruta nueva:

```powershell
python examples/tr4_constant_progression_consistency_audit.py --source results/tr4_stage2_initial_conditions/diagnostic_20261105 --output results/tr4_constant_progression_audit/otra_auditoria
```

[Resultados de las comprobaciones](../results/tr4_constant_progression_audit/audit_20261105/consistency_checks.json) y [tabla de las 150 transferencias](../results/tr4_constant_progression_audit/audit_20261105/rate_transfer_checks.csv).

## 7. Identificabilidad y comparación previstas

Hay posibles compensaciones PL–If0, PH–L0 y PrC–H0; beta_f–Im0; beta_f–Vf0; y entre transmisión en ambos sexos y el reservorio femenino. Cf0 no aparece directamente en q_C: su información procede de efectos indirectos sobre balance y demografía. Estas son razones para investigar sensibilidad, no demostraciones previas de no identificabilidad estructural.

Se necesitará un Jacobiano de residuos **31×11**, con diferencias finitas de pasos contrastados, tratamiento unilateral de fronteras, SVD en escalas físicas explícitas, diagnóstico separado de coordenadas, cosenos de columnas y comparación de soluciones multiinicio. 31 observaciones frente a 11 incógnitas no garantiza rango completo ni estimación precisa. Un rango numérico completo tampoco acredita unicidad global.

La incertidumbre de las trayectorias se describirá con las reconstrucciones de varias candidatas admisibles de errores próximos, separando convergidas y puntos de presupuesto. Pueden utilizarse márgenes de J del 1% y 5% como comparadores descriptivos predeclarados; sus envolventes no serán intervalos de confianza. Los stocks If/L/H/Cf y Bf deben mantenerse separados de los eventos anuales.

La comparación con 2B.2 usará sus predicciones archivadas y exactamente las mismas observaciones/métricas. **No se debe exigir que el modo constante reproduzca la trayectoria histórica de progresión variable.** Los modelos no están necesariamente anidados: tener once parámetros en lugar de seis no garantiza un J menor, porque se elimina la variación temporal de tres tasas.

Las cotas y conclusiones condicionales anteriores —incluida la cota sobre If0 deducida con PL histórica fija— no se trasladan automáticamente cuando PL es libre. No se fijará ninguna de las seis CI para mejorar artificialmente el condicionamiento.

## 8. Implementación, pruebas y presupuesto propuestos

Orden de trabajo posterior a esta auditoría:

1. Crear proveedor/evaluador independiente de once parámetros; sobreescribir explícitamente las tres progresiones antes de entregar `p` a las ecuaciones y acumuladores. Registrar cada tasa efectiva para descartar remanentes históricos o factores multiplicativos.
2. Probar codificación/decodificación y balance de todas las CI libres, constantes en fronteras anuales, máscara de 31 residuos, transferencias consistentes, ausencia de mutación y terminación por presupuesto.
3. Ejecutar multiinicio reproducible variando también Vf0/Cf0/Im0; usar soluciones anteriores solo como parte de las semillas. Evitar como única inicialización el estado sin infección/lesiones y tasas nulas, donde pueden desaparecer columnas de sensibilidad. Esto no excluye ceros del dominio.
4. Comparar convergencia, límites activos, errores de cada indicador, cambios interanuales y estabilidad con tolerancias estrictas. No convertir fallos numéricos en penalizaciones encubiertas.
5. Analizar sensibilidad y familias de soluciones antes de interpretar parámetros epidemiológicamente; presentar también trayectorias diferentes con errores próximos y resultados no convergidos.

Presupuesto inicial propuesto, a registrar antes del ajuste: ocho inicios, hasta 100 evaluaciones residuales/1300 simulaciones reales por inicio, 180 segundos por inicio y 1200 segundos globales de búsqueda principal. Después, hasta tres refinamientos cortos con tolerancias estrictas, 30 evaluaciones residuales/400 simulaciones y 120 segundos por refinamiento. Los cálculos del Jacobiano cuentan como simulaciones. Es un límite computacional, no una restricción de tasas o CI, y los agotamientos deben declararse.

**Estado de esta entrega:** auditoría y comprobaciones algebraicas completadas. La variante de once parámetros, sus pruebas de integración y la calibración completa quedan para la fase siguiente, después de presentar esta auditoría. No se modificaron MATLAB, ecuaciones o etapas anteriores; no se continuó con Tr6 ni Tr8.
