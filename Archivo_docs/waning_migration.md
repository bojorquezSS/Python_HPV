# Waning: migración fiel de anticuerpos y pérdida efectiva de inmunidad

## Alcance y fuentes

Esta entrega añade exclusivamente waning.py y sus pruebas. No implementa
projections.py ni modifica demography.py, transmission.py o progression.py.
No cambia la interpretación de omega ni introduce un modelo probabilístico.

Referencias originales:
- BD_param.m: títulos, límites, tiempos de medición, t_peak y r.
- Decaimiento_D_Anticuerpos.m: datos específicos de ajuste, polyfit,
  A0, K, umbrales Ac, tiempos, omega, variantes y matrices.
- CaidaDeAnticuerpos.m: umbrales de visualización, curvas con K almacenadas y cruces.
- Omega_Anual.m: omega_anual = 12 * omegas.
- f_modeloCaida.m: variante lineal con punto final exponencial.
- f_Graf_CaidaAnticuerpos.m y VS: unidades y referencias R491/R492.
- Auto_CaidaDeAnticuerpos.m: ejemplo de uso antiguo; no se migra su llamada errónea.

Snapshots íntegros de todos los scripts de carpeta 4 y de sus tres .mat:
tests/fixtures/waning/matlab4. La copia de BD_omegas.mat de carpeta 9 está en
matlab9. El manifest identifica origen, tamaño y SHA-256, incluidos los hashes
de los módulos anteriores. No se ejecutó MATLAB ni se regeneraron sus bases.

Fuente externa citada: Drive/BD/Mias/INSP y
INSP - Titulos de anticuerpos, hojas ABCD - Ln. No se consultó la hoja remota
ni se inventaron sus referencias bibliográficas.

## Grupos, mediciones y límites

A/B: 18–24 años; C/D: 9–10 años. A/C: vacunación meses 0,1,6.
B/D: meses 0,6,60. Cada grupo tiene HPV16 y HPV18.
original_measurements() devuelve GTM, ICL e ICH de los ocho grupos, sin alterar
valores ni límites. No se recalculan intervalos a partir de información ausente.
Unidades GTM: EU/mL según el graficador principal; el graficador VS pregunta
«¿Unidades ELISA?», texto conservado en el snapshot.

- td.m = [0,7,21,48,61]; td.n = [7,21,48,61].
- tf.m = [0,7,21,48]; tf.n = [7,21,48].
- t_peak = 7 meses; r = 3/t_peak.
- Se conservan los valores de booster; no se incorporan al ajuste que los excluye.

## Separación de API y significado

| API | Contenido | Procedencia |
|---|---|---|
| original_measurements() | GTM, ICL, ICH, td, tf | BD_param.m / BD_params.mat |
| original_fit_inputs() | Tiempos y títulos específicos de regresión | Decaimiento_D_Anticuerpos.m |
| fit_exponential_decay() | p, lnA, K_monthly, A0 | Ajuste calculado en Python |
| exponential_curve(A0,K,t) | A0*exp(-K*t), sin desplazamiento implícito | Ecuación del ajuste |
| calculate_waning(fit) | Ac, t*, omega, variantes, matrices | Hipótesis efectiva original |
| legacy_decay_rates_monthly() | Ocho K almacenadas históricas | k_8Grupos.mat |
| measured_protection_thresholds() | Umbrales relativos al máximo de dos mediciones | CaidaDeAnticuerpos.m |
| legacy_antibody_curves() | Curvas de visualización con K históricas por defecto | CaidaDeAnticuerpos.m |
| linear_decline_curve() | Interpolación lineal; no sustituye al exponencial | f_modeloCaida.m |

Ninguna función de cálculo lee .mat en ejecución. Las K almacenadas se
transcriben como entradas con procedencia explícita, no se presentan como
resultados del ajuste actual. Todas las estructuras de entrada se devuelven
como copias independientes.

## Ajuste y protección: ecuaciones originales separadas

~~~text
lnA = log(titulos)
p = polyfit(t, lnA, 1)
K = -p[0]
A0 = exp(p[1])
A(t) = A0 * exp(-K*t)
alpha = [0.01, 0.05]
Ac = alpha * A0
t_star = (1/K) * log(A0/Ac)
omega = 1/t_star
omega_low = 0.9 * omega
omega_high = 1.1 * omega
~~~

Se mantiene la secuencia de operaciones de MATLAB para t_star, aunque sea
algebraicamente igual a log(1/alpha)/K. No se añade el mes 7 a t_star para
obtener omega, ni se propone otro modelo de pérdida de protección.
Las variantes son perturbaciones ±10 %, no intervalos de confianza estimados.

