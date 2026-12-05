# Tr8: formulación matemática y adaptación centralizada

## Alcance y archivos

Solo se añaden los cuatro módulos de src/hpv/models/tr8:
- __init__.py: interfaz pública.
- parameters.py: adaptación de resultados centrales y entradas explícitas.
- initial_conditions.py: nueve estados iniciales propios y política masculina registrada.
- equations.py: nueve derivadas y rhs(t, state, parameters), sin integración.

Se añaden tests/test_tr8.py, snapshots MATLAB y manifiesto SHA-256 en
tests/fixtures/tr8, y esta documentación.
No se modifica Tr0, Tr4, Tr6, la base centralizada ni los originales MATLAB.
No se crean simulaciones, diagnósticos, figuras, main ni carpetas de resultados.

Fuentes: Matlab/10 - Trs/mod_Tr8HPV.m, main1_modelos_Tr.m, Set_CI.m y
Set_Compartimentos0Mod.m. El manifiesto registra estos originales y los hashes
de todos los archivos de producción Python previos a la entrega.
Los snapshots son fuentes de referencia; no contienen una segunda base de parámetros.

## Compartimentos y ecuaciones

Orden exacto: Sf, Vf, If, L, H, Cf, Sm, Vm, Im.
LSIL=L, HSIL=H. No hay recuperados explícitos.
La recuperación regresa a susceptibles.
Las seis ecuaciones femeninas son las de Tr6; Tr8 añade Vm y reemplaza
el submodelo masculino por:

    dSm = Am + omega*Vm + gammam*Im - (lambdam+km+dm)*Sm
    dVm = km*Sm - (lambdam*(1-eV)+omega+dm)*Vm
    dIm = lambdam*(Sm+(1-eV)*Vm) - (gammam+dm)*Im

Los denominadores y flujos son:

    Nf = Sf+Vf+If+L+H+Cf
    Nm = Sm+Vm+Im
    Nf_safe = max(Nf,eps)
    Nm_safe = max(Nm,eps)
    d = Jd
    df = Jdf
    dm = Jdm
    lambdaf = betaf*(Im/Nm_safe)
    lambdam = betam*((If+L+H)/Nf_safe)

El componente Vm se incluye en todos los cálculos de población masculina.
Se conserva una sola omega para ambos sexos, y también una sola eficacia eV.
Las tasas k_f y k_m son entradas distintas.
No se reemplaza la pérdida de protección por una dinámica de anticuerpos.
No hay recorte de estados, normalización automática ni corrección de ecuaciones.
Con Vm=0 y k_m=0 el submodelo se reduce a Tr6 para los mismos parámetros.

## Parametrización única y unidades

El adaptador solo consume CalculatedDataset de hpv.data, construido mediante
recalculate(original_dataset()). No abre bases .mat ni migra la base antigua.
No importa módulos de otros modelos ni duplica cálculos de ajuste/proyección/waning.

| Entrada Tr8 | Origen o composición | Unidad |
|---|---|---|
| A_f, A_m | Af, Am centrales | personas normalizadas/año |
| J_d | pf.d = mfAs-mCAs+muC | año⁻¹ según entradas centrales |
| J_df | pf.df | año⁻¹ |
| J_dm | pm.dm | año⁻¹ |
| PL, PH, PrC | progresión/proyecciones centrales | año⁻¹, convención original |
| gamma_f, gamma_m | gammaf, gammam | año⁻¹ |
| r_I, r_L | pf.rL, pf.rH | año⁻¹ |
| eV | pV.eV | adimensional |
| beta_f, beta_m | explicitas o calculadas con CI de Tr8 de 2016 | año⁻¹ |
| k_f, k_m | explicitas o escenario compartido de ambos sexos | año⁻¹ |
| omega | selección explícita de resultados centrales anuales | año⁻¹ |

Se utilizan directamente pf.d, pf.df y pm.dm centrales, sin abs ni division
por poblaciones dinamicas. muC se incluye una sola vez en d. Cf permanece hasta
el fallecimiento, incluso despues de los 49 anos; su entrada es PrC*H y su unica
salida d*Cf, sin Of ni df adicionales. Se conserva Cf en Nf. Son correcciones
respecto de MATLAB historico, cuyos snapshots permanecen sin modificar.

PL, PH y PrC conservan las series y el supuesto central de progresion poblacional
promedio mediante coeficientes efectivos. Las incidencias no se usan directamente
como beta. La vacunacion masculina, infeccion residual de vacunados y perdida de
proteccion son mecanismos propios conservados, no errores a eliminar.

### Betas especificas de Tr8

Con Nf=Sf+Vf+If+L+H+Cf y Nm=Sm+Vm+Im, los flujos de nuevas infecciones son:

- F_f=beta_f*(Im/Nm)*[Sf+(1-eV)*Vf].
- F_m=beta_m*((If+L+H)/Nf)*[Sm+(1-eV)*Vm].

calculate_beta_for_tr8(general) utiliza un estado fijo de referencia de 2016:

- D_f=[Sf0+(1-eV)*Vf0]*Im0/Nm0.
- D_m=[Sm0+(1-eV)*Vm0]*(If0+L0+H0)/Nf0.
- beta_f[y]=incidence_f[y]/D_f; beta_m[y]=incidence_m[y]/D_m.

Los vectores contienen 25 tasas anuales para 2016-2040. Se validan estados finitos
no negativos, totales positivos normalizados a uno y denominadores positivos,
sin eps. Reconstruyen incidencias en la referencia fija, no durante cualquier
trayectoria. Las CI son provisionales; no se implementan ajustes ni minimos cuadrados.

El modo predeterminado beta_mode="explicit" conserva entradas anteriores y
procedencia; beta pendiente sigue None. El modo optativo "tr8_calculated" rechaza
betas explicitas simultaneas. Las CI originales no se modifican. El calculo usa
por defecto la politica masculina matlab_original existente. Si Vm0 es distinto
de cero, esa politica puede producir Nm0 real distinto del declarado: se rechaza
la referencia inconsistente sin renormalizar. La alternativa existente se solicita
con reference_male_policy="population_consistent" en adapt_parameters, o
male_policy="population_consistent" en calculate_beta_for_tr8. La seleccion se
registra en metadatos. No se aplica automaticamente ni altera las CI originales.

### Vacunacion compartida y calendario

vaccination_schedule= recibe un VaccinationSchedule de hpv.utils con los 25 anos
ordenados 2016-2040 y copia tanto k_f como k_m. Admite historical_then_fixed y
fixed, casos predefinidos o coberturas personalizadas. Conserva OFFICIAL=0.9884
en 2018. No duplica coberturas ni la conversion; registra procedencia y periodo.
Rechaza combinar el escenario con k_f, k_m o vaccination_source explicitos.
Las llamadas explicitas siguen disponibles; None indica un parametro pendiente.

at_time(t) conserva 2016+t, interpolacion lineal con extrapolacion para betas y
otras series y seleccion previous para k_f y k_m. Omega conserva su seleccion
central explicita, unidades anuales y aplicacion compartida a ambos sexos.

## Selección de omega

OmegaSelection requiere explícitamente:
- group: A16/A18/B16/B18/C16/C18/D16/D18.
- alpha: un umbral central disponible; originalmente 0.01 o 0.05.
- variant: low, central, high.
- source: group o matlab_matrix.

Sin selección, omega queda pendiente. No hay grupo, umbral, variante ni rama
seleccionados de forma implícita.
source=group accede a los resultados por grupo.
source=matlab_matrix preserva las matrices centrales originales, incluidas
las sustituciones de B16 y D16 en las celdas centrales del primer umbral
de las matrices B18/D18.
Las variantes low/high originales son perturbaciones ±10%, no intervalos de
confianza calculados. Si cambian las configuraciones centrales, se consumen
los valores recalculados, sin reintroducir factores fijos en producción.

La misma omega elegida se aplica a mujeres y hombres; no se eligen dos grupos
distintos ni se infiere una tasa masculina a partir de otras mediciones.
La tasa se lee de resultados ya anuales; no se multiplica por 12 otra vez.
K de anticuerpos, t* y omega siguen separados en la parametrización central.
Las K históricas y las curvas lineales no sustituyen esos resultados.

La hipótesis original omega=1/t* no se redefine ni se recalcula en el adaptador.
La diferencia de nomenclatura pf.omegas frente a omegas_anuales se conserva
en la trazabilidad, pero el modelo Python exige resultados anuales explícitos.

## Condiciones iniciales masculinas: dos fórmulas claramente separadas

Las entradas son las CI revisadas de 2016, normalizadas a uno.
El vector utiliza Vf, If, L, H, Cf, Vm e Im de la base central.
Sf=N0F-(Vf+If+L+H+Cf).

