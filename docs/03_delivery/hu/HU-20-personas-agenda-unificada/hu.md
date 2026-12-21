# HU-20: una agenda de conversación por persona

**Estado:** contrato aprobado el 2026-12-18, antes del código. Implementación en `feat/personas-agenda-unificada`, validada por el usuario el 2026-12-21, con integración y publicación de **v1.15.0** autorizadas ese mismo día. Entrega inicial de código por tag en Bitbucket; después se autorizó una última publicación binaria en GitHub del mismo tag.

Como usuario quiero apuntar qué hablar con una persona y opcionalmente cuándo recordarlo, sin crear primero un asunto y después un recordatorio.

## Contrato y decisiones

La fuente funcional es [Personas](../../../05_modules/personas.md), junto a [Recordatorios](../../../05_modules/recordatorios.md). Sus reglas y tabla de aceptación constituyen los criterios de esta HU; no se copian aquí.

El usuario aprobó expresamente incluir también los recordatorios previamente no compartidos en la agenda de su persona, y conservar recordatorios al eliminar personas, bloqueando antes si hay pendientes sin fecha. Se mantienen los vínculos de referencia desde el trabajo, no las listas recíprocas. 1:1 y participantes quedan fuera.

## Diseño previo

- Migración 026: reconstruir `reminders` y el historial de cambios de fecha para admitir fechas nulas; añadir creación y vínculo contextual e identificador de origen del asunto migrado. Migrar etiquetas y retirar `person_followups` como almacenamiento activo, sin deduplicar.
- `task_id`/`item_id` siguen representando destino y ciclo de vida de un aviso. `context_task_id` solo aporta contexto; nunca rellenar `task_id` al migrar un tema.
- Los identificadores de origen permiten redirigir enlaces históricos; decisiones antiguas sin revisión se rechazan. Formularios nuevos usan los controles de concurrencia de Recordatorios.
- Rutas canónicas `/personas`; compatibilidad explícita de consultas `/para-hablar`. Un único servicio de creación/edición/decisiones de recordatorios; la agenda solo consulta.
- Guardar creación, contexto, fechas, estados e historial en una transacción. Validar integridad referencial al migrar; copias existentes incluyen todo por estar en SQLite.
- Consolidar índice del corpus, workflow proporcional, instrucciones del repositorio y plantilla de PR. Comprobar enlaces/anclas en pytest; revisar semántica contra aceptación, sin presentar ese comprobador como prueba de consistencia total.

## Verificación prevista

Pruebas de migración desde esquema 025, identidad y resolución compartidas, ausencia de señales sin fecha, cambios hacia/desde fecha nula, contexto independiente del cierre, etiquetas, eliminación protegida, copia/restauración, borrador tras errores, formularios obsoletos y móvil sin JavaScript. Después, regresión del conjunto existente y comprobación documental.

## Resultado

Implementada y validada por el usuario, que confirmó el recorrido y solicitó integrar el trabajo pendiente y generar el tag de versión. La entrega v1.15.0 incluye la agenda unificada, migración 026, consolidación del corpus y el flujo de versiones en Bitbucket. La integración se tramita por PR; la publicación se verifica contra el tag remoto, no contra una GitHub Release.

La PR #1 de Bitbucket integró la entrega en `cf3641415a06fd9a1c28bbacfe54836407f60a4a`, commit del tag anotado v1.15.0. La petición posterior de una [última release en GitHub](../../../WORKFLOW.md#última-publicación-en-github) añade distribución binaria, no otra versión del dominio ni una modificación de ese tag. La documentación de cierre posterior explica el cambio de decisión respecto al README conservado en aquella instantánea.

Verificación realizada sobre datos temporales:

- `python -m pytest -q --ignore=tests\e2e`: 371 pruebas correctas y dos fallos detectados. Se corrigieron el enlace histórico de reapertura y la prueba genérica de conservación de tablas para verificar la conversión intencionada de asuntos en recordatorios, en vez de exigir la tabla retirada.
- `python -m pytest -q tests\test_followups.py::test_upgrade_preserves_every_previous_row_and_enforces_foreign_keys tests\test_followups.py::test_invalid_old_relationship_aborts_migration_without_changing_database tests\test_documentation.py`: 3 correctas tras esas correcciones; incluye conservación de un asunto con contexto y etiqueta y rollback ante referencias inválidas. No se repitió la suite completa tras estos cambios de documentación y prueba.
- `python -m pytest -q tests\e2e\test_para_hablar.py tests\e2e\test_reminder_workflow.py`: 9 correctas.
- `python -m pytest -q tests\e2e --ignore=tests\e2e\test_para_hablar.py --ignore=tests\e2e\test_reminder_workflow.py`: 53 correctas.

La comprobación automática de enlaces se acompaña de revisión de reglas, estados y límites en README, índice, contratos, modelo, casos de uso, preguntas abiertas y referencias históricas. No equivale a certificar un expediente histórico exhaustivo.
