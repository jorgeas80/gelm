# Focus Now

**Estado: antecedentes de Discovery.** Las señales previstas aquí no equivalen a funciones disponibles. Consultar el [modelo vigente](../../05_modules/modelo-dominio.md), [Tareas y Focus](FEAT-01-tareas-focus-now/feature.md) y [el índice del corpus](../../README.md). Hitos está suspendido; no hay atención automática por próximos 1:1 ni puntuación de personas.

## Estado

Concepto explorado y validado parcialmente en Discovery. Para Tareas, la [especificación acordada en Shaping](FEAT-01-tareas-focus-now/feature.md) define las señales, las agrupaciones y la navegación de la primera entrega.

## Problema

La lista completa de tareas no ayuda necesariamente a decidir dónde poner la atención. GELM debe manejar simultáneamente Tareas, Objetivos, Eventos, Personas, Seguimientos e Hitos.

## Resultado esperado

Al abrir GELM, el usuario debe identificar rápidamente qué requiere intervención, por qué, cuál puede ser la siguiente acción y qué contexto reciente explica la situación.

> ¿Qué requiere mi atención ahora?

## Principio

Una entidad aparece en Focus Now cuando tiene una o más señales activas. Focus Now es una proyección del dominio, no una entidad persistida.

## Señales previstas durante Discovery

### Tarea

- prioridad alta;
- fecha límite próxima o vencida;
- Seguimiento cuya revisión ha llegado;
- relación con Objetivo en riesgo.

### Objetivo

- `En riesgo`;
- `Fuera de trayectoria`;
- próxima evaluación;
- evolución desfavorable de Métrica;
- Tareas críticas relacionadas en espera;
- proximidad de Hito relevante.

### Persona

- Seguimiento pendiente;
- próximo Evento como 1:1;
- asuntos relacionados relevantes para una conversación próxima.

### Evento

- proximidad temporal;
- Seguimientos pendientes relacionados.

## Independencia de señales

Posponer un recordatorio de una Tarea deja activas sus demás señales. Por ejemplo, si la Tarea vence hoy, continúa en Focus Now aunque el recordatorio se posponga hasta mañana.

## Explicabilidad

Cada elemento debe responder `¿Por qué me estás mostrando esto?`. GELM muestra razones concretas y no un `attention score` opaco.

## Próxima acción

Cuando exista una siguiente acción clara, Focus Now puede mostrarla como orientación sin sustituir las razones ni el contexto.

## Próxima revisión

El prototipo exploró la próxima revisión de un Seguimiento. En el primer slice el usuario programa un recordatorio para una Tarea o un elemento concreto. Puede atenderlo o posponerlo, y puede añadir notas en cualquier momento.

## Restricciones

Focus Now:

- no es lista completa de Tareas;
- no es bandeja de notificaciones;
- no es lista manual de favoritos;
- no permite ocultar arbitrariamente un riesgo vigente;
- no requiere IA para calcular las señales del MVP.

## Validación realizada

El prototipo validó: aparición con varias razones, acceso a detalle de Tarea, histórico, alta de Seguimiento, próxima revisión, explicación de supresión temporal de esa señal y permanencia en Focus Now cuando existen otras señales activas.

## Cuestión relacionada

La [cuestión de selección y orden](../cuestiones-abiertas.md) quedó resuelta para Tareas. Focus Now muestra todas las candidatas una vez y abre agrupado por prioridad.
