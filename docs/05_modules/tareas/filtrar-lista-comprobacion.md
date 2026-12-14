# Filtrar la lista de comprobación de una tarea

**Estado:** implementado en `ui/filtro-lista-pendientes`, pendiente de validación e integración para **v1.10.1**. Todavía no publicado ni incluido en v1.10.0. Sustituye la propuesta de Discovery del mismo nombre.

## Recorrido

1. Abrir la ficha de una tarea o seguimiento con lista de comprobación. Inicialmente se muestran todos sus elementos.
2. Activar **Solo pendientes** junto al orden de la lista. Se ocultan los elementos completados y retirados; los pendientes bloqueados siguen visibles con sus requisitos.
3. Desactivar la casilla para recuperar la lista completa, en el mismo orden y sin cambiar sus datos.

El filtro también puede utilizarse al consultar una tarea finalizada. No se muestra si la tarea no tiene elementos, ni en la pestaña Historial.

## Reglas acordadas

- **Todos por defecto, sin recordar la elección.** Abrir, recargar, invertir el orden o volver a la ficha restablece la vista completa. No se guarda preferencia en la base, cookies, almacenamiento del navegador ni URL.
- Marcar, desmarcar, retirar o añadir un elemento sigue el recorrido habitual y vuelve a mostrar todos al recargar la ficha. Para seguir filtrando hay que activar otra vez la casilla.
- **Sin pendientes:** se indica «No quedan elementos pendientes» y se puede desactivar el filtro para consultar todos. No se finaliza la tarea por filtrar ni se oculta la propuesta habitual de cierre.
- El contador general continúa mostrando completados frente a elementos no retirados. No se recalcula sobre la selección visual.
- El filtro solo afecta a las filas de esta lista: no cambia notas, recordatorios, etiquetas, requisitos, señales de Focus Now, fechas ni históricos.
- Los elementos ocultos siguen existiendo y las restricciones para completar y desmarcar siguen vigentes.
- Sin JavaScript se muestra la lista completa y no aparece un control que no pueda funcionar.

## Datos, actualización y alcance

Es un ajuste de presentación, sin cambios de esquema, migración ni formato de copias de seguridad. Se conserva el comportamiento de v1.10.0 al no activar el filtro. La rama prepara la base 1.10.1 y se identifica como **1.10.1-dev** al arrancar desde Python.

No incluye búsqueda dentro de la lista, filtros de otros módulos, preferencias persistentes ni cambios de ordenación. La publicación de v1.10.1 requiere validación posterior y se hará en GitHub con sus ejecutables.

El recorrido está integrado en [UC-04 · Actualizar el trabajo](casos-de-uso/UC-04-actualizar-trabajo.md). `tests/e2e/test_task_lifecycle.py` comprueba en escritorio y móvil filas pendientes, completadas, retiradas y bloqueadas, contador, lista sin pendientes, desmarcado, reinicio de la selección, ausencia de escrituras al filtrar y alternativa sin JavaScript.
