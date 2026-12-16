# UC-03 · Completar y recuperar una Tarea

**Actor:** usuario de GELM. **Situación:** El usuario quiere registrar el resultado conseguido y poder consultarlo después.

| Flujo | Comportamiento observable |
|---|---|
| P | Marca un elemento. GELM registra la finalización real y, si era el último requerido, ofrece cerrar la Tarea. El usuario confirma. Se registra el cierre, la Tarea sale de Focus Now y se puede recuperar finalizada, con sus fechas e histórico, al volver a abrir GELM. |
| A1 | Declina el cierre. El elemento continúa completado y la Tarea abierta. Puede cerrarla posteriormente. Con lista vacía el cierre es manual. Una Tarea vencida también puede cerrarse. |
| E1 | Si intenta cerrar con elementos pendientes, GELM los identifica y mantiene abierta la Tarea. |
| E2 | Si quedan requisitos externos, GELM indica cuáles impiden cerrar aunque toda la lista esté completada o retirada. |

La asignación de flujos a entregas figura en el [catálogo de Tareas](README.md).

## Reapertura · candidata v1.12.0-dev

Pendiente de validación y publicación. Desde la ficha finalizada, **Reabrir tarea** permite elegir un compromiso de hoy o posterior y un estado, conservando prioridad, identidad, contenido y vínculos. La lista no se desmarca y los avisos anteriores no se reactivan. Cada cierre y reapertura queda en el historial.

Cancelar no modifica nada. Los errores de fecha o almacenamiento conservan el formulario; un formulario obsoleto se rechaza. Si hay dependientes ya finalizadas con un vínculo vigente, hay que reabrirlas primero. Véanse las [reglas completas y la migración](../reabrir-tareas-seguimientos.md).
