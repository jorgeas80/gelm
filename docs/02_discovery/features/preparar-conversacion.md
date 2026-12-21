# Preparar conversación

**Archivo histórico de Discovery y del primer recorrido, no contrato vigente.** El rediseño desde v1.15.0 se especifica en [Personas](../../05_modules/personas.md) y [Recordatorios](../../05_modules/recordatorios.md). Las hipótesis siguientes sobre seguimientos contextuales y 1:1 no son funciones implementadas. El recorrido vigente mantiene los temas futuros visibles en la agenda, aunque todavía no generen atención por fecha.

## Estado

Discovery - concepto validado mediante prototipo.

El recorrido ampliado de Discovery se conserva como referencia. Las menciones a Seguimientos de Tarea describen la interacción explorada en Figma. El [primer slice](FEAT-01-tareas-focus-now/feature.md) ya define notas y recordatorios para Tareas; su integración con «Para hablar» queda pendiente del shaping de conversaciones.

## Primera entrega

El usuario probó y validó el primer recorrido de asuntos por persona. La antigua referencia a HU-11 no cuenta con un expediente de esa historia en el repositorio; no constituye trazabilidad completa de Delivery.

Desde **Para hablar**, registra a una persona mediante su nombre o acrónimo y apunta qué necesitas tratar. Puedes enlazar una tarea para recuperar su contexto. El asunto sigue pendiente mientras quede algo que hablar con esa persona. Al resolverlo, queda disponible en **Resueltos**. Si surge una acción posterior, puedes registrarla desde Tareas o Recordatorios. La lista se puede consultar cuando tengas ocasión de hablar con la persona.

## Problema

Antes de una conversación, especialmente un 1:1, el usuario necesita recuperar asuntos que pueden proceder de observaciones personales, Tareas, Objetivos, Eventos y Seguimientos anteriores. Mantener una lista independiente duplicaría información.

## Resultado esperado

El usuario debe poder identificar qué conviene tratar, por qué aparece, de qué entidad procede, consultar contexto, registrar nueva información y decidir cuándo revisarla de nuevo.

> ¿De qué tengo que hablar con esta persona?

## Hipótesis validada

Para el MVP, Persona + Evento + Seguimiento son suficientes. No es necesaria una entidad `TemaConversación`.

`Para hablar` es una proyección del dominio.

## Responsabilidades

### Persona

Representa con quién está relacionado el contexto. Puede tener Seguimientos directos cuando una observación no pertenece más naturalmente a otra entidad.

### Evento

Representa cuándo ocurre una conversación. No contiene sus temas. Los asuntos y el contexto sobreviven al Evento.

### Seguimiento

Conserva qué se observó, cuándo, sobre qué entidad y cuándo revisar de nuevo. La información nueva se asocia a la entidad a la que pertenezca realmente.

## Vista Para hablar

Puede incluir Seguimientos de Persona, Tareas relacionadas, Objetivos relacionados, elementos cuya revisión ha llegado y contexto relevante para un próximo Evento.

Cada elemento muestra qué conviene tratar, por qué, de dónde procede y el último contexto disponible.

## Añadir asunto

`Añadir asunto` crea un Seguimiento sobre Persona, Tarea, Objetivo u otra entidad existente. No crea `TemaConversación`.

## Tratar ahora

Permite registrar un Seguimiento sobre la entidad de origen y, opcionalmente, una próxima revisión. No existe un estado artificial `Hablado`.

Si se fija revisión futura, el asunto deja de aparecer en `Para hablar` hasta que vuelva a generar señal; el histórico permanece.

## Privacidad

Las observaciones son manuales, privadas y subjetivas. No son evaluaciones, rankings, puntuaciones ni inferencias automáticas sobre la Persona.

## Validación realizada

El prototipo validó:

1. acceso desde Focus Now;
2. próximo 1:1 como Evento relacionado;
3. asuntos procedentes de Persona, Tarea y Objetivo;
4. nuevo asunto como Seguimiento de Persona;
5. registro durante conversación sobre Persona, Tarea u Objetivo;
6. próxima revisión;
7. retirada temporal de `Para hablar`;
8. conservación en histórico.

## Pendiente de Delivery

Se probará con persistencia real:

- reaparición al llegar la revisión;
- recuperación en conversación posterior;
- supervivencia tras finalizar Evento;
- reconstrucción completa de `Para hablar` desde datos persistidos.
