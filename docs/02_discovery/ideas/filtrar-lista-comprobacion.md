# Filtrar la lista de comprobación de una tarea

**Estado:** solicitado para después de Tareas automáticas; pendiente de implementación. Candidata a **v1.10.1**, después de publicar v1.10.0. No forma parte de la implementación actual.

## Necesidad

En una lista larga, poder mostrar únicamente los elementos que quedan por resolver, sin que los ya resueltos ocupen la vista.

## Alcance previsto

Un control visual en la lista de comprobación de la tarea permite alternar entre todos los elementos y solo los pendientes de resolver. El filtro no elimina ni modifica elementos, estados, previsiones, dependencias o históricos. Se mantiene la posibilidad de consultar todos.

Antes de implementarlo se concretarán el estado inicial del filtro, su posible conservación entre visitas y la presentación de una lista sin pendientes. No se incorporan estos cambios a v1.10.0.

El número v1.10.1 presupone un ajuste de presentación sin cambios en el dominio ni en los datos. Si el alcance cambia, se revisará conforme a SemVer. La release, cuando se solicite, se publicará en GitHub.
