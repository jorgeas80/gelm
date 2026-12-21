# UC-06 · Recordar una intervención y conservar su contexto

**Actor:** usuario de GELM. **Situación:** El usuario quiere recordar una acción concreta o guardar una observación.

| Flujo | Comportamiento observable |
|---|---|
| P | Programa un recordatorio con texto y fecha sobre la Tarea o un elemento. Desde el día elegido sigue visible hasta atenderlo, posponerlo o quedar sin efecto. Al atenderlo puede registrar una nota asociada. |
| A1 | Pospone uno de varios avisos del mismo destino. Cambia solo cuándo se mostrará ese aviso. Si pasan días sin abrir GELM, recupera los avisos pendientes. |
| A2 | Escribe una nota fechada por iniciativa propia, o atiende un recordatorio sin añadir nota. El retraso del trabajo sigue visible mientras persista. |
| A3 | Completar o retirar un elemento deja sus avisos pendientes sin efecto. Al desmarcar se recuperan los anulados por ese marcado. Cerrar la Tarea desactiva sus avisos pendientes. |
| A4 · v1.7.0 | Crea un recordatorio independiente con texto y fecha, sin tarea ficticia. Desde ese día aparece en su sección de Focus Now y permanece hasta atenderlo, posponerlo o descartarlo. Puede editar un aviso pendiente y consultar atendidos, descartados, avisos sin efecto y su historial de fechas. |
| A5 · candidata v1.15.0 | Elegir persona muestra el mismo recordatorio en su agenda, también antes de la fecha. Sin destino de tarea puede dejarse sin fecha, sin señal de Focus. Atenderlo desde cualquier vista actualiza las demás; no se crea un asunto separado. |

La [especificación de Recordatorios](../../recordatorios.md) y [Personas](../../personas.md) detallan la concurrencia, migración y límites de la candidata, todavía no publicada. Se conserva el comportamiento anterior de los avisos destinados a tareas y elementos; una tarea solo contextual no gobierna la vida de la conversación.

La asignación de flujos a entregas figura en el [catálogo de Tareas](README.md).

[Historia HU-02 y recorrido de aceptación](../../../03_delivery/hu/HU-02-recordatorios-y-notas/hu.md).

Estos apartados se reservan a tareas normales. [Seguimiento](../../seguimiento.md) usa **Añadir nota**, con texto obligatorio y próxima revisión opcional; no tiene notas ni recordatorios de tarea ni bloque de contexto anterior. Las nuevas altas destinadas a seguimientos se rechazan también desde formularios antiguos; al activar como tarea se recuperan los apartados y sus datos previos. Esto no impide usar un seguimiento como mero contexto de un recordatorio de persona.

Desde [v1.12.0](../reabrir-tareas-seguimientos.md), los recordatorios antiguos no se reactivan al reabrir una tarea o seguimiento. Se conservan sus resoluciones y los demás quedan sin efecto de forma persistente, incluso al desmarcar después un elemento. Los recordatorios nuevos y el desmarcado de elementos de tareas que no se han cerrado conservan su comportamiento.
