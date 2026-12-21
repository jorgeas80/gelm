# Personas de referencia · v1.13.0

**Estado:** disponible desde v1.13.0.

**Cambio en la candidata v1.15.0:** el catálogo se llama **Personas** y su ficha se centra en la [agenda Para hablar](personas.md). No muestra tareas/seguimientos de referencia; se conservan todas las relaciones y su gestión desde las fichas del trabajo. Esta ampliación todavía no está publicada.

**Navegación desde v1.13.1:** en las fichas de tareas y seguimientos, abre la pestaña **Personas** para consultar y modificar estas relaciones. Añadir o quitar vínculos vuelve a esa pestaña; el alta sigue ofreciendo la selección original. Véase la [organización de las fichas](seguimiento.md#pestañas-de-tareas-y-seguimientos).

## Alcance

Una tarea o seguimiento puede tener ninguna, una o varias personas de referencia. Se seleccionan del catálogo de **Personas** (antes **Para hablar**), sin duplicar personas ni crear contactos dentro del formulario. Es una relación de contexto: no asigna responsables, no envía notificaciones ni crea temas de conversación o recordatorios.

Los asuntos de conversación que ya estaban vinculados a una tarea conservan su recorrido independiente. No se convierten automáticamente en personas de referencia.

## Recorridos

1. Crea las personas que necesites en **Personas → Añadir persona**, con su nombre o acrónimo.
2. En **Nueva tarea** o **Nuevo seguimiento**, marca varias casillas de **Personas de referencia**. La selección es opcional. En una tarea, **Revisar tarea** muestra los nombres y **Volver a editar** conserva las casillas antes de confirmar.
3. En una ficha existente, abre **Personas de referencia → Añadir personas de referencia**, marca las disponibles y confirma **Vincular personas seleccionadas**. Puedes repetir para incorporar otras.
4. Abre una persona desde la ficha para consultar su contexto. **Quitar vínculo** retira solo esa relación y vuelve a la misma tarea o seguimiento; no elimina la persona, el asunto ni los demás vínculos.
5. La ficha de persona abre su agenda, no listas recíprocas del trabajo. Las referencias no incrementan su contador de temas pendientes. Para consultar o quitar la relación, usa la pestaña **Personas** de la tarea/seguimiento.

## Reglas y límites

- Cambiar entre tarea y seguimiento, cerrar o reabrir conserva las personas asociadas. Se pueden añadir o quitar referencias también en fichas cerradas: no modifica su estado, fechas, prioridad ni historial de cierres.
- Los seguimientos siguen sin prioridad ni compromiso de entrega. Vincular una persona no cambia sus revisiones ni las señales de Focus Now.
- Cada lote se valida y guarda completo en una transacción. Si una persona desaparece antes de confirmar, se rechaza la selección sin vínculos parciales. Reenviar o repetir un identificador no duplica vínculos.
- Un alta nueva guarda contenido, etiquetas, elementos y personas conjuntamente. Los errores de validación o almacenamiento conservan el borrador y su selección. Si una persona ya no está disponible, se señala expresamente y se puede desmarcar.
- Reenviar la confirmación de un alta no recupera vínculos retirados después. Cambiar las personas de ese mismo borrador ya confirmado produce conflicto; se deben gestionar desde la ficha.
- Eliminar una tarea o seguimiento retira sus vínculos, conservando las personas. Eliminar una persona retira sus referencias, conservando tareas, seguimientos y recordatorios. La candidata incorpora la [protección de pendientes sin fecha](personas.md): resolverlos, fecharlos o reasignarlos antes. Las relaciones retiradas por una eliminación se incluyen en su archivo histórico. No hay deshacer individual.
- Los formularios funcionan sin JavaScript y en móvil. No se añaden filtros de búsqueda por persona, gestión de contactos externa ni edición de vínculos desde la ficha de la persona.

## Migración, copias y actualización

La entrega original incorporó la **migración 024**, con `task_people` inicialmente vacía, sin inferir asociaciones ni añadir datos personales de ejemplo. La candidata v1.15.0 conserva estas relaciones y añade la [migración 026 de agenda](personas.md). Las copias completas incluyen los vínculos; restaurar una copia compatible anterior actualiza el esquema, dejando vacías las relaciones que no existían en esa copia. El formato `.gelm` sigue siendo el 1.

**Antes de probar o actualizar, cierra GELM y guarda una copia completa de su directorio de datos.** El arranque guarda también una copia previa a migrar. Para una prueba aislada, utiliza `--datos RUTA_DE_PRUEBA`: el modo desarrollo por sí solo no aísla los datos.

**v1.12.1 y anteriores no pueden abrir una base o copia con el esquema 024.** Para volver a una versión anterior, utiliza la copia previa en otro directorio; no arranques el ejecutable antiguo sobre los datos migrados.
