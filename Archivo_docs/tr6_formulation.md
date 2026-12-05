# Tr6: formulación matemática y adaptación centralizada

## Alcance

Se crean exclusivamente __init__.py, parameters.py, initial_conditions.py y
equations.py en src/hpv/models/tr6/, más pruebas, snapshots de fuente y esta guía.
Se incorpora un simulador determinista RK4 y un ejemplo reproducible, cuya
ejecucion exige una seleccion explicita de omega; no se establece una por defecto.
Tr0, Tr4, hpv/data, hpv/parameters y los originales MATLAB no se modifican.
Tr8 queda fuera de esta actualizacion.

Fuentes leídas: Matlab/10 - Trs/mod_Tr6HPV.m, main1_modelos_Tr.m,
Set_CI.m y Set_Compartimentos0Mod.m. Sus snapshots y hashes se conservan en
tests/fixtures/tr6. El manifiesto también registra los hashes de todos los
archivos Python de producción anteriores a esta entrega.
Los snapshots son código de referencia, no otra base de parametrización.

## Ecuaciones propias y diferencia respecto a Tr4

Orden: Sf, Vf, If, L, H, Cf, Sm, Im. Son ocho compartimentos.
L=LSIL, H=HSIL. No hay recuperados explícitos ni vacunados masculinos.
Tr6 mantiene sus ecuaciones y constructor inicial propios, sin importar
ecuaciones, tipos o adaptadores de Tr0/Tr4.

Respecto a Tr4, solo cambian dos ecuaciones:

- dSf = Af + omega*Vf + gammaf*If - (lambdaf+kf+df)*Sf.
- dVf = kf*Sf - (lambdaf*(1-eV)+omega+df)*Vf.

La pérdida de protección es un traslado femenino Vf → Sf; no crea ni elimina
población. Con omega=0 y los mismos parámetros explícitos se recuperan las
derivadas de Tr4. Cero solo se utiliza explícitamente en las pruebas; nunca es
el valor por defecto de un parámetro pendiente.

Las otras seis ecuaciones mantienen exactamente los términos de mod_Tr6HPV.m.
En particular, lambdam utiliza If+L+H; se conserva recuperación If → Sf,
regresiones L → If y H → L, y progresión If → L → H → Cf.
Los egresos son tasas centrales directas: d=J_d, df=J_df y dm=J_dm,
sin abs ni division por poblacion. No se recortan estados ni se renormalizan.
r_I recibe pf.rL y r_L recibe pf.rH.
El encabezado interno original dice «EDOs de Tr4-HPV» aunque la función es Tr6;
es una discrepancia textual preservada en el snapshot.

## Fuente única de parámetros y composiciones

adapt_parameters(general, ...) recibe CalculatedDataset generado por
recalculate(original_dataset()). No abre .mat, no incorpora valores de
BD_2016a2040.mat antiguo, no recalcula ajustes de anticuerpos ni calibra beta.
Selecciona las series centrales 2016–2040 y los parámetros fijos disponibles.

| Adaptación | Origen | Unidades conservadas |
|---|---|---|
| A_f, A_m | Af, Am centrales | personas normalizadas/año |
| J_d | pf.d = mfAs-mCAs+muC | año⁻¹ de las entradas centrales |
| J_df | pf.df | año⁻¹ |
| J_dm | pm.dm | año⁻¹ |
| PL, PH, PrC | progresión/proyecciones centrales | año⁻¹ según convención original |
| gamma_f, gamma_m | gammaf, gammam | año⁻¹ |
| r_I, r_L | pf.rL, pf.rH | año⁻¹ |
| eV | pV.eV | adimensional |
| beta_f, beta_m | explicitas o calculadas con CI fijas de Tr6 de 2016 | año⁻¹ |
| k_f | explicita o escenario compartido | año⁻¹ |
| omega | selección explícita de resultados anuales centrales | año⁻¹ |

J_d reutiliza pf.d central, con muC una sola vez. Cf conserva mujeres hasta
el fallecimiento incluso despues de los 49 anos: no se incorpora Of ni df como
salida adicional. La entrada a CC es PrC*H y se conserva Cf en Nf. Esta correccion
difiere del MATLAB historico, que excluia muC y dividia abs(J) entre poblaciones.

