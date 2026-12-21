# Modelo de dominio

**Estado: histórico de Discovery y acuerdos acumulados hasta v1.14.0.** No es la fuente funcional vigente. El [modelo actual](../05_modules/modelo-dominio.md) y [el índice del corpus](../README.md) distinguen funciones disponibles, candidatas y exploratorias. Las propuestas de Teams, participantes, 1:1 y seguimiento contextual que aparecen aquí no están implementadas; el antiguo reparto entre asuntos y avisos está sustituido en la candidata.

Este documento describe el modelo conceptual de GELM durante Discovery. No representa todavía un modelo físico de base de datos ni presupone una tecnología de implementación.

## Entidades

- Tarea
- Programación de tareas automáticas (desde v1.10.0)
- Recordatorio
- Objetivo
- Métrica
- Evento
- Hito
- Persona
- Team
- Participación
- Seguimiento contextual (Discovery)
- Referencia de Memoria (módulo opcional)
- Etiqueta compartida

## Proyecciones

- Focus Now
- Para hablar

Las proyecciones no son entidades persistidas. Se calculan a partir del estado de las entidades y sus relaciones.

## Tarea

Representa algo que el usuario debe hacer. No representa necesariamente una tarea de desarrollo, sprint o proyecto.

### Campos explorados en Discovery

- Título
- Descripción
- Responsable
- Fecha límite
- Fecha de inicio
- Fecha de fin
- Prioridad
- Estado
- Recurrencia
- Objetivo relacionado, opcional
- Etiquetas

### Relaciones y consideraciones

- Tiene una Persona como responsable.
- Puede estar vinculada a un Objetivo.
- Una Tarea puede existir sin Objetivo.
- En Discovery se exploró el Seguimiento para explicar la espera. En el primer slice el usuario conserva contexto en notas y programa intervenciones con recordatorios sobre la Tarea o un elemento de su lista.
- Shaping incorpora vínculos de bloqueo entre Tareas y entre elementos de una misma lista. Una dependencia puede impedir el cierre aunque el usuario siga trabajando. El estado «En espera» se elige manualmente.

Los campos y comportamientos incluidos en la primera entrega se detallan en la [especificación de Tareas y Focus Now](features/FEAT-01-tareas-focus-now/feature.md).

La repetición basada en completar una Tarea no está implementada. La creación independiente por calendario se define en [Tareas automáticas](features/FEAT-05-tareas-automaticas/feature.md), disponible desde v1.10.0.

## Programación de tareas automáticas

Una Programación conserva título, descripción, prioridad y etiquetas para crear Tareas Pendientes en ciertos días de la semana o cada N meses desde una fecha de inicio. No es una Tarea ni depende del estado de las anteriores. Cada aparición identifica su programación, fecha nominal, fecha ajustada de compromiso y Tarea generada.

Si GELM no se ha usado durante varias apariciones, crea solo la última debida por programación. La generación se realiza durante el uso de la aplicación, nunca mediante un servicio con GELM cerrado. Las tareas empiezan sin lista, notas, recordatorios ni vínculos. Editarlas, completarlas, pasarlas a Seguimiento o renegociar su compromiso no modifica el calendario ni el contenido de las siguientes.

La próxima aparición puede adelantarse o retrasarse desde hoy y antes de la siguiente fecha nominal, sin mover el calendario posterior. Los meses sin el día de inicio usan su último día y después recuperan el día original. Cambiar la regla recalcula el futuro y retira el ajuste puntual; cambiar solo el contenido conserva la próxima aparición. Pausar detiene las altas, no las tareas existentes; reanudar omite los días anteriores a la reanudación. Eliminar una tarea conserva la marca de su aparición y no detiene la programación.

## Tareas de seguimiento

Son Tareas con una modalidad distinta, no copias ni fichas de Memoria. Tienen espacio propio en **Seguimiento**, sin prioridad ni compromiso de vencimiento. Conservan estado, descripción, lista de comprobación, notas, etiquetas, recordatorios y relaciones. Se pueden crear directamente o pasar desde una Tarea abierta, manteniendo el identificador original.

Su única señal de Focus Now es una próxima revisión opcional. Si no tienen fecha, permanecen en Seguimiento sin generar atención por fechas antiguas, elementos, recordatorios o bloqueos. Una revisión vencida permanece pendiente hasta que el usuario la registre, cambie su fecha o la posponga. Revisar no significa finalizar: puede dejarse sin nueva fecha o programar otra posterior a hoy.

