# HU-18 · Editar título y descripción de una tarea

Como usuario quiero corregir el título y la descripción de una tarea abierta sin recrearla ni perder su contexto.

El usuario acordó limitar esta edición a tareas abiertas. La recurrencia no forma parte de esta entrega: figura como campo explorado en el modelo de dominio, pero no existe una opción implementada de repetición de tareas.

Esta decisión describe el alcance histórico de HU-18 y v1.2.0. La creación posterior por calendario se documenta por separado en [FEAT-05 · Tareas automáticas](../../../02_discovery/features/FEAT-05-tareas-automaticas/feature.md), implementada en rama y pendiente de release; no se añade retroactivamente a esta historia.

## Criterios de aceptación

1. El detalle de una tarea abierta ofrece **Editar título y descripción**, con sus valores actuales. El título es obligatorio y se recortan sus espacios exteriores. La descripción es opcional y conserva su texto.
2. Guardar actualiza la misma tarea, su cabecera, el listado y el título mostrado en Focus Now. No modifica fechas, estado, prioridad, elementos, etiquetas, recordatorios ni vínculos.
3. Cada cambio efectivo conserva los textos anterior y nuevo y su instante y día local. El histórico permanece consultable después de finalizar la tarea.
4. Un título vacío se rechaza sin guardar y conserva el formulario corregible. Una tarea inexistente responde 404. Una finalizada no ofrece la acción y rechaza el intento de modificación.
5. Si otro formulario cambió el texto mientras se editaba, se rechaza el envío obsoleto. Reenviar los mismos valores ya guardados no duplica el histórico. Cambiar estado o prioridad no invalida una edición de texto.
6. La actualización y su histórico se guardan en una única transacción. Un fallo revierte ambas escrituras. La migración conserva las tareas existentes sin inventar cambios históricos.

## Diseño técnico y tareas

1. Añadir una migración para el histórico de contenido, con tarea, valores anteriores y nuevos, instante UTC y día local. Su último ID sirve como versión del formulario, sin incluir copias ocultas de la descripción.
2. Incorporar la operación transaccional en `gelm/tasks.py` y una ruta POST CSRF en `gelm/web.py`. Releer la tarea y su versión bajo bloqueo de escritura.
3. Reutilizar el detalle Jinja para el formulario, los errores corregibles y el histórico. Mantener el estilo de las acciones existentes, sin añadir dependencias.
4. Verificar los criterios con pytest y un recorrido Chromium que edita, reinicia y recupera el texto y su histórico.

Rama de trabajo: `hu/HU-18-editar-texto-tareas`. Tras la implementación, el usuario solicitó integrar estos cambios y publicar una versión. Se prepara 1.2.0 como nueva funcionalidad compatible, siguiendo el criterio de SemVer documentado en el flujo de trabajo. La recurrencia sigue fuera de alcance.

## Verificación en la rama

Las 8 pruebas seleccionadas pasaron en Windows. Cubren actualización e identidad de la tarea, conservación de los elementos, escape de texto, formulario inválido corregible, historial y reenvíos, versiones obsoletas, cambios de estado independientes, rechazo de tareas cerradas, CSRF, rollback y migración desde el esquema 16. El recorrido Chromium verifica edición, saltos de línea, visibilidad en Focus Now y el listado, reinicio, borrado de la descripción y consulta del histórico tras finalizar.
