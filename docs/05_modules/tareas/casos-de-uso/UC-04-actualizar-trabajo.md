# UC-04 · Actualizar el trabajo ya confirmado

**Actor:** usuario de GELM. **Situación:** La Tarea sigue abierta y el usuario conoce un cambio en su trabajo.

| Flujo | Comportamiento observable |
|---|---|
| P | Añade y confirma un nuevo elemento. Se registra cuándo se incorporó. Mientras la Tarea siga en plazo, su previsión debe caber en el compromiso; una vez vencida puede incorporar una previsión posterior. |
| A1 | Cambia manualmente prioridad o estado entre Pendiente, En proceso y En espera. Se actualizan las agrupaciones y razones correspondientes. |
| A2 | Desmarca un elemento completado por error. Se conserva el historial de ambos actos y se recuperan las señales vigentes. |
| A3 | Retira un elemento con motivo. Quedan su previsión y la fecha y razón de retirada. Se liberan sus bloqueos. Puede ordenar la lista por previsión en ambos sentidos, con orden de incorporación en empates. |
| E1 | GELM impide completar un elemento bloqueado o desmarcar un requisito si deja un dependiente completado con el requisito pendiente. |

La asignación de flujos a entregas figura en el [catálogo de Tareas](README.md).

## Primera entrega de UC-04

Desde el detalle de una tarea abierta, **Añadir elemento de comprobación** permite confirmar su título, descripción opcional y previsión. Se registra el día de incorporación. Una previsión posterior al compromiso se admite a partir del día siguiente al vencimiento. El formulario conserva lo escrito si GELM rechaza la previsión.

## Estado y prioridad

En el detalle de una tarea abierta, **Cambiar estado o prioridad** guarda la decisión manual y su historial. **En espera** añade una razón a Focus Now y la prioridad elegida determina su grupo. Al salir de **En espera**, los avisos y las señales de fecha siguen sus propias reglas.
