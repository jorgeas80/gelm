# Copias de seguridad y recuperación

Disponible desde GELM v1.6.0. Referencia funcional vigente de copias y restauración; la rama original `feat/copias-seguridad` es historia de aquella entrega, no trabajo pendiente.

## Problema y alcance

El usuario necesita recuperar su información ante corrupción, borrados accidentales, problemas de actualización o pérdida del equipo. Las transacciones de SQLite evitan escrituras parciales, pero no sustituyen un historial de copias ni una copia fuera del disco del ordenador.

Se incluyen copias automáticas y manuales, descarga, destino configurable, restauración completa y recuperación cuando GELM no arranca. No se incluyen sincronización entre dispositivos, conectores cloud, cifrado propio, exportación selectiva ni mezcla de dos almacenes.

## Reglas

- Al utilizar GELM por primera vez cada día local se crea una copia, si no existe una automática de ese día. No es un servicio programado cuando GELM está cerrado, ni garantiza conservar los cambios posteriores a esa copia hasta la siguiente.
- Antes de migrar una base existente se crea una copia del esquema anterior. Si falla, no se aplica la migración. El primer arranque con un almacén vacío no necesita esta copia previa.
- Se retienen las siete últimas copias diarias automáticas y la última disponible de cada una de las cuatro últimas semanas ISO con copias. Las selecciones pueden coincidir: no se necesitan once archivos distintos.
- Las copias manuales, previas a migraciones y previas a restauraciones no caducan automáticamente. Las copias cuyo manifiesto no puede leerse se muestran con advertencia y no se eliminan por retención.
- El destino predeterminado está en `backups` junto a la base, dentro de una subcarpeta del almacén. Un destino personalizado requiere una ruta absoluta; se verifica creando una copia antes de guardarlo. No mueve ni borra copias anteriores.
- La subcarpeta identifica el almacén mediante un resumen de su clave local; no publica la clave. Los almacenes independientes no comparten retención.
- Una carpeta sincronizada por un cliente autorizado puede transportar los archivos terminados. GELM no contacta con el proveedor cloud. Nunca debe sincronizarse directamente la base SQLite activa.
- Las copias no están cifradas y contienen toda la información, incluida configuración interna. Deben tratarse como datos privados.

## Recorridos

### Crear y descargar

1. Abrir **Configuración → Gestionar copias de seguridad**.
2. Consultar la fecha de la última copia y las copias disponibles, o pulsar **Crear copia ahora**.
3. Descargar el archivo `.gelm` correspondiente.

La creación utiliza la API de backup de SQLite, no una copia del archivo abierto. Se comprueban estructura, integridad física y vínculos; el archivo comprimido también se verifica antes de publicarse con un nombre único. Los temporales no aparecen como copias disponibles.

Un fallo automático se registra y muestra en todas las pantallas, sin impedir seguir utilizando los datos. No se reintenta en cada petición: se reintenta al día siguiente, al reiniciar, al cambiar el destino o mediante el botón explícito. Un fallo manual no se presenta como copia creada.

### Restaurar desde la aplicación

1. Seleccionar una copia `.gelm` y confirmar expresamente que sustituirá todos los datos.
2. GELM extrae únicamente los dos archivos esperados a un temporal privado, sin utilizar rutas del archivo comprimido.
3. Comprueba manifiesto, SHA-256, versión de esquema, estructura de GELM, integridad y relaciones. Una copia antigua compatible se migra en el temporal, sin modificar el original.
4. Con las escrituras bloqueadas por SQLite, guarda una copia de los datos actuales. Si no puede crearla, no restaura.
5. Sustituye el contenido de todas las tablas en una única transacción y vuelve a comprobar las relaciones. Cualquier fallo revierte toda la sustitución.
6. Conserva la clave de sesión y el destino del almacén actual, y cambia una revisión de restauración. Los formularios antiguos y las escrituras en curso que pertenecían a los datos anteriores deben volver a abrirse.

No se reemplaza el archivo de la base mientras otros hilos lo tienen abierto. Los módulos, tareas de seguimiento, notas, históricos, etiquetas y relaciones pertenecen a la misma copia completa. Restaurar no fusiona información.

### Recuperar si GELM no arranca

Ejecutar GELM con `--datos RUTA_NUEVA --restaurar ARCHIVO.gelm`. La ruta de recuperación no puede contener una base ni sus archivos auxiliares de diario. La copia se valida y migra antes de publicarse sin reemplazar archivos existentes. Después GELM abre el almacén recuperado. La base averiada queda intacta.

La recuperación en otro directorio genera una clave de sesión nueva y utiliza el destino de copias predeterminado. Para continuar usando ese almacén hay que iniciar GELM con el mismo `--datos`.

## Formato y compatibilidad

Un `.gelm` es un ZIP con exactamente `gelm.sqlite3` y `manifest.json`. El formato 1 del manifiesto incluye identificación de GELM, fecha UTC, día local, versión de aplicación, versión de esquema, tipo de copia, identificador de almacén y SHA-256 de la base.

La compatibilidad la determina el formato del archivo y el esquema SQLite reconocido. Se rechazan esquemas futuros, estructuras ajenas o alteradas y bases con errores de integridad, aunque se haya recalculado su suma. La suma detecta modificaciones accidentales; no es una firma digital ni acredita la procedencia de un archivo.

**Disponible desde v1.14.0:** la migración 025 incorpora [adjuntos y capturas](../../../05_modules/adjuntos-y-capturas.md) como bytes en SQLite. Todas las copias incluyen los archivos y los borradores que sigan almacenados, sin añadir entradas al ZIP ni cambiar el manifiesto. Restaurar o recuperar conserva sus bytes y relaciones junto con el resto de las tablas; la copia previa a restaurar conserva también los archivos actuales. Las versiones anteriores no abren el esquema 025.

La **candidata v1.15.0** incorpora el esquema 026 de [Personas](../../../05_modules/personas.md). La copia anterior a migrar conserva los asuntos originales; las copias del esquema nuevo conservan la agenda unificada, notas de resolución, etiquetas, contextos y cambios hacia/desde fecha vacía. No cambia el formato 1. Restaurar una copia compatible anterior migra en el temporal sin modificar el archivo de origen. Ejecutables anteriores no pueden abrir una base de esquema 026.

## Evidencia

- `tests/test_backups.py`: conservación de datos y vínculos, descarga, restauración y reversión ante fallos; datos inválidos, configuración, retención, formularios obsoletos, migración y recuperación.
- `tests/e2e/test_backups.py`: creación, descarga, cambio de destino, restauración y reinicio en escritorio y móvil.
