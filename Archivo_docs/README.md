# Documentación de Python_HPV

Entrada de consulta científica y técnica. La navegación conserva las fuentes originales y su cronología: un documento puede pertenecer a varios temas sin duplicarse.

## Empezar aquí

- [Guía vigente del código, ejecución e identidades — etapa 6](code_reorganization_stage6_20261111/guia_uso.md).
- [Tr0: formulación original y migración](tr0_migration.md), [ajustes de beta](tr0_beta_adjustment.md) y guía vigente para uso actual.
- Formulaciones: [Tr4](tr4_formulation.md), [Tr6](tr6_formulation.md), [Tr8](tr8_formulation.md).
- Metodología seleccionada Tr4: [F1/F2](tr4_four_progression_blocks_experiment_F_protocol.md) y [G](tr4_joint_epidemiological_CI_experiment_G_protocol.md); [reproducción F1/G sin recalibrar](tr4_selected_simulation.md).
- [Catálogo de validación numérica compartida y retrospectiva](../results/validacion_numerica/README.md).

F1/G son candidatos descriptivos seleccionados de Tr4, no parametrizaciones epidemiológicas definitivas. Los protocolos conservan el contexto previo de aprobación y las comparaciones; los informes posteriores y la guía vigente explican su estado actual.

## Índices temáticos

- [Documentación científica y técnica vigente](indices/vigente.md).
- [Modelos epidemiológicos y parámetros](indices/modelos.md).
- [Calibración y reconstrucción retrospectiva Tr4](indices/tr4_calibracion.md).
- [Calibraciones seleccionadas F1/G](indices/seleccionados.md).
- [Validación numérica y auditorías](indices/validacion.md).
- [Migración MATLAB–Python](indices/migracion.md).
- [Experimentos e informes históricos](indices/historico.md).
- [Guías de ejecución y mantenimiento](indices/uso_mantenimiento.md).

Metadatos verificables de esta navegación: [catalogo.json](indices/catalogo.json). Incluyen título, ámbito, función, estado de revisión, contexto temporal, ubicación física y SHA-256 de cada fuente enlazada.

## Cómo interpretar las revisiones

Distinguir formulaciones originales, migraciones posteriores a LSODA, simulaciones centrales y reproducciones de parámetros seleccionados. RK4 conserva sus usos y contratos propios; no sustituir tolerancias o calendarios por analogía. Las aclaraciones sobre trece documentos de B0 aparecen únicamente en los índices nuevos.

Los 262 enlaces históricos recuperables por equivalencia permanecen intactos. Los índices ofrecen destinos actuales verificados; Markdown no ejecuta resolve_result_path(). La referencia MATLAB externa no verificada no se presenta como un enlace validado.

Las 49 referencias Tr6/Tr8 son regresiones históricas de simulaciones. Las antiguas clasificaciones de fallos y la línea base vigente de 91 eventos históricos corresponden a contextos diferentes. No se han repetido pruebas científicas ni se interpretan errores anteriores como nuevos.

## Tr6/Tr8 y trabajo futuro

[Diseño de reutilización futura de estrategias F1/G](code_reorganization_stage3_20261111/reutilizacion_Tr6_Tr8.md). **Las calibraciones F1/G de Tr6/Tr8 todavía no están implementadas.** Las simulaciones centrales existen; sus estados, procesos, parámetros y criterios de omega se justifican por modelo. No transferir automáticamente los catorce parámetros de Tr4.

## Preservación

Los 41 paquetes históricos permanecen completos y en sus rutas, con fuentes ZIP, manifiestos y verificadores. No se reorganizó examples/ ni se crearon copias de documentación científica. Los índices son navegación, no contratos, resultados o una nueva certificación científica.
