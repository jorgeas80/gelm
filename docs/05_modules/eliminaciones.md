# Eliminaciones e historial · v1.9.0

**Referencia vigente:** incluye los cambios de conservación de Personas de la **candidata v1.15.0**, todavía sin publicar. El historial y la eliminación existen desde v1.9.0.

## Recorrido

1. Abre la ficha y pulsa **Eliminar**. Para un elemento, nota, métrica o asunto, usa el enlace junto al registro. Para una medición, despliega **Historial de mediciones**. Para una etiqueta, abre **Configuración → Etiquetas** y despliega la etiqueta.
2. Comprueba el nombre y el aviso sobre los datos asociados. Puedes escribir un motivo o dejarlo vacío. **Cancelar** vuelve a la ficha o al catálogo sin cambiar nada.
3. Pulsa **Confirmar eliminación**. GELM toma la fecha y hora locales al confirmar y abre **Configuración → Historial de eliminaciones**. Las operaciones más recientes aparecen primero. Cada entrada identifica el tipo, el título o texto y el motivo si se indicó.
4. Si eliminas un elemento, una nota o un recordatorio de una tarea, también verás la entrada en **Historial** de esa tarea.

## Volver al contexto · v1.10.2

**Estado:** disponible desde v1.10.2. La eliminación y su historial están disponibles desde v1.9.0.

Después de confirmar, se sigue abriendo el historial de eliminaciones. Un enlace permite regresar al contexto que se conserva:

| Registro eliminado | Destino de vuelta |
|---|---|
| Elemento, nota o recordatorio vinculado a tarea | Ficha de su tarea o seguimiento. |
| Métrica o medición | Ficha del objetivo. |
| Recordatorio de persona sin destino de tarea | Ficha de la persona. |
| Nota de Memoria | Ficha de la referencia. |
| Tarea o seguimiento completos | Todas las tareas o Seguimiento, respectivamente. |
| Recordatorio independiente, objetivo, persona, evento, etiqueta o referencia de Memoria | Listado correspondiente. |

Por ejemplo, tras eliminar un elemento pulsa **Volver a la tarea** para continuar en su lista de comprobación, ya sin ese elemento. No se vuelve a la confirmación ni a una ficha eliminada.

El contexto viaja en la URL del historial, con destinos internos predefinidos y el identificador de la ficha cuando corresponde. Se conserva al recargar y no se comparte como preferencia entre pestañas. Al abrir el historial desde Configuración no aparece un enlace residual de otra eliminación. No se aceptan URLs arbitrarias como destino.

Al mostrar el historial se comprueba que la ficha de destino siga existiendo. Si también se eliminó, se avisa y se ofrece un listado válido. Si Memoria se ha desactivado, sus operaciones permanecen ocultas y el retorno lleva a Configuración sin abrir contenido del módulo.

Se recupera el contexto del registro, no necesariamente la pantalla desde la que se navegó hasta él: no se conservan búsquedas, filtros, pestañas ni posición de desplazamiento. No añade una entrada al historial, no modifica registros antiguos y no permite deshacer. No requiere migraciones ni cambia las copias de seguridad.

## Qué se elimina y qué se conserva

| Eliminación | Efecto |
|---|---|
| Tarea o seguimiento | Se eliminan sus elementos, notas y avisos destinados a ella, también si tienen persona. Se quitan vínculos y bloqueos. Los recordatorios que solo la usan como contexto se conservan, retirando ese enlace. Se conservan las demás entidades. |
| Elemento | Se eliminan sus recordatorios y dependencias. Las notas siguen en la tarea. La tarea no se cierra automáticamente. |
| Recordatorio independiente o vinculado | Desaparece también de Focus Now y Para hablar. Las notas de atención guardadas en la tarea se conservan. |
| Objetivo o métrica | Se eliminan las métricas del objetivo y las mediciones de cada métrica eliminada. Las tareas se conservan. |
| Medición | Se recalcula la evaluación con las mediciones restantes. Las revisiones anteriores mantienen su instantánea. |
| Persona | Se conservan sus recordatorios sin persona vinculada. Si quedan pendientes sin fecha, se impide hasta atenderlos, descartarlos, fecharlos o reasignarlos. Los históricos resueltos sin fecha se conservan. |
| Evento o etiqueta | Se quitan sus asociaciones. Los registros asociados se conservan. |
| Referencia de Memoria | Se eliminan sus notas y se desvinculan sus tareas. Desactivar Memoria oculta también sus entradas del historial hasta reactivarla. |
| Nota de tarea o nota de Memoria | Se elimina solo ese registro y sus vínculos. |

**Desde v1.13.0:** las [personas de referencia](personas-referencia.md) añaden relaciones entre personas y tareas o seguimientos. Eliminar cualquiera de los extremos retira y archiva sus relaciones, conservando el otro extremo. Eliminar una persona no elimina las tareas o seguimientos que la referencian. Esta ampliación incorpora la migración 024.

La candidata incorpora la migración 026 y unifica los antiguos asuntos con recordatorios. El archivo de eliminación conserva los vínculos contextuales/personales retirados; no borra el recordatorio por eliminar su contexto. Las reglas y escenarios están en [Personas](personas.md).

## Límites y actualización

Eliminar retira el registro de las listas, búsquedas, revisiones pendientes y fichas. Para conservar una ficha consultable, usa las acciones de completar, retirar, resolver o descartar cuando proceda.

Hay una entrada por operación. La base local conserva una copia de los registros eliminados, incluidos los subordinados y sus históricos, junto con el motivo. La pantalla muestra el resumen de la operación. Si falla el registro, se revierte toda la eliminación. No hay papelera, recuperación individual ni borrado seguro. Las copias completas también contienen el historial. Restaurar una copia previa afecta a toda la base.

Los registros históricos, los ajustes y las copias de seguridad quedan fuera de esta acción. Hitos sigue suspendido. La migración 021 añade el historial vacío al actualizar desde v1.8.0. Las operaciones anteriores no se reconstruyen.

**Disponible desde v1.14.0:** al eliminar una entidad se retiran también sus adjuntos y los de las notas eliminadas con ella. La instantánea del historial incluye nombre, tamaño, identificador y SHA-256, pero no los bytes del archivo. Los archivos de otras fichas vinculadas se conservan. La eliminación individual de un archivo se confirma en **Gestionar adjuntos**, sin añadir una operación al historial de negocio; no ofrece deshacer ni borrado seguro. La recuperación de los bytes requiere restaurar una copia anterior completa. Véanse [Adjuntos y capturas](adjuntos-y-capturas.md).

Desde v1.10.0, en [Tareas automáticas](../02_discovery/features/FEAT-05-tareas-automaticas/feature.md), eliminar una tarea generada conserva la marca de su aparición. No se recrea esa tarea ni se detienen las siguientes; su programación la muestra como eliminada. Para detener las altas futuras hay que pausar la programación. No se ofrece eliminación de programaciones en esta primera implementación.