PL, PH y PrC conservan las series centrales y el supuesto de coeficientes
efectivos de progresion poblacional promedio: cocientes adimensionales de casos
nuevos, interpretados operacionalmente como tasas anuales, no probabilidades
individuales ni estimaciones longitudinales. Las proyecciones son escenarios.

incidence_f e incidence_m se guardan separadas; no se interpretan directamente
como coeficientes de transmision. El modo predeterminado beta_mode="explicit"
conserva las entradas y procedencia anteriores; sin beta suministrada sigue None.
El modo optativo "tr6_calculated" calcula los dos vectores anuales con las CI
centrales de Tr6 de 2016 y las fuerzas propias de infeccion por HPV:

- D_f = [Sf0+(1-eV)*Vf0]*Im0/Nm0.
- D_m = Sm0*(If0+L0+H0)/Nf0.
- beta_f[y] = incidence_f[y]/D_f; beta_m[y] = incidence_m[y]/D_m.

Son las mismas expresiones que Tr4 porque los flujos de nuevas infecciones
coinciden; omega solo transfiere Vf a Sf y no entra en dichos denominadores.
No hay dependencia de produccion entre modelos. Las CI actuales son provisionales;
se reconstruyen incidencias en el estado fijo, no a lo largo de toda trayectoria.
No se recalculan betas en rhs ni se implementa estimacion retrospectiva.

vaccination_schedule= admite el contenedor compartido de hpv.utils con calendario
completo 2016-2040 y utiliza solo k_f. Rechaza combinarlo con k_f o su fuente
explicitos. No duplica coberturas ni conversiones; conserva OFFICIAL=0.9884 en
2018 y la procedencia del escenario. Omega conserva su seleccion independiente.
None significa pendiente; derivatives/rhs rechazan parametros pendientes.

at_time(t) conserva calendario 2016+t, interpolación lineal y extrapolación
para parámetros; k_f utiliza previous y extrapolación.
Un valor beta/k escalar explícito es constante y un vector tiene 25 valores
alineados con los años centrales. Omega es constante, como pf.omega original.
No se impone continuidad artificial en 2024.
No se afirma validación de extrapolaciones fuera de 2016–2040.

Se reutiliza el cálculo de hpv.data/hpv.parameters y sus resultados de waning;
no hay fórmulas de ajuste, t* u omega duplicadas dentro de Tr6.
No se crea una dependencia entre modelos para compartir sus formulaciones.
Las operaciones NumPy no requieren Matplotlib ni un integrador.

## Selección explícita de omega

OmegaSelection exige cuatro argumentos, todos explícitos:

- group: A16, A18, B16, B18, C16, C18, D16 o D18.
- alpha: un umbral de la configuración central actual; originalmente 0.01 o 0.05.
- variant: low, central o high.
- source: group o matlab_matrix.

No se selecciona por defecto ni grupo, ni umbral, ni variante, ni rama.
Si se omite omega_selection, el parámetro queda None y no se evalúan derivadas
hasta definirlo. El adaptador no permite introducir una omega numérica que
evite la procedencia central; los escalares de Tr6Parameters sirven para
pruebas explícitas de las ecuaciones.

### Rama group

Selecciona directamente omega_low_annual, omega_annual u omega_high_annual
del grupo solicitado. Los factores originales son 0.9, 1 y 1.1; no son
intervalos de confianza estimados. Si se modifican las configuraciones centrales,
se utilizan los resultados recalculados correspondientes.

### Rama matlab_matrix

Selecciona una celda de las matrices anuales centrales:
Omega_Mujeres_HPV16, Omega_Mujeres_HPV18,
Omega_Ninnas_HPV16 u Omega_Ninnas_HPV18.
Cada grupo tiene dos filas (umbrales) y las columnas low/central/high.
Las rutas de metadatos usan índices Python desde cero.

Esta rama preserva las celdas cruzadas del código original:
para B18 y D18, el valor central del primer umbral procede respectivamente
de B16 y D16. La rama group no tiene esa sustitución; la elección de rama
no es automática ni se corrige la matriz.

El main original selecciona pf.omegas(1,2) y pf.omegas(3,2), Aw1 y Bw1.
Su correspondencia estructural revisada se obtiene explícitamente con A16/B16,
alpha=0.01, variant=central, source=matlab_matrix.
Los valores antiguos no se trasladan. Los valores revisados pueden diferir.

