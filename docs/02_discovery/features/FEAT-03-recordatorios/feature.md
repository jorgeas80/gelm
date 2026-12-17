# FEAT-03 · Recordatorios

**Estado:** implementado para v1.7.0. Amplía la entidad de avisos de Tareas; no crea una entidad competidora.

**Navegación en la candidata 1.13.1-dev:** los avisos y notas de una tarea pasan a **Notas y recordatorios**, fuera de la vista principal de su ficha. Programar, atender, posponer y añadir notas vuelve a esa pestaña. Las reglas y los recordatorios independientes no cambian. Pendiente de validación del usuario, integración y publicación; véanse las [pestañas de tareas y seguimientos](../../../05_modules/seguimiento.md#pestañas-de-tareas-y-seguimientos).

## Intención

«El lunes quiero acordarme de preguntar algo o enviar un correo», sin prioridad, compromiso de vencimiento, lista de comprobación ni necesidad de inventar una tarea. Para hablar sigue sirviendo para «cuando hable con Ana», mientras que Recordatorio añade «quiero recordarlo el lunes».

## Reglas y recorridos

1. **Recordatorios → Nuevo recordatorio:** texto y fecha obligatorios; contexto, Persona y destino Tarea opcionales. Sin Tarea, es independiente.
2. Los independientes aparecen en su sección de Focus Now desde la fecha inclusive y siguen pendientes aunque pase el día. No se señalan como trabajo vencido ni se mezclan en la prioridad de las Tareas.
3. **Atender** guarda fecha y nota opcional. **Posponer** exige una fecha posterior a hoy y al aviso actual. **Descartar** conserva el registro, la fecha y una nota opcional en lugar de borrarlo.
4. **Editar** permite cambiar texto, contexto, Persona, participación en Para hablar y fecha de un aviso pendiente. Puede adelantarse; cada cambio de fecha conserva antes, después y día de decisión. No se cambia el destino Tarea/elemento original.
5. Asociar una Persona no genera un asunto de conversación. **Mostrar también en Para hablar** es explícito y exige Persona. Se muestra allí aun antes de la fecha del aviso y cuenta entre sus pendientes. Es el mismo registro: las acciones desde la conversación o la ficha actualizan también Focus Now y el listado.
6. El listado permite buscar por texto, contexto, Persona y Tarea, sin comodines y sin distinguir mayúsculas ni representaciones Unicode equivalentes. Se filtra por pendientes, atendidos, descartados y sin efecto.
7. El detalle conserva fecha inicial, historial de cambios de fecha y nota de resolución. Las notas de atención de avisos sobre Tareas siguen siendo las notas originales de esa Tarea.

## Compatibilidad y protección

- Los avisos ya existentes mantienen identificadores, destino Tarea/elemento, notas, aplazamientos y etiquetas. La migración 020 conserva sus relaciones y crea previamente una copia de seguridad consistente de la base anterior.
- Terminar o retirar un elemento deja sus avisos sin efecto; desmarcarlo recupera los anulados por ese marcado, no los atendidos ni descartados. Cerrar la Tarea deja sus pendientes sin efecto.
- Seguimiento conserva su regla: las fechas de sus avisos no generan señales ordinarias; la revisión programada de Seguimiento es su única señal en Focus Now.
- Desde v1.11.0, [Seguimiento](../../../05_modules/seguimiento.md) deja de ofrecer Notas y Recordatorios: las nuevas altas sobre esa modalidad se rechazan y el selector solo ofrece tareas normales abiertas. Los datos anteriores de una tarea se conservan al cambiar de modalidad, sin mostrarlos como contexto antiguo; atender un aviso no puede añadirle una nota mientras siga en Seguimiento. Los recordatorios independientes y las tareas normales conservan su recorrido.
- La edición y las decisiones desde las nuevas vistas comprueban la revisión actual dentro de la transacción. Un formulario antiguo no sobrescribe otra decisión y muestra conflicto. Se mantienen CSRF, la protección tras restaurar datos y los errores explícitos de almacenamiento.
- El alta repetida con la misma clave no duplica el registro; cambiar su contenido con esa clave produce conflicto. El borrador de alta/edición conserva los valores ante errores de validación o guardado.
- La vista previa muestra los independientes que corresponderían a esa fecha, sin enlaces de actuación ni formularios y sin cambiar datos.
- Las copias completas y su restauración incluyen contexto, Persona, estado y notas de estos avisos.

## Límites

No hay recurrencia, hora del día, alarmas del sistema, notificaciones con GELM cerrado, borrado definitivo ni conversión de recordatorios en otras entidades. No se copian asuntos de Para hablar ni se modifica el modelo de etiquetas en esta entrega.

## Comprobación

`tests/test_reminders.py` cubre activación, persistencia, acciones, concurrencia, búsqueda, errores, migración desde v1.6.0 y compatibilidad con Tareas/Seguimiento. `tests/test_backups.py` incluye un independiente con Persona y nota en el recorrido de copia y restauración. `tests/e2e/test_reminder_workflow.py` conserva el recorrido anterior y añade creación, edición, Focus y atención compartida en escritorio y móvil.
