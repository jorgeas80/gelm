# Modelo de dominio vigente

**Referencia de entidades y relaciones.** Resume el producto publicado hasta v1.14.0 y señala expresamente el contrato de la candidata v1.15.0. Las reglas detalladas pertenecen a los documentos enlazados, no se redefinen aquí.

## Trabajo y contexto

- **Tarea:** trabajo con compromiso, prioridad, estado, elementos y dependencias. Puede existir sin objetivo; tiene a lo sumo un objetivo vinculado. [Tareas y Focus](../02_discovery/features/FEAT-01-tareas-focus-now/feature.md), [vínculos con objetivos](tareas/vinculos-objetivos.md).
- **Seguimiento de trabajo:** modalidad de la misma tarea, no una copia. Sin prioridad ni compromiso; abierto/cerrado. Una nota obligatoria puede fijar la próxima revisión opcional; la fecha vigente y la instantánea histórica no son calendarios independientes. [Contrato](seguimiento.md).
- **Persona de referencia:** relación contextual de varias personas con tareas/seguimientos. No asigna responsables ni crea pendientes de conversación. [Contrato](personas-referencia.md).
- **Referencia de Memoria:** recurso/contexto independiente, opcional y desactivado por defecto. Notas, etiquetas, relaciones con trabajo y revisión opcional propias. No equivale a Seguimiento. [Contrato](memoria-vinculos.md).

## Personas y recordatorios

En **v1.14.0 publicada** conviven asuntos de conversación sin fecha y avisos compartidos opcionalmente. **El contrato aprobado de la candidata v1.15.0** los unifica en Recordatorio: Persona conserva su identidad; Para hablar es una proyección por persona. Fecha opcional solo para pendientes con persona que no sean avisos destinados a tareas/elementos. [Personas](personas.md), [Recordatorios](recordatorios.md).

La tarea contextual de una conversación no es el destino de un aviso de tarea: sus reglas de cierre son distintas. Ninguna asociación crea por sí misma eventos, revisiones o recordatorios adicionales.

## Objetivos, métricas y eventos

- **Objetivo:** resultado con estado manual, próxima evaluación, tareas relacionadas y métricas. La última medición hasta la fecha de evaluación informa la revisión; el usuario decide su estado. Sin mediciones, no se inventa un resultado. Al llegar la evaluación, permanece en Focus Now hasta posponerla o marcar el objetivo conseguido.
- **Métrica y medición:** pertenecen al objetivo. Tipo explícito `number` o `boolean` y valor textual normalizado: números tratados con `Decimal`, booleanos `Sí`/`No`. La meta es opcional; números comparan con mínimo, máximo, desigualdad estricta o igualdad y booleanos por igualdad. La última medición hasta la fecha evaluada informa la condición; sin medición/meta no se inventa cumplimiento. Las mediciones conservan fecha y nota. Los tipos adicionales explorados no son capacidades disponibles.
- **Evento:** fecha y contexto, con vínculos muchos-a-muchos a tareas/seguimientos. No es una conversación ni un contenedor obligatorio de temas. [Vínculos](seguimiento.md#vínculos-con-eventos). No hay gestión de participantes ni agenda automática de 1:1.

## Capacidades transversales

- **Focus Now:** proyección del estado persistido y del día civil, no otra lista almacenada. Agrupa las señales sin copiar las entidades; un evento puede aportar contexto temporal a una tarea, no una sección independiente de reuniones. La vista previa no muta datos ni genera futuras tareas.
- **Etiquetas:** catálogo compartido y relaciones explícitas, sin herencia automática entre entidades. [Contrato](../02_discovery/features/FEAT-04-etiquetas-agiles/feature.md).
- **Programaciones:** crean tareas independientes por calendario; no repiten al cerrar una tarea ni ejecutan un servicio con GELM cerrado. [Contrato](../02_discovery/features/FEAT-05-tareas-automaticas/feature.md).
- **Adjuntos:** archivos en la misma base SQLite, con pertenencia explícita y borradores temporales. [Contrato y límites](adjuntos-y-capturas.md).
- **Eliminaciones y copias:** archivo histórico no equivale a deshacer; la recuperación completa depende de una copia. [Eliminación](eliminaciones.md), [copias](../02_discovery/features/FEAT-02-copias-seguridad/feature.md).

## No disponible

**Hitos está suspendido:** conserva datos, sin navegación ni señales. Teams, participación, directorio corporativo, seguimiento contextual genérico y reuniones 1:1 automáticas son ideas de [Discovery histórico](../02_discovery/modelo-dominio.md), no funciones implementadas. No confundir aquel Seguimiento contextual con la modalidad de trabajo actual.
