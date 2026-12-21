# Seguimiento: asuntos, notas y próxima revisión

**Estado:** recorrido simplificado disponible desde **v1.13.1**. Sustituye los controles de revisión introducidos en v1.11.0; no añade otra modalidad ni duplica los asuntos.

## Qué representa

Un seguimiento es un asunto abierto que quieres volver a mirar: por ejemplo, un ticket pendiente de respuesta. Conserva título, descripción editable y fecha de creación fija. Las revisiones registran qué ocurrió y cuándo has acordado volver a revisarlo, hasta que decidas cerrarlo.

No es un recordatorio por cada conversación ni una entrada de Memoria. El recordatorio independiente sirve para recordar algo un día concreto. **Notas del seguimiento** guarda lo hablado y la siguiente fecha juntos; no usa ni duplica las notas o los recordatorios de las tareas normales.

## Recorrido

1. Crea un seguimiento con título, descripción y próxima revisión opcional, o pasa una tarea abierta a Seguimiento.
2. Abre la ficha y pulsa **Añadir nota** en **Notas del seguimiento**. Está disponible con o sin fecha programada, aunque sea futura o ya haya vencido.
3. Escribe una **Nota del seguimiento**, obligatoria, y elige una **Próxima revisión**, opcional y posterior a hoy. Pulsa **Guardar nota** para guardar ambos datos juntos.
4. Si dejas la próxima fecha vacía, se retira la fecha anterior, aunque fuera futura. El asunto sigue abierto y accesible en Seguimiento, pero sin señal en Focus Now.
5. Consulta las notas en la ficha, de más reciente a más antigua. **Historial** conserva además los cambios de fecha y aplazamientos anteriores y las conversiones de modalidad.
6. Cuando llegue la fecha, Focus Now muestra el mismo seguimiento. Ofrece las mismas acciones: **Añadir nota** con próxima revisión opcional, o **Cerrar seguimiento**.
7. Cuando el asunto termine, pulsa **Cerrar seguimiento**, sin necesidad de escribir una nota ni fijar otra fecha. La ficha y sus notas siguen consultables en **Seguimiento → Cerrados**. Se mantiene el bloqueo de cierre si quedan elementos o requisitos pendientes.

## Reglas y límites

- La fecha de creación no cambia al revisar, reprogramar o cerrar. Si el seguimiento procede de una tarea, conserva la fecha de creación de esa tarea.
- La fecha de registro de cada nota la fija el reloj real de GELM. La próxima fecha es opcional, pero, si se indica al añadir una nota, debe ser posterior a hoy.
- Puedes añadir varias notas el mismo día, incluso sin fecha programada. Cada nota confirmada añade un registro, sin sobrescribir los anteriores. El texto vacío o compuesto solo por espacios se rechaza.
- La próxima revisión vigente se muestra como información. Se retiran **Guardar fecha de revisión**, **Posponer revisión** y el selector de estado de trabajo de Seguimiento, también en alta y reapertura. El listado distingue **Abierto** y **Cerrado**, no estados propios de ejecución de tareas.
- Los formularios antiguos de fecha aislada o aplazamiento se rechazan con un conflicto que remite a **Añadir nota**. Los cambios de estado o prioridad sobre un seguimiento se rechazan. Las tareas normales conservan esas funciones.
- Un formulario obsoleto no sobrescribe otra revisión, un cierre o una activación. Reenviar la misma revisión produce un conflicto, no una entrada duplicada.
- Si la fecha no es válida o falla el guardado, se muestra el error. El formulario conserva lo escrito en la ficha para corregirlo o reintentarlo. Historial y próxima fecha se guardan en la misma transacción; si falla, no se guarda ninguna parte.
- Un seguimiento cerrado no admite más revisiones. Si conserva elementos o requisitos pendientes, siguen aplicándose las reglas de cierre anteriores: deben resolverse antes de cerrarlo.
- No se muestran los apartados de notas de tarea, Recordatorios ni Contexto anterior. Las notas del seguimiento usan su propio recorrido; se rechazan las rutas de notas y avisos de tarea sobre un seguimiento. El selector de destino de un recordatorio solo ofrece tareas normales abiertas.
- La búsqueda de Seguimiento consulta título, descripción, elementos y revisiones, no notas o recordatorios anteriores que no se muestran en la ficha.
- Activar como tarea conserva el identificador, creación, contenido, vínculos y revisiones; exige elegir prioridad y compromiso. Su historial sigue accesible. No se convierte cada revisión en una tarea nueva.
- La vista previa de fechas sigue siendo de solo lectura y no ofrece acciones de revisión. No hay alarmas con GELM cerrado ni avisos externos.

## Compatibilidad y alcance