### Referencia: matlab_original

El argumento male_policy tiene como referencia registrada matlab_original:

    Sm = N0M-Im
    Sm+Vm+Im = N0M+Vm

Set_CI.m comprueba n==7 en la rama Tr4/Tr6/Tr8; Tr8 tiene n==8, por lo que
no descuenta Vm al calcular susceptibles.
Esta inconsistencia se reproduce, sin normalizar ni truncar el resultado.

### Alternativa explícita: population_consistent

Solo si se solicita por nombre o mediante MaleInitialPolicy:

    Sm = N0M-(Vm+Im)
    Sm+Vm+Im = N0M

Esta es una alternativa declarada, no una corrección silenciosa ni el cambio de
la configuración de referencia. Las ecuaciones son las mismas en ambas políticas.

Tr8InitialConditions registra male_policy y notas sobre ambas fórmulas.
Expone male_population, male_balance_error, original_Sm y consistent_Sm para
inspeccionar la construcción sin modificar el estado.
Si el residuo susceptible elegido es negativo, se rechaza; no se recorta.
Las entradas ausentes se rechazan, no se convierten a cero como en Set_X0.

En la base revisada original Vm=0 y ambas políticas coinciden:

[0.9409056042577931, 0.027775595742206824, 0.024, 0.0062832, 0.0007176, 0.00031800000000000003, 0.95, 0.0, 0.05]


El año disponible es 2016 y las poblaciones nominales son N0F=N0M=1.
El constructor rechaza trasladar estas condiciones a otro año sin validación.
Con Vm=0.2 e Im=0.05 en una prueba sintética, la referencia genera
Sm=0.95 y total masculino=1.2; la alternativa explícita genera Sm=0.75
y total=1. Es un caso de prueba, no una propuesta de entrada epidemiológica.

Las prevalencias históricas prev* y las poblaciones de 100000 de la base
antigua no se mezclan con las condiciones revisadas. Sus diferencias ya están
documentadas en docs/tr4_formulation.md; aquí solo se conserva la procedencia
de las fórmulas y el orden de compartimentos.

## Ejemplo sin simulación

~~~python
from hpv.data import original_dataset, recalculate
from hpv.models.tr8 import (
    OmegaSelection, adapt_parameters, initial_conditions, rhs,
)

general = recalculate(original_dataset())
original = initial_conditions(general, male_policy="matlab_original")

# Inspección de la alternativa, solo por selección explícita.
consistent = initial_conditions(general, male_policy="population_consistent")
assert original.year == consistent.year == 2016

selection = OmegaSelection(
    group="A16", alpha=0.01, variant="central", source="matlab_matrix",
)

pending = adapt_parameters(general, omega_selection=selection)
assert pending.at_time(0).beta_f is None
assert pending.at_time(0).k_m is None

# Entradas sintéticas para probar la interfaz; no calibración epidemiológica.
parameters = adapt_parameters(
    general,
    beta_f=0.5, beta_m=0.8, beta_source="ejemplo sintético, sin calibración",
    k_f=0.1, k_m=0.15, vaccination_source="tasas sintéticas explícitas",
    omega_selection=selection,
)
dX = rhs(0.0, original.state, parameters)
assert dX.shape == (9,)
~~~

No se integra ni guarda ninguna trayectoria en este ejemplo.

## Pruebas y límites de equivalencia

tests/test_tr8.py añade 25 pruebas, entre ellas:
- Nueve derivadas mediante un balance independiente de transferencias y Fraction.
- Balances femeninos/masculinos y cancelación de vacunación/waning.
- Nueve estados base, eficacias 0/1, abs y denominadores protegidos por eps.
- Denominador masculino completo y contagio de Vm.
- Traslados k_m*Sm y omega*Vm con signos opuestos en los compartimentos correctos.
- La misma omega aplicada a ambos sexos; reducción a Tr6 con Vm=k_m=0.
- Condiciones iniciales originales y alternativas con Vm=0 y Vm>0,
  año, orden, unidades, dimensiones y ausencia de mutación.
- Adaptación de 25 años; previous para k_f/k_m, interpolación y extrapolación.
- Selecciones explícitas de omega por grupo/matriz, variantes, unidades anuales,
  discrepancias cruzadas y propagación de cambios.
- Parámetros pendientes, procedencia requerida y conservación por hashes del
  código anterior y los originales MATLAB referenciados.

