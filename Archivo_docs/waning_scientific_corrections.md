# Correcciones científicas autorizadas de anticuerpos HPV

## Alcance

Se corrige únicamente C16=17861 en los títulos de ajuste, las celdas centrales
B18/D18 de matrices HPV18, y el origen temporal de las curvas C/D. K se estima
con los tiempos existentes [7,21,48,61] para A/C y [7,21,48] para B/D. No se cambia
polyfit, ninguna otra medición ni los IC. K es decaimiento mensual de anticuerpos;
omega es la tasa efectiva de pérdida de protección derivada del umbral supuesto.

Al leer los archivos guardados, MATLAB todavía contenía 17891 en el ajuste y
también en BD_param.m. Se corrigieron ambos a 17861 bajo la autorización del
usuario. B18 ya estaba corregido en el script MATLAB; D18 se corrigió ahora.
Python conserva el resto de asignaciones. Las celdas dependientes de C16 se
recalculan naturalmente por el cambio de entrada, no por nuevas asignaciones.

## Calendario del estudio

A/B: [0,7,21,48,61]. C/D: [7,21,48,61]. No se añade medición basal para C/D.
La amplitud P se selecciona de GTM en el mes 7: segunda posición para A/B,
primera para C/D. Por ello todas las curvas usan P*exp(-K*(t-7)).
Los cruces existentes HPV16 usan 7+log(P/U)/K, con U igual al umbral relativo
de 1 % ya implementado. Los tests evalúan la curva en ese instante real, sin
redondearlo a un mes entero.

t_star del ajuste y t_cross gráfico permanecen separados: el primero usa
Ac=alpha*A0 y su procedimiento original; el segundo utiliza P medido y el
calendario gráfico del estudio. No se cambia omega a 1/(t_star+7).

## Referencias reales de MATLAB

tests/fixtures/waning_scientific_20261028 contiene las fuentes corregidas,
fit_reference.mat, curves_reference.mat y copias nuevas de las bases generadas.
Se ejecutaron copias locales de Decaimiento_D_Anticuerpos.m y BD_param.m con
MATLAB R2021a, guardando sus resultados exclusivamente en esa carpeta nueva.
No se sobrescribieron los MAT originales ni snapshots anteriores.

El primer ejecutor produjo ajuste y bases, pero su bloque de curvas necesitó
incluir la lista grupos. Se conserva esa primera versión y su log; un segundo
ejecutor generó correctamente curvas y cruces HPV16. Los bloques numéricos
son copias literales del script MATLAB corregido. No se ejecutó el bloque
HPV18 inválido ni se eligió un umbral para él. El ejecutor completo quedó
documentado con la lista original de grupos.

decimal_reference.json aporta además una referencia independiente de 80
dígitos desde las entradas del script. comparison_before_after.json conserva
las diferencias numéricas. Los manifiestos nuevos verifican integridad de
nuevos archivos; no se actualizan los hashes históricos para hacer pasar tests.

## Pendiente explícito

CaidaDeAnticuerpos.m conserva las cuatro asignaciones activas HPV18 que usan
protect.alpha.A18/B18/C18/D18, estructura no definida. Solución mínima propuesta:
comentar únicamente esas cuatro líneas para poder ejecutar las figuras HPV16.
No se aplicó. La decisión de umbral y representación de cruces HPV18 queda pendiente.

Auto_CaidaDeAnticuerpos.m no se modifica ni se migra: es un intento inconcluso.

Las ecuaciones epidemiológicas Tr6/Tr8 permanecen idénticas. Solo se actualizan
comentarios y la descripción de procedencia de sus adaptadores; la selección
numérica existente ahora lee matrices consistentes con los valores por grupo.

## Ejecución de figuras Python

    python -m hpv.visualization.antibodies --groups all --dpi 300
    python -m hpv.visualization.antibodies --groups all --k-source both --compare --overlay

Cada ejecución crea una carpeta nueva en results/antibodies y registra el
calendario del estudio y el mes de referencia de P en configuration.json.
