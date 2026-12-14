# UC-08 · Programar tareas automáticas

**Estado:** implementado en rama, pendiente de release. Fuente: [FEAT-05](../../../02_discovery/features/FEAT-05-tareas-automaticas/feature.md). No amplía la recurrencia de Recordatorios ni depende de completar una Tarea.

## P · Recorrido principal

1. El usuario abre **Tareas automáticas → Nueva programación**.
2. Introduce título, descripción opcional, prioridad, etiquetas y fecha de inicio de hoy o posterior. Elige días semanales o un intervalo de meses.
3. GELM valida y guarda la programación y sus etiquetas conjuntamente. Muestra próxima aparición y contenido.
4. Al usar GELM en una fecha debida, crea una Tarea Pendiente con ese compromiso, sin lista ni vínculos. Registra la aparición y avanza el calendario en la misma transacción.
5. El usuario trabaja sobre esa Tarea mediante los recorridos ordinarios. Su ficha enlaza la programación de origen.
6. La siguiente fecha crea otra Tarea independiente, aunque la anterior siga abierta.

## A · Alternativas

- **A1 · Ausencia.** Si hay varias fechas omitidas, se crea solo la última debida por programación, con su compromiso original. No se borran las tareas que ya existían.
- **A2 · Ajustar próxima fecha.** Desde la ficha se elige hoy o después y antes de la siguiente aparición nominal. Solo cambia esa aparición; el calendario posterior conserva sus fechas.
- **A3 · Tarea ya creada.** Se usa [UC-05](UC-05-renegociar-compromiso.md) para cambiar su compromiso, sin desplazar la programación.
- **A4 · Editar.** Cambiar contenido afecta solo al futuro y conserva la próxima fecha. Cambiar calendario recalcula el futuro desde hoy, sin recuperar el pasado, y retira el ajuste puntual.
- **A5 · Pausar/reanudar.** La pausa no afecta al trabajo ya creado. Reanudar omite los días previos a hoy y continúa el calendario, sin acumular lo omitido.
- **A6 · Eliminar tarea.** Se conserva la marca de la aparición como eliminada y no se recrea. Para detener futuras tareas se pausa la programación.
- **A7 · Reinicio/restauración.** Las programaciones persisten y pertenecen a la copia completa. La siguiente visita normal comprueba las fechas debidas con la regla de ausencia.

## E · Excepciones

- **E1 · Datos inválidos.** Se rechazan inicio pasado al crear, ausencia de días semanales, intervalo fuera de 1–120 y ajustes de próxima fecha que se solapen con la siguiente. No hay guardado parcial.
- **E2 · Formulario obsoleto.** Si la revisión ha cambiado, GELM pide volver a abrir la ficha, sin sobrescribir el cambio ajeno.
- **E3 · Error de almacenamiento.** Se revierte la operación. Durante la generación aparece un aviso para reintentar; el alta conserva el borrador si falla.
- **E4 · Uso simultáneo.** Dos páginas no crean dos tareas para la misma aparición.
- **E5 · Vista previa o aplicación cerrada.** No se genera trabajo. La próxima visita normal vuelve a evaluar el calendario real.

Las reglas de anclaje mensual, ajuste y ausencia, el esquema y los límites completos están en FEAT-05.
