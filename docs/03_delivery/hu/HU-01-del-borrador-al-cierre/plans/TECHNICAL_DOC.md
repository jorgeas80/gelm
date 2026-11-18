# HU-01 · Diseño técnico del recorrido de una Tarea

**Estado:** aprobado por el responsable. **Entrada:** [PRD Ready](../specs/PRD.md). **Ámbito:** RF-01 a RF-04 y CA-01 a CA-06. El diseño cubre tanto el navegador como el almacenamiento de la aplicación local.

## Decisiones para esta entrega

| ID | Elección | Alternativa considerada y motivo |
|---|---|---|
| DD-01 | Una aplicación Python 3.12 con Flask, plantillas Jinja, CSS y JavaScript pequeño para editar filas del borrador. Waitress sirve HTML, formularios y recursos en un único origen local. | Una SPA y una API separadas, como en el ejemplo del taller, exigirían dos aplicaciones y un contrato JSON para un recorrido que se resuelve con formularios. El flujo SDD y los criterios de aceptación son independientes del stack del taller. |
| DD-02 | SQLite mediante el módulo estándar de Python. Datos en un archivo del usuario y transacciones para los cambios de estado. | Un archivo JSON requeriría resolver escrituras concurrentes, recuperación tras fallos y relaciones entre registros. El almacenamiento del navegador ligaría los datos al perfil y al origen de la página. |
| DD-03 | El servidor calcula las señales al consultar los datos, con un reloj sustituible en pruebas. Las fechas de negocio son días del calendario local. | Persistir tarjetas o materializar vencimientos mediante un proceso diario añade riesgo de resultados obsoletos al cerrar la app durante varios días. |
| DD-04 | Pruebas con pytest y SQLite real; Playwright para demostrar el recorrido por el navegador. Cada ejecución recibe su archivo temporal, reloj y fixtures explícitos. | Comprobar solo las rutas permitiría que un fallo entre formulario, confirmación y navegación pasara inadvertido. |

Se propone una sola unidad instalable en la raíz, con paquete `gelm/`, plantillas y recursos dentro del paquete, migraciones SQL versionadas y pruebas en `tests/`. La composición de la aplicación recibe configuración, ruta de datos y reloj. Las rutas traducen HTTP; las operaciones de Tarea aplican las reglas y delimitan transacciones; el acceso a SQLite usa parámetros; la proyección de Focus Now se puede probar como función de datos y día. El esquema inicial representa únicamente los datos utilizados por HU-01.

## Arranque, configuración y datos privados

Contrato de instalación previsto: entorno virtual, instalación del paquete con sus dependencias fijadas y arranque con `python -m gelm`. El lanzador indica la URL `http://127.0.0.1:8765/` y el archivo de datos activo. La entrega incluirá instrucciones reproducibles para instalar, iniciar, detener y ejecutar las pruebas; estos comandos estarán disponibles tras implementar la historia.

Por defecto, usar `$XDG_DATA_HOME/gelm/gelm.sqlite3` o, si no está definido, `~/.local/share/gelm/gelm.sqlite3` en el equipo Linux de referencia. Crear el directorio privado del usuario y el esquema vacío al primer arranque. Versionar el esquema con `PRAGMA user_version` y aplicar migraciones en transacción. Ante un esquema más reciente, un archivo ilegible o un error de migración, detener el arranque indicando el problema; nunca sustituir la base existente por una vacía. La copia de seguridad para esta versión consiste en detener GELM y copiar su directorio de datos.

El proceso escucha solo en loopback, sin depurador. Validar el host local configurado y proteger los formularios de escritura con token CSRF de sesión. Mantener la clave local fuera del repositorio. Escapar el texto introducido por el usuario en las plantillas y servir los recursos localmente. Los logs de error identifican operación y causa técnica sin volcar el contenido del borrador. Excluir del control de versiones las bases locales, sus auxiliares y los artefactos de prueba.

## Modelo y tiempo