Una Tarea en Seguimiento puede activarse otra vez eligiendo prioridad y compromiso de hoy o posterior. El compromiso debe cubrir las previsiones pendientes; no se alteran automáticamente. La activación retira la revisión de seguimiento y restablece las señales ordinarias de la tarea. Los bloqueos se conservan y siguen impidiendo finalizar sus dependientes mientras queden requisitos pendientes.

El historial registra las conversiones, el compromiso y prioridad anteriores, las revisiones programadas, las decisiones y sus notas. Los cambios de modalidad y revisión se validan frente a la revisión actual del flujo, dentro de la misma transacción que guarda el historial.

Desde v1.11.0, **Registrar revisión** está disponible en cualquier momento, haya o no fecha programada y aunque sea futura. Guarda lo hablado y la próxima fecha juntos, sin duplicarlos como nota o recordatorio. La creación original permanece fija; las revisiones se consultan en la ficha y el cierre es explícito. Notas y recordatorios vinculados se reservan a las tareas normales: no hay esos apartados, bloque de contexto anterior ni nuevas altas en Seguimiento. Los datos previos se conservan internamente al cambiar de modalidad, sin convertirlos en revisiones; vuelven a mostrarse al activar como tarea. Los recordatorios independientes conservan su dominio. Se reutiliza el almacenamiento existente, sin separar ni duplicar los asuntos. Véanse las [reglas de Seguimiento](../05_modules/seguimiento.md).

**Corrección disponible desde v1.13.1:** una única acción **Añadir nota**, con texto obligatorio y próxima revisión opcional, sustituye el cambio aislado de fecha y el aplazamiento. La fecha actual en `tasks.review_day` y la instantánea histórica de cada nota en `task_workflow_history` tienen responsabilidades distintas; no son calendarios independientes ni se duplican en `notes`. Seguimiento solo expone abierto/cerrado, sin selector de estado de trabajo. El estado previo y todos los históricos se conservan; las reglas de las tareas normales no cambian. Cerrar no requiere nota, pero mantiene los requisitos pendientes como bloqueo.

## Etiquetas compartidas

Las etiquetas pertenecen a un catálogo común, no a un módulo concreto. Su nombre se normaliza en Unicode y se reutiliza sin distinguir mayúsculas. El color es opcional; cambiarlo o renombrar la etiqueta afecta a todos sus usos.

Desde v1.8.0 se pueden seleccionar varias etiquetas existentes y preparar otras nuevas durante el alta de una Tarea, también en Seguimiento, un Objetivo o una Referencia de Memoria. El borrador conserva la selección al corregir errores y, en Tareas, al revisar y volver a editar. Objeto, etiquetas nuevas y relaciones se confirman en una sola transacción, sin crear etiquetas por el mero hecho de escribir en el selector. Véase [FEAT-04 · Etiquetado ágil](features/FEAT-04-etiquetas-agiles/feature.md).

## Recordatorio

Representa algo que el usuario quiere recordar un día concreto, sin convertirlo en una Tarea, un Seguimiento ni una referencia de Memoria. Es la ampliación de los avisos ya existentes, no una segunda entidad de recordatorios.

Texto y fecha de aviso son obligatorios; el contexto y la Persona son opcionales. No tiene prioridad, compromiso de vencimiento ni lista de comprobación. Un recordatorio independiente aparece en una sección propia de Focus Now desde su fecha inclusive, hasta atenderlo, posponerlo o descartarlo. Si pasan días sin abrir GELM, sigue pendiente.

Relacionar una Persona solo aporta contexto. La opción explícita **Mostrar también en Para hablar** proyecta ese mismo registro en la conversación, incluso antes de su fecha: no crea un asunto ni una copia independiente. Atender, posponer o descartar desde una vista afecta a todas.

Los avisos sobre Tareas y elementos conservan su destino y las reglas de cierre, desmarcado, retirada y supresión de señales en Seguimiento. El destino no se cambia después de guardar. La edición permite adelantar o retrasar la fecha de un aviso pendiente; posponer exige un día posterior a hoy y a la fecha actual del aviso. Los cambios de fecha quedan en el historial; la atención y el descarte guardan fecha y nota opcional.

Las decisiones y la edición comprueban la revisión actual en la transacción para evitar sobrescribir cambios desde otra pestaña. No incluye recurrencia, notificaciones del sistema ni alarmas con GELM cerrado. Véase [FEAT-03 · Recordatorios](features/FEAT-03-recordatorios/feature.md).

## Reapertura de tareas y seguimientos

Desde v1.12.0 se puede reabrir la misma Tarea o Seguimiento después de un cierre, conservando sus relaciones, incluidos los vínculos con Memoria. Cada cierre y reapertura queda registrado con sus fechas y modalidad. No se duplican asuntos ni se reactivan elementos o avisos automáticamente; véanse las [reglas de reapertura](../05_modules/tareas/reabrir-tareas-seguimientos.md).

