# Cuestiones abiertas

**Revisado el 2026-12-18.** Solo las preguntas de la primera sección están abiertas. Los acuerdos resueltos enlazan su contrato, sin mantener aquí una segunda versión de sus reglas. [Índice y estados](../README.md).

## Pendiente de Discovery, sin compromiso de implementación

- **OQ-CONVERSATION-001, parte futura:** ¿cómo vincular una persona con un evento 1:1 y recuperar la agenda/contexto entre reuniones? No hay participantes de eventos ni preparación automática del siguiente 1:1. Fechar un tema no crea una reunión. La candidata resuelve persistencia y atención por fecha de los temas, no estas capacidades.
- **OQ-RELATION-001, parte futura:** ¿es necesaria una relación explícita Persona-Objetivo u otras formas de participación? Las personas de referencia de tareas/seguimientos ya existen; no implican responsables ni conversaciones automáticas.
- **OQ-METRIC-002, ampliaciones:** ¿qué semántica necesitan métricas categóricas, monetarias u otros tipos? No está pendiente elegir la representación de los tipos numérico y booleano implementados.
- **OQ-ATTENTION-001, evolución:** cualquier nueva señal, agrupación transversal o priorización distinta requiere shaping. La existencia de secciones de objetivos, Seguimiento, Memoria y recordatorios ya no es una pregunta pendiente. No están acordados avisos de próximos 1:1 ni puntuaciones de atención.

## Resuelto o con contrato aprobado

<a id="oq-reopen-001---reabrir-tareas-y-seguimientos"></a>

| Cuestión | Resolución y fuente |
|---|---|
| Selección, orden y razones de tareas en Focus Now | [Tareas y Focus](features/FEAT-01-tareas-focus-now/feature.md). |
| OQ-METRIC-001: representación de valores implementados | Tipo explícito y valor textual normalizado; [modelo vigente](../05_modules/modelo-dominio.md#objetivos-métricas-y-eventos). |
| Filtrar lista de comprobación | Disponible desde v1.10.1; [reglas](../05_modules/tareas/filtrar-lista-comprobacion.md). |
| Seguimientos vinculados con Memoria | Disponible desde v1.11.4; [relaciones](../05_modules/memoria-vinculos.md). |
| OQ-REOPEN-001: reapertura | Implementada en el tag v1.12.0 y publicada con ejecutables en v1.12.1; [contrato actual](../05_modules/tareas/reabrir-tareas-seguimientos.md). |
| Referencias Persona-Tarea/Seguimiento | Disponibles desde v1.13.0; [contrato](../05_modules/personas-referencia.md). No convierten el trabajo en agenda. |
| Notas y próxima revisión de Seguimiento | Recorrido simplificado desde v1.13.1; [contrato](../05_modules/seguimiento.md). Sustituye el estado elegible y los controles aislados. |
| Adjuntos y capturas | Disponibles desde v1.14.0; [contrato](../05_modules/adjuntos-y-capturas.md). |
| Unificar personas y temas con/sin fecha | Contrato aprobado para la candidata v1.15.0; [Personas](../05_modules/personas.md), [HU-20](../03_delivery/hu/HU-20-personas-agenda-unificada/hu.md). Pendiente de validación/integración/publicación. |
| Proceso proporcional y corpus coherente | Acuerdo permanente del 2026-12-18 en [WORKFLOW](../WORKFLOW.md) y [AGENTS](../../AGENTS.md). |
