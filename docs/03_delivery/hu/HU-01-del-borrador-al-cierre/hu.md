# HU-01 · Del borrador de una Tarea a su cierre en Focus Now

**Estado:** integrada en `main` y validada en el [sprint 01](../../../01_roadmap/sprints/sprint-01.md). **Origen:** [FEAT-01 · Tareas y Focus Now](../../../02_discovery/features/FEAT-01-tareas-focus-now/feature.md). **Trazabilidad:** [catálogo de casos de uso](../../../05_modules/tareas/casos-de-uso/README.md).

Como usuario de GELM, quiero registrar una Tarea con su compromiso y previsiones, ver qué requiere atención hoy y recuperar el resultado después de cerrarla, para poder confiar en GELM al volver otro día.

## Demostración en el navegador local

Creo «Preparar staging» con vencimiento mañana y un elemento «Instalar certificado» previsto para hoy. Reviso y confirmo el borrador. Al abrir Focus Now veo una entrada en Media con la razón «Instalar certificado está previsto para hoy». Completo el elemento y confirmo el cierre. Cierro y vuelvo a abrir la aplicación: en Todas las tareas recupero la Tarea finalizada con las fechas previstas y reales. Elegir mañana para el compromiso permite comprobar que la señal procede del elemento.

## Prueba de uso con una tarea real

El usuario creó una tarea con vencimiento mañana y un elemento previsto para hoy. La tarea apareció en Focus Now. Al completar el elemento y elegir mantener la tarea abierta, desapareció de Focus Now y siguió accesible en Todas las tareas. Con ello comprobó el recorrido de atención por previsión y la posibilidad de aplazar el cierre (CA-03, CA-04 y CA-05). La [verificación automatizada](tasks/ROADMAP.md#verificación-de-la-entrega) recoge también el cambio de día y la recuperación tras reiniciar.

El usuario también comprobó que **Avanzar un día** muestra la fecha de mañana desde la vista previa de desarrollo.

El usuario quiere acercar la interfaz a las capturas de Discovery en una revisión visual posterior. Las referencias para estas pantallas son [Focus Now](../../../02_discovery/prototypes/figma-make/screenshots/01-today.png) y [detalle de tarea](../../../02_discovery/prototypes/figma-make/screenshots/02-task-detail-review-due.png).

## Criterios observables para el PRD

El [PRD de HU-01](specs/PRD.md) detalla los requisitos, las verificaciones por flujo y el uso de fixtures de prueba.

El [diseño técnico aprobado](plans/TECHNICAL_DOC.md) se ha implementado según el [plan de implementación](tasks/ROADMAP.md).

| Criterio | Resultado que debe poder comprobarse | Flujo |
|---|---|---|
| CA-01 | Puedo revisar y corregir título, descripción opcional, prioridad, vencimiento y elementos en borrador. Al confirmar, la Tarea queda Pendiente, con prioridad Media por defecto o la que elegí. Quedan la fecha de incorporación y los datos fijos de cada elemento. | UC-01 · P, A1 |
| CA-02 | Se impide confirmar si una previsión supera el compromiso. GELM identifica el elemento; puedo corregirlo y confirmar, incluso si ambas fechas coinciden. | UC-01 · E1 |
| CA-03 | En la fecha local correspondiente, Focus Now muestra todas las Tareas candidatas una sola vez por prioridad, con sus motivos de fecha. Dentro de cada prioridad ordena por vencimiento. Un elemento pendiente previsto para hoy y un compromiso que vence hoy se explican en la misma entrada. | UC-02 · P |
| CA-04 | Al volver al día siguiente, los pendientes de ayer aparecen retrasados. Si desaparece su última señal, una Tarea abierta sigue accesible en Todas las tareas. | UC-02 · A2 |
| CA-05 | El intento de cerrar con elementos pendientes identifica lo que falta. Al marcar el último se registra su fecha real y se ofrece finalizar la Tarea. Si declino, sigue abierta; puedo cerrarla manualmente más tarde, incluso fuera de plazo. También puedo cerrar una Tarea con lista vacía. | UC-03 · P, A1, E1 |
| CA-06 | Tras confirmar el cierre, la Tarea sale de Focus Now. Después de cerrar y volver a abrir GELM en el mismo ordenador, la recupero en Todas las tareas con sus elementos, fechas de incorporación, previsiones y finalizaciones reales. | UC-03 · P |

## Límite de la entrega

Esta historia cubre Tareas y elementos sin dependencias, con las señales derivadas de sus fechas y la vista por prioridad. El catálogo asigna explícitamente a entregas posteriores las demás vistas, los cambios posteriores a la confirmación, las dependencias, las notas y los recordatorios. El recorrido completo de staging de FEAT-01 sigue siendo el criterio de integración del conjunto de historias.
