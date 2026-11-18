# UC-02 · Identificar qué requiere atención

**Actor:** usuario de GELM. **Situación:** El usuario abre GELM o regresa tras varios días. La fecha de referencia es su día local.

| Flujo | Comportamiento observable |
|---|---|
| P | Focus Now abre por prioridad y muestra una sola entrada por Tarea abierta con razones activas. Un elemento pendiente previsto para hoy o retrasado y un compromiso que vence hoy o ya vencido explican por separado su inclusión. Se ven todas las candidatas. En cada panel las ordena el vencimiento ascendente. |
| A1 | Cambia a vencimiento o estado. Se conservan las candidatas y razones. En vencimiento se usa el compromiso vigente y la semana de lunes a domingo. En estado se ordena por prioridad y después vencimiento; a igual fecha en la vista por vencimiento se desempata por prioridad. |
| A2 | Al desaparecer una razón, siguen visibles las demás. Sin señales, la Tarea abierta sigue accesible en Todas las tareas. La fecha local se reevalúa al volver a abrir GELM. |
| A3 | La espera, un recordatorio exigible o un bloqueo externo también pueden hacerla visible. Se puede recorrer la cadena hasta sus orígenes, con sus motivos y sin duplicados. Una dependencia exclusivamente interna no activa la Tarea por sí sola. |

La asignación de flujos a entregas figura en el [catálogo de Tareas](README.md).