### Unidades e interpretación

select_omega lee exclusivamente resultados ya anuales: no vuelve a multiplicar
por 12 ni confunde la constante de anticuerpos K [mes⁻¹] con omega [año⁻¹].
Las mediciones, K, t* y omega siguen separadas en la base central.

Se conserva la hipótesis original: t*=ln(1/alpha)/K y omega=1/t*, según
el procedimiento previamente migrado. No se introduce una nueva interpretación
probabilística de la pérdida de protección ni se recalculan esas fórmulas aquí.
Las K históricas de las curvas, las variantes lineales y las mediciones
no se utilizan como sustitutos implícitos del resultado de ajuste/protección.

En la rama matriz A16/B16 central al 1 %, los resultados actuales son:

- A16: 0.1049050070589741 año⁻¹.
- B16: 0.1967471761661783 año⁻¹.

## Condiciones iniciales

Constructor propio desde general.initial_conditions, año 2016, N0F=N0M=1,
escala de personas normalizadas. Orden: Sf,Vf,If,L,H,Cf,Sm,Im.

Sf = N0F-(Vf+If+L+H+Cf); Sm=N0M-Im.
Se conserva la vacunación femenina inicial; omega no modifica estas entradas.
No hay Vm en Tr6; si se introduce CI_Vm en un escenario central, no se añade
a este modelo ni se resta de Sm. Esta es la construcción propia de Tr6.
No se sustituyen entradas faltantes por ceros.

Vector revisado obtenido: [0.9409056042577931, 0.027775595742206824, 0.024, 0.0062832, 0.0007176, 0.00031800000000000003, 0.95, 0.05]


Los nombres históricos prevIf/prevIm/prevLs/prevHs/prevCC/prevVf/prevVm se
empleaban multiplicados por N0F/N0M en Set_CI. La base antigua tenía
poblaciones de 100000 y otras prevalencias; esa parametrización no se instala
ni se mezcla con las condiciones revisadas.
Las diferencias históricas documentadas en docs/tr4_formulation.md siguen
siendo aplicables. La inconsistencia masculina de Tr8 queda para esa entrega.

## Ejemplo, sin simulación ni calibración

~~~python
from hpv.data import original_dataset, recalculate
from hpv.models.tr6 import (
    OmegaSelection, adapt_parameters, initial_conditions, rhs,
)

general = recalculate(original_dataset())
ci = initial_conditions(general)

pending = adapt_parameters(general)
assert pending.at_time(0).omega is None
assert pending.at_time(0).beta_f is None

selection = OmegaSelection(
    group="A16", alpha=0.01, variant="central", source="matlab_matrix",
)

# Valores sintéticos para probar la interfaz; no calibración epidemiológica.
parameters = adapt_parameters(
    general, omega_selection=selection,
    beta_f=0.5, beta_m=0.8, beta_source="ejemplo sintético, sin calibración",
    k_f=0.1, vaccination_source="tasa sintética explícita",
)
dX = rhs(0.0, ci.state, parameters)
assert dX.shape == (8,)
~~~

La función rhs solo evalúa las derivadas; no integra ni guarda resultados.

## Pruebas y límites de validación

tests/test_tr6.py conserva 20 pruebas adaptadas a la formulacion corregida:
- Ocho derivadas contra un balance independiente de transferencias con Fraction.
- Signo y localización exactos del traslado omega*Vf y conservación poblacional.
- Equivalencia con Tr4 cuando omega=0, sin dependencia Tr4 en producción.
- Ocho estados base, eficacia 0/1, denominadores cero/negativos/pequenos y tasas directas sin abs.
- Condiciones iniciales, orden, unidades, datos ausentes y copias independientes.
- Adaptación de 25 años, interpolación/extrapolación y vacunación previous.
- Las 48 selecciones por grupo y las 48 selecciones de matrices
  (8 grupos × 2 umbrales × 3 variantes), incluidas celdas cruzadas.
- Unidades anuales frente a tasas mensuales y t* de la base.
- Parámetros pendientes, elecciones inválidas, propagación de cambios de entrada.
- Hashes de fuentes MATLAB y preservación de todos los módulos anteriores.

