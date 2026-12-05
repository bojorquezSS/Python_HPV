"""
    PARÁMETROS DEL MODELO EPIDEMIOLÓGICO

    Este módulo reúne los datos y procedimientos necesarios para calcular los parámetros 
    utilizados en los modelos epidemiológicos de HPV y CC.

    Los cálculos se organizan en seis componentes:

    1. Demografía:
    Calcula los parámetros de entrada y salida de la población, así como las tasas de 
    mortalidad general y asociada a CC.

    2. Transmisión: 
    Calcula las incidencias históricas de HPV en mujeres y hombres, incorpora las tasas de 
    recuperación y la eficacia vacunal.

    3. Progresión: 
    Calcula los parámetros que representan la evolución de HPV a LSIL, de LSIL a HSIL y de 
    HSIL a CC, además de incorporar las tasas de regresión.

    4. Condiciones iniciales:
    Determina la distribución inicial de la población entre los compartimentos 
    epidemiológicos. Las condiciones se normalizan a 1 para la simulación y también se 
    expresan por cada 100,000 habitantes para su presentación.

    5. Proyecciones: 
    Utiliza funciones logísticas para extender los parámetros históricos de transmisión y 
    progresión de 2016–2023 hasta 2040.

    6. Pérdida de protección: 
    Analiza el decaimiento de anticuerpos y calcula los parámetros de pérdida de protección 
    a partir de los umbrales establecidos.

    En conjunto, estos procedimientos proporcionan los parámetros demográficos y 
    epidemiológicos necesarios para las simulaciones, manteniendo separados los datos 
    originales, los valores calculados y los resultados destinados exclusivamente a 
    presentación.


"""
