# Modelo de dominio

Este documento describe el modelo conceptual de GELM durante Discovery. No representa todavía un modelo físico de base de datos ni presupone una tecnología de implementación.

## Entidades

- Tarea
- Objetivo
- Métrica
- Evento
- Hito
- Persona
- Team
- Participación
- Seguimiento

## Proyecciones

- Focus Now
- Para hablar

Las proyecciones no son entidades persistidas. Se calculan a partir del estado de las entidades y sus relaciones.

## Tarea

Representa algo que el usuario debe hacer. No representa necesariamente una tarea de desarrollo, sprint o proyecto.

### Campos explorados en Discovery

- Título
- Descripción
- Responsable
- Fecha límite
- Fecha de inicio
- Fecha de fin
- Prioridad
- Estado
- Recurrencia
- Objetivo relacionado, opcional
- Etiquetas

### Relaciones y consideraciones

- Tiene una Persona como responsable.
- Puede estar vinculada a un Objetivo.
- Una Tarea puede existir sin Objetivo.
- En Discovery se exploró el Seguimiento para explicar la espera. En el primer slice el usuario conserva contexto en notas y programa intervenciones con recordatorios sobre la Tarea o un elemento de su lista.
- Shaping incorpora vínculos de bloqueo entre Tareas y entre elementos de una misma lista. Una dependencia puede impedir el cierre aunque el usuario siga trabajando. El estado «En espera» se elige manualmente.

Los campos y comportamientos incluidos en la primera entrega se detallan en la [especificación de Tareas y Focus Now](features/FEAT-01-tareas-focus-now/feature.md).

## Objetivo

Representa un resultado que el usuario quiere conseguir.

### Campos

- Título
- Descripción
- Métrica
- Fecha de evaluación
- Estado

### Estados previstos

- En buen camino
- En riesgo
- Fuera de trayectoria
- Conseguido

### Relaciones y consideraciones

- Está relacionado con una Métrica.
- Puede tener Tareas relacionadas.
- Puede tener Seguimientos.
- Su estado no debe deducirse exclusivamente del porcentaje de Tareas completadas.

## Métrica

Representa la forma de evaluar cuantitativa o cualitativamente un Objetivo.

### Campos

- Título
- Descripción
- Tipo de valor
- Unidad, opcional
- Valor inicial
- Valor objetivo

### Tipo y valor actual

La Métrica determina el tipo de Valor inicial, Valor objetivo y Valores registrados mediante Seguimientos. El dominio considera estos valores como `ValorMétrica`; su representación técnica queda pendiente de arquitectura.

Tipos potenciales: entero, decimal, porcentaje, monetario, duración, booleano, categórico o texto.

El valor actual se obtiene del Seguimiento más reciente de esa Métrica que tenga Valor. La evolución histórica se representa mediante Seguimientos.

## Evento

Representa algo que ocurre en un momento determinado y puede resultar relevante para la atención.

### Campos

- Título
- Descripción
- Fecha
- Recurrencia
- Persona relacionada, opcional

### Consideraciones

- Puede estar asociado a una Persona.
- Puede tener Seguimientos.
- Un 1:1 puede tener Persona; una demo puede no tenerla.
- Cuando representa una conversación, indica cuándo ocurre. No contiene los asuntos que deben tratarse.
- El contexto producido durante una conversación debe sobrevivir al Evento.

## Hito

Representa un compromiso relevante y poco flexible asociado a una fecha determinada.

### Campos

- Título
- Descripción
- Fecha
- Dependencia con otro Hito, opcional
- Estado
- Cantidad, opcional y sensible

### Consideraciones

- Puede depender de otro Hito anterior.
- La Cantidad económica es sensible y solo debe mostrarse donde sea necesaria.
- Los Hitos no tienen Seguimientos en el modelo actual, porque representan compromisos relativamente inamovibles.

## Persona

Representa una referencia mínima a una persona relevante para el usuario.

### Campos

- Acrónimo
- Team

### Consideraciones

GELM no replica el directorio corporativo. El acrónimo permite localizar posteriormente datos como nombre, correo, cargo o fotografía en una fuente externa.

Una Persona puede tener Seguimientos directos cuando una observación no pertenece de forma más natural a otra entidad.

## Team

Representa un equipo.

### Campos

- Acrónimo

Un Team puede contener Personas y participar en varios Hitos.

## Participación

Representa la relación muchos-a-muchos entre Team e Hito.

- Un Team puede participar en varios Hitos.
- Un Hito puede involucrar varios Teams.

## Seguimiento

Representa un registro temporal de información relevante sobre otra entidad. Funciona como memoria contextual, histórico y mecanismo para indicar cuándo un asunto debe volver a recibir atención.

### Campos

- Entidad seguida
- Fecha
- Observación
- Valor, opcional
- Próxima fecha de revisión, opcional

### Entidades exploradas durante Discovery

- Tarea (la especificación del primer slice concreta este uso mediante notas, recordatorios e histórico)
- Objetivo
- Métrica
- Evento
- Persona

Todo Seguimiento debe identificar una entidad concreta.

### Valor

El Valor es opcional y su principal caso previsto es Métrica. Cuando sigue una Métrica debe respetar el tipo definido por ella.

### Próxima fecha de revisión

Indica cuándo ese Seguimiento vuelve a ser candidato para generar una señal de atención. No modifica estado, prioridad, fecha límite ni otras propiedades de la entidad seguida.

### Uso en conversaciones

Puede representar algo que preguntar a una Persona, contexto de una conversación anterior, información obtenida durante una conversación o algo que revisar posteriormente.

La nueva información debe asociarse a la entidad a la que pertenezca de forma más natural. No debe duplicarse para conseguir visibilidad en `Para hablar`.

# Proyecciones del dominio

## Focus Now

Proyección de entidades con una o más señales de atención activas.

## Para hablar

Proyección de Seguimientos y otras entidades relacionadas con una Persona que resultan relevantes para una conversación próxima.

Ni Focus Now ni Para hablar almacenan copias independientes del contenido del dominio.
