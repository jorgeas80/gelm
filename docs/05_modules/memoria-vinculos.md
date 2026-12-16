# Memoria: vínculos con tareas y seguimientos

**Estado:** candidata v1.11.4-dev, pendiente de validación, integración y publicación. Este documento describe los vínculos; no es una especificación completa del módulo Memoria.

La relación interna ya admitía seguimientos, pero la ficha de Memoria los mezclaba con las tareas bajo controles llamados únicamente «tarea». Esta iteración los presenta explícitamente, por separado y con selección múltiple.

## Recorrido

Activa Memoria en Configuración. En una referencia aparecen **Tareas relacionadas** y **Seguimientos relacionados**. Abre **Vincular tareas** o **Vincular seguimientos**, marca uno o varios asuntos y confirma el grupo. Cada selector ofrece solo su modalidad y excluye los vínculos existentes.

Desde la ficha de una tarea o seguimiento, **Referencias de Memoria** permite buscar referencias existentes y vincular una. El vínculo aparece en ambas fichas, sin duplicar registros. Puedes repetir para asociar más referencias o asuntos.

**Quitar vínculo** elimina solo esa relación, desde cualquiera de sus extremos. No elimina el asunto, la referencia ni otros vínculos.

## Reglas y límites

- Cada lote se guarda en una transacción. Si una selección no existe o ha cambiado de modalidad, se rechaza completo con un error. Un fallo de almacenamiento revierte todas las inserciones.
- Repetir un envío o un identificador no duplica vínculos. Un lote vacío muestra un error. Se conservan las rutas anteriores para vincular un único asunto.
- Se mantiene la posibilidad de vincular asuntos abiertos o cerrados. Los seguimientos cerrados dicen **Cerrado** y las tareas finalizadas **Finalizada**. Cerrar un asunto no quita sus referencias.
- Pasar de tarea a Seguimiento o activarlo como tarea conserva los vínculos y lo mueve al apartado correspondiente al volver a abrir la referencia.
- Relacionar un seguimiento no lo convierte en tarea, no le asigna prioridad ni compromiso y no cambia su revisión. La revisión de Memoria es independiente: el vínculo no crea ni sincroniza señales de Focus Now.
- Desactivar Memoria oculta sus controles y bloquea sus operaciones, sin borrar datos ni vínculos. Al reactivarla se recuperan también desde los seguimientos.

No hay migraciones ni cambios en el formato de las copias respecto a v1.11.3.

La reapertura de tareas y seguimientos no forma parte de esta candidata. Sus reglas aprobadas están en [OQ-REOPEN-001](../02_discovery/cuestiones-abiertas.md#oq-reopen-001---reabrir-tareas-y-seguimientos) y se abordarán después de esta mejora.
