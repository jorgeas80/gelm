# Focus Now

## Estado

Discovery - concepto validado parcialmente mediante prototipo.

## Problema

La lista completa de tareas no ayuda necesariamente a decidir dónde poner la atención. GELM debe manejar simultáneamente Tareas, Objetivos, Eventos, Personas, Seguimientos e Hitos.

## Resultado esperado

Al abrir GELM, el usuario debe identificar rápidamente qué requiere intervención, por qué, cuál puede ser la siguiente acción y qué contexto reciente explica la situación.

> ¿Qué requiere mi atención ahora?

## Principio

Una entidad aparece en Focus Now cuando tiene una o más señales activas. Focus Now es una proyección del dominio, no una entidad persistida.

## Señales previstas

### Tarea

- prioridad alta;
- fecha límite próxima o vencida;
- estado `En espera`;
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

Posponer una señal no elimina las demás. Una Tarea puede seguir en Focus Now por prioridad, deadline u Objetivo en riesgo aunque su Seguimiento se revise en una fecha futura.

## Explicabilidad

Cada elemento debe responder `¿Por qué me estás mostrando esto?`. GELM muestra razones concretas y no un `attention score` opaco.

## Próxima acción

Cuando exista una siguiente acción clara, Focus Now puede mostrarla como orientación sin sustituir las razones ni el contexto.

## Próxima revisión

El usuario puede establecer cuándo un Seguimiento debe volver a generar señal: más tarde, mañana, próxima semana o fecha elegida. Esto cambia la revisión del Seguimiento, no propiedades de la entidad seguida.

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

La selección y orden cuando hay más candidatos que espacio sigue abierta en `OQ-ATTENTION-001`.
