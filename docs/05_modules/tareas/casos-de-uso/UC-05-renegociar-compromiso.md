# UC-05 · Renegociar el compromiso

**Actor:** usuario de GELM. **Situación:** El usuario necesita adelantar o aplazar el vencimiento de una Tarea abierta.

| Flujo | Comportamiento observable |
|---|---|
| P | Revisa y confirma una fecha de hoy o posterior. Si hay previsiones pendientes posteriores, revisa su adelanto al nuevo compromiso y confirma todos los cambios juntos. GELM conserva las fechas anteriores, las nuevas y el momento del cambio y las aplica a Focus Now. |
| A1 | Renegocia después del vencimiento. El histórico permite recuperar el período ya incumplido y los retrasos propios de los elementos siguen generando señales. |
| A2 | Cancela la revisión sin modificar el compromiso ni las previsiones. Los recordatorios y los elementos completados o retirados nunca se desplazan. |
| E1 | Se rechaza una fecha pasada, una tarea finalizada o una revisión obsoleta. No se modifica ningún dato y se identifica la causa. |
| E2 | Un fallo al guardar revierte el compromiso, las previsiones y sus históricos en conjunto. Reenviar una confirmación ya aplicada no duplica registros. |

La asignación de flujos a entregas figura en el [catálogo de Tareas](README.md).

## Ampliación en desarrollo · v1.11.2

Pendiente de validación, integración y publicación; no incluida en v1.11.1.

| Flujo | Comportamiento observable |
|---|---|
| P2 | Al aplazar el compromiso, la revisión muestra cada elemento pendiente con su fecha actual y una nueva fecha editable. Permite conservar, cambiar algunas o cambiar todas las previsiones, individualmente, y confirmar el conjunto. |
| A3 | No modifica ninguna previsión: conserva incluso las atrasadas y solo cambia el compromiso. Si alguna superaba el nuevo compromiso, propone ajustarla a ese límite. |
| A4 | Comete un error de fecha o falla el almacenamiento. Ve el error con sus propuestas conservadas y puede corregir o reintentar sin altas parciales de historial. |
| E3 | Se rechazan nuevas fechas anteriores a hoy o posteriores al compromiso, elementos de otra lista, completados o retirados y formularios obsoletos. No se modifica ningún dato. |

No desplaza recordatorios ni altera las dependencias. Adelantar o mantener el compromiso conserva las reglas del recorrido anterior. Las [reglas completas](../../../02_discovery/features/FEAT-01-tareas-focus-now/feature.md#aplazamiento-con-fechas-individuales) describen límites, historial y reenvíos.
