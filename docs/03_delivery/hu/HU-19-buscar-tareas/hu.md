# HU-19 · Buscar tareas por texto y etiqueta

Como usuario quiero localizar una tarea por su texto o su etiqueta sin abrir cada ficha.

## Alcance acordado

El usuario eligió incluir en la búsqueda el título y la descripción de la tarea, los títulos y descripciones de sus elementos, las notas y el texto de los recordatorios. El buscador vive en **Todas las tareas** y no altera Focus Now.

1. El texto se busca como una subcadena literal, sin distinguir mayúsculas y minúsculas, también con caracteres españoles. No se interpretan comodines ni instrucciones SQL.
2. Se puede seleccionar una etiqueta asignada directamente a la tarea y combinarla con el texto: ambos criterios deben cumplirse. La etiqueta no se hereda de elementos u otras entidades.
3. Las coincidencias en varios elementos, notas o avisos muestran la tarea una sola vez. Se incluyen sus elementos y avisos históricos y las tareas finalizadas; las coincidencias cerradas se muestran desplegadas.
4. Se mantienen la ordenación y las etiquetas del listado. Los filtros viajan en la URL y pueden limpiarse sin modificar datos.
5. Si no hay coincidencias se muestra un resultado vacío explícito. Una etiqueta inexistente se rechaza con explicación.

## Implementación y verificación

Consulta SQLite parametrizada con `EXISTS`, sin migraciones ni dependencias. Normalización Unicode y casefold para la comparación de texto, preservando los datos originales. Formularios GET y componentes de listado existentes.

Rama `hu/HU-19-buscar-tareas`. Queda fuera de la release patch 1.2.1, que solo publica información de versión y el enlace de actualizaciones.

## Mejora adicional: enlaces en el contexto

El usuario también solicitó hacer pinchables las URLs escritas en descripciones, notas y otros textos de contexto. Se reutiliza el filtro `urlize` de Jinja al mostrar esos textos, incluidos los históricos y los avisos de Focus Now, sin transformar lo almacenado ni el contenido editable de los formularios. Los enlaces se abren en otra ventana con `noopener noreferrer nofollow`; se mantiene el escape HTML y no se habilitan esquemas ejecutables. Esta mejora también queda fuera de 1.2.1.

## Verificación en la rama

Las 92 pruebas de la suite completa pasaron en Windows. Los casos nuevos cubren búsqueda en los seis orígenes, Unicode, texto literal y escape HTML, combinación con etiqueta sin herencia desde elementos, ausencia de duplicados, tareas cerradas, lectura sin escrituras y enlaces seguros en las descripciones y el contexto. Chromium verifica búsqueda por nota y etiqueta, filtros tras recargar, limpieza y apertura de un enlace en otra ventana sin contactar con una web externa.

El usuario validó ambas mejoras en local y autorizó su publicación en v1.3.0. El rediseño visual queda para una entrega posterior.
