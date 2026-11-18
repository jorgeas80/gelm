# PRD · HU-01 · Del borrador al cierre en Focus Now

**Estado: Ready para diseño técnico.** [Historia](../hu.md) · [Sprint 01](../../../../01_roadmap/sprints/sprint-01.md) · [FEAT-01](../../../../02_discovery/features/FEAT-01-tareas-focus-now/feature.md)

## Resultado y alcance

Una persona usa GELM desde un navegador en su ordenador. Registra su propio compromiso y puede confiar en que GELM señalará el día que corresponda tanto ese compromiso como el trabajo previsto para conseguirlo. Tras cerrar una Tarea podrá consultar cuándo se incorporaron y terminaron sus elementos, cuándo vencía y cuándo la dio por finalizada.

Esta entrega incluye Tareas y elementos sin dependencias, señales de fecha, Focus Now por prioridad y consulta secundaria desde Todas las tareas. Para las demás vistas, operaciones posteriores sobre la planificación, recordatorios, notas y bloqueos, véase la asignación del [catálogo](../../../../05_modules/tareas/casos-de-uso/README.md).

## Requisitos funcionales obligatorios

| ID | Acción y resultado | Casos límite que debe cubrir la entrega |
|---|---|---|
| RF-01 | Preparar, revisar y confirmar una Tarea con título, descripción opcional, prioridad, vencimiento y elementos con título, descripción opcional y fecha prevista. Antes de confirmar se pueden corregir o descartar elementos. La confirmación fija los datos del elemento y registra su incorporación. | Lista vacía válida. Previsión igual al vencimiento válida. Un elemento fuera de plazo entre varios válidos impide confirmar la Tarea entera e identifica qué corregir. |
| RF-02 | Al abrir Focus Now, calcular para el día local las señales del compromiso y de cada elemento pendiente. Mostrar todas las candidatas una vez, con sus razones concretas, en su grupo de prioridad y por vencimiento ascendente dentro de él. | Un elemento previsto para hoy basta aunque la Tarea venza mañana. Varias razones para una Tarea se agrupan. El vencimiento incluye todo el día y se convierte en retraso al día siguiente. Completar el último elemento elimina su señal aunque la Tarea continúe abierta. |
| RF-03 | Marcar un elemento y registrar su finalización real. Al completar el último, ofrecer finalizar la Tarea. El cierre confirmado registra su fecha real y pasa el estado a Finalizada. | Intento de cierre con pendientes. Rechazo de la oferta de cierre tras el último elemento. Cierre manual con lista vacía. Cierre de una Tarea fuera de plazo. |
| RF-04 | Volver al mismo conjunto de datos al reabrir GELM. Todas las tareas permite recuperar las abiertas sin señal y las finalizadas. | Primera ejecución con datos de usuario vacíos. Tarea abierta que pierde su última señal. Tarea cerrada que sigue consultable tras reiniciar. Dos títulos iguales conservan Tareas independientes. |

## Aceptación y trazabilidad

Las comprobaciones siguientes son condiciones para aceptar la futura aplicación. Los resultados esperados se evalúan sobre datos creados por el usuario o por la prueba.

| Criterio | Requisito y flujo | Comprobación observable |
|---|---|---|
| CA-01 | RF-01 · UC-01 P, A1 | Revisar y corregir un borrador; confirmar con prioridad Media por defecto y repetir con otra elegida. Se inicia Pendiente. Al consultar el detalle aparecen los datos confirmados y las fechas de incorporación; la previsión, el título y la descripción confirmados del elemento son fijos. |
| CA-02 | RF-01 · UC-01 E1 | Al confirmar una previsión posterior al compromiso, GELM señala el elemento y conserva el borrador para corregirlo. La Tarea aún no figura entre las confirmadas. Tras igualar ambas fechas se confirma una sola Tarea. |
| CA-03 | RF-02 · UC-02 P | Preparar varias Tareas con prioridades y vencimientos distintos. Ver todas las candidatas en sus paneles, por vencimiento ascendente. Si coinciden compromiso y dos elementos previstos para hoy, la misma entrada permite reconocer las tres razones. |
| CA-04 | RF-02, RF-04 · UC-02 A2 | Al reabrir el día siguiente, una previsión de ayer aún pendiente se muestra retrasada. Si se completa y no queda otra señal, la Tarea abierta se recupera en Todas las tareas. Si persiste el vencimiento como motivo, conserva su entrada en Focus Now. |
| CA-05 | RF-03 · UC-03 P, A1, E1 | El intento de cerrar con requisitos pendientes identifica los elementos y mantiene la Tarea abierta. Completar el último registra su fecha incluso si se pospone la confirmación de cierre. Se puede finalizar después, también vencida o con lista vacía. |
| CA-06 | RF-03, RF-04 · UC-03 P | Confirmar el cierre, salir y reiniciar con los mismos datos locales. En Focus Now hay cero entradas de esa Tarea. En Todas las tareas hay una finalizada con su compromiso, previsiones, fechas de incorporación y finalizaciones reales de elementos y Tarea, según corresponda. |

## Datos sintéticos y verificación

En el primer arranque ordinario, GELM presenta el espacio de trabajo del usuario vacío. Los nombres «Preparar staging» e «Instalar certificado» pertenecen a un ejemplo documental. La interfaz obtiene títulos, elementos, motivos de fecha y estados de los datos reales de la Tarea. Los textos generales de la interfaz, como «Vence hoy», forman parte del producto.

- Las pruebas cargarán explícitamente sus datos sintéticos desde fixtures propias de la suite. Cada ejecución utilizará un espacio de datos temporal y aislado. La preparación y limpieza de pruebas solo afectarán a ese espacio.
- La prueba del recorrido principal partirá de un espacio vacío y usará la fixture como **entrada a las acciones normales del usuario**. Verificará creación, explicación, cierre y recuperación; precargar el estado final ocultaría fallos en ese recorrido.
- La suite repetirá el recorrido con al menos dos conjuntos de títulos, elementos y fechas, incluido uno ajeno a staging. Las razones mostradas deben corresponder a cada entrada, sin condiciones especiales para nombres, identificadores o fechas del ejemplo.
- Las pruebas de cambio de día dispondrán de una fecha local controlada. Con los mismos datos se comprobarán el día anterior, el propio día y el posterior al vencimiento. En uso ordinario GELM empleará el día local real.

## Condiciones de calidad y decisiones aplicables

| Condición | Evidencia exigida |
|---|---|
| Integridad | Tras un reinicio completo en el mismo ordenador, se recupera el 100 % de las Tareas y elementos confirmados del escenario, con sus fechas. Una confirmación rechazada produce cero altas parciales. |
| Independencia del ejemplo | Un primer arranque con almacenamiento nuevo muestra cero Tareas y elementos de ejemplo. Ejecutar dos veces la suite deja cero registros de prueba en el espacio del usuario. El arranque de producto no carga ni depende de fixtures. |
| Trazabilidad de entrega | La revisión relaciona los seis criterios con pruebas ejecutadas y resultados observados, incluidos los flujos alternativos y de excepción seleccionados. |

El usuario controla los títulos y descripciones, que pueden contener información personal. Se conservan en el equipo para organizar y recuperar su trabajo, también tras finalizarlo. La suite usa datos ficticios y el repositorio excluye las bases de datos de uso personal. Las decisiones aplicables son el uso local en un ordenador y la persistencia en un archivo local, acordados para esta entrega. La selección de herramientas se concreta en el diseño técnico.

**Preguntas funcionales abiertas para HU-01:** ninguna.
