# Normalización poblacional

Creación: 12/11/2026
Actualización: 12/11/2026

## 

Durante la revisión de la parametrización en Python, se estableció una población inicial normalizada a la unidad para cada sexo:

\[
N_f(0)=1,\qquad N_m(0)=1.
\]

Las variables de estado representan proporciones de sus respectivas poblaciones, por lo que la suma de los compartimentos femeninos y masculinos es igual a 1 al inicio de la simulación.

Para interpretar los resultados en términos epidemiológicos, las cantidades normalizadas pueden expresarse por cada 100,000 habitantes multiplicándolas por \(10^5\).

Esta normalización facilita la comparación de los modelos Tr0, Tr4, Tr6 y Tr8, sin implicar que las poblaciones permanezcan constantes durante toda la simulación. Su conservación depende de los supuestos demográficos utilizados.