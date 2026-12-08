# HU-02 · Recordar una intervención y conservar su contexto

Como usuario quiero programar un aviso sobre una tarea o uno de sus elementos y encontrarlo cuando vuelva a GELM. El [UC-06](../../../05_modules/tareas/casos-de-uso/UC-06-recordatorios-y-notas.md) fija las reglas funcionales.

El usuario validó esta entrega y aprobó su integración en `main`.

## Recorrido de aceptación

1. La tarea y su elemento vencen el viernes. Programo dos avisos sobre el elemento y uno general sobre la tarea. Cada uno tiene texto y fecha propios.
2. El aviso del miércoles aparece en Focus Now desde el miércoles. El jueves sigue visible con su fecha, incluso después de reiniciar. La tarjeta reúne todos los motivos activos.
3. Puedo atender solo ese aviso, con una nota opcional, o posponerlo a una fecha posterior. Se conserva el resto de avisos y señales. También puedo escribir una nota independiente.
4. Si completo el elemento, sus avisos pendientes quedan sin efecto y siguen consultables. Al cerrar la tarea ocurre lo mismo con sus avisos generales. El detalle conserva las notas y el aviso al que corresponde cada una.

## Implementación y prueba

Añadir una migración compatible con los datos de HU-01. Guardar avisos, aplazamientos y notas en SQLite; calcular la vigencia desde el estado del destino. Incorporar los avisos a la misma consulta de Focus Now que usa la vista previa. Probar el recorrido con reloj controlado, persistencia, pertenencia de elementos y reenvíos. Las acciones de retirar y desmarcar elementos corresponden a UC-04.

## Verificación en la rama

La suite completa pasó 27 pruebas. Las pruebas de HU-02 cubren el recorrido en Chromium, dos avisos sobre el mismo elemento, aplazamiento, atención con nota opcional, recuperación del histórico, vista previa de solo lectura y migración de una base de HU-01 con tareas y elementos.