## Memoria (módulo opcional)

Una Referencia conserva contexto sobre un asunto, recurso o solución disponible, aunque no haya una acción propia que realizar. No es una Tarea, un Objetivo ni un Hito y puede existir de forma independiente.

- Título, contexto y enlaces como texto, sin consultar fuentes externas.
- Notas y etiquetas reutilizadas del catálogo de GELM.
- Vínculos muchos-a-muchos con Tareas, también en modalidad Seguimiento, sin duplicar su contenido.
- Fecha opcional de próxima revisión; no es un vencimiento ni determina prioridad.

Al llegar la fecha, la referencia aparece en una sección propia de Focus Now y permanece pendiente si se deja pasar. El usuario puede registrar la revisión y quitar la fecha o programar otra posterior a hoy; posponer exige una fecha futura. El historial conserva la fecha prevista, la fecha de decisión, la próxima revisión y la nota opcional. Editar o retirar la fecha programada también es posible desde la referencia.

Se activa en Configuración y está desactivado por defecto. Desactivarlo oculta navegación, pantallas, vínculos y señales, pero conserva las referencias y sus relaciones. La implementación está separada en un módulo de dominio y un blueprint propio; el núcleo solo incorpora los puntos de navegación, contexto y atención. No incluye un sistema general de plugins, LLM ni conexiones con servicios externos.

Desde v1.11.4, Memoria presenta por separado **Tareas relacionadas** y **Seguimientos relacionados** y permite seleccionar varios asuntos de la misma modalidad por lote. Los vínculos con seguimientos no añaden compromiso ni cambian sus revisiones. Véanse sus [reglas y límites](../05_modules/memoria-vinculos.md).

El Seguimiento genérico explorado en Discovery registra información sobre una entidad existente. Una Referencia de Memoria, en cambio, puede guardar un recurso o asunto por sí mismo; no obliga a crear una tarea ficticia para darle cabida.

## Objetivo

Representa un resultado que el usuario quiere conseguir.

### Campos

- Título
- Descripción
- Fecha de evaluación
- Estado

### Estados previstos

- En buen camino
- En riesgo
- Fuera de trayectoria
- Conseguido

### Relaciones y consideraciones

- Puede tener cero o varias Métricas.
- Puede tener Tareas relacionadas.
- Puede tener Seguimientos.
- El usuario establece el estado manualmente. El resultado de las Métricas se consulta por separado.

Al llegar la fecha de evaluación, Focus Now muestra las mediciones disponibles hasta ese día y su resultado. La revisión sigue visible si se deja pasar. El usuario puede posponerla a un día futuro, guardar el estado que elija y añadir una nota opcional. También puede marcar el objetivo como conseguido con una nota opcional. El historial conserva la evaluación que se mostró, la decisión y su fecha.

## Métrica

Representa la forma de evaluar cuantitativa o cualitativamente un Objetivo.

### Campos

- Título
- Descripción
- Tipo de valor
- Unidad, opcional
- Valor inicial
- Valor objetivo

### Tipo y valor actual

La Métrica determina el tipo de su valor objetivo y de sus Mediciones. La primera Medición aporta el valor inicial.

Tipos explorados en Discovery: entero, decimal, porcentaje, monetario, duración, booleano, categórico o texto.

### Acuerdos para la primera entrega

Una Medición pertenece a una Métrica y guarda un valor, su fecha de registro y una nota opcional. Para evaluar la condición de una Métrica se usa la última Medición registrada hasta la fecha de evaluación, inclusive. Si todavía no hay una Medición, la condición queda sin evaluar. El historial conserva cada Medición. Este registro concreta el uso del Seguimiento con Valor explorado en Discovery.

La primera entrega contempla valores numéricos y booleanos. La unidad se define en la Métrica. Una condición numérica combina un valor objetivo con uno de estos operadores: mayor o igual, menor o igual, estrictamente mayor, estrictamente menor e igualdad. Una condición booleana compara por igualdad con el valor esperado (Sí o No).

## Evento

Representa algo que ocurre en un momento determinado y puede resultar relevante para la atención.

### Campos

- Título
- Descripción
- Fecha
- Recurrencia
- Persona relacionada, opcional

### Consideraciones

- Puede estar asociado a una Persona.
- Puede tener Seguimientos.
- Un 1:1 puede tener Persona; una demo puede no tenerla.
- Cuando representa una conversación, indica cuándo ocurre. No contiene los asuntos que deben tratarse.
- El contexto producido durante una conversación debe sobrevivir al Evento.

