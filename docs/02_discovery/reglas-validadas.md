# Reglas de negocio exploradas y validadas en Discovery

**Estado: histórico de Discovery, no contrato funcional vigente.** La validación conceptual no significa implementación. Las referencias actuales están en [el índice del corpus](../README.md) y el [modelo vigente](../05_modules/modelo-dominio.md). Hitos está suspendido; participantes, Teams y seguimiento contextual genérico no son capacidades disponibles. Las reglas de conversación siguientes pertenecen al prototipo, no al recorrido de la candidata de Personas.

Estas reglas describen el comportamiento esperado del dominio de GELM, no su implementación técnica.

## Tareas

### RB-TASK-001 - Objetivo opcional

Una Tarea puede estar vinculada a un Objetivo, pero la relación es opcional.

### RB-TASK-002 - Contexto de espera

El usuario puede poner una Tarea `En espera` y explicar la causa en una nota. También puede registrar una dependencia formal que impida el cierre. El estado de trabajo y el bloqueo son independientes. Véase la [especificación de Tareas y Focus Now](features/FEAT-01-tareas-focus-now/feature.md).

## Objetivos

### RB-GOAL-001 - Estado del objetivo

Un Objetivo dispone de estado: `En buen camino`, `En riesgo`, `Fuera de trayectoria` o `Conseguido`. El usuario establece ese estado manualmente.

## Métricas

### RB-METRIC-001 - Tipo de valor

Una Métrica determina el tipo de los valores utilizados para evaluarla. El valor objetivo y las Mediciones deben ser compatibles con ese tipo.

### RB-METRIC-002 - Valor actual

El valor actual es el de la última Medición registrada para esa Métrica. Para una evaluación con fecha se consideran las Mediciones registradas hasta ese día, inclusive.

### RB-METRIC-003 - Histórico

La evolución histórica de una Métrica se representa mediante sus Mediciones.

## Eventos

### RB-EVENT-001 - Persona opcional

Un Evento puede relacionarse con una Persona, pero esta relación es opcional.

## Hitos

### RB-MILESTONE-001 - Dependencias entre hitos

Un Hito puede depender de varios hitos. GELM muestra la cadena, rechaza los ciclos y avisa si un requisito está fechado después del hito.

### RB-MILESTONE-002 - Fecha de referencia

Un Hito ocurre una vez y se describe mediante título, descripción opcional y fecha. Las tareas necesarias conservan su propio vencimiento. Si una vence el día del hito o después, GELM avisa.

## Personas y equipos

### RB-PERSON-001 - Referencia mínima

GELM mantiene únicamente la información mínima para referenciar una Persona. El acrónimo permite resolver posteriormente los datos de directorio desde una fuente externa.

### RB-TEAM-001 - Participación en hitos

La relación entre Team e Hito es muchos-a-muchos.

## Seguimientos

### RB-TRACKING-001 - Naturaleza transversal

En el modelo explorado durante Discovery, cada Seguimiento identifica la Tarea, Objetivo, Métrica, Evento o Persona a la que pertenece. Para Tareas, Shaping concreta el contexto en notas fechadas y las revisiones en recordatorios manuales. Las reglas sobre Seguimientos en otros ámbitos conservan su alcance de Discovery.

### RB-TRACKING-002 - Próxima revisión

Un Seguimiento puede tener próxima fecha de revisión. Antes de esa fecha no genera una señal por revisión pendiente; a partir de ella vuelve a ser candidato para hacerlo.

### RB-TRACKING-003 - Independencia de la entidad seguida

Cambiar la próxima revisión no modifica prioridad, estado, fecha límite ni otras propiedades o señales de la entidad seguida.

## Atención

### RB-ATTENTION-001 - Inclusión en Focus Now

Una entidad aparece en Focus Now cuando presenta una o más señales de atención activas. Deja de aparecer cuando dejan de existir o alcanza un estado resuelto/finalizado.

### RB-ATTENTION-002 - Señales independientes

Las señales son independientes. Posponer o desactivar una señal no elimina las demás señales activas de la entidad.

### RB-ATTENTION-003 - Explicabilidad

Toda entidad mostrada en Focus Now debe indicar las razones relevantes por las que GELM considera que requiere atención. El MVP no usa un `attention score` opaco como explicación.

### RB-ATTENTION-004 - Posponer no equivale a resolver

Posponer una revisión solo establece cuándo vuelve a generar su señal de atención. En el slice de Tareas se pospone el recordatorio concreto. El compromiso de la Tarea y las previsiones de los elementos conservan sus fechas.

### RB-ATTENTION-005 - Sin ocultación arbitraria

El MVP no ofrece un mecanismo genérico para ocultar una entidad que continúa generando señales activas. Para desaparecer de Focus Now deben cambiar las condiciones reales que originan esas señales.

## Preparación de conversaciones

### RB-CONVERSATION-001 - Para hablar es una proyección

`Para hablar` es una vista derivada de entidades y Seguimientos existentes. No constituye una entidad independiente y su desaparición no debe provocar pérdida de información.

### RB-CONVERSATION-002 - No existe TemaConversación en el MVP

Un asunto para tratar se representa mediante un Seguimiento de Persona o mediante una Tarea, Objetivo u otra entidad relacionada. Esta decisión podrá revisarse si el uso real descubre información con identidad y ciclo de vida propios que no pueda representarse sin duplicación.

### RB-CONVERSATION-003 - Evento representa cuándo se conversa

Un Evento de conversación indica cuándo tiene lugar. Los asuntos no se almacenan dentro del Evento. Los Seguimientos y próximas revisiones sobreviven al Evento.

### RB-CONVERSATION-004 - Entidad de origen

La información registrada durante una conversación se asocia a la entidad a la que pertenezca de forma más natural. No debe duplicarse el mismo conocimiento en varias entidades para conseguir visibilidad.

### RB-CONVERSATION-005 - Añadir asunto crea Seguimiento

`Añadir asunto` crea un Seguimiento sobre una entidad existente. Si el asunto no pertenece más naturalmente a otra entidad, puede asociarse directamente a Persona.

### RB-CONVERSATION-006 - Tratar un asunto

Tratar un asunto genera un nuevo Seguimiento sobre la entidad de origen. No se requiere un estado `Hablado`.

### RB-CONVERSATION-007 - Revisión futura

Cuando un asunto tratado recibe una próxima fecha de revisión futura, deja de generar una señal de conversación pendiente hasta la fecha, permanece en histórico y vuelve posteriormente a ser candidato para atención.

### RB-CONVERSATION-008 - Contexto posterior al evento

El conocimiento producido en una conversación debe continuar disponible tras finalizar el Evento y poder recuperarse posteriormente desde las entidades y Seguimientos correspondientes.

## Privacidad de observaciones

### RB-PRIVACY-001 - Introducción manual

Las observaciones relacionadas con Personas son introducidas manualmente por el usuario y no se presentan como hechos objetivos sobre la Persona.

### RB-PRIVACY-002 - Ausencia de inferencias

El MVP no infiere automáticamente emociones, estado de ánimo, actitud, rendimiento, motivación, riesgo personal ni otras características internas de una Persona.

### RB-PRIVACY-003 - Ausencia de evaluación

Las observaciones de Personas no se utilizan para puntuar, clasificar, comparar, ordenar ni evaluar su rendimiento.

### RB-PRIVACY-004 - Espacio privado

Los Seguimientos y observaciones personales de preparación de conversaciones forman parte del espacio privado del usuario y no se comparten automáticamente.
