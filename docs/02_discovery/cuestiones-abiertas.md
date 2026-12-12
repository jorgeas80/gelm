# Cuestiones abiertas

Este documento registra cuestiones que todavía requieren validación o una decisión posterior.

## OQ-IDENTITY-001 - Identidad corporativa e integraciones

### Contexto

Se ha registrado la [idea de conectar una cuenta GMV mediante Microsoft Entra ID](ideas/identidad-corporativa-entra-id.md) para facilitar futuras integraciones. No está implementada, priorizada ni asociada a una versión.

### Preguntas

- ¿Qué integración o necesidad de acceso justifica incorporar identidad?
- ¿Conectar una cuenta será opcional o se exigirá autenticación para utilizar GELM? ¿Qué ocurrirá sin conexión?
- ¿Cómo se asociarán los datos locales a una identidad y cómo se gestionarán los cambios de cuenta?
- ¿Qué políticas, permisos y aprobación de TI de GMV serán necesarios?

### Momento de resolución

Al priorizar una integración o una necesidad explícita de control de acceso, antes de aprobar su especificación y diseño técnico. La nota de Discovery conserva la orientación propuesta y sus límites; no constituye una decisión de arquitectura.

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
