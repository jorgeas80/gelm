# UC-06 · Recordar una intervención y conservar su contexto

**Actor:** usuario de GELM. **Situación:** El usuario quiere recordar una acción concreta o guardar una observación.

| Flujo | Comportamiento observable |
|---|---|
| P | Programa un recordatorio con texto y fecha sobre la Tarea o un elemento. Desde el día elegido sigue visible hasta atenderlo, posponerlo o quedar sin efecto. Al atenderlo puede registrar una nota asociada. |
| A1 | Pospone uno de varios avisos del mismo destino. Cambia solo cuándo se mostrará ese aviso. Si pasan días sin abrir GELM, recupera los avisos pendientes. |
| A2 | Escribe una nota fechada por iniciativa propia, o atiende un recordatorio sin añadir nota. El retraso del trabajo sigue visible mientras persista. |
| A3 | Completar o retirar un elemento deja sus avisos pendientes sin efecto. Al desmarcar se recuperan los anulados por ese marcado. Cerrar la Tarea desactiva sus avisos pendientes. |

La asignación de flujos a entregas figura en el [catálogo de Tareas](README.md).

[Historia HU-02 y recorrido de aceptación](../../../03_delivery/hu/HU-02-recordatorios-y-notas/hu.md).