| Registro | Datos y restricciones |
|---|---|
| Tarea | ID generado, título requerido, descripción opcional, prioridad enumerada, fecha de compromiso, instante de creación y finalización opcional. En HU-01 el estado inicial es Pendiente; una finalización confirmada determina Finalizada. El título admite duplicados. |
| Elemento | ID propio, Tarea propietaria obligatoria, posición de incorporación dentro de la Tarea, título, descripción opcional, previsión, fecha de incorporación y finalización opcional. Los datos confirmados del elemento solo admiten en esta historia la operación de completarlo. |

Usar identificadores opacos en rutas y referencias, claves foráneas activas en cada conexión e índice para recuperar los elementos por Tarea y posición. Guardar fechas de compromiso y previsión en formato canónico `AAAA-MM-DD`, validando fechas reales antes de persistir. Para las acciones que requieren una fecha real local, guardar el día local del hecho al realizarlo, además del instante UTC cuando corresponda. Esto preserva el día histórico aunque el usuario cambie después la zona del sistema.

El reloj de producción proporciona el instante actual y el día civil del equipo. Capturar una única referencia temporal por operación. La categoría *hoy* usa igualdad de fechas y *vencida* una comparación estrictamente anterior. Recalcular al abrir, recargar o recuperar el foco y al pasar la medianoche local con Focus Now visible. Programar el cambio de día con la siguiente medianoche civil; volver a comprobar el día si el equipo sale de suspensión.

## Contrato entre interfaz y servidor

Las respuestas son páginas HTML. Una escritura correcta redirige con 303 a una lectura. Cada operación de escritura comprueba los datos en el servidor, también si el formulario ya los ha validado en el navegador.

| Operación | Ruta prevista | Comportamiento |
|---|---|---|
| Consultar atención | `GET /` | Paneles por prioridad, todas las candidatas con sus razones y acceso al detalle. Con cero candidatas, explicar el estado vacío y ofrecer crear o consultar Tareas. |
| Preparar y revisar | `GET /tareas/nueva`, `POST /tareas/revisar` | Formulario con lista editable; revisión del conjunto y opción de volver a editar conservando campos. El borrador viaja con el formulario y solo se persiste al confirmar. |
| Confirmar | `POST /tareas` | Validar de nuevo todos los campos y previsiones. Insertar cabecera y todos los elementos en una transacción. Tras el alta, abrir el detalle con acceso a Focus Now. |
| Consultar | `GET /tareas`, `GET /tareas/<id>` | Todas las tareas incluye abiertas sin señal y finalizadas. El detalle muestra previsiones y fechas reales de la Tarea y de cada elemento. |
| Completar elemento | `POST /tareas/<id>/elementos/<eid>/completar` | Verificar pertenencia y Tarea abierta. Fijar la fecha real solo en la primera transición. Si fue el último pendiente, ofrecer confirmar el cierre o volver al detalle. |
| Finalizar | `POST /tareas/<id>/finalizar` | Acción explícita. Comprobar los pendientes y registrar el cierre en una misma transacción. Rechazar con los elementos concretos que faltan. Con lista vacía se permite cerrar desde el detalle. |

Separar el marcado y el cierre en dos transacciones: declinar el cierre o cerrar la pestaña después del marcado conserva el elemento completado. Usar una conexión por petición y adquirir el bloqueo de escritura antes de releer el estado para mutarlo. Repetir marcado o cierre devuelve el resultado ya guardado, sin cambiar fechas. Para reintentos del alta, asignar una clave de confirmación única al borrador y conservarla con la Tarea. Un reenvío idéntico recupera la misma Tarea; una reutilización con contenido diferente se rechaza. Una Tarea nueva puede tener exactamente el mismo título.

## Proyección de Focus Now

Leer Tareas abiertas y elementos pendientes en una misma instantánea. Para cada Tarea, reunir una razón por vencimiento aplicable y otra por cada elemento pendiente con previsión igual o anterior al día consultado. Las razones del elemento llevan su ID y su título real. Emitir una sola entrada por ID de Tarea si tiene al menos una razón. Agrupar por Urgente, Importante, Media y Baja; ordenar por vencimiento ascendente dentro del grupo. Para fechas idénticas dentro de una misma prioridad, usar orden estable de creación e ID. La vista Todas las tareas lee directamente las Tareas con independencia de las señales.

