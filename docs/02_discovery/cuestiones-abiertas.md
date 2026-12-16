# Cuestiones abiertas

Este documento registra cuestiones que todavía requieren validación o una decisión posterior.

## Próximas mejoras solicitadas

- [Filtro de pendientes en la lista de comprobación](../05_modules/tareas/filtrar-lista-comprobacion.md): resuelto y disponible desde v1.10.1. Vista inicial completa, sin recordar la selección y sin cambios de datos.
- **Vincular seguimientos con Memoria:** resuelto en v1.11.4, antes de la reapertura. Véanse sus [reglas y recorrido](../05_modules/memoria-vinculos.md).
- **Reabrir tareas finalizadas y seguimientos cerrados:** reglas aprobadas e implementadas en la candidata v1.12.0-dev, pendiente de validación y publicación. Véanse el [recorrido, los límites y la migración](../05_modules/tareas/reabrir-tareas-seguimientos.md). No forma parte de v1.11.4.

## OQ-REOPEN-001 - Reabrir tareas y seguimientos

### Contexto

El usuario quiere recuperar una tarea finalizada o un seguimiento cerrado para continuar trabajando en el mismo asunto. Las reglas siguientes están aprobadas e implementadas en la candidata v1.12.0-dev; todavía no están publicadas en una release estable.

### Reglas aprobadas

- Acción **Reabrir** en la ficha cerrada, con confirmación. Conservar identidad, fecha de creación y vínculos; registrar cierres y reaperturas en el historial.
- Tareas: elegir un compromiso de hoy o posterior, conservar prioridad y permitir elegir estado, inicialmente **Pendiente**.
- Seguimientos: próxima revisión opcional e inicialmente vacía; estado elegible, inicialmente **En espera**.
- No desmarcar elementos, recuperar retirados ni reactivar recordatorios antiguos automáticamente.
- Si una tarea ya finalizada depende del asunto que se quiere reabrir, impedirlo y explicar que primero debe reabrirse la dependiente, para no dejar una tarea finalizada con requisitos pendientes.

### Momento de resolución

Tras publicar v1.11.4 con los vínculos de Memoria y recuperar `main` limpio, la implementación de reapertura se prepara en `feat/reabrir-tareas-seguimientos`, como v1.12.0-dev. Pendiente de validación del usuario antes de integrar y publicar; no se mezcla con la entrega de Memoria.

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

**Resuelta para el primer slice.** Se muestran todas las Tareas abiertas con señales activas, una sola vez por Tarea. El usuario puede agruparlas por prioridad, vencimiento o estado. El orden dentro de cada grupo está definido en la [especificación de Tareas y Focus Now](features/FEAT-01-tareas-focus-now/feature.md).

### Pendiente para futuros slices

¿Cómo se presentarán juntas las señales de Tareas, Objetivos, Eventos y Personas cuando esos tipos se incorporen a la misma vista?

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
