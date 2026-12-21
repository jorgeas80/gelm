# FEAT-01 · Tareas y Focus Now

**Referencia funcional de Tareas y sus señales de Focus Now.** Nació del primer slice y mantiene sus ampliaciones; las fuentes de otros módulos se identifican en [el índice del corpus](../../../README.md).

El [catálogo del módulo Tareas](../../../05_modules/tareas/casos-de-uso/README.md) enlaza los casos de uso y sus ampliaciones, distinguiendo lo entregado de las candidatas.

El usuario registra un compromiso, conserva el contexto del trabajo y puede volver a GELM días después para saber qué requiere atención, por qué y dónde puede actuar. Focus Now se deriva de las Tareas, sus elementos de comprobación, sus vínculos, sus recordatorios y la fecha local del usuario.

**Navegación desde v1.13.1:** **Detalle** de una tarea conserva compromiso, estado, prioridad y lista de comprobación. Requisitos, personas, eventos, Memoria, notas y recordatorios se consultan en sus pestañas, junto a Historial. No cambia las señales de Focus ni las reglas del dominio. Véanse las [reglas y límites de las pestañas](../../../05_modules/seguimiento.md#pestañas-de-tareas-y-seguimientos).

## 1. Tarea y compromiso

Una Tarea personal tiene título, descripción opcional, prioridad, estado y fecha de vencimiento. Puede existir con la lista de comprobación vacía y sin Objetivo.

| Concepto | Comportamiento |
|---|---|
| Estado de trabajo | Una Tarea se crea **Pendiente**. El usuario decide todos los cambios entre **Pendiente**, **En proceso** y **En espera**. En espera indica que ha pausado el trabajo. Puede registrar información y actuar sobre la Tarea en cualquiera de los tres estados. |
| Prioridad | El usuario elige **Urgente**, **Importante**, **Media** o **Baja**. El valor inicial es **Media**. El vencimiento y los bloqueos pueden explicar la atención sin alterar la prioridad elegida. |
| Título y descripción | En una Tarea abierta se pueden editar sin recrearla ni modificar sus fechas, elementos o relaciones. El título es obligatorio y la descripción opcional. Se conservan los textos anterior y nuevo y el momento del cambio. Una edición obsoleta no sobrescribe otra posterior. |
| Vencimiento | El compromiso incluye todo el día indicado. Una Tarea abierta que vence el 24 *vence hoy* durante el 24 y está *vencida* desde el inicio del 25. Esto también se aplica si todos sus elementos están completos o la lista está vacía. |
| Cierre | El usuario confirma que ha conseguido el resultado. GELM comprueba los requisitos, registra la fecha real de finalización y pasa la Tarea a **Finalizada**. Una Tarea fuera de plazo se puede finalizar y conserva tanto el compromiso como la fecha real. |

La espera, el incumplimiento de una fecha y el bloqueo del cierre tienen consecuencias independientes. Por ejemplo, una Tarea puede estar **En proceso**, vencer hoy y depender de C. Completar C libera ese requisito. La Tarea sigue en proceso y sigue venciendo hoy.

## 2. Borrador y lista de comprobación

En borrador se pueden preparar, corregir y descartar elementos y vínculos. Se puede introducir primero la lista o el vencimiento de la Tarea. Antes de confirmar, el usuario puede revisar conjuntamente las previsiones, los requisitos y el compromiso.

| Acción | Criterio de aceptación |
|---|---|
| Confirmar el borrador | Cada previsión debe ser igual o anterior al vencimiento de la Tarea. Si un elemento depende de otro, la previsión del requisito debe ser igual o anterior a la del dependiente. GELM identifica cualquier conflicto e impide confirmar hasta corregirlo. Dos elementos dependientes se pueden completar en orden el mismo día. |
| Confirmar un elemento | Quedan fijos el título y la descripción. La previsión solo cambia mediante la renegociación conjunta del compromiso descrita abajo. GELM registra automáticamente cuándo se incorporó. Si el trabajo descrito deja de corresponder al necesario, se puede retirar y añadir el elemento correcto. |
| Añadir trabajo a una Tarea abierta | Se conserva el momento de incorporación y se confirma la previsión. Mientras la Tarea esté en plazo, también durante el propio día de vencimiento, se impide una previsión posterior al compromiso. **Si la Tarea ya está vencida**, se permite reconocer trabajo nuevo con una previsión posterior. |
| Marcar un elemento | Si quedan requisitos pendientes, GELM los identifica e impide completarlo. En otro caso, registra la fecha real automáticamente. Cuando se marca el último elemento requerido, ofrece finalizar la Tarea. Si el usuario declina, la Tarea queda abierta. |
| Desmarcar un elemento | Con la Tarea abierta se puede corregir el marcado, siempre que no deje un dependiente completado con un requisito pendiente. En ese caso hay que desmarcar primero el dependiente. El elemento vuelve a pendiente, deja de tener una finalización real vigente y recupera las señales aplicables. Se conservan ambos actos en el histórico. |
| Retirar un elemento confirmado | El usuario indica por qué deja de ser necesario. Se conservan el elemento, su previsión, el motivo y la fecha de retirada, sin atribuirle una finalización. Se liberan sus bloqueos. El período durante el que estuvo pendiente o fuera de previsión sigue siendo reconstruible. |
| Ordenar | Por fecha prevista, ascendente por defecto o descendente a elección del usuario. Se conserva el orden de incorporación en los empates. |

Para finalizar la Tarea deben estar completados o retirados todos sus elementos y resueltos todos sus requisitos externos. GELM identifica lo que falta si se intenta cerrar antes. Una lista vacía permite el cierre manual sujeto a esos mismos requisitos externos.

## 3. Renegociar una fecha de compromiso

El usuario puede adelantar o aplazar el vencimiento de una Tarea abierta. La nueva fecha debe ser **hoy o posterior**. Antes de confirmar, GELM muestra el compromiso anterior, el propuesto y los elementos pendientes cuyas previsiones lo superan, proponiendo adelantar esas previsiones al nuevo vencimiento. Desde v1.11.2, al aplazar también permite elegir las previsiones individuales descritas abajo. Cancelar conserva todas las fechas.

La confirmación aplica el compromiso y las previsiones afectadas en una sola operación. No modifica elementos completados o retirados ni recordatorios. Las previsiones iguales o anteriores al nuevo vencimiento se conservan salvo que el usuario las cambie expresamente al aplazar. Si el compromiso o los elementos pendientes cambiaron desde la revisión, GELM pide revisar de nuevo en lugar de aplicar una propuesta obsoleta.

GELM registra el vencimiento anterior, el nuevo y el momento del cambio, y conserva las fechas anterior y nueva de cada previsión modificada. Focus Now aplica las fechas vigentes desde ese momento. Se puede reconstruir si la Tarea o un elemento estuvieron fuera de plazo antes de renegociarse.

### Aplazamiento con fechas individuales

**Estado:** disponible desde v1.11.2. Amplía el recorrido de renegociación anterior de v1.11.1.

Al proponer un compromiso posterior al actual, **Revisar nuevo compromiso** muestra todos los elementos pendientes con su previsión actual y una fecha editable por elemento. No desplaza la lista automáticamente ni exige modificarla: conserva las fechas iniciales, salvo las que superen el compromiso propuesto, que propone ajustar a ese compromiso y muestra también en el resumen de adelantos. Puedes cambiar una, varias o todas, de forma independiente.

Una previsión modificada debe ser una fecha válida de hoy o posterior y no superar el nuevo compromiso. Una previsión atrasada puede mantenerse sin alteración. Completados, retirados y recordatorios no se desplazan. Tampoco se cambian vínculos ni sus reglas de bloqueo; las discrepancias entre fechas de elementos vinculados continúan siendo avisos, no reajustes automáticos.

El compromiso, las previsiones elegidas y todos sus históricos se guardan en una única transacción. Solo se registra historial para fechas que realmente cambian. Cancelar no escribe nada; los errores de fecha o almacenamiento conservan las fechas propuestas y permiten corregir o reintentar. Una revisión obsoleta se rechaza sin sobrescribir cambios ajenos, y repetir una confirmación aplicada no duplica el historial ni aplica una selección diferente sobre ella.

La edición individual solo está disponible al aplazar desde la revisión del compromiso, no como editor independiente de la lista ni en Seguimiento. Al adelantar se mantiene el recorrido anterior de ajuste conjunto al compromiso; dejar el compromiso igual no habilita cambios de previsión. No cambia el esquema ni el formato de las copias respecto a v1.11.1.

## 4. Recordatorios manuales, notas e histórico

Se pueden [reabrir tareas finalizadas y seguimientos cerrados](../../../05_modules/tareas/reabrir-tareas-seguimientos.md) con un compromiso o revisión opcional, conservando cada cierre. Solo las tareas eligen estado; Seguimiento conserva el interno. No se desmarcan elementos ni se reactivan avisos anteriores; el bloqueo de dependientes finalizados impide dejar requisitos pendientes bajo un trabajo cerrado. Se implementó con la migración 023 y el tag v1.12.0; los ejecutables se publicaron en v1.12.1.

Un recordatorio expresa qué quiere recordar el usuario y en qué fecha. Puede referirse a toda la Tarea o a un elemento concreto. Pueden coexistir varios recordatorios pendientes sobre el mismo destino.

- **Pendiente.** Desde la fecha elegida, inclusive, un recordatorio aparece cada día hasta que el usuario lo atiende, lo pospone o pierde su finalidad. Al regresar tras varios días de ausencia, el usuario ve los pendientes con sus fechas.
- **Atender o posponer.** Atender registra que el usuario se ocupó de ese aviso. Posponer cambia cuándo volverá a reclamar atención. Ambas acciones afectan únicamente al recordatorio elegido.
- **Sin efecto por finalización o retirada.** Completar o retirar un elemento deja sin efecto sus recordatorios pendientes. Desmarcarlo recupera los que perdieron su efecto por ese marcado. Los ya atendidos siguen atendidos. Al finalizar la Tarea dejan de reclamar atención todos sus recordatorios pendientes.

El usuario puede registrar una **nota fechada** en cualquier momento y también al atender un recordatorio. En este último caso puede reconocer a qué aviso corresponde. Escribir la nota es voluntario. Atender una llamada sobre un elemento atrasado resuelve el recordatorio de llamar; la señal de previsión incumplida sigue activa mientras el elemento siga pendiente.

El seguimiento de la Tarea puede reconstruirse a partir de las notas y los hechos registrados por GELM. El paso de los días genera señales de atención sin crear observaciones en nombre del usuario. Un intento de cambio rechazado debe explicar qué impide continuar. Los cambios efectivos, incluidos marcados y correcciones, retiradas, vínculos y renegociaciones, se pueden consultar después.

## 5. Dependencias

«B bloquea A» y «A depende de B» son dos lecturas del mismo vínculo dirigido. Se admiten entre Tareas o entre elementos de una misma lista. Un bloqueo activo permite avanzar sobre el dependiente e impide finalizarlo. Se rechazan los ciclos.

| Situación | Resultado esperado |
|---|---|
| Se descubre que B bloquea A y B vence después de A | Se permite registrar el vínculo. GELM explica la discrepancia y conserva ambos compromisos. B puede completarse antes de su vencimiento. |
| Se descubre un vínculo entre elementos ya confirmados con previsiones incompatibles | Se permite registrar el vínculo con aviso. Se conserva cuándo se descubrió y cuáles eran las previsiones. Esta regla se aplica después de la confirmación; las inconsistencias conocidas en borrador impiden confirmarlo. |
| El dependiente ya está completado y el requisito sigue pendiente | GELM impide crear ese bloqueo activo. Si se trataba de un marcado erróneo de un elemento y la Tarea sigue abierta, se puede corregir primero. |
| Deja de existir una dependencia entre trabajos que siguen siendo necesarios | Se puede retirar solo el vínculo, indicando el motivo. Se conservan origen, destino, fecha de creación, fecha de retirada y motivo. Se recalculan los bloqueos y las señales. |
| Hay varios requisitos | Completar un requisito libera solo ese bloqueo. Retirar un elemento libera los bloqueos que ejercía desde la retirada. El último desbloqueo permite finalizar el dependiente cuando el usuario decida hacerlo. |

### Cadenas, ramas y acción posible

Desde una Tarea bloqueada se debe poder llegar a todos los orígenes pendientes, sin límite funcional de profundidad. Si dos ramas comparten un origen, este aparece una sola vez y se pueden consultar los caminos afectados. Al resolver un requisito, GELM permite reconocer el siguiente punto en el que ya se puede actuar.

Por ejemplo, B bloquea A, C bloquea B y, dentro de B, *emitir el certificado* bloquea *instalarlo*. Desde A se puede localizar tanto C como el trabajo que aún puede adelantarse en B. Completar la lista de B deja pendiente el requisito externo C. Completar C libera ese requisito, pero no marca los elementos internos.

## 6. Focus Now, agrupaciones y navegación

**GELM abre en Focus Now agrupado por prioridad.** Muestra todas las Tareas abiertas con señales activas, una sola vez cada una y con sus razones agrupadas. Cambiar de agrupación conserva las candidatas y sus motivos. Al volver a abrir GELM se recupera el contexto y se evalúan las señales para la fecha local actual.

Las razones para mostrar una Tarea incluyen vencer hoy o estar vencida, tener un elemento previsto para hoy o retrasado, tener un recordatorio exigible o bloquear activamente otra Tarea. **En espera** describe el estado de trabajo y se muestra como contexto cuando existe una señal activa. Al desaparecer una razón, la Tarea sigue visible mientras conserve otra. No hay un límite de selección ni una acción genérica para ocultar riesgos vigentes.

**Una dependencia exclusivamente interna no activa Focus Now por sí sola.** Una lista con diez pasos futuros puede permanecer fuera de la vista. Cuando la Tarea aparece por una señal, GELM permite identificar qué elementos pendientes bloquean a otros y están libres de requisitos. En cambio, una Tarea que bloquea a otra sí permanece visible mientras el bloqueo esté activo, incluso si su vencimiento queda lejos.

| Agrupar por | Paneles | Dentro del panel |
|---|---|---|
| **Prioridad** (inicial) | Urgente, Importante, Media y Baja | Primero el vencimiento más temprano. |
| **Vencimiento** | Vencidas, Vencen hoy, Resto de esta semana y Más adelante | Primero la fecha más temprana; a igualdad de fecha, la prioridad más alta. La semana natural va de lunes a domingo. |
| **Estado** | Pendiente, En proceso y En espera | Primero la prioridad más alta; a igualdad de prioridad, el vencimiento más temprano. |

Los paneles de vencimiento usan el compromiso vigente de la Tarea. *Resto de esta semana* comprende desde mañana hasta el domingo incluido; *Más adelante* empieza el lunes siguiente. Un recordatorio para hoy sobre una Tarea que vence el mes próximo es visible en *Más adelante*, con el motivo «Recordatorio para hoy».

Una Tarea urgente que vence hoy debe destacar frente a otra vencida de menor prioridad. A igual prioridad, el compromiso que vence hoy tiene precedencia sobre el retraso de un elemento de una Tarea cuyo compromiso es posterior. La agrupación elegida explicita la lectura: en *Resto de esta semana*, una Tarea media con vencimiento el martes precede a una urgente con vencimiento el viernes. Se puede destacar la magnitud de un retraso mostrando, por ejemplo, «Certificado pendiente desde hace 30 días · La Tarea vence en 3 días».

Un origen de bloqueo debe destacar en relación con el compromiso al que afecta, conservando su propia prioridad y ubicación. Si Z es de prioridad Baja y vence en tres meses, pero bloquea indirectamente a una Tarea Urgente que vence hoy, Z aparece en *Baja* con ese motivo visible. Desde la Tarea urgente se puede llegar a Z aunque las separen diez vínculos.

**Todas las tareas** es el acceso secundario para localizar una Tarea abierta sin señales o consultar las **Finalizadas**, con su histórico. Finalizar una Tarea la retira de Focus Now y conserva el acceso desde la consulta histórica, incluidos los vínculos con otras Tareas.

## 7. Recorrido de aceptación: dejar operativo el entorno de staging

El 17 de noviembre se confirma la Tarea con vencimiento el 24. La VPN está prevista para el 19 y el certificado para el 23. Hay un recordatorio sobre la VPN para el 18 y dos sobre el certificado, para el 20 y el 22. La Tarea externa C bloquea el cierre de staging.

| Día | Acción y resultado observable |
|---|---|
| **18** | La VPN ya funciona al probarla. Al marcar el elemento, queda completado el 18. Su aviso pierde efecto por finalización y no figura como llamada atendida. |
| **21** | Tras dos días de ausencia, el usuario encuentra el recordatorio del 20. Lo atiende, añade «La emisión del certificado está bloqueada» y pone la Tarea en espera. El recordatorio del 22 sigue programado. |
| **22–23** | El segundo aviso aparece el 22. Si se atiende el 23, desaparece ese aviso. El certificado sigue previsto para hoy y la Tarea sigue en espera como contexto. |
| **24** | Una sola entrada muestra «Certificado pendiente desde el 23» y «La Tarea vence hoy». El usuario puede identificar a C. Si intenta finalizar la Tarea, GELM señala los requisitos pendientes. |
| **25** | Comienza el día y el compromiso está incumplido. El usuario descubre que debe validar HTTPS el 28. Se permite añadir el elemento porque la Tarea está vencida. Queda registrada la incorporación el 25. |
| **26** | Renegociar al 27 propone adelantar HTTPS del 28 al 27 y requiere confirmación conjunta. El usuario cancela y elige el 28, que no requiere cambiar previsiones. Al confirmar, queda registrado el cambio del 24 al 28. Desaparece la señal de Tarea vencida. El certificado pendiente y el requisito C mantienen sus efectos respectivos. |
| **28** | El usuario completa los elementos. Si C sigue pendiente, GELM explica por qué aún no se puede cerrar. Una vez completada C, confirma el cierre. Staging sale de Focus Now y puede recuperarse en *Todas las tareas* con sus fechas e histórico. |

## 8. Relación con Discovery y límites

Este acuerdo concreta para Tareas la [feature Focus Now](../focus-now.md) y la cuestión de selección y orden [OQ-ATTENTION-001](../../cuestiones-abiertas.md). Conserva los principios de señales independientes y explicables de las [reglas de negocio](../../reglas-validadas.md). Shaping incorpora dependencias formales y distingue tres necesidades que Discovery trataba mediante Seguimientos: recordar una intervención, detectar condiciones temporales y anotar contexto.

El Seguimiento contextual genérico de Discovery no está implementado. El [Seguimiento de trabajo](../../../05_modules/seguimiento.md), las revisiones de objetivos y los [recordatorios](../../../05_modules/recordatorios.md) tienen contratos propios; la candidata [Personas](../../../05_modules/personas.md) no utiliza revisiones de tarea para representar conversaciones. Métricas agregadas, umbrales de color y evaluación automática de riesgo no están implementados. Hitos está suspendido, no comprometido para el siguiente slice.

Las capturas y la [exportación de Figma Make](../../prototypes/figma-make/README.md) son referencias históricas, no la autoridad sobre el producto actual. La arquitectura ya elegida y sus decisiones duraderas están en [DECISIONS](../../../07_architecture_principles/DECISIONS.md).