Los datos explícitos de la prueba de derivadas son sintéticos, no resultados
de simulación ni calibraciones. Con omega=0.07 año⁻¹ y Vf=0.1, la diferencia
respecto a omega=0 es +0.007 en dSf, -0.007 en dVf y cero en los otros seis.
tests/test_tr6_corrected.py incorpora ocho pruebas adicionales de tasas centrales,
muC una sola vez, betas anuales, flujos de referencia, vacunacion compartida,
selecciones invalidas, balances y direccion de las derivadas en las fronteras
del dominio no negativo. Compara las derivadas reducidas con Tr4 en varios
estados admisibles y poblaciones no necesariamente unitarias, k_f=Vf=0 y omega
finita. Vf permanece cero y los siete estados compartidos coinciden.
Estas pruebas no garantizan positividad de cualquier integrador o paso temporal.
No se implementan reconstruccion retrospectiva ni minimos cuadrados.
Los hashes y snapshots historicos no se actualizan; se reportan sus discrepancias.

No se ejecutó MATLAB ni se generaron referencias numéricas nuevas en él.
La validación independiente de derivadas es algebraica y numérica interna,
no una afirmación de equivalencia directa con salidas MATLAB.
Las bases antiguas BD_C*.mat no validan una simulación con entradas revisadas.
No se crea ninguna carpeta de ejecución ni resultado de simulación de Tr6.

## Ejemplo de parametrizacion corregida

~~~python
from hpv.data import original_dataset, recalculate
from hpv.utils import vaccination_schedule
from hpv.models.tr6 import adapt_parameters, OmegaSelection

general = recalculate(original_dataset())
schedule = vaccination_schedule(scenario="historical_then_fixed", case=0)
parameters = adapt_parameters(
    general, beta_mode="tr6_calculated", vaccination_schedule=schedule,
    omega_selection=OmegaSelection("A16", .01, "central", "group"),
)
~~~

La seleccion A16 del ejemplo es explicita, no un valor predeterminado. Para la
comparacion reducida se utiliza k_f=0 explicito y estados Vf=0; el caso historico
mas fijo cero no equivale a vacunacion nula durante todo el calendario.

## Simulacion determinista preparada, pendiente de elegir omega

tr6.simulation.simulate recibe parametros y CI ya construidos y utiliza
hpv.utils.integration.rk4_step. Conserva los cambios anuales de k_f mediante
subintervalos y el limite izquierdo en la etapa final de cada intervalo.
No modifica ecuaciones, CI ni parametros y no recorta ni renormaliza estados.
validate_result comprueba finitud, no negatividad con tolerancia de 1e-12,
balances algebraicos y el traslado omega*Vf. Los residuos de balances se evaluan
con las derivadas; no representan una cota del error de integracion.

examples/tr6_deterministic.py prepara 2016-2040, beta_mode="tr6_calculated",
CI originales, historical_then_fixed caso 0 y RK4 dt=0.1/0.05. El caso conserva
la historia de vacunacion hasta 2023 y k_f=0 desde 2024. Solo ejecuta al recibir
los cuatro criterios de OmegaSelection; sin ellos no crea carpetas ni figuras.
No existe una seleccion predeterminada para el estudio.

Opciones centrales disponibles:

- Grupo: A16, A18, B16, B18, C16, C18, D16 o D18.
- Umbral alpha: 0.01 o 0.05.
- Variante: low, central o high; perturbaciones, no intervalos de confianza.
- Procedencia: group o matlab_matrix; no se fusionan ambas ramas.

Consultar los valores sin simular:

~~~powershell
.venv/Scripts/python.exe -B examples/tr6_deterministic.py --list-omega
~~~

Cuando el usuario elija, se proporcionaran --omega-group, --omega-alpha,
--omega-variant y --omega-source. La exportacion preparada genera CSV de
estados y parametros, validation.json con seleccion y procedencia, y seis
figuras PNG/SVG en docs/tr6_figures: estados femeninos, masculinos, totales,
betas, k_f y contribucion omega*Vf. No sobrescribe una carpeta no vacia.

Las cinco pruebas de tests/test_tr6_simulation.py usan parametros sinteticos
identificados expresamente como pruebas, incluida una solucion analitica de
perdida de proteccion. No constituyen ejecucion del escenario epidemiologico
con una seleccion central arbitraria ni validacion epidemiologica.