La v1.13.1 no añade migraciones ni cambia las copias respecto a v1.13.0; se mantiene el esquema 024. Se reutilizan la modalidad existente y su historial de flujo: no se separan ni duplican registros, no se convierten notas antiguas en revisiones inventadas y no se modifica retrospectivamente el historial.

`tasks.review_day` guarda una única próxima revisión vigente. `task_workflow_history` conserva cada nota, su fecha real de registro y la instantánea de próxima revisión acordada. Esa instantánea histórica no es otro calendario activo; ambas escrituras son atómicas. No se inserta una segunda copia en `notes`. Los antiguos registros `schedule` y `postpone`, incluidos los que no tenían texto, permanecen consultables con su significado original.

El estado de trabajo almacenado se conserva internamente para no perder la información al convertir o reabrir asuntos antiguos; ya no se elige ni se muestra como estado de un seguimiento. Se recupera al activar como tarea. Una nueva alta usa internamente **En espera**; reabrir conserva el valor existente. Abierto o cerrado depende de su cierre real, no de ese campo.

Cambiar de modalidad no borra físicamente notas o recordatorios previos de una tarea ni los presenta como contexto antiguo en Seguimiento. Al activarla de nuevo como tarea, recupera esos apartados con sus datos. Los avisos anteriores mantienen su supresión de señales mientras el asunto esté en Seguimiento; no se pueden añadir nuevas notas al atenderlos en esa modalidad.

Las tareas ordinarias conservan sus reglas de trabajo; sus apartados se organizan en pestañas como se describe a continuación. Los recordatorios independientes y Memoria conservan sus recorridos. El concepto histórico de **Seguimiento contextual (Discovery)** del [modelo de dominio](../02_discovery/modelo-dominio.md) sigue siendo una idea distinta, no otra capacidad implementada por esta entrega.

## Pestañas de tareas y seguimientos

**Disponible desde v1.13.1.** La ficha deja de apilar todo el contexto en una pantalla. La cabecera común conserva título, descripción, etiquetas y objetivo vinculado cuando exista.

| Pestaña | Contenido |
|---|---|
| Detalle de una tarea | Compromiso, estado, prioridad, registro y lista de comprobación. Conserva las acciones de finalizar, reabrir y pasar a Seguimiento. |
| Detalle de un seguimiento | Próxima revisión vigente, registro, notas del seguimiento y lista de comprobación. Conserva el cierre, la reapertura y la activación como tarea. |
| Requisitos | Dependencias externas, cadena de requisitos, alta y retirada de vínculos. Los requisitos entre elementos permanecen junto a sus elementos en la lista principal. |
| Personas | Personas de referencia y sus controles de vinculación. |
| Eventos | Eventos vinculados y sus controles de vinculación. |
| Memoria | Referencias vinculadas, búsqueda y vinculación. Solo aparece con el módulo activado. |
| Notas y recordatorios | Solo en tareas normales: notas de tarea y avisos con sus acciones anteriores. No duplica las notas propias del seguimiento. |
| Historial | Los históricos existentes, sin mezclarlos con la vista principal ni modificar datos antiguos. |

Cada pestaña tiene un enlace con `vista` y señala la selección actual. Abrir una ficha desde un listado, Focus Now u otro asunto lleva a **Detalle**; vincular o quitar contexto vuelve a su pestaña. Buscar referencias conserva **Memoria** y la consulta. Los cambios de etiquetas de notas o avisos regresan a **Notas y recordatorios**.

La navegación carga una página, funciona sin JavaScript y permite recargar o usar Atrás sin volver a mostrar todos los apartados juntos. Las pestañas se distribuyen en varias líneas si no caben en móvil. Confirma los formularios antes de cambiar de pestaña: no se añade guardado automático de borradores. Una pestaña inexistente, Memoria desactivada o las notas de tarea sobre un seguimiento no tienen una vista accesible y responden 404.

No cambia la persistencia, la pertenencia de las notas, los vínculos ni las reglas de cierre. No añade migraciones ni cambios en copias respecto a v1.13.0.

**Disponible desde v1.14.0:** añade una pestaña **Adjuntos** tanto a tareas como a seguimientos, sin cargar la vista principal con ese apartado. Los formularios de alta y de nota admiten archivos y capturas pegadas; los archivos de cada nota se consultan junto a ella. Conserva el modelo de notas, el cierre y la próxima revisión. Esta ampliación sí añade la migración 025. Véanse las [reglas, copias y limitaciones de plataforma](adjuntos-y-capturas.md).

## Vínculos con eventos

**Disponible desde v1.11.3.** El vínculo de un evento con un seguimiento ya está admitido en las versiones anteriores; esta entrega separa ambas modalidades y permite seleccionar varias de una vez.

