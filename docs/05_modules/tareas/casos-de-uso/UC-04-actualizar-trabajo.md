# UC-04 · Actualizar el trabajo ya confirmado

**Actor:** usuario de GELM. **Situación:** La Tarea sigue abierta y el usuario conoce un cambio en su trabajo.

| Flujo | Comportamiento observable |
|---|---|
| P | Añade y confirma un nuevo elemento. Se registra cuándo se incorporó. Mientras la Tarea siga en plazo, su previsión debe caber en el compromiso; una vez vencida puede incorporar una previsión posterior. |
| A1 | Cambia manualmente prioridad o estado entre Pendiente, En proceso y En espera. Se actualizan las agrupaciones y razones correspondientes. |
| A2 | Desmarca un elemento completado por error. Se conserva el historial de ambos actos y se recuperan las señales vigentes. |
| A3 | Retira un elemento con motivo. Quedan su previsión y la fecha y razón de retirada. Se liberan sus bloqueos. Puede ordenar la lista por previsión en ambos sentidos, con orden de incorporación en empates. |
| A4 | Edita el título y la descripción de la Tarea abierta. Se actualiza el texto sin cambiar fechas ni relaciones y se conserva el historial de la edición. |
| A5 | Desde v1.10.1, activa **Solo pendientes** para ocultar completados y retirados, conservando los bloqueados y el contador general. Desactivarlo recupera todos; abrir o recargar reinicia la selección. |
| E1 | GELM impide completar un elemento bloqueado o desmarcar un requisito si deja un dependiente completado con el requisito pendiente. |
| E2 | Rechaza un título vacío, un formulario de texto obsoleto o la edición de una Tarea finalizada, sin modificarla. |

La asignación de flujos a entregas figura en el [catálogo de Tareas](README.md).

## Primera entrega de UC-04

Desde el detalle de una tarea abierta, **Añadir elemento de comprobación** permite confirmar su título, descripción opcional y previsión. Se registra el día de incorporación. Una previsión posterior al compromiso se admite a partir del día siguiente al vencimiento. El formulario conserva lo escrito si GELM rechaza la previsión.

## Estado y prioridad

En el detalle de una tarea abierta, los selectores **Estado** y **Prioridad** guardan cada decisión manual y su historial. Con JavaScript se guardan al cambiar la selección; sin él se usan sus botones de guardar. La prioridad elegida determina su grupo en Focus Now cuando existe una señal activa. **En espera** se muestra como contexto en la tarjeta.

## Título y descripción

Los controles **Editar título** y **Editar descripción**, junto a cada campo de una tarea abierta, permiten corregirlos por separado. El título no puede quedar vacío; la descripción puede borrarse. El formulario conserva lo escrito si el título no es válido. Guardar no cambia el ID ni las fechas, elementos o vínculos. El histórico recoge los valores anteriores y nuevos y el momento del cambio, y sigue disponible tras finalizar la tarea. Reenviar una edición ya guardada no crea otro registro y un formulario obsoleto no sobrescribe una edición posterior.

## Filtro visual de la lista · v1.10.1

La lista muestra todos los elementos inicialmente. **Solo pendientes** oculta los completados y retirados sin modificar su estado, relaciones ni históricos. Un elemento bloqueado sigue pendiente. Si no queda ninguno, se indica expresamente y se mantiene disponible la casilla para recuperar todos. La elección no persiste al navegar o recargar; la propuesta de finalizar y el resto de secciones no cambian. Consulta las [reglas completas](../filtrar-lista-comprobacion.md).

## Retorno tras eliminar · v1.10.2

Eliminar un elemento abre el historial de eliminaciones y ofrece **Volver a la tarea**, también después de recargar. El enlace vuelve al detalle con el elemento ya eliminado; no deshace la operación ni conserva filtros. Para un seguimiento se ofrece **Volver al seguimiento**. Si la ficha desaparece antes de volver a mostrar el historial, se indica y se ofrece un listado válido. Consulta las [reglas comunes de eliminación](../../eliminaciones.md#volver-al-contexto--v1102).