## Hito

**Función suspendida desde v1.3.2.** No se muestra en navegación, pantallas ni Focus Now; las rutas están deshabilitadas. Se conservan los datos para una posible integración con otra herramienta de planificación. El texto siguiente describe el comportamiento anterior, no una función disponible actualmente.

Fecha de referencia que ocurre una sola vez. Tiene título, descripción opcional y fecha. Puede depender de varios hitos. El detalle muestra la cadena completa y avisa si un requisito está fechado después del hito. Se impiden los ciclos.

Una tarea puede estar vinculada a hitos y eventos a la vez. Si debe estar lista antes de un hito, GELM avisa en el detalle y en Focus Now cuando vence ese mismo día o después. Con fechas compatibles, Focus Now destaca el hito desde la víspera del vencimiento. El hito sirve como referencia temporal y cada tarea conserva su propio estado.

## Persona

Representa una referencia mínima a una persona relevante para el usuario.

### Campos

- Acrónimo
- Team

### Consideraciones

GELM no replica el directorio corporativo. El acrónimo permite localizar posteriormente datos como nombre, correo, cargo o fotografía en una fuente externa.

Una Persona puede tener Seguimientos directos cuando una observación no pertenece de forma más natural a otra entidad.

## Team

Representa un equipo.

### Campos

- Acrónimo

Un Team puede contener Personas y participar en varios Hitos.

## Participación

Representa la relación muchos-a-muchos entre Team e Hito.

- Un Team puede participar en varios Hitos.
- Un Hito puede involucrar varios Teams.

## Seguimiento contextual (Discovery)

Este concepto histórico describe registros sobre una entidad. No debe confundirse con la modalidad **Tarea en Seguimiento**, descrita arriba.

Representa un registro temporal de información relevante sobre otra entidad. Funciona como memoria contextual, histórico y mecanismo para indicar cuándo un asunto debe volver a recibir atención.

### Campos

- Entidad seguida
- Fecha
- Observación
- Valor, opcional
- Próxima fecha de revisión, opcional

### Entidades exploradas durante Discovery

- Tarea (la especificación del primer slice concreta este uso mediante notas, recordatorios e histórico)
- Objetivo
- Métrica
- Evento
- Persona

Todo Seguimiento debe identificar una entidad concreta.

### Valor

El Valor es opcional y su principal caso previsto es Métrica. Cuando sigue una Métrica debe respetar el tipo definido por ella.

### Próxima fecha de revisión

Indica cuándo ese Seguimiento vuelve a ser candidato para generar una señal de atención. No modifica estado, prioridad, fecha límite ni otras propiedades de la entidad seguida.

### Uso en conversaciones

Puede representar algo que preguntar a una Persona, contexto de una conversación anterior, información obtenida durante una conversación o algo que revisar posteriormente.

La nueva información debe asociarse a la entidad a la que pertenezca de forma más natural. No debe duplicarse para conseguir visibilidad en `Para hablar`.

# Proyecciones del dominio

## Focus Now

Proyección de entidades con una o más señales de atención activas.

## Para hablar

Proyección de Seguimientos y otras entidades relacionadas con una Persona que resultan relevantes para una conversación próxima.

Ni Focus Now ni Para hablar almacenan copias independientes del contenido del dominio.

Los Recordatorios solo aparecen en Para hablar cuando se ha elegido expresamente compartirlos con una Persona. Su fecha determina la señal temporal en Focus Now, no su disponibilidad contextual en la conversación.

## Eventos y tareas necesarias

Un Evento puede depender de una o varias Tareas. GELM recomienda que cada tarea venza antes del día del evento. Si vence el mismo día o después, permite guardar el vínculo y muestra el conflicto en el evento y en Focus Now. Con fechas compatibles, Focus Now destaca el evento desde la víspera del vencimiento de la tarea. La señal se mantiene hasta el día del evento mientras la tarea esté abierta y el vínculo exista.

El vínculo también admite Tareas en modalidad Seguimiento, como contexto sin compromiso de entrega. No convierte el asunto ni le asigna vencimiento: las señales de Seguimiento siguen dependiendo solo de su próxima revisión. Cerrar el asunto conserva la relación; quitar la relación no elimina el asunto.

Desde v1.11.3, GELM separa **Tareas vinculadas** y **Seguimientos vinculados** en la interfaz de Eventos. Cada apartado permite seleccionar y vincular varios asuntos de su modalidad mediante casillas, con guardado atómico de cada lote y retirada individual de vínculos. Conserva la distinción **Cerrado/Finalizada**. Véase el [recorrido de vínculos](../05_modules/seguimiento.md#vínculos-con-eventos).
