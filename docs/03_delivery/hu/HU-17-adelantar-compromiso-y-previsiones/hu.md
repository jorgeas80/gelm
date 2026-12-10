# HU-17 · Adelantar el compromiso y las previsiones pendientes

Como usuario quiero adelantar el vencimiento de una tarea y revisar las previsiones que lo impiden, para confirmar el cambio conjunto sin renegociar cada elemento por separado.

## Alcance y criterios de aceptación

1. Renegociar el compromiso abre una revisión con la fecha anterior, la nueva y los elementos pendientes cuya previsión supera el nuevo vencimiento. Propone llevar únicamente esos elementos a la nueva fecha.
2. Confirmar guarda el compromiso y las previsiones afectadas en una sola transacción. Cancelar no escribe nada. La fecha nueva debe ser hoy o posterior y la tarea debe seguir abierta.
3. Las previsiones iguales o anteriores al nuevo compromiso, los elementos completados o retirados y los recordatorios no cambian. Tampoco se modifican títulos, descripciones, estados ni vínculos.
4. El detalle conserva el histórico de compromiso y, para cada previsión modificada, el elemento, la fecha anterior, la nueva y el momento del cambio. No se inventa histórico para datos anteriores.
5. Si cambian el compromiso o los elementos pendientes después de la revisión, se rechaza la confirmación y se pide revisar de nuevo. Un reenvío del cambio ya aplicado no duplica el histórico.
6. Focus Now y el orden de la lista usan las nuevas fechas. El cambio no elimina otras razones de atención. Al reiniciar se conservan las fechas y el histórico.
7. Un fallo de escritura revierte tanto el compromiso como todas las previsiones y sus registros históricos.

No incluye edición individual de previsiones ni desplazamiento automático de recordatorios. Las dependencias siguen bloqueando el marcado como antes. Llevar a la misma fecha todas las previsiones pendientes posteriores al compromiso no crea incompatibilidades en vínculos antes coherentes; las discrepancias ya registradas no se borran.

## Diseño técnico

Mantener Flask/Jinja, SQLite y los formularios CSRF existentes. Añadir una revisión de solo lectura mediante POST antes de la confirmación. Firmar el plan revisado con la clave local de la aplicación, incluyendo tarea, compromiso anterior, fecha propuesta y la instantánea de IDs y previsiones pendientes. No confiar en una lista de elementos editable enviada por el navegador.

La operación de dominio adquiere el bloqueo de escritura, vuelve a comprobar el estado y aplica todo en una transacción. Una nueva migración añade el histórico de previsiones enlazado al cambio de compromiso que lo originó. La proyección de Focus Now sigue leyendo las fechas vigentes.

## Tareas y verificación

1. Actualizar FEAT-01, UC-05 y el catálogo para documentar la revisión conjunta.
2. Incorporar migración, operación transaccional, revisión firmada y formularios e histórico en el detalle.
3. Probar revisión sin escrituras, selección de afectados, validaciones, reenvíos, formularios obsoletos, rollback, recordatorios, Focus Now y migración. Demostrar confirmación y recuperación tras reiniciar en Chromium.

Trabajo en `hu/HU-17-adelantar-compromiso-y-previsiones`. El usuario validó el recorrido local y autorizó su integración en `main` junto con la entrega de escritorio para publicar la versión estable 1.1.0.

## Verificación en la rama

La suite completa pasó 61 pruebas en Windows, incluido el recorrido de Chromium que cancela una revisión, confirma el adelanto conjunto y recupera las fechas y el histórico tras reiniciar el servidor. Las pruebas de HU-17 también cubren migración desde el esquema 15, revisión sin escrituras, elementos excluidos, recordatorios y dependencias sin modificaciones, formularios obsoletos, firma y pertenencia del plan, reenvíos y rollback después de actualizar las previsiones.
