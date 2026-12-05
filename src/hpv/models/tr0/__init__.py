"""
    SBS - 22/10/2026 - 28/10/2026

    PAQUETE DEL MODELO EPIDEMIOLÓGICO Tr0

    Agrupa los módulos del modelo Tr0 para la simulación
    determinista y estocástica de HPV y CC.

    Componentes:
        parameters: parametrización epidemiológica.
        initial_conditions: condiciones iniciales.
        equations: ecuaciones diferenciales del modelo.
        vaccination: escenarios de vacunación.
        simulation: integración mediante Euler-Maruyama.
        diagnostics: análisis de resultados.
        plotting: visualización de resultados.
        main: coordinación y ejecución del modelo.

    Consideraciones:
        El paquete separa las ecuaciones, la simulación, 
        los diagnósticos y las visualizaciones.
        Su inicialización no ejecuta estos procedimientos.
"""