Unidades:
- K_monthly: mes^-1; A0 y Ac: EU/mL.
- t_star_months: meses; t_star_years = t_star_months/12.
- omega_monthly y variantes: mes^-1.
- omega_annual y variantes: año^-1, multiplicando exactamente por 12.
- La conversión anual de tiempos y de todas las tasas se expone explícitamente;
  el original aplica la conversión a omegas en Omega_Anual.m y carpeta 9.

Las matrices de cuatro filas ordenan: primer grupo alpha1/alpha5, segundo
grupo alpha1/alpha5. Columnas: omega_low, omega, omega_high.
omegas es exclusivamente Omega_Mujeres_HPV16, como el save original.

## Curvas de visualización y variante lineal

legacy_antibody_curves() usa el tiempo 7:150 meses y las K de k_8Grupos.mat:
- A/B: GTM[1] * exp(-K*(t-7)).
- C/D: GTM[0] * exp(-K*t), sin desplazar por el pico.
- Umbrales 1/5 % del máximo de las dos primeras mediciones, no del A0 ajustado.
- R491: rango natural 7–64 EU/mL.
- R492: nivel 14.6 EU/mL asociado a protección parcial y reducción de riesgo
  de reinfección cercana a 30–36 %, según el comentario original.
- t_cross sólo para A16/B16/C16/D16. Se preserva el +7 incluso en C/D.

linear_decline_curve() conserva:
~~~text
t_peak = 7
t_fin = t[-1]
GTM_final = GTM_peak * exp(-K*(t_fin-t_peak))
model = GTM_peak + (GTM_final-GTM_peak)*(t-t_peak)/(t_fin-t_peak)
~~~

## Discrepancias conservadas sin corrección

1. Los ocho K de k_8Grupos.mat y BD_params.mat coinciden entre sí, pero todos
   difieren del ajuste del script actual. No hay generador local que explique
   esos valores. Se conservan separados, sin actualizarlos silenciosamente.
2. BD_omegas.mat sí concuerda con el ajuste actual A16/B16. Las copias de
   carpetas 4 y 9 son idénticas byte a byte y la parametrización revisada
   almacena esa matriz multiplicada por 12.
3. Mediciones: último mes 61; ajuste: 60. No se unifican.
4. C16: GTM inicial 17861 en BD_param.m/BD_params.mat y 17891 en el ajuste.
5. A0 es la exponencial del intercepto extrapolado por polyfit, no necesariamente
   el título medido del pico. No se fuerza coincidencia ni se recentran tiempos.
6. Los umbrales Ac del ajuste usan A0; los de visualización usan max(GTM[0:2]).
   Se mantienen dos funciones y estructuras para evitar confundirlos.
7. Las curvas C/D no se desplazan por t_peak, pero sus t_cross sí incluyen +7.
   No se fuerza que ese valor sea el cruce efectivo de la curva dibujada.
8. Omega_Mujeres_HPV18[2,1] usa omega.B16[0] y
   Omega_Ninnas_HPV18[2,1] usa omega.D16[0], índices Python.
   Se preservan las mezclas de genotipo; el centro de B18 puede incluso quedar
   fuera de los extremos 0.9/1.1 de su propia tasa.
9. Algunos comentarios nombran mal grupo/genotipo; omega_high está descrito
   como pérdida «más lenta», aunque se multiplica por 1.1. Se preserva la
   operación y se registran los textos originales en los snapshots.
10. Auto_CaidaDeAnticuerpos llama al graficador con una firma antigua.
    No se ejecuta ni se crea una adaptación gráfica en esta entrega.
11. No se implementan cruces HPV18 comentados ni aumentos de booster sugeridos
    como ideas: no son cálculos activos del original.

## Pruebas y uso

~~~powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
~~~

~~~python
from hpv.parameters.waning import (
    original_measurements, fit_exponential_decay, calculate_waning,
    legacy_antibody_curves, linear_decline_curve,
)

measured = original_measurements()
fit = fit_exponential_decay()
waning = calculate_waning(fit)
print(fit.K_monthly["A16"])
print(waning.t_star_months["A16"])  # alpha 1 % y 5 %
print(waning.omega_annual["A16"])
legacy = legacy_antibody_curves()  # K almacenadas, no las del ajuste
~~~

El paquete debe estar instalado o src en PYTHONPATH para ese ejemplo.
Las referencias independientes incluyen bases MATLAB existentes y regresión
por ecuaciones normales de mínimos cuadrados en Decimal de 80 dígitos.
Se usa log(1/alpha)/K en la referencia Decimal de t*, distinta de la secuencia
numérica A0/Ac de producción. No se toma la salida Python como valor esperado.
Tolerancias: rtol=1e-12, atol=1e-14; mediciones y hashes se comparan exactamente.
