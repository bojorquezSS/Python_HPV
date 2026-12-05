# Guías de ejecución y mantenimiento

[Entrada principal](../README.md) · [Catálogo de navegación](catalogo.json)

Entrada operativa: guía de etapa 6 y sus identidades. Mantener separadas simulación, calibración y reportes. Los validate_*.py y finalizadores históricos pueden escribir o exigir un snapshot exacto; no ejecutarlos para consultar estos índices.

Referencia operativa: [Guía del código vigente de Python_HPV](../code_reorganization_stage6_20261111/guia_uso.md).

## Documentos

| Documento | Modelo o ámbito | Función | Estado y contexto temporal |
|---|---|---|---|
| [Guía del código vigente de Python_HPV](../code_reorganization_stage6_20261111/guia_uso.md) | Compartido / ciencia, validación o mantenimiento | Guía técnica/de ejecución | guia_operativa_vigente; Paquete/revisión 2026-11-11 |
| [Simulaciones seleccionadas de Tr4: F1 y G](../tr4_selected_simulation.md) | Tr4 | Guía de reproducción sin recalibración | Seleccionado Tr4; candidato descriptivo, no parametrización epidemiológica definitiva; Tr4, observaciones 2016–2023; contrato/resultados y cierre de etapa 6 (2026-11-11) |
| [Figuras de caída de anticuerpos HPV](../antibody_plotting.md) | Anticuerpos | Guía técnica/de ejecución | guia_activa_con_revision_pendiente; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Mapa de m?dulos ? propuesta sin movimientos](../code_reorganization_proposal_20261111/mapa_modulos.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-11 |
| [Mapa definitivo propuesto del código Python_HPV](../code_reorganization_proposal_20261111/propuesta.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-11 |
| [Etapa 0: preservación histórica y preparación de compatibilidad](../code_reorganization_stage0_20261111/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-11 |
| [Etapa 1: nuevos espacios de nombres y fachadas de delegación](../code_reorganization_stage1_20261111/informe.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-11 |
| [Etapa 2: extracción controlada del soporte compartido Tr4](../code_reorganization_stage2_20261111/informe.md) | Tr4 | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-11 |
| [Etapa 3: consolidación F1/G Tr4 y diseño de reutilización futura](../code_reorganization_stage3_20261111/informe.md) | Tr4 | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-11 |
| [Reutilización futura de estrategias: evaluación previa a los movimientos](../code_reorganization_stage3_20261111/reutilizacion_Tr6_Tr8.md) | Tr4, Tr6, Tr8 | Diseño futuro, sin implementación | diseno_futuro_vigente; Paquete/revisión 2026-11-11 |
| [Etapa 4: separación controlada de ejecutores históricos de Tr4](../code_reorganization_stage4_20261111/informe.md) | Tr4 | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-11 |
| [Etapa 5: resolución controlada de dependencias pendientes de Tr4](../code_reorganization_stage5_20261111/informe.md) | Tr4 | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-11 |
| [Cierre formal de la reorganización del código Python_HPV](../code_reorganization_stage6_20261111/informe_final.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | cierre_tecnico_vigente; Paquete/revisión 2026-11-11 |
| [Informe de auditoría A0](../remaining_organization_A0_20261112/informe_auditoria.md) | Compartido / ciencia, validación o mantenimiento | Auditoría/validación documentada | paquete_historico_integro; Paquete/revisión 2026-11-12 |
| [Fase A0: auditoría y propuesta de archivos restantes](../remaining_organization_A0_20261112/propuesta.md) | Compartido / ciencia, validación o mantenimiento | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-12 |
| [Organización de resultados Tr0, Tr6 y Tr8 — 11 de noviembre de 2026](../results_reorganization_tr0_tr6_tr8_20261111/informe.md) | Tr0, Tr6, Tr8 | Documento científico/técnico de su revisión | paquete_historico_integro; Paquete/revisión 2026-11-11 |
| [Utilidades compartidas: reorganización autorizada](../shared_utilities.md) | Compartido / ciencia, validación o mantenimiento | Guía técnica/de ejecución | guia_activa_con_revision_pendiente; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Programa principal reproducible de Tr0](../tr0_main.md) | Tr0 | Guía técnica/de ejecución | guia_activa_con_revision_pendiente; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Muestra integral de Tr0](../tr0_main_sample.md) | Tr0 | Documento científico/técnico de su revisión | guia_activa_con_revision_pendiente; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |
| [Visualización Tr0: originales, opcionales y comparaciones](../tr0_plotting.md) | Tr0 | Guía técnica/de ejecución | guia_activa_con_revision_pendiente; Sin fecha editorial explícita; conservar el contexto de revisión de la fuente |

## Aclaraciones editoriales de B0

Estas notas pertenecen a este índice nuevo. La fuente original conserva íntegros su texto, cronología y huella.

- [Figuras de caída de anticuerpos HPV](../antibody_plotting.md): Revisar comandos/rutas y separación futura figures/ en una guía nueva versionada; no migrar figuras archivadas ni editar esta referencia congelada.
- [Utilidades compartidas: reorganización autorizada](../shared_utilities.md): Revisar comandos/rutas y separación futura figures/ en una guía nueva versionada; no migrar figuras archivadas ni editar esta referencia congelada.
- [Programa principal reproducible de Tr0](../tr0_main.md): Revisar comandos/rutas y separación futura figures/ en una guía nueva versionada; no migrar figuras archivadas ni editar esta referencia congelada.
- [Muestra integral de Tr0](../tr0_main_sample.md): Revisar comandos/rutas y separación futura figures/ en una guía nueva versionada; no migrar figuras archivadas ni editar esta referencia congelada.
- [Visualización Tr0: originales, opcionales y comparaciones](../tr0_plotting.md): Revisar comandos/rutas y separación futura figures/ en una guía nueva versionada; no migrar figuras archivadas ni editar esta referencia congelada.

## Rutas antiguas: destinos actuales verificados

Los enlaces históricos dentro de los documentos no se editaron. Markdown no aplica resolve_result_path(); aquí se enlaza directamente la ubicación física actual. Para una referencia de directorio se muestra una entrada existente del paquete, no una copia ni una equivalencia de archivo inventada.

<details>
<summary>Organización de resultados Tr0, Tr6 y Tr8 — 11 de noviembre de 2026 — 5 referencias</summary>

Fuente: [Organización de resultados Tr0, Tr6 y Tr8 — 11 de noviembre de 2026](../results_reorganization_tr0_tr6_tr8_20261111/informe.md).

| Referencia antigua (texto conservado) | Destino actual |
|---|---|
| `docs/tr0_figures/` | [results/Tr0/visualizacion_referencia/README.md](../../results/Tr0/visualizacion_referencia/README.md) |
| `docs/tr0_main_sample/` | [results/Tr0/muestra_principal/manifest.json](../../results/Tr0/muestra_principal/manifest.json) |
| `docs/tr6_figures/` | [results/Tr6/validacion_modelo/validation.json](../../results/Tr6/validacion_modelo/validation.json) |
| `docs/tr8_figures/` | [results/Tr8/validacion_modelo/validation.json](../../results/Tr8/validacion_modelo/validation.json) |
| `docs/tr8_figures/case_4/validation.json` | [results/Tr8/validacion_modelo/case_4/validation.json](../../results/Tr8/validacion_modelo/case_4/validation.json) |

</details>


Identidad activa: [active_identity.json](../code_reorganization_stage6_20261111/active_identity.json); identidad histórica: [historical_identity.json](../code_reorganization_stage0_20261111/historical_identity.json); identidad recuperada: [recovered_historical_identity.json](../code_reorganization_stage0_20261111/recovered_historical_identity.json). Los comandos de verificación están en la guía etapa 6; estos metadatos de navegación no sustituyen identidades ni manifiestos científicos.


Los fragmentos de línea/anclas y la referencia MATLAB externa identificada en B0 conservan su contexto; no se incorporan enlaces externos no verificados. No se ejecutaron validadores científicos al crear esta navegación.