La ficha del evento tiene dos apartados independientes: **Tareas vinculadas** y **Seguimientos vinculados**. **Vincular tareas** y **Vincular seguimientos** ofrecen, mediante casillas, los asuntos abiertos de su modalidad que todavía no estén vinculados. Puedes marcar varias tareas y confirmar **Vincular tareas seleccionadas**, o varios seguimientos y confirmar **Vincular seguimientos seleccionados**, y repetir para añadir más. Funciona sin JavaScript y no exige escoger un único asunto.

Cada apartado permite abrir las fichas o **Quitar vínculo** individualmente, sin afectar a los demás vínculos ni eliminar el asunto. Cada vínculo referencia el mismo registro, no una copia. Un seguimiento se muestra **sin compromiso de entrega**: no se le exige fecha, no se activa como tarea y no genera avisos de entrega del evento. Su próxima revisión mantiene sus propias reglas de Focus Now.

El lote seleccionado se guarda en una única transacción. Si un registro no existe, ha cambiado de modalidad o se ha cerrado antes de confirmar, se rechaza el lote con un error y no se vincula parcialmente. Un error de almacenamiento revierte el lote. Repetir un envío o repetir un identificador no duplica vínculos; no elegir ninguna casilla muestra un error. Se conservan las rutas y los vínculos anteriores.

Cerrar el seguimiento conserva el vínculo y lo identifica como **Cerrado**, mientras una tarea finalizada mantiene **Finalizada**. Los cerrados no se ofrecen para crear vínculos nuevos desde el selector. No hay migraciones ni cambios en las copias respecto a v1.11.2.

Desde **v1.12.0**, **Reabrir seguimiento** está disponible en una ficha cerrada, con revisión opcional inicialmente vacía. Hasta v1.13.0 ofrecía estado elegible, inicialmente **En espera**; desde v1.13.1 conserva el estado interno, sin selector. Conserva identidad, fecha de creación, revisiones y vínculos, sin recuperar elementos ni avisos antiguos. Los cierres y reaperturas se consultan en Historial. Véanse las [reglas y la migración](tareas/reabrir-tareas-seguimientos.md).

## Vínculos con Memoria

Desde **v1.11.4**, los seguimientos tienen su propio apartado en la referencia de Memoria y se pueden vincular varios mediante casillas. Desde la ficha del seguimiento también se pueden buscar y vincular referencias existentes. Se conserva el mismo asunto, sin prioridad ni compromiso de entrega; cerrar el seguimiento o desactivar Memoria no borra el vínculo. Véanse el [recorrido, la compatibilidad y los límites](memoria-vinculos.md).

## Personas de referencia · v1.13.0

**Disponible desde v1.13.0.** Permite seleccionar varias personas del catálogo al crear el seguimiento o desde su ficha. No crea temas de conversación ni recordatorios, ni altera su contador de pendientes. Cerrar, reabrir o activar como tarea conserva los vínculos. En la candidata v1.15.0, **Personas** sustituye el nombre Para hablar y se retiran las listas recíprocas de trabajo de la ficha de persona, sin eliminar las relaciones. Véanse los [recorridos, reglas y precauciones](personas-referencia.md).

## Eventos desde la tarea o el seguimiento · v1.12.1

**Disponible desde v1.12.1.** Completa el recorrido de los vínculos existentes desde la ficha de una tarea o seguimiento.

En la ficha de una tarea o seguimiento, abre **Eventos vinculados → Vincular eventos**, marca uno o varios eventos existentes y confirma **Vincular eventos seleccionados**. La lista ofrece los eventos aún no asociados, ordenados por fecha y título, también si su fecha ya ha pasado. **Ir a Eventos** permite acceder al alta habitual; no crea un evento dentro de este formulario.

Los vínculos se ven desde ambos extremos y permiten navegar al otro registro. **Quitar vínculo** retira solo esa relación y vuelve a la misma ficha; también se puede quitar desde el evento. No borra ni duplica tareas, seguimientos o eventos, ni cambia sus fechas. En una tarea abierta se muestran los conflictos de plazo existentes; un seguimiento aporta contexto sin compromiso de entrega ni avisos nuevos.

Solo los asuntos abiertos pueden añadir vínculos nuevos desde este formulario, igual que desde el selector del evento. Cerrar conserva los vínculos, que siguen consultables y se pueden quitar individualmente; reabrir recupera la opción de añadir. Cambiar entre tarea y seguimiento conserva las relaciones.

El lote se guarda completo o no se guarda: se rechaza una selección vacía, un evento o asunto eliminado, o un asunto cerrado o cambiado de modalidad antes de confirmar. Los errores se muestran expresamente. Reenviar o repetir un identificador no duplica vínculos; un fallo de almacenamiento revierte todo el lote y permite reintentarlo. Funciona sin JavaScript y en móvil. Reutiliza `event_tasks`, sin migraciones ni cambios en el formato de las copias respecto a v1.12.0.