Los valores de estados y tasas sintéticos de las pruebas no son datos migrados
ni calibraciones. Para el caso explícito de referencia de la prueba:

Derivadas: [0.009999999999999995, 0.051475, -0.038075, -0.013200000000000003, -0.0138, 0.023200000000000002, -0.05989999999999998, 0.115022, -0.030121999999999954]


No se ejecutó MATLAB ni se generaron nuevas referencias numéricas con él.
Los snapshots aseguran trazabilidad del fuente, no equivalencia numérica por sí solos.
La verificación independiente de derivadas utiliza balances racionales internos.
La comparación directa con derivadas generadas por MATLAB sigue pendiente.

El comentario interno de mod_Tr8HPV.m todavía dice «EDOs de Tr4-HPV».
También se mantienen las diferencias generales ya identificadas: campos d,
nombres rL/rH, celdas cruzadas de omega, y diferencias entre calc_flujos.m
y las ecuaciones. No se migra ni corrige calc_flujos en esta entrega.
No se evalúa aquí R0, mortalidad acumulada ni ninguna otra métrica.

## Actualizacion corregida y pruebas de equivalencia

Las 25 pruebas originales se adaptan a los egresos directos. Se agregan ocho
pruebas en tests/test_tr8_corrected.py de tasas, muC una sola vez, betas con Vm0
no nulo, ambos escenarios de vacunacion, balances y fronteras no negativas.
Con k_m=Vm=0 y parametros iguales, Tr8 reduce a Tr6, incluso con Vf distinto de
cero y poblaciones no unitarias. Si ademas k_f=Vf=0, reduce a Tr4 para cualquier
omega finita: ambos compartimentos vacunados permanecen cero.
Las pruebas no garantizan positividad de cualquier integrador o paso numerico.
No se recortan estados ni se renormalizan. Los hashes historicos no se actualizan.

~~~python
from hpv.utils import vaccination_schedule
from hpv.models.tr8 import adapt_parameters, OmegaSelection

schedule = vaccination_schedule(scenario="historical_then_fixed", case=4)
parameters = adapt_parameters(
    general, beta_mode="tr8_calculated", vaccination_schedule=schedule,
    omega_selection=OmegaSelection("A16", .01, "central", "group"),
)
~~~

El grupo de omega del ejemplo es una seleccion explicita, no un valor por defecto.

## Primera simulacion determinista de HPV y CC

tr8.simulation utiliza hpv.utils.integration.rk4_step con parametros ya construidos.
Se separan los cambios anuales de k_f y k_m y se usa el limite izquierdo en la
etapa final del intervalo, sin modificar at_time ni las ecuaciones. No se aplican
recortes, abs a estados ni renormalizacion. La politica masculina y el estado de
referencia calculado de beta deben coincidir con las CI entregadas al simulador.

examples/tr8_deterministic.py ejecuta 2016-2040, CI originales (Vm0=0), modo
tr8_calculated, historical_then_fixed caso 0 y pasos 0.1/0.05/0.025. Exige los
cuatro criterios de omega explicitamente; no existe seleccion predeterminada.
La primera ejecucion autorizada usa A16, alpha=0.01, central, group; recupera el
valor exacto de los resultados centrales. No cambia las CI ni parametros.

~~~powershell
.venv/Scripts/python.exe -B examples/tr8_deterministic.py --omega-group A16 --omega-alpha 0.01 --omega-variant central --omega-source group --output docs/tr8_figures
~~~

Se exportan tres CSV de estados, parameters.csv, validation.json,
convergence_check.json y seis figuras PNG/SVG: estados femeninos y masculinos,
totales, betas, ambas tasas vacunales y ambas contribuciones omega*V.
El ejemplo compara tambien las trayectorias con Tr6 usando parametros efectivos
iguales y la misma malla. Ante una diferencia mayor de 1e-12 se detiene para
investigar sin alterar ecuaciones. Vm debe permanecer cero en este caso.

Los residuos de balance y transferencias se calculan mediante derivadas del
modelo; no son cotas del error global de integracion. La no negatividad se
comprueba con tolerancia 1e-12. Las pruebas incluyen convergencia, reproducibilidad,
calendario, alineacion de referencia y equivalencia dinamica Tr8-Tr6. Estos
resultados no constituyen validacion epidemiologica ni estimacion retrospectiva.
