# GELM

GELM es una herramienta personal para dirigir la atención sobre trabajo, objetivos, compromisos y personas.

Su pregunta principal es:

> ¿Qué requiere mi atención ahora?

## Qué puedes hacer

**En preparación · 1.14.0-dev:** [adjuntos y capturas pegadas](docs/05_modules/adjuntos-y-capturas.md) durante el alta y desde las fichas de tareas, seguimientos, objetivos, eventos, personas, referencias de Memoria y sus notas. Varios archivos locales de hasta 20 MB cada uno, incluidos en copias y restauraciones. Implementación candidata; pendiente de validación del usuario, integración y publicación. Añade la migración 025.

**Disponible desde v1.13.2:** [quitar el vínculo de una tarea con un objetivo](docs/05_modules/tareas/vinculos-objetivos.md) desde la ficha del objetivo, mediante un botón compacto separado del título, sin eliminar ninguno y permitiendo asociarla a otro. Sin migraciones.

**Disponible desde v1.13.1:** [Seguimiento simplificado](docs/05_modules/seguimiento.md): una nota obligatoria con próxima revisión opcional, o cierre sin nota, sin controles redundantes de fecha, aplazamiento o estado. Las [fichas de tareas y seguimientos se organizan en pestañas](docs/05_modules/seguimiento.md#pestañas-de-tareas-y-seguimientos): Detalle conserva lo esencial y separa el contexto. También se muestran las [etiquetas en el listado de personas](docs/02_discovery/features/FEAT-04-etiquetas-agiles/feature.md#personas-en-el-listado--v1131). Sin migraciones adicionales respecto a v1.13.0.

- **[Personas de referencia en tareas y seguimientos](docs/05_modules/personas-referencia.md) · v1.13.0.** Seleccionar varias personas de Para hablar al crear y desde la ficha. Cada persona muestra sus tareas y seguimientos por separado, sin generar asuntos pendientes.
- **[Eventos desde tareas y seguimientos](docs/05_modules/seguimiento.md#eventos-desde-la-tarea-o-el-seguimiento--v1121) · v1.12.1.** Vincular varios eventos desde cualquiera de estas fichas, consultar la relación desde ambos extremos y quitar vínculos individualmente sin eliminar los asuntos.
- **[Reabrir tareas y seguimientos](docs/05_modules/tareas/reabrir-tareas-seguimientos.md) · v1.12.0.** Retomar el mismo asunto desde su ficha cerrada, eligiendo un nuevo compromiso o una revisión opcional. Conserva los cierres en el historial, sin desmarcar elementos ni reactivar recordatorios antiguos.
- **[Memoria: tareas y seguimientos por separado](docs/05_modules/memoria-vinculos.md) · v1.11.4.** Asociar varios seguimientos o varias tareas a una referencia mediante casillas, en apartados independientes. También puedes vincular referencias desde la ficha del seguimiento, sin convertirlo en tarea.
- **[Eventos: tareas y seguimientos por separado](docs/05_modules/seguimiento.md#vínculos-con-eventos) · v1.11.3.** Vincular varias tareas o varios seguimientos de una vez con casillas, desde sus propios apartados. Los seguimientos se identifican sin compromiso de entrega y conservan la etiqueta **Cerrado** tras su cierre.
- **[Revisar previsiones al aplazar](docs/02_discovery/features/FEAT-01-tareas-focus-now/feature.md#aplazamiento-con-fechas-individuales) · v1.11.2.** Al mover el compromiso a una fecha posterior, elegir individualmente la previsión de cada elemento pendiente o conservarla, antes de confirmar el cambio conjunto.
- **[Etiquetas al crear eventos](docs/02_discovery/features/FEAT-04-etiquetas-agiles/feature.md#eventos--v1111) · v1.11.1.** Elegir etiquetas existentes o crear nuevas desde **Nuevo evento**, guardándolas junto con el evento y conservando el borrador si hay errores.
- **[Revisiones de Seguimiento](docs/05_modules/seguimiento.md) · v1.11.0.** Registrar una revisión cualquier día, también sin fecha o antes de la prevista, guardando lo hablado y la próxima fecha juntos. Sin apartados de Notas ni Recordatorios: la ficha muestra las revisiones y conserva su fecha de creación; **Cerrar seguimiento** es una acción aparte.
- **[Volver tras eliminar](docs/05_modules/eliminaciones.md#volver-al-contexto--v1102) · v1.10.2.** El historial ofrece un enlace a la ficha que conserva el elemento eliminado, o al listado si has eliminado la ficha completa.
- **[Eliminaciones e historial](docs/05_modules/eliminaciones.md) · v1.9.0.** Pulsa **Eliminar** en la ficha o junto al registro, revisa qué datos se retirarán y confirma con un motivo opcional. GELM registra la fecha y hora automáticamente en **Configuración → Historial de eliminaciones**. No hay deshacer individual.
- **Focus Now.** Ver qué tareas necesitan atención y por qué, agruparlas por prioridad, vencimiento o estado y revisar los seguimientos y objetivos cuando llegue su fecha.
- **Tareas.** Editar título y descripción en su ubicación mediante el lápiz. Cambiar estado y prioridad con sus selectores y revisar un nuevo compromiso desde la fecha visible. Los requisitos externos están junto a la información general; los requisitos de cada elemento se eligen al crearlo o desde el propio elemento. Los históricos se consultan en la pestaña **Historial**. Buscar por texto y etiqueta en Todas las tareas y gestionar recordatorios y notas.
- **[Filtro de lista de comprobación](docs/05_modules/tareas/filtrar-lista-comprobacion.md) · v1.10.1.** Activar **Solo pendientes** para ocultar completados y retirados, manteniendo visibles los bloqueados. Todos se muestran de nuevo al abrir o recargar.
- **[Tareas automáticas](docs/02_discovery/features/FEAT-05-tareas-automaticas/feature.md) · v1.10.0.** Crear tareas independientes los días de la semana elegidos o cada cierto número de meses, aunque las anteriores sigan pendientes. Ajustar la próxima aparición sin desplazar el calendario y pausar o reanudar la programación.
- **Seguimiento.** Mantener asuntos abiertos en su propio espacio, sin prioridad ni vencimiento. Crear uno directamente o pasar una tarea abierta a Seguimiento conservando su identidad, contenido y vínculos. La próxima revisión es opcional; al llegar su fecha aparece en una sección propia de Focus Now. Se puede posponer, registrar y programar otra revisión, o activar de nuevo como tarea con prioridad y compromiso.
- **Recordatorios.** Recordar algo un día concreto sin crear una tarea. Tienen espacio propio y aparecen en Focus Now desde su fecha hasta atenderlos, posponerlos o descartarlos. El contexto y la persona son opcionales; compartirlos expresamente en Para hablar muestra el mismo aviso, no una copia. También puedes consultar los recordatorios vinculados a tareas y elementos.
- **Para hablar.** Guardar asuntos pendientes por persona y vincularlos a una tarea cuando necesites contexto.
- **Objetivos y métricas.** Registrar mediciones numéricas o de Sí/No, evaluarlas frente a una meta y posponer la revisión o marcar el objetivo como conseguido.
- **Eventos.** Vincular las tareas que deben estar listas antes de una fecha. GELM señala los conflictos de plazo.
- **Memoria (opcional).** Guardar referencias y recursos con contexto, enlaces, notas y etiquetas, buscarlos por texto y etiqueta y vincularlos a tareas y seguimientos sin copiar el contenido. Las revisiones son opcionales y tienen su propio espacio en Focus Now, sin prioridad ni vencimiento.
- **Etiquetas desde el alta.** Seleccionar varias etiquetas o crear nuevas mientras preparas una tarea, un seguimiento, un evento, un objetivo o una referencia de Memoria, sin guardar antes. El selector compacto permite buscar, elegir con casillas y añadir con Intro. Las fichas reutilizan el mismo selector.
- **Configuración → Etiquetas.** Renombrar etiquetas y escoger un color opcional con una paleta compacta o el selector de color exacto, sin rueda gigante. Las etiquetas también se muestran en los listados de tareas, eventos y objetivos.
- **Configuración → Copias de seguridad.** Copias completas automáticas y manuales, descarga, carpeta de destino configurable y restauración con comprobaciones y copia previa de los datos actuales.

La interfaz combina una barra lateral blanca con iconos de trazo, fondo gris claro, tarjetas redondeadas y rojo como acento. La navegación se adapta a pantallas pequeñas sin ocultar las opciones.

Los hitos están temporalmente fuera de uso: no se muestran en navegación, pantallas ni señales de Focus Now. Sus datos y vínculos anteriores se conservan para una posible integración con una herramienta de planificación.

La parte inferior de la barra lateral muestra la versión, el modo y el origen de la ejecución. Desde v1.10.0, al arrancar desde Python en una rama de desarrollo se añade **-dev**, con rama y commit; en `main` sin cambios se muestra la versión base como **Estable**. Véanse las [reglas de arranque y versiones](docs/05_modules/arranque-y-versiones.md). **Configuración**, identificada por una rueda dentada, reúne las copias de seguridad, los módulos opcionales, la gestión de etiquetas y **Versión y actualizaciones**, con un enlace a la última release estable de GitHub. La consulta es manual: GELM no contacta con GitHub al arrancar ni comprueba o instala actualizaciones en segundo plano.

Memoria está desactivado por defecto. **Configuración → Activar Memoria** muestra su navegación y los vínculos en las tareas. Desactivarlo vuelve a ocultarlos, junto con sus revisiones, pero conserva todos los datos. Es un módulo incluido en GELM, no un cargador de plugins externos: no utiliza LLM ni realiza conexiones con otras aplicaciones o con las URLs guardadas.

Las URLs de las descripciones, notas, recordatorios y demás textos de contexto son pinchables y se abren en otra ventana. Los formularios conservan el texto original.

La [especificación de Tareas y Focus Now](docs/02_discovery/features/FEAT-01-tareas-focus-now/feature.md) incluye el recorrido de staging. El [modelo de dominio](docs/02_discovery/modelo-dominio.md) y el [flujo de trabajo](docs/WORKFLOW.md) recogen las decisiones y el proceso de desarrollo.

## Ejecutar GELM

Desde la raíz del repositorio, con Python 3.12 en Linux:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock
.venv/bin/python -m gelm
```

Abre [GELM en el navegador](http://127.0.0.1:8765/) y detén el servidor con Ctrl+C. El primer arranque crea un almacén vacío. Los datos se guardan en `$XDG_DATA_HOME/gelm/` o en `~/.local/share/gelm/` por defecto. Para hacer una copia, detén GELM y copia ese directorio completo.

En Windows, desde este repositorio puedes arrancar con `.\venv\Scripts\python.exe -m gelm`. La consola indica versión, modo, rama, commit, vista previa activa o desactivada, URL y ruta de datos. El modo desarrollo no habilita el depurador de Flask ni aísla los datos: para probar sin utilizar tu almacén habitual, añade `--datos RUTA_DE_PRUEBA`.

## Probar el recorrido

En ramas de desarrollo, **Avanzar un día** aparece automáticamente en Focus Now al arrancar desde Python, sin argumentos adicionales. En `main` o en un ejecutable hay que añadir `--vista-previa` para habilitarlo expresamente. Muestra las señales de la fecha seleccionada sobre el estado actual de las tareas y las revisiones de objetivos y Memoria. La vista previa es de solo lectura: no cambia el reloj real ni crea futuras tareas automáticas. **Volver a hoy** recupera la vista de trabajo con la fecha real.

En **Nueva tarea**, introduce un compromiso para mañana y añade un elemento previsto para hoy. Revisa y confirma. En **Focus Now** verás la tarea con la razón correspondiente al elemento. Ábrela, marca el elemento y elige entre finalizar la tarea y mantenerla abierta. Puedes recuperar las tareas cerradas en **Todas las tareas → Finalizadas**.

En los formularios de alta, abre **Seleccionar etiquetas**, busca una existente y márcala, o escribe un nombre nuevo y pulsa Intro o **Crear «nombre»**. Puedes elegir un color opcional para la nueva etiqueta y quitar selecciones antes de guardar. Si dejas un nombre escrito, también se incorpora al guardar. Las etiquetas nuevas no se crean en el catálogo hasta confirmar el objeto. En una tarea se conservan al revisar y volver a editar; si la validación o el guardado fallan, se mantiene el borrador y no queda un alta parcial. Véase [Etiquetado ágil](docs/02_discovery/features/FEAT-04-etiquetas-agiles/feature.md), disponible desde v1.8.0. No añade una migración de base de datos.

Desde **v1.11.1**, **Eventos → Nuevo evento** incorpora ese mismo selector antes de **Crear evento**. Las etiquetas aparecen en su ficha y en el listado. La ampliación no añade migraciones ni cambia el formato de las copias respecto a v1.11.0. Las búsquedas por etiqueta de tareas y seguimientos no cambian.

Desde **v1.11.3**, la ficha del evento separa **Tareas vinculadas** y **Seguimientos vinculados**. Abre **Vincular tareas** o **Vincular seguimientos**, marca varias casillas y confirma el grupo seleccionado. Puedes añadir más vínculos después y quitar uno sin afectar a los demás ni eliminar el asunto. Los seguimientos cerrados se mantienen como **Cerrado**, sin avisos de entrega. Cada lote se guarda completo o no se guarda nada si falla o una selección ya no es válida. No añade migraciones ni cambia las copias respecto a v1.11.2. Véanse sus [reglas y límites](docs/05_modules/seguimiento.md#vínculos-con-eventos).

Desde **v1.12.1**, también puedes iniciar la relación desde una tarea o seguimiento abierto: **Eventos vinculados → Vincular eventos**, marca varios eventos y confirma **Vincular eventos seleccionados**. Los vínculos permiten abrir el evento y quitarlos individualmente sin salir de la ficha. Cerrar conserva las relaciones; un seguimiento sigue sin compromiso ni avisos de entrega. Véanse sus [reglas y límites](docs/05_modules/seguimiento.md#eventos-desde-la-tarea-o-el-seguimiento--v1121).

Desde **v1.13.0**, marca varias **Personas de referencia** de Para hablar al crear una tarea o seguimiento. En una tarea, la revisión muestra sus nombres y volver a editar conserva la selección. Desde cualquier ficha puedes añadir otras y quitar vínculos individualmente, también después del cierre. La persona muestra **Tareas de referencia** y **Seguimientos de referencia**, separados de sus asuntos pendientes y sin aumentar su contador. Véanse los [recorridos, reglas y compatibilidad](docs/05_modules/personas-referencia.md).

Desde el detalle de una tarea, **Programar recordatorio** permite elegir toda la tarea o uno de sus elementos pendientes. Indica el texto y la fecha. Cuando aparezca en Focus Now, abre la tarea para atender o posponer el aviso. **Añadir nota** conserva contexto en el detalle, también después del cierre.

En **Recordatorios → Nuevo recordatorio** basta con texto y fecha. No tiene prioridad, vencimiento ni lista de comprobación. Puedes añadir contexto y una persona sin generar un asunto de conversación; **Mostrar también en Para hablar** lo comparte expresamente con esa persona, incluso antes de la fecha. Atenderlo, posponerlo o descartarlo desde cualquier vista cambia el mismo registro. Su detalle conserva la nota de resolución y el historial de fechas; el listado permite buscar y consultar atendidos, descartados y avisos sin efecto.

Los independientes tienen una sección propia de Focus Now desde el día elegido, y no desaparecen porque pase la fecha. Si eliges una tarea como destino, conservan las reglas anteriores: el cierre de la tarea o del elemento deja el aviso sin efecto y Seguimiento suprime sus señales ordinarias. Puedes editar el texto, contexto, persona y fecha de un aviso pendiente, pero no cambiar su destino original. No hay recurrencia, alarmas del sistema ni notificaciones con GELM cerrado. Las reglas completas están en la [especificación de Recordatorios](docs/02_discovery/features/FEAT-03-recordatorios/feature.md), disponible desde v1.7.0.

Para adelantar una tarea de mañana a hoy, cambia su fecha de **Compromiso** a hoy y pulsa **Revisar nuevo compromiso**. GELM muestra las previsiones pendientes que también deben adelantarse. Confirma el cambio conjunto o cancela sin modificar nada. Los recordatorios y los elementos completados o retirados no cambian.

Desde **v1.11.2**, al aplazar el compromiso, **Revisar nuevo compromiso** muestra una fecha editable por elemento pendiente. Conserva sus previsiones salvo las que superen el nuevo compromiso, que propone ajustar a esa fecha y mantiene visibles en el resumen de adelantos. Puedes cambiar las que necesites, una a una, o dejar las demás como están, también si ya estaban atrasadas. Las fechas modificadas deben ser de hoy o posteriores y no superar el compromiso. Al confirmar se guardan las fechas y sus históricos juntos; cancelar no cambia nada. No mueve recordatorios ni elementos completados o retirados, ni añade migraciones o cambios en las copias respecto a v1.11.1. Véanse las [reglas y límites](docs/02_discovery/features/FEAT-01-tareas-focus-now/feature.md#aplazamiento-con-fechas-individuales).

**Solo pendientes** filtra visualmente la lista de comprobación de una tarea o seguimiento. No modifica datos ni el contador general. Si no queda ninguno, aparece un mensaje; desactivar la casilla recupera todos. La elección se reinicia al abrir o recargar, también después de marcar un elemento o invertir el orden. Véanse sus [reglas y límites](docs/05_modules/tareas/filtrar-lista-comprobacion.md).

Desde v1.10.2, elimina un elemento de comprobación y confirma. El historial conserva el registro y añade **Volver a la tarea** para regresar a su ficha. El enlace se mantiene al recargar; si eliminas la tarea completa, vuelve a **Todas las tareas**. No restaura lo eliminado ni recupera filtros o la posición anterior. Véanse los [destinos y límites](docs/05_modules/eliminaciones.md#volver-al-contexto--v1102).

En **Tareas automáticas → Nueva programación**, indica el contenido, prioridad, etiquetas y fecha de inicio. Selecciona martes y jueves para una reserva semanal, o **Cada cierto número de meses → 3** para revisar un PI trimestral. En su ficha puedes mover solo la próxima aparición; las siguientes mantienen su calendario original. Las tareas se crean al abrir o navegar por GELM, no con la aplicación cerrada. Después de una ausencia solo se crea la última que correspondía por programación, con su fecha original, que puede estar vencida. Cada tarea empieza sin lista de comprobación; los cambios y el cierre de una no afectan a las siguientes. Véanse las [reglas y límites](docs/02_discovery/features/FEAT-05-tareas-automaticas/feature.md).

En **Seguimiento → Nuevo seguimiento** basta con un título y puedes dejar la revisión vacía. También puedes abrir una tarea y elegir **Pasar a Seguimiento**: su compromiso y prioridad anteriores quedan en el historial y se conservan notas, etiquetas, lista, recordatorios y relaciones. Mientras esté en Seguimiento no aparecerá en Focus Now por las fechas de esos elementos o recordatorios, ni por bloquear otras tareas: solo por una revisión programada. Las dependencias siguen siendo requisitos para finalizar las tareas.

**Activar como tarea** devuelve el asunto al trabajo activo, con una prioridad y un compromiso de hoy o posterior que el usuario elige. Ese compromiso debe cubrir las previsiones de los elementos pendientes; no se cambian automáticamente. Los recordatorios y demás señales vuelven a funcionar como en cualquier tarea. Registrar una revisión no finaliza el seguimiento: se conserva en su lista hasta que decidas cerrarlo.

Desde **v1.13.1**, **Notas del seguimiento → Añadir nota** sustituye los controles de revisión anteriores. Escribe una nota y, si quieres, una próxima revisión futura; dejar la fecha vacía retira la programación, sin cerrar el asunto. La fecha vigente se muestra una sola vez y las notas conservan lo acordado, de más reciente a más antigua. No se añaden notas o avisos de tarea duplicados. **Cerrar seguimiento** no exige nota y mantiene los bloqueos por elementos y requisitos pendientes. Focus Now ofrece el mismo recorrido. Las reglas de trabajo de las tareas normales no cambian. Véanse las [reglas, el recorrido y la compatibilidad](docs/05_modules/seguimiento.md).

Desde esta versión, **Detalle** de una tarea conserva compromiso, estado, prioridad y lista de comprobación; sus notas y avisos pasan a **Notas y recordatorios**. En un seguimiento conserva próxima revisión, notas y lista. Ambos separan **Requisitos**, **Personas**, **Eventos**, **Memoria** e **Historial** en pestañas, sin apilar esos apartados debajo de la lista. Memoria solo se ofrece si está activada. Se mantiene la cabecera de identificación, descripción y etiquetas. Los formularios de contexto vuelven a su pestaña al guardar; funciona también sin JavaScript y en móvil.

Desde **v1.12.0**, abre una tarea de **Finalizadas** o un seguimiento de **Cerrados** y pulsa **Reabrir tarea** o **Reabrir seguimiento**. Elige un compromiso de hoy o posterior para la tarea, o una próxima revisión opcional para el seguimiento. Desde v1.13.1 solo la tarea ofrece elegir estado; el seguimiento conserva su estado interno. Cancelar no cambia nada. La lista conserva sus marcados y retiradas; los avisos antiguos siguen sin efecto y puedes crear otros. **Historial → Historial de cierres y reaperturas** conserva cada ciclo. Si otro asunto finalizado depende de este, hay que reabrir primero el dependiente. Véanse las [reglas, los recorridos y la compatibilidad](docs/05_modules/tareas/reabrir-tareas-seguimientos.md).

Para probar Memoria, actívalo en Configuración y crea una referencia. Puedes dejar **Próxima revisión** vacía para conservarla sin generar señales. Si llega su fecha, seguirá en **Memoria por revisar** hasta que registres la revisión o la pospongas a un día futuro. Al revisarla puedes dejarla sin otra fecha o programar la siguiente; las decisiones y sus notas quedan en el historial. El detalle de la tarea permite buscar y vincular referencias existentes; desde una referencia también puedes vincular tareas.

Desde **v1.11.4**, abre una referencia de Memoria y elige **Vincular seguimientos** o **Vincular tareas** en su apartado correspondiente. Marca uno o varios asuntos y confirma. Desde un seguimiento también puedes buscar y vincular una referencia en **Referencias de Memoria**. Quitar un vínculo no elimina el asunto ni la referencia. Los seguimientos cerrados se identifican como **Cerrado**; se conserva la posibilidad anterior de relacionar asuntos cerrados. No añade migraciones ni cambia las copias respecto a v1.11.3. Véanse las [reglas y límites](docs/05_modules/memoria-vinculos.md).

Antes de probar una rama con migraciones sobre datos propios, cierra GELM y copia su directorio de datos completo. El arranque actualiza el esquema automáticamente; un ejecutable anterior no podrá abrir una base con un esquema más reciente. Para una prueba aislada, usa `--datos` con un directorio diferente.

La v1.10.0 añade la migración 022, con programaciones e historial de apariciones inicialmente vacíos; no convierte tareas existentes ni añade ejemplos personales. Crea una copia previa al actualizar desde v1.9.0. Las copias completas incluyen estos datos y restaurarlas recupera también el calendario y sus pausas.

La v1.10.1 incorpora el filtro visual sin añadir migraciones ni cambiar el formato de las copias.

La v1.10.2 añade el enlace de retorno sin migraciones ni cambios en las copias respecto a v1.10.1.

La v1.11.0 amplía Seguimiento sin migraciones ni cambios en las copias respecto a v1.10.2, conservando los asuntos y revisiones existentes.

La v1.11.1 amplía el selector de etiquetas al alta de eventos, sin migraciones ni cambios en las copias respecto a v1.11.0. Cierra GELM antes de sustituir el ejecutable y conserva una copia completa de tus datos.

La v1.11.2 permite elegir las previsiones individuales al aplazar, sin migraciones ni cambios en las copias respecto a v1.11.1. Cierra GELM y conserva una copia completa de tus datos antes de sustituir el ejecutable.

La v1.11.3 separa los vínculos de tareas y seguimientos en eventos y permite seleccionarlos en grupo, sin migraciones ni cambios en las copias respecto a v1.11.2. Conserva los vínculos existentes. Cierra GELM y haz una copia completa antes de sustituir el ejecutable.

La v1.11.4 identifica y permite asociar tareas y seguimientos por separado en Memoria. No añade migraciones ni cambia las copias respecto a v1.11.3; conserva las referencias y relaciones existentes. Cierra GELM y guarda una copia completa antes de sustituir el ejecutable.

**Actualización a v1.12.0:** incorpora la migración 023, con historial de cierres y reaperturas y conservación de avisos sin efecto. Cierra GELM y guarda una copia completa antes de sustituir el ejecutable y arrancarlo. Para una prueba aislada, utiliza `--datos RUTA_DE_PRUEBA`. El arranque crea también una copia previa a migrar. Las bases y copias antiguas compatibles se actualizan automáticamente; v1.11.4 no puede abrir una base ya migrada a 023. Para volver a esa versión, conserva y recupera la copia anterior en otro directorio.

**Actualización a v1.12.1:** completa el recorrido de los vínculos a eventos sin añadir migraciones ni cambiar las copias respecto a v1.12.0. Cierra GELM y guarda una copia completa antes de sustituir el ejecutable. Si vienes de v1.11.4 o anterior, también se aplica la migración 023 y las precauciones anteriores.

**Actualización a v1.13.0:** incorpora la migración 024 para las personas de referencia. Cierra GELM y guarda una copia completa de tus datos antes de sustituir el ejecutable y arrancarlo. El arranque guarda también una copia previa a migrar. Las relaciones nuevas empiezan vacías, sin convertir asuntos de conversación existentes. Las copias completas incluyen los vínculos; **v1.12.1 y anteriores no pueden abrir una base o copia de esquema 024**. Para volver a una versión anterior, recupera la copia previa en otro directorio. Para una prueba aislada, usa `--datos RUTA_DE_PRUEBA`.

**Actualización a v1.13.1:** cierra GELM y guarda una copia completa antes de sustituir el ejecutable. Conserva notas, revisiones, estados internos y vínculos; no añade migraciones ni cambia las copias respecto a v1.13.0 (esquema 024). Si vienes de una versión anterior, se aplican las migraciones y precauciones indicadas arriba. Para una prueba aislada, usa `--datos RUTA_DE_PRUEBA`.

**Actualización a v1.13.2:** cierra GELM y guarda una copia completa antes de sustituir el ejecutable. No añade migraciones ni cambia las copias respecto a v1.13.1 (esquema 024). Se conservan las tareas y objetivos; solo se retiran los vínculos que elijas expresamente.

**Prueba de la candidata 1.14.0-dev:** usa un almacén de prueba o una copia completa, nunca tu única base. La migración 025 incorpora los adjuntos dentro de SQLite; las copias `.gelm` los incluyen sin cambiar de formato. Los ejecutables anteriores no pueden abrir una base ya migrada. En tareas y seguimientos usa **Adjuntos**; en el alta selecciona archivos o pega una imagen en el texto o la zona de adjuntos. El pegado requiere JavaScript y compatibilidad del portapapeles del entorno; no se incrustan imágenes en el texto. Véanse sus [recorridos y límites](docs/05_modules/adjuntos-y-capturas.md).

## Copias de seguridad

En **Configuración → Gestionar copias de seguridad** puedes crear y descargar una copia completa `.gelm`, consultar cuándo se creó la última, cambiar la carpeta y restaurar otra copia. Se crea una automática al primer uso de cada día y otra antes de migrar una base existente. Se conservan las siete últimas diarias y una por semana de las cuatro últimas semanas con copias; las manuales y las previas a actualizar o restaurar no se eliminan automáticamente.

Antes de restaurar hay que elegir el archivo y confirmar la sustitución completa. GELM comprueba su integridad y compatibilidad, guarda una copia de los datos actuales y restaura en una transacción. Si algo falla, conserva los datos actuales. Las copias antiguas compatibles se actualizan en un temporal; no se admite una base de un esquema futuro. Después hay que volver a abrir los formularios de otras pestañas.

Si GELM no arranca, recupera una copia en un **directorio nuevo**, sin sobrescribir la base averiada. En Windows, desde este repositorio:

```powershell
.\venv\Scripts\python.exe -m gelm --datos "$env:LOCALAPPDATA\GELM-recuperado" --restaurar "C:\ruta\copia.gelm"
```

El ejecutable empaquetado admite los mismos argumentos. En los siguientes arranques, usa `--datos` con ese directorio para seguir trabajando con la información recuperada.

El destino puede ser una carpeta sincronizada por OneDrive u otro cliente autorizado, sin un conector de GELM. **Sincroniza solo las copias terminadas, nunca la base activa.** Las copias contienen todos tus datos y no están cifradas. Una copia en el mismo disco no protege contra su avería; conserva también copias fuera del equipo. La copia diaria no incluye automáticamente todos los cambios posteriores de ese día: crea una manual antes de una operación delicada.

Las reglas, el formato y los recorridos de recuperación están en la [especificación de copias de seguridad](docs/02_discovery/features/FEAT-02-copias-seguridad/feature.md). Esta capacidad está disponible a partir de GELM v1.6.0.

## Ejecutar las pruebas

```sh
.venv/bin/python -m pip install -r requirements-dev.lock
.venv/bin/python -m playwright install chromium
.venv/bin/python -m pytest -q
```

La suite usa directorios temporales. Las pruebas de navegador arrancan su propio servidor en un puerto local libre y repiten el recorrido con dos conjuntos de datos de `tests/fixtures/`. En un Linux sin las bibliotecas de Chromium, Playwright permite instalarlas con `.venv/bin/python -m playwright install-deps chromium`.

## Paquetes para Windows, macOS y Linux

El workflow **Pruebas y ejecutables** de GitHub Actions construye en cada sistema y comprueba que el programa empaquetado puede crear una tarea y recuperarla al reiniciar. En Windows y macOS también espera a que la ventana nativa haya cargado Focus Now; si no lo consigue, muestra el contenido recibido para diagnosticar el fallo. Puedes descargar los artefactos de una ejecución en **Actions**. En **Releases**, un tag `v*` publica los tres paquetes y sus sumas SHA-256 cuando todas las comprobaciones pasan.

- **Windows x64.** Ejecuta `GELM-windows-x64.exe` para abrir la ventana nativa, que usa el runtime Microsoft Edge WebView2. Los datos se guardan en `%LOCALAPPDATA%\GELM`.
- **macOS Apple Silicon.** Descomprime `GELM-macos-arm64.tar.gz` y abre `GELM.app`. El menú **Acerca de GELM** muestra la versión del paquete. Los datos se guardan en `~/Library/Application Support/GELM`.
- **Linux x64.** Descomprime `GELM-linux-x64.tar.gz` y ejecuta `./GELM`. El paquete se construye en Ubuntu 24.04. Los datos conservan la ruta indicada arriba.

El ejecutable abre una ventana nativa en Windows y macOS y el navegador en Linux. Crea la base SQLite del usuario al arrancar por primera vez y conserva el mismo directorio de datos de las versiones anteriores. Para actualizar, cierra GELM y haz una copia de ese directorio antes de reemplazar el ejecutable. La v1.10.0 incorpora las Tareas automáticas mediante la migración 022 sobre v1.9.0; las bases anteriores también reciben las migraciones intermedias, incluido el historial de eliminaciones de la 021. Los paquetes de uso personal se generan sin firma de distribución. Para probar con otra base, puedes arrancar con `--datos RUTA`.

Cada release se publica en GitHub con su tag y ejecutables, no solo como etiqueta local. Después de validar, solicitar la publicación e integrar los cambios mediante PR, el ejemplo para v1.13.2 es:

```sh
git tag -a v1.13.2 -m "GELM v1.13.2"
git push origin v1.13.2
```

## Licencia

El código de GELM se distribuye bajo la [licencia MIT](LICENSE).
