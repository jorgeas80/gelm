# FEAT-04 · Etiquetado ágil desde el alta

**Estado:** implementado para v1.8.0. Entrega independiente posterior a Recordatorios v1.7.0, con rama, PR y etiqueta de versión propias.

## Petición acordada

- Poder seleccionar varias etiquetas mientras se crea una Tarea, un Objetivo o una referencia de Memoria, sin tener que guardar primero y volver a su ficha.
- Reutilizar el catálogo común, buscar etiquetas existentes y crear una nueva sin abandonar el formulario.
- Sustituir la rueda de color gigante y la interacción tosca por un selector compacto inspirado en Notion. El color debe seguir siendo opcional.
- Mantener las etiquetas seleccionadas y el resto del borrador si hay errores, y guardar objeto y relaciones sin dejar un alta parcial.
- Mantener coherencia con la gestión de etiquetas de las fichas y la configuración.

## Reglas y recorrido entregados

1. **Seleccionar etiquetas** está disponible en Nueva tarea, Nuevo seguimiento, Nuevo objetivo y Nueva referencia de Memoria. Las Tareas en Seguimiento usan las mismas relaciones de etiquetas que las demás Tareas.
2. El selector muestra las etiquetas elegidas como chips que pueden retirarse del borrador. El catálogo se filtra al escribir y permite elegir varias mediante casillas. Intro selecciona el nombre exacto existente o prepara una etiqueta nueva; el botón de crear hace lo mismo. Escape cierra el desplegable.
3. Un nombre que quede escrito se incorpora al enviar el formulario. El color para una etiqueta nueva es opcional y se elige con una lista compacta. No hay peticiones externas ni creación anticipada del catálogo.
4. Las etiquetas nuevas y las relaciones se guardan en la misma transacción que el objeto. Un fallo de validación o almacenamiento conserva el borrador y revierte también catálogo y vínculos; no quedan objetos parciales.
5. En Tareas, las selecciones viajan por revisión, vuelta a edición y confirmación. Las existentes se identifican por su ID; las nuevas reutilizan la normalización Unicode y el nombre sin distinguir mayúsculas del catálogo. No se crean duplicados ni se recolorea una etiqueta existente por escoger otro color durante el alta.
6. Reenviar un alta no duplica el objeto ni los vínculos ni repone etiquetas antiguas sobre cambios posteriores de la ficha. Las nuevas selecciones incompatibles se rechazan con conflicto.
7. Las fichas reutilizan el selector para añadir varias etiquetas; se conservan las acciones de quitar y las rutas anteriores. Configuración usa una paleta de muestras pequeñas y mantiene **Sin color** y **Color exacto** para conservar la elección libre anterior. Se elimina la rueda.
8. Sin JavaScript se pueden marcar las etiquetas existentes y escribir una nueva con color opcional; el servidor conserva la validación y la operación atómica. La búsqueda dinámica, los chips removibles y varias etiquetas nuevas antes de guardar usan JavaScript.

No cambia el esquema de base de datos ni introduce etiquetas privadas por módulo. Editar el nombre o color de una etiqueta compartida sigue afectando a todos sus usos.

## Comprobación

`tests/test_tags.py` cubre las cuatro altas, reutilización y normalización, reenvíos, validación, conservación del borrador y rollback del objeto, catálogo y vínculos. `tests/e2e/test_tag_color.py` verifica la paleta sin rueda y las altas de Tarea, Objetivo y Memoria en escritorio y móvil. Se mantienen los recorridos anteriores de etiquetado de fichas.
