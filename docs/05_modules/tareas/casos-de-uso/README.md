# Catálogo de casos de uso · Tareas

Fuente funcional: [FEAT-01 · Tareas y Focus Now](../../../02_discovery/features/FEAT-01-tareas-focus-now/feature.md). Los identificadores P, A y E designan el recorrido principal, alternativas y excepciones dentro de cada caso. La tabla recoge el alcance entregado en el primer slice. Las pruebas de extremo a extremo y el recorrido de staging verifican la integración de los flujos.

| Caso | Flujos entregados |
|---|---|
| [UC-01 · Confirmar una Tarea y sus previsiones](UC-01-confirmar-tarea.md) | Alta, revisión de fechas y validación de requisitos en borrador. Ampliado en v1.8.0 con etiquetas durante el alta y conservación al revisar y corregir. |
| [UC-02 · Identificar qué requiere atención](UC-02-consultar-focus-now.md) | Señales de fecha, avisos y bloqueos, con agrupaciones por prioridad, vencimiento y estado. |
| [UC-03 · Completar y recuperar una Tarea](UC-03-completar-y-recuperar.md) | Marcado, cierre sujeto a requisitos y consulta del histórico. |
| [UC-04 · Actualizar el trabajo ya confirmado](UC-04-actualizar-trabajo.md) | Incorporación, marcado y desmarcado, retirada, estado, prioridad, ordenación y edición de título y descripción de la Tarea abierta. |
| [UC-05 · Renegociar el compromiso](UC-05-renegociar-compromiso.md) | Cambio de fecha con validación e historial; HU-17 incorpora revisión y adelanto conjunto de previsiones pendientes. Desde v1.11.2 añade fechas individuales opcionales al aplazar. |
| [UC-06 · Recordar una intervención y conservar su contexto](UC-06-recordatorios-y-notas.md) | Avisos, aplazamiento, atención, notas y efectos al marcar, desmarcar, retirar o cerrar. Ampliado en v1.7.0 con recordatorios independientes, descarte y proyección explícita en Para hablar. |
| [UC-07 · Registrar, seguir y retirar dependencias](UC-07-gestionar-bloqueos.md) | Vínculos, conflictos de fechas, cadenas, retirada y rechazo de ciclos. |
| [UC-08 · Programar tareas automáticas](UC-08-programar-tareas-automaticas.md) | Días semanales o cada N meses, ajuste de próxima aparición, tareas independientes y pausa. Disponible desde v1.10.0. |

Desde v1.9.0 se pueden [eliminar tareas, seguimientos, elementos, notas y recordatorios](../../eliminaciones.md). El historial de la tarea recoge las eliminaciones individuales mientras la tarea exista.

Desde v1.10.1, [UC-04 incorpora el filtro visual de pendientes](../filtrar-lista-comprobacion.md). No cambia datos ni conserva la elección al recargar.

Desde v1.10.2, [el retorno tras eliminar](../../eliminaciones.md#volver-al-contexto--v1102) permite volver desde el historial a la tarea o seguimiento que conserva el elemento, nota o recordatorio eliminado.

Desde v1.11.0, el [recorrido de Seguimiento](../../seguimiento.md) permite registrar revisiones cualquier día, guardar lo hablado y la próxima fecha juntos, consultar las revisiones en la ficha y cerrar expresamente. No cambia el recorrido de las tareas ordinarias.

La candidata **v1.12.0-dev**, pendiente de validación y publicación, amplía UC-03 con la [reapertura de tareas y seguimientos](../reabrir-tareas-seguimientos.md). Conserva cada cierre, no desmarca elementos y mantiene sin efecto los avisos antiguos; incorpora la migración 023.

El [recorrido de staging](../../../02_discovery/features/FEAT-01-tareas-focus-now/feature.md#7-recorrido-de-aceptación-dejar-operativo-el-entorno-de-staging) se verifica con `tests/test_staging.py`. Los datos personales se mantienen fuera del recorrido de prueba.
