# Adjuntos y capturas

**Estado:** disponible desde **v1.14.0**. No forma parte de v1.13.2.

## Alcance

Se pueden añadir varios archivos a tareas, seguimientos, objetivos, eventos, personas y referencias de Memoria. También a las notas de tareas, las notas de Memoria y las notas del seguimiento, sin duplicarlas ni cambiar su modelo. La candidata v1.15.0 renombra Para hablar a Personas; no añade adjuntos a los temas/recordatorios.

Los archivos se pueden seleccionar durante el alta o añadir después. Las notas existentes ofrecen **Adjuntos de la nota** para consultar, añadir y eliminar sus archivos. Las notas de atención a recordatorios que ya aparecen como notas de tarea también admiten adjuntos desde ese enlace.

No se amplía a elementos de comprobación, recordatorios como entidad, asuntos de conversación, métricas, mediciones, etiquetas, revisiones de objetivos o de Memoria ni plantillas de tareas automáticas. Los Hitos siguen suspendidos. Las nuevas tareas automáticas no heredan archivos.

## Crear con archivos o capturas

1. Rellena los datos básicos como hasta ahora. En **Archivos adjuntos**, selecciona uno o varios archivos.
2. Para una captura, copia la imagen al portapapeles y pulsa **Ctrl+V** sobre el texto del formulario o sobre la zona de adjuntos, que puede recibir el foco con Tab. En macOS se utiliza el pegado habitual, **Cmd+V**. Es necesario que el portapapeles contenga una imagen, no solo una ruta a un archivo.
3. La lista muestra los archivos preparados. Con JavaScript puedes pulsar **Quitar** antes de guardar. El texto sigue siendo texto plano: la captura no sustituye la descripción ni se inserta entre sus párrafos.
4. Guarda el elemento. En tareas, revisa y confirma: volver a editar conserva tanto el texto como los archivos preparados.

Con JavaScript, la selección y el pegado preparan los archivos en el almacén local antes de confirmar. El envío espera a que termine la preparación. Si falla, muestra el error y no continúa automáticamente sin los archivos. Puedes reintentarlo o pulsar **Descartar selección fallida** expresamente; se conservan los archivos preparados con anterioridad.

El selector de archivos funciona también sin JavaScript: se envían al continuar el formulario. Al volver a un borrador, marca **Quitar al continuar** junto a un archivo preparado para retirarlo con el siguiente envío. El pegado de imágenes requiere JavaScript y que el navegador o la ventana nativa entregue la imagen en el evento de pegado. Si el entorno no lo permite, guarda la captura como archivo y selecciónala.

Los borradores no son fichas creadas ni un guardado automático del texto. Los archivos preparados sin confirmar caducan a las 24 horas desde su primera carga; se limpian al preparar otra selección. Al intentar guardar un borrador caducado se avisa, se conserva el texto y se pide volver a seleccionar los archivos. Cambiar de página o cancelar no crea una entidad. No hay un catálogo de borradores recuperables.

## Consultar y gestionar

- En tareas y seguimientos, abre la pestaña **Adjuntos**. La vista principal conserva solo sus datos esenciales y la lista de comprobación; las notas del seguimiento siguen en Detalle.
- En objetivos, eventos, personas y referencias de Memoria, usa el apartado **Adjuntos**.
- En una nota, usa sus enlaces de descarga o **Adjuntos de la nota**. Los archivos pertenecen a esa nota, no se copian al adjunto general de la ficha.
- **Gestionar adjuntos** muestra nombre, tamaño, SHA-256 y el formulario para añadir más. Para eliminar un archivo, marca la confirmación correspondiente y pulsa **Eliminar archivo**.

La descarga es explícita. GELM no abre ni ejecuta los archivos, no muestra documentos o imágenes incrustados y no analiza su contenido. Una captura es un archivo de imagen con nombre automático; no requiere un editor enriquecido. Pegar texto normal conserva el comportamiento del campo.