## Casos límite y respuestas

| Condición | Efecto observable |
|---|---|
| RF-01 · Lista vacía, descripción vacía, previsión igual al compromiso | Admitir las tres situaciones. Preseleccionar Media y conservar la prioridad elegida. |
| RF-01 · Título vacío, fecha inválida o un elemento fuera de plazo entre varios válidos | Responder 422, asociar el error al campo o fila y devolver el borrador corregible. Cero altas parciales. |
| RF-02 · Solo un elemento requiere atención; varias razones; cambia el día | Incluir la Tarea una vez con todos sus motivos, distinguir hoy de retraso y conservar las señales independientes al completar un elemento. |
| RF-03 · Cierre con pendientes; completar el último y declinar; cierre tardío o lista vacía | Conflicto 409 con los pendientes en el primer caso. En los demás se conserva el marcado y se cierra solo mediante confirmación, con la fecha real. |
| RF-04 · Primera apertura, reapertura sin señales, títulos duplicados | Almacén nuevo vacío; abiertas sin señales y finalizadas recuperables tras reiniciar; títulos iguales distinguibles por ID. |
| ID inexistente o elemento ajeno a la Tarea | 404 sin modificar registros. |
| Fallo de escritura o bloqueo de SQLite que persiste tras espera acotada | Revertir la operación completa y mostrar que no se guardó. Permitir reintentar conservando el borrador de alta. |

## Verificación y trazabilidad

| Criterio | Prueba prevista y evidencia |
|---|---|
| CA-01 | Formulario, revisión, corrección y confirmación por la ruta normal. Comprobar Pendiente, prioridad, textos, incorporación y previsiones en el detalle. |
| CA-02 | Intentar el alta con una fila posterior al compromiso. Verificar error en esa fila y cero registros; corregir a igualdad de fechas y obtener una única Tarea. Inyectar un fallo después de insertar la cabecera para comprobar el rollback real. |
| CA-03 | Comparar las tarjetas visibles con los IDs esperados en distintos paneles. Dos elementos para hoy y el compromiso para hoy producen tres razones en una sola tarjeta. |
| CA-04 | Con reloj controlado, leer los mismos datos la víspera, el día previsto y al día siguiente. Cubrir medianoche local distinta de UTC y el regreso a la ventana. Al extinguirse la última señal, verificar acceso desde Todas las tareas. |
| CA-05 | Intentar cerrar con elementos pendientes, marcar el último y declinar el cierre; cerrar después. Repetir con lista vacía y fuera de plazo. Verificar que un reenvío no modifica la primera fecha real. |
| CA-06 | Lanzar la aplicación con archivo temporal vacío, introducir los datos por navegador, finalizar y detener el proceso. Iniciar otro proceso sobre el mismo archivo, abrir Todas las tareas y comprobar fechas e identidad; cero entradas de la Tarea cerrada en Focus Now. |

El lanzador de pruebas exige una ruta temporal explícita y construye la app con esa ruta y un reloj de prueba. Ejecutar el mismo recorrido al menos dos veces con fixtures distintas en `tests/fixtures/`, incluida una ajena a staging. El reloj se inyecta en el arranque del proceso de pruebas; el producto carece de controles para manipular la fecha. Comprobar que un arranque ordinario sobre un directorio nuevo contiene cero registros antes y después de ejecutar la suite, y que un archivo de control preexistente permanece intacto. Las verificaciones de navegador usan los títulos como entradas y comprueban resultados por ID o detalle para distinguir homónimos.

## Revisión del diseño

**Decisiones técnicas abiertas:** ninguna para HU-01. El [plan de implementación](../tasks/ROADMAP.md) descompone el diseño aprobado en tareas verificables. Los resultados de las pruebas se recogerán cuando exista la aplicación.

Referencias: [servidor local con Waitress](https://flask.palletsprojects.com/en/stable/deploying/waitress/), [SQLite en Python 3.12](https://docs.python.org/3.12/library/sqlite3.html), [Playwright con pytest](https://playwright.dev/python/docs/test-runners).
