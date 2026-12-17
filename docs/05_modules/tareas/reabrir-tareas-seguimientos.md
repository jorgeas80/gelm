# Reabrir tareas y seguimientos

**Disponible desde v1.12.0.** Implementa las reglas aprobadas en [OQ-REOPEN-001](../../02_discovery/cuestiones-abiertas.md#oq-reopen-001---reabrir-tareas-y-seguimientos), sobre v1.11.4.

## Recorridos

Desde **Todas las tareas → Finalizadas**, abre la tarea y pulsa **Reabrir tarea**. Elige un compromiso de hoy o posterior y un estado; inicialmente se propone **Pendiente**. La prioridad se conserva. Confirma la reapertura o cancela para volver sin modificar nada.

Desde **Seguimiento → Cerrados**, abre el asunto y pulsa **Reabrir seguimiento**. La próxima revisión es opcional e inicialmente está vacía. Hasta v1.13.0, el estado propuesto es **En espera**, pero puedes elegir otro. Confirma para recuperar el mismo seguimiento, sin convertirlo en tarea ni asignarle prioridad o compromiso.

**En preparación · 1.13.1-dev:** la reapertura del seguimiento deja de ofrecer estado de trabajo: conserva internamente el que tenía, sin mostrarlo ni cambiarlo. Las tareas normales mantienen la elección de estado. Esta corrección forma parte del [recorrido simplificado de Seguimiento](../seguimiento.md) y no requiere migraciones.

La revisión al reabrir admite cualquier fecha válida, igual que al crear un seguimiento. Una fecha de hoy o anterior lo muestra entre los seguimientos por revisar; sin fecha no genera esa señal. Una tarea reabierta sigue las reglas normales de Focus Now según su nuevo compromiso, elementos y dependencias, sin aparecer por el mero hecho de reabrirse.

## Qué se conserva

La identidad, fecha de creación, título, descripción, notas, etiquetas, revisiones y vínculos son los del mismo asunto. No se crean copias ni nuevas apariciones de una programación automática. Los vínculos con eventos, objetivos y Memoria se mantienen.

La lista de comprobación conserva fechas, completados y retirados. No se desmarca ni recupera ningún elemento automáticamente; después puedes desmarcar un completado con las reglas existentes o añadir trabajo nuevo. Si una base antigua contiene previsiones pendientes, el compromiso elegido debe cubrirlas. No se modifican sus fechas.

Los recordatorios antiguos no se reactivan. Los atendidos o descartados mantienen su resolución; los demás permanecen **Sin efecto**, también si después se desmarca un elemento o se activa un seguimiento como tarea. Se pueden crear avisos nuevos sobre una tarea reabierta. Los avisos independientes no cambian.

## Dependencias y protección de cambios

No se puede reabrir un requisito si uno de sus dependientes sigue finalizado o cerrado y el vínculo no está retirado. GELM indica qué asuntos hay que reabrir primero. Al abrirlos y después reabrir el requisito, se recupera el bloqueo normal: el dependiente no puede volver a finalizar mientras ese requisito siga abierto. Los vínculos retirados no bloquean la reapertura.

La reapertura, los avisos que deben permanecer sin efecto y el historial se guardan en una única transacción. Un fallo de almacenamiento no deja cambios parciales y conserva el formulario para reintentar. Los errores de fecha o estado conservan lo enviado para corregirlo.

Un formulario de reapertura obsoleto o de un asunto ya abierto se rechaza sin sobrescribir datos ni duplicar historial. Los formularios de cierre nuevos también comprueban su revisión para no cerrar desde una pestaña anterior un asunto que se acaba de reabrir. Se conservan las llamadas de cierre anteriores sin revisión.

## Historial, migración y copias

**Historial → Historial de cierres y reaperturas** conserva cada cierre y reapertura, con fecha, modalidad, estado y compromiso/prioridad o revisión de ese momento. Reabrir retira el cierre de la ficha activa, no de su historial. Los próximos cierres se añaden sin sustituir los anteriores.

La migración **023** incorpora ese historial y una fecha persistente para mantener sin efecto los avisos anteriores. Para los asuntos ya cerrados registra el cierre que consta en la base, conservando su fecha y hora si existen: no inventa horas ni cierres anteriores que no estuvieran almacenados. No modifica sus datos ni los abre.

Antes de actualizar, cierra GELM y guarda una copia completa. Para una prueba aislada, usa un directorio diferente con `--datos`. El arranque guarda una copia previa a la migración. El formato del archivo `.gelm` se mantiene, incorporando el esquema 023 y los nuevos datos; las copias antiguas compatibles se migran en un temporal al restaurar. Una versión anterior no puede abrir la base migrada ni una copia de ese esquema. Para volver a v1.11.4, utiliza la copia previa en otro directorio.

Eliminar un asunto incluye su historial de cierres/reaperturas en el archivo de la eliminación. No hay un deshacer automático ni restauración individual de ese registro.
