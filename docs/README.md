# Corpus de conocimiento de GELM

Este índice identifica las fuentes funcionales y su estado. **Una regla se mantiene en su referencia, no se redefine en cada release.** El README raíz resume uso y actualización. El [workflow](WORKFLOW.md) y [AGENTS](../AGENTS.md) fijan cómo mantener ambos coherentes.

## Referencias funcionales

| Tema | Fuente | Estado |
|---|---|---|
| Entidades y relaciones | [Modelo vigente](05_modules/modelo-dominio.md) | Contrato del producto hasta v1.15.0; distingue implementación de Discovery. |
| Tareas y Focus Now | [Feature de Tareas](02_discovery/features/FEAT-01-tareas-focus-now/feature.md), [catálogo de recorridos](05_modules/tareas/casos-de-uso/README.md) | Disponibles. Su ubicación en Discovery es heredada, no significa que estén pendientes. |
| Seguimiento y pestañas | [Seguimiento](05_modules/seguimiento.md) | Disponible; el recorrido vigente sustituye los controles anteriores. |
| Personas y Para hablar | [Personas](05_modules/personas.md) | Disponible desde v1.15.0; sustituye los asuntos separados de v1.14.0 por la agenda de recordatorios. |
| Recordatorios | [Recordatorios](05_modules/recordatorios.md) | Agenda unificada y fechas opcionales con persona desde v1.15.0; conserva el recorrido de avisos de tarea. |
| Personas de referencia | [Relaciones con tareas y seguimientos](05_modules/personas-referencia.md) | Disponibles; v1.15.0 retira únicamente las listas recíprocas de la ficha de persona. |
| Adjuntos y capturas | [Archivos y portapapeles](05_modules/adjuntos-y-capturas.md) | Disponibles desde v1.14.0. |
| Memoria | [Contexto y relaciones](05_modules/memoria-vinculos.md) | Disponible, módulo opcional desactivado por defecto. |
| Renegociación y edición de tareas | [UC-04](05_modules/tareas/casos-de-uso/UC-04-actualizar-trabajo.md), [UC-05](05_modules/tareas/casos-de-uso/UC-05-renegociar-compromiso.md) | Disponibles. |
| Lista de comprobación | [Filtro visual](05_modules/tareas/filtrar-lista-comprobacion.md) | Disponible. |
| Reapertura | [Tareas y seguimientos](05_modules/tareas/reabrir-tareas-seguimientos.md) | Disponible en ejecutables desde v1.12.1; el tag v1.12.0 no tuvo release independiente. |
| Objetivos, métricas y eventos | [Modelo vigente](05_modules/modelo-dominio.md#objetivos-métricas-y-eventos), [vínculos de objetivos](05_modules/tareas/vinculos-objetivos.md), [vínculos de eventos](05_modules/seguimiento.md#vínculos-con-eventos) | Disponibles; no implican participantes ni agendas automáticas de reuniones. |
| Etiquetas | [Etiquetado ágil](02_discovery/features/FEAT-04-etiquetas-agiles/feature.md) | Disponible. |
| Tareas automáticas | [Programaciones](02_discovery/features/FEAT-05-tareas-automaticas/feature.md) | Disponibles. |
| Eliminación y conservación | [Eliminaciones](05_modules/eliminaciones.md) | Disponible; Personas documenta la nueva protección de pendientes sin fecha. |
| Copias y restauración | [Copias completas](02_discovery/features/FEAT-02-copias-seguridad/feature.md) | Disponibles. |
| Arranque, desarrollo y versiones | [Arranque y versiones](05_modules/arranque-y-versiones.md) | Disponible. |

El código de las versiones nuevas se publica mediante tags remotos en Bitbucket, según el [acuerdo de repositorio y versionado](WORKFLOW.md#repositorio-y-migración). Un número previsto o un tag únicamente local no demuestra publicación. [GitHub Releases](https://github.com/jorgeas80/gelm/releases) conserva los ejecutables históricos, incluida la [última publicación excepcional v1.15.0](WORKFLOW.md#última-publicación-en-github); no es el catálogo de futuras versiones de código.

## Decisiones, Discovery e historia

- [Decisiones de arquitectura](07_architecture_principles/DECISIONS.md): fundamentos y consecuencias duraderas; no sustituye las especificaciones funcionales.
- [Cuestiones abiertas](02_discovery/cuestiones-abiertas.md): solo preguntas pendientes; las cerradas enlazan su resolución.
- [Modelo de Discovery](02_discovery/modelo-dominio.md), [reglas exploradas](02_discovery/reglas-validadas.md), [Focus exploratorio](02_discovery/features/focus-now.md), [conversaciones exploratorias](02_discovery/features/preparar-conversacion.md) y [prototipo](02_discovery/prototypes/figma-make/README.md): antecedentes, no capacidades adicionales disponibles.
- [Delivery](03_delivery/README.md): contratos y evidencias por historia. No hay un expediente completo por cada release histórica; no se presupone esa cobertura.
- [Sprint 01](01_roadmap/sprints/sprint-01.md): planificación y cierre históricos del primer slice, no roadmap actual.
- [Diseño de ventana nativa](superpowers/specs/2026-12-09-ventana-nativa-design.md) y [plan](superpowers/plans/2026-12-09-ventana-nativa.md): artefactos de aquella entrega, no otro workflow vigente.
- **Hitos, Teams, participación y seguimientos contextuales de Discovery:** no confundir con funciones activas. Hitos está suspendido; Teams, participación y agenda automática de 1:1 no están implementados. Los seguimientos de trabajo actuales tienen su contrato propio.

Los documentos históricos pueden describir decisiones posteriormente sustituidas: sus resultados no se reescriben, pero no deben utilizarse como instrucciones actuales. Si se detecta una contradicción en una fuente vigente, se corrige en el mismo cambio y se revisan sus enlaces y resúmenes.

## Cobertura declarada

El índice no implica un catálogo exhaustivo de casos de uso de todos los módulos. Tareas tiene catálogo propio; Personas y Recordatorios definen sus recorridos y aceptación en sus contratos. Objetivos y métricas tienen un resumen vigente del modelo, pero no un expediente completo de casos de uso comparable al de Tareas. Un cambio en esos recorridos debe completar sus escenarios antes del código. La ausencia de una HU histórica no se disimula creando documentación supuestamente previa.
