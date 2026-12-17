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

## Eventos · v1.11.1

**Estado:** disponible desde v1.11.1.

**Eventos → Nuevo evento** incorpora **Seleccionar etiquetas** antes de crear el evento. Permite elegir varias existentes, buscar o preparar nombres nuevos con color opcional, quitarlos del borrador y guardar un nombre que haya quedado escrito. Reutiliza el catálogo y el selector anteriores, sin crear etiquetas anticipadamente.

El evento, las etiquetas nuevas y sus vínculos se guardan en una única transacción. Los errores de título, fecha o etiquetas vuelven al formulario abierto y conservan sus campos, selección y clave de alta. Un fallo de almacenamiento se comunica explícitamente, conserva el borrador y revierte todos los cambios. Reenviar no duplica el evento ni repone etiquetas retiradas después: una selección incompatible se rechaza con conflicto.

Las etiquetas se muestran en la ficha y en el listado de eventos y pueden modificarse después desde la ficha. Sin JavaScript se pueden marcar existentes y escribir una nueva con color opcional, con las mismas comprobaciones del servidor. No hay herencia de etiquetas hacia las tareas vinculadas, filtros nuevos ni cambios en las búsquedas de tareas o seguimientos. No cambia el esquema ni el formato de las copias respecto a v1.11.0.

`tests/test_tags.py` amplía a Eventos las comprobaciones de alta atómica, normalización, reenvío, validación y rollback, y cubre la corrección del formulario y el rechazo de reenvíos tras quitar una etiqueta. `tests/e2e/test_tag_color.py` comprueba la selección y creación de etiquetas en el alta del evento y su visibilidad posterior, en escritorio y móvil.

## Personas en el listado · 1.13.1-dev

**Estado: implementado en rama, pendiente de validación, integración y publicación.** En **Para hablar**, cada tarjeta de persona muestra sus etiquetas ya asignadas, con el mismo nombre, color y contraste que la ficha. Las personas sin etiquetas no muestran un bloque vacío. Cambiar un nombre o color compartido, o quitar una etiqueta desde la ficha, se refleja al recargar el listado.

Se reutilizan el catálogo, las relaciones y los chips existentes. La gestión sigue en la ficha de la persona y en Configuración; no se añaden edición dentro del listado ni filtros nuevos. No modifica asuntos ni contadores, no crea etiquetas y no añade migraciones o cambios en copias respecto a v1.13.0. Funciona sin JavaScript y en móvil.
