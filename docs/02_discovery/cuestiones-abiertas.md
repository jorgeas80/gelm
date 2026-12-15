# Cuestiones abiertas

Este documento registra cuestiones que todavía requieren validación o una decisión posterior.

## Próximas mejoras solicitadas

- [Filtro de pendientes en la lista de comprobación](../05_modules/tareas/filtrar-lista-comprobacion.md): resuelto y disponible desde v1.10.1. Vista inicial completa, sin recordar la selección y sin cambios de datos.
- **Reabrir tareas finalizadas y seguimientos cerrados:** solicitado; pendiente de Discovery. Abordar después de integrar y publicar v1.11.3 y recuperar `main` limpio, en una rama y versión nuevas. No forma parte de v1.11.2 ni de v1.11.3.

## OQ-REOPEN-001 - Reabrir tareas y seguimientos

### Contexto

El usuario quiere recuperar una tarea finalizada o un seguimiento cerrado para continuar trabajando en el mismo asunto. Es una mejora futura, no una función disponible ni una corrección ya implementada.

### Decisiones pendientes

Definir la acción explícita de reapertura y cómo se conservan identidad, fecha de creación e historial de cierres; concretar el estado inicial, el compromiso o la próxima revisión, y el efecto sobre lista de comprobación, recordatorios, dependencias y señales de Focus Now. No asumir el desmarcado de elementos ni la reactivación automática de avisos.

### Momento de resolución

Después de integrar y publicar v1.11.3 y dejar `main` limpio. Preparar entonces el shaping y una nueva rama/versión, sin incluir la reapertura en la candidata de eventos y seguimientos.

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
