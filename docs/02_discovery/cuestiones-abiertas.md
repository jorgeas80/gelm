# Cuestiones abiertas

Este documento registra cuestiones que todavía requieren validación o una decisión posterior.

## OQ-RELATION-001 - Persona y entidades de trabajo

### Contexto

`Para hablar` puede mostrar Tareas y Objetivos relacionados con una Persona. La experiencia visual está validada, pero el modelo conceptual todavía debe aclarar cómo se expresa explícitamente esa relación.

### Pregunta

¿Cómo conoce GELM que una Persona es relevante para una Tarea u Objetivo determinados?

### Alternativas

- responsable de Tarea;
- Seguimientos;
- Eventos;
- relaciones externas;
- relación explícita Persona-entidad;
- concepto transversal de participación.

### Restricción

La solución no debe exigir duplicar información ni crear Seguimientos artificiales solo para obtener visibilidad en `Para hablar`.

### Momento de resolución

Durante shaping, antes de cerrar las especificaciones afectadas.

## OQ-ATTENTION-001 - Selección y orden de Focus Now

### Contexto

Sabemos cuándo una entidad genera señales, pero no qué ocurre cuando hay más candidatos que espacio disponible.

### Preguntas

- ¿Cuántos elementos muestra Focus Now?
- ¿Cómo se ordenan de forma determinista y explicable?
- ¿Qué señales prevalecen?
- ¿Se garantiza diversidad de tipos?
- ¿Existe una sección secundaria para candidatos no seleccionados?

## OQ-METRIC-001 - Representación técnica de ValorMétrica

### Pregunta

¿Cómo se representa `ValorMétrica` en base de datos, API, backend y frontend?

### Alternativas consideradas

- JSON discriminado;
- columnas por tipo;
- valor numérico y textual;
- value object adaptado al stack.

### Momento de resolución

Durante arquitectura, una vez elegido el stack. No bloquea Discovery funcional.

## OQ-CONVERSATION-001 - Recuperación después del paso del tiempo

### Contexto

El prototipo ha validado registrar Seguimiento, fijar próxima revisión, retirar temporalmente el asunto y conservar histórico, pero no una persistencia real ni el paso efectivo del tiempo.

### Preguntas

- ¿Reaparece correctamente un asunto cuando llega su fecha de revisión?
- ¿Un siguiente 1:1 recupera contexto del anterior?
- ¿Se conserva contexto tras finalizar el Evento?
- ¿Puede reconstruirse `Para hablar` solo desde datos persistidos?

### Momento de resolución

Mediante specs, criterios de aceptación y tests durante Delivery. No requiere ampliar Figma.
