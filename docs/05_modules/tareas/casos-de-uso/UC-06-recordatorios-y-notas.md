# UC-06 · Recordar una intervención y conservar su contexto

**Actor:** usuario de GELM. **Situación:** El usuario quiere recordar una acción concreta o guardar una observación.

| Flujo | Comportamiento observable |
|---|---|
| P | Programa un recordatorio con texto y fecha sobre la Tarea o un elemento. Desde el día elegido sigue visible hasta atenderlo, posponerlo o quedar sin efecto. Al atenderlo puede registrar una nota asociada. |
| A1 | Pospone uno de varios avisos del mismo destino. Cambia solo cuándo se mostrará ese aviso. Si pasan días sin abrir GELM, recupera los avisos pendientes. |
| A2 | Escribe una nota fechada por iniciativa propia, o atiende un recordatorio sin añadir nota. El retraso del trabajo sigue visible mientras persista. |
| A3 | Completar o retirar un elemento deja sus avisos pendientes sin efecto. Al desmarcar se recuperan los anulados por ese marcado. Cerrar la Tarea desactiva sus avisos pendientes. |
| A4 · v1.7.0 | Crea un recordatorio independiente con texto y fecha, sin tarea ficticia. Desde ese día aparece en su sección de Focus Now y permanece hasta atenderlo, posponerlo o descartarlo. Puede editar un aviso pendiente y consultar atendidos, descartados, avisos sin efecto y su historial de fechas. |
| A5 · v1.7.0 | Añade contexto y Persona opcionales. Elegir Persona no crea un asunto; compartir expresamente en Para hablar muestra el mismo aviso, incluso antes de su fecha. Atenderlo allí también retira su señal de Focus Now. |

La [especificación de Recordatorios](../../../02_discovery/features/FEAT-03-recordatorios/feature.md) detalla esta ampliación, la concurrencia y sus límites. Se conserva el comportamiento anterior de los avisos sobre tareas y elementos.

La asignación de flujos a entregas figura en el [catálogo de Tareas](README.md).

[Historia HU-02 y recorrido de aceptación](../../../03_delivery/hu/HU-02-recordatorios-y-notas/hu.md).

Desde v1.11.0, estos apartados se reservan a las tareas normales. [Seguimiento](../../seguimiento.md) registra lo hablado y la siguiente fecha mediante revisiones, sin Notas, Recordatorios ni bloque de contexto anterior. Las nuevas altas sobre seguimientos se rechazan también desde formularios antiguos; al activar como tarea se recuperan los apartados y sus datos previos.

La candidata [v1.12.0-dev](../reabrir-tareas-seguimientos.md), pendiente de validación y publicación, no reactiva los recordatorios antiguos al reabrir una tarea o seguimiento. Se conservan sus resoluciones y los demás quedan sin efecto de forma persistente, incluso al desmarcar después un elemento. Los recordatorios nuevos y el desmarcado de elementos de tareas que no se han cerrado conservan su comportamiento.
