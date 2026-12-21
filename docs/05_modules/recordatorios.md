# Recordatorios

**Estado:** contrato de la candidata **v1.15.0**, aprobado el 2026-12-18 e implementado en su rama; pendiente de validación del usuario, integración y publicación. El recorrido fechado está disponible desde v1.7.0. La agenda unificada y fechas opcionales de Personas todavía no están publicadas.

## Identidad, fechas y destinos

Un recordatorio expresa algo que se quiere recordar, sin prioridad, compromiso de entrega ni lista de comprobación. Texto obligatorio; contexto y persona opcionales. En la candidata, la fecha solo se puede omitir si hay persona y no se trata de un aviso destinado a una tarea/elemento.

- **Independiente:** aparece en Focus Now desde su fecha inclusive, hasta atenderlo o descartarlo, aunque pasen días. Sin fecha solo permanece en Personas y Recordatorios.
- **Persona:** aparece en su agenda desde el alta, también si es futuro. No se copia ni requiere compartirlo expresamente. Véase [Personas](personas.md).
- **Destino tarea/elemento (`task_id`, `item_id`):** conserva las reglas de sus avisos. Terminar/retirar el destino los deja sin efecto; desmarcar recupera los anulados por ese marcado, no atendidos/descartados. Cerrar y reabrir no reactiva avisos antiguos. Seguimiento suprime sus señales y no admite nuevas notas o avisos de tarea. No se cambia el destino después de guardar.
- **Tarea/seguimiento contextual (`context_task_id`):** aporta solo un enlace a una conversación. No es destino del aviso; cierre, reapertura o modalidad no gobiernan su estado ni su fecha. Borrarla retira el enlace, no el recordatorio.

## Decisiones e historial

**Atender** guarda fecha real y nota opcional. En avisos de tarea, su nota sigue siendo la nota original de esa tarea; no se duplica. **Descartar** conserva el registro con fecha y nota opcional. No equivale a eliminar.

**Editar** permite cambiar texto, contexto, persona y fecha pendiente; puede adelantarse o retirarse con persona, sin alterar el destino original. **Posponer** exige un día posterior a hoy y a la fecha vigente, si existe. Asignar o retirar fecha conserva también antes, después y día real de decisión. No se cambia la fecha inicial al editar.

Las decisiones y la edición comprueban la revisión dentro de la transacción. Un formulario antiguo no sobrescribe otra decisión. Alta idempotente por clave/contenido; errores de validación o almacenamiento conservan el borrador y se explican.

## Consulta y eliminación

Recordatorios permite buscar por texto, contexto, persona y tarea contextual/destino, sin comodines y con normalización Unicode. Filtros: pendientes, atendidos, descartados y sin efecto. Los registros sin fecha se identifican como **Sin fecha**, nunca como `None` ni con una fecha inventada.

La ficha conserva fecha inicial, historial de cambios, estado y nota de resolución. Eliminar un recordatorio exige confirmación; deja de aparecer en todos los espacios y queda su archivo en el historial de eliminaciones, sin deshacer individual. Las notas de tarea se conservan. Véanse [eliminaciones](eliminaciones.md) y la protección al [eliminar personas](personas.md).

La vista previa de Focus es de solo lectura y solo proyecta los avisos fechados debidos. Las copias completas incluyen los registros y sus relaciones; véanse [copias](../02_discovery/features/FEAT-02-copias-seguridad/feature.md).

## Límites

No hay recurrencia, hora del día, alarmas del sistema, notificaciones con GELM cerrado, conversión automática a eventos ni adjuntos propios de recordatorios. Un tema para un 1:1 no crea una reunión. El histórico resuelto sin fecha puede quedar sin persona después de eliminarla; no permite crear nuevos pendientes sin persona y sin fecha.
