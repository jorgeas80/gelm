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