## Reglas y conservación

- Máximo **20 MB por archivo**, equivalentes a 20 × 1024 × 1024 bytes. Se admiten varias selecciones y cualquier extensión. Los nombres se limitan a 200 caracteres; se retiran rutas y caracteres de control. Los archivos con el mismo nombre no se sobrescriben.
- Una selección se prepara completa o se rechaza completa si algún archivo no es válido. Los archivos preparados previamente permanecen.
- La creación de la entidad y la asignación de los archivos se confirman en la misma transacción. Si falla, no queda una entidad a medias; los archivos preparados permiten reintentar dentro de la misma sesión.
- Los borradores están ligados a la sesión y no se pueden usar para reasignar archivos ya guardados a otra ficha. Cada descarga y eliminación comprueba la entidad y la pertenencia del archivo.
- Personas mantiene su regla anterior: si añades una persona con el mismo nombre o acrónimo, sin distinguir mayúsculas, se utiliza la ficha existente y los archivos se añaden a ella.
- Cerrar, reabrir o convertir una tarea en seguimiento conserva todos sus archivos y los de sus notas. Los archivos no crean fechas, avisos, etiquetas, tareas o relaciones con otras fichas.
- Desactivar Memoria oculta también sus archivos y los de sus notas, incluidas las URLs directas. No los elimina.
- Eliminar una entidad elimina sus archivos y los de sus notas eliminadas, pero no los de otras entidades vinculadas. El historial de eliminación conserva los metadatos de los archivos retirados, no sus bytes.
- Eliminar un archivo individual requiere confirmación y es definitivo para la base activa; no añade otra nota ni modifica el historial de negocio. No hay deshacer, papelera, borrado seguro ni antivirus. Una copia anterior puede conservar el archivo.

## Almacenamiento, copias y actualización

Los bytes, nombres y sumas se guardan en la base SQLite del almacén, no como referencias a rutas del equipo. No se envían archivos a servicios externos. La base y las copias crecen con los adjuntos; GELM no impone una cuota global adicional ni compacta automáticamente la base al borrar archivos. Debe haber espacio suficiente también para las copias y los temporales.

La migración **025** añade las tablas de lotes y archivos, sin modificar los registros existentes. Antes de actualizar, cierra GELM y guarda una copia completa. El arranque crea su copia previa habitual antes de migrar una base existente.

Las copias automáticas, manuales, previas a migración y previas a restauración incluyen los archivos guardados y los borradores que aún estén almacenados. El formato `.gelm` sigue siendo el mismo ZIP con base de datos y manifiesto: los bytes viajan dentro de SQLite y quedan cubiertos por la suma de la copia.

Restaurar sustituye los archivos junto con el resto de datos, no mezcla almacenes. La copia de seguridad previa conserva el estado anterior. Los formularios y las cargas de la sesión anterior a la restauración quedan invalidados.

Las versiones anteriores a v1.14.0 no pueden abrir una base de esquema 025. Para volver atrás, utiliza el ejecutable anterior con una copia anterior a la migración, nunca la base ya migrada. La recuperación de copias antiguas compatibles sigue migrándolas en un temporal.

## Comprobaciones y límites de plataforma

Las pruebas usan archivos y capturas sintéticos en almacenes temporales, nunca datos personales. Cubren las altas admitidas, revisión y retorno a edición, errores y transacciones, tamaño límite, separación de sesiones, caducidad, Memoria desactivada, conversiones, eliminación, reinicio y copia/restauración de los bytes. Las pruebas de navegador cubren selección sin JavaScript y el evento de pegado de imagen en escritorio y móvil.

La compatibilidad del pegado mediante teclado en las ventanas nativas de Windows/macOS depende del portapapeles y del motor del entorno. Las pruebas automáticas verifican el evento de imagen en navegador, no el atajo real en cada plataforma; no modifican el portapapeles del equipo. Si el entorno no entrega la imagen, utiliza el selector de archivos.
