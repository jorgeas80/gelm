# FEAT-05 · Tareas automáticas por calendario

**Estado:** implementado en `feat/tareas-recurrentes`, pendiente de integración y release. No forma parte de v1.9.0. La recurrencia condicionada al cierre sigue fuera del alcance.

## Problema y decisión

Reservar sitio los martes y jueves o revisar las features de un PI cada tres meses requiere tareas nuevas en fechas concretas. No debe ser necesario completar la anterior para crear la siguiente.

Se introduce una **Programación**, separada de las Tareas que crea. Una programación por proyecto permite mantener dos revisiones trimestrales con fechas y ajustes independientes.

## Reglas

| Aspecto | Comportamiento |
|---|---|
| Calendario semanal | Uno o varios días de la semana, a partir de la fecha de inicio inclusive. |
| Calendario mensual | Cada 1–120 meses desde la fecha de inicio, conservando el día original. El 31 de enero cada mes produce 28/29 de febrero y 31 de marzo. Cada 3 meses representa un trimestre, no 90 días. |
| Inicio | Hoy o después al crear. No se crean tareas previas al alta ni tareas futuras por adelantado. Si hoy es una aparición, se crea al abrir la ficha tras guardar. |
| Tarea generada | Pendiente, con título, descripción, prioridad y etiquetas actuales de la programación. El compromiso es la fecha de aparición, ajustada si procede. Sin lista, notas, recordatorios, dependencias, objetivos, eventos ni referencias vinculadas. |
| Independencia | Se crea la siguiente aunque queden anteriores pendientes. Completar, renegociar, convertir a Seguimiento o editar una tarea no altera las demás ni su programación. |
| Ausencias | Solo se crea la última aparición debida por programación; las intermedias no se acumulan ni se reconstruyen después. Conserva su fecha de compromiso, que puede estar vencida. Las tareas ya creadas no se eliminan por esta regla. |
| Ajuste puntual | La próxima aparición puede adelantarse o retrasarse a hoy o después, siempre antes de la siguiente fecha nominal. No mueve las fechas posteriores. Una aparición anterior omitida por ausencia deja de ser la próxima si ya corresponde otra más reciente. |
| Cambio de contenido | Título, descripción, prioridad y etiquetas solo afectan a las tareas que se creen después. No desplazan la próxima aparición ni su ajuste. Las etiquetas reutilizan el catálogo compartido. |
| Cambio de calendario | Cambiar frecuencia, días, intervalo o inicio recalcula desde hoy, sin regenerar apariciones anteriores. Elimina el ajuste puntual anterior. No modifica tareas existentes. |
| Pausa | No crea tareas nuevas ni modifica las existentes. Al reanudar omite fechas anteriores a hoy y continúa el calendario; conserva un ajuste todavía futuro. |
| Eliminación de tarea | Conserva la marca de la aparición y la muestra como eliminada. No la recrea; la programación continúa. Para detenerla hay que pausarla. |
| Límite del calendario | Al superar las fechas representables se indica que no quedan apariciones; puede editarse el calendario. No se generan fechas inválidas. |

### Ejemplos

- **Martes y jueves:** una tarea el martes y otra el jueves, aunque la primera siga pendiente. Si no se abre GELM hasta el viernes de dos semanas después, se crea solo la del último jueves; no todas las reservas omitidas.
- **PI trimestral:** inicio el 20 de noviembre, cada 3 meses. Mover la aparición de febrero al 18 o al 22 no cambia la del 20 de mayo. Si ya existe la tarea de febrero, su compromiso se cambia con la renegociación habitual de esa tarea.
- **Ajuste y ausencia:** una aparición del día 20 ajustada al 22 conserva ese ajuste si se abre GELM el 23 antes de la siguiente aparición. Si también ha pasado una aparición nominal posterior, solo se recupera esta última, sin trasladarle el ajuste anterior.

## Recorrido

1. Abrir **Tareas automáticas → Nueva programación**, o el enlace de **Todas las tareas**.
2. Indicar título, descripción opcional, prioridad, fecha de inicio y días semanales o intervalo mensual. Seleccionar o preparar etiquetas en el mismo formulario.
3. Guardar y consultar la próxima aparición. Cambiar solo esa fecha desde la ficha si hace falta, o editar el contenido/calendario para modificar el futuro.
4. Encontrar cada tarea generada en las vistas ordinarias de Tareas y Focus Now. La ficha identifica su programación de origen; las acciones de trabajo siguen siendo las habituales.
5. Consultar el historial de apariciones en la programación. Pausar y reanudar desde allí.

El [caso de uso UC-08](../../../05_modules/tareas/casos-de-uso/UC-08-programar-tareas-automaticas.md) recoge alternativas y excepciones.

## Generación, errores y datos

- La generación se comprueba al abrir o navegar por las páginas normales. Focus Now también vuelve a cargar al cambiar de día o recuperar el foco. No hay proceso de alarmas, servicio en segundo plano ni tareas creadas con GELM cerrado. La vista previa de fechas no genera tareas y las pantallas de copias no desencadenan altas.
- Se utiliza el día local real de GELM, no la fecha de una vista previa. Un retroceso del reloj no vuelve a crear apariciones ya generadas.
- Las altas debidas de un intento, sus marcas y el avance del calendario se confirman juntos. Las visitas simultáneas no duplican tareas. Un fallo revierte el intento y muestra un aviso explícito para reintentarlo al volver a abrir la página.
- La edición de programación, pausa y próxima fecha comprueba una revisión. Si otra pestaña la ha cambiado o ha generado una tarea, se rechaza el formulario obsoleto; hay que volver a abrir la ficha.
- Un fallo de validación o almacenamiento durante el alta conserva el borrador y no deja programaciones ni etiquetas parciales.
- La migración **022** añade programaciones y apariciones vacías y conserva las tareas existentes. Se hace copia previa al actualizar una base existente. No convierte tareas manuales ni incorpora programaciones de ejemplo.
- Las copias completas incluyen contenido, etiquetas, pausas, ajustes, próximas fechas y marcas de apariciones eliminadas. Restaurar recupera el estado completo de la copia; la próxima visita normal aplica la regla de ausencia sobre ese calendario restaurado.

## Fuera de alcance

Repetición a partir de la finalización, plantillas de listas de comprobación, recordatorios recurrentes, horas, reglas de días laborables o festivos, fin por número de repeticiones, vista previa de todas las tareas futuras, avisos del sistema, sincronización externa y eliminación de programaciones. Hitos permanece suspendido.

## Evidencia

`tests/test_schedules.py` cubre calendario semanal/mensual, fin de mes y bisiestos, ausencias, ajustes, independencia, edición, pausa, concurrencia, errores y reversión, previsualización, reinicio, migración desde v1.9.0, eliminación y copia/restauración.

`tests/e2e/test_schedules.py` recorre creación con etiquetas, dos tareas pendientes en martes y jueves, origen, pausa y ajuste trimestral sin desplazar el futuro, en escritorio y pantalla estrecha.
