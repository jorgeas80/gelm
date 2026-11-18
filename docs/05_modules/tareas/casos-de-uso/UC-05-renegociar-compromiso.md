# UC-05 · Renegociar el compromiso

**Actor:** usuario de GELM. **Situación:** El usuario necesita adelantar o aplazar el vencimiento de una Tarea abierta.

| Flujo | Comportamiento observable |
|---|---|
| P | Confirma una fecha de hoy o posterior que cubre los elementos pendientes. GELM registra anterior, nueva y momento del cambio y aplica la nueva fecha a Focus Now. |
| A1 | Renegocia después del vencimiento. El histórico permite recuperar el período ya incumplido y los retrasos propios de los elementos siguen generando señales. |
| E1 | Se rechaza una fecha pasada o anterior a alguna previsión pendiente. El compromiso anterior sigue vigente y se identifica la causa. |

La asignación de flujos a entregas figura en el [catálogo de Tareas](README.md).
