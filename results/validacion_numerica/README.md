# Catálogo de validación numérica

Este catálogo organiza el acceso a las evidencias existentes sin moverlas, copiarlas ni modificarlas. Fase A1, 12 de noviembre de 2026 (America/Hermosillo).

- [Compartida: LSODA, solve_ivp, odeint y RK4](compartida/README.md): validaciones transversales de los modelos.
- [Retrospectivo Tr4](retrospectivo_tr4/README.md): integrador de reconstrucción con betas fijas, nueve escenarios.
- [Inventario con rutas reales, tamaños y SHA-256](catalog.json).
- [Informe A1 y condiciones de A2](_auditoria_A1_20261112/informe.md).
- [Propuesta concreta de grupos A2](_auditoria_A1_20261112/A2_groups.csv).

## Rutas que permanecen físicamente protegidas

- [results/lsoda_validation.json](../lsoda_validation.json)
- [results/odeint_interface_baseline.npz](../odeint_interface_baseline.npz)
- [results/retrospective_lsoda_validation/](../retrospective_lsoda_validation/)

La prueba `test_migration_artifacts_are_not_relocated` exige su permanencia. Los otros 18 archivos sueltos también se conservan en A1; los grupos A2 son propuestas condicionadas a compatibilidad y nueva autorización. Los verificadores históricos leen rutas directamente; añadir una equivalencia no basta para trasladarlas.

No ejecutar validadores para consultar evidencia: algunos generan simulaciones y sobrescriben salidas históricas. Este catálogo no contiene calibraciones ni una nueva certificación numérica; reutiliza el cierre de etapa 6, con sus 91 eventos históricos documentados. Se mantienen las 49 referencias Tr6/Tr8, los paquetes F1/G, sus cuatro entradas temporales y las equivalencias actuales de resultados.
