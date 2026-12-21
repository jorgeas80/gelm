# Personas y agenda Para hablar

**Estado:** disponible desde **v1.15.0**, entregada inicialmente como código mediante tag en Bitbucket. Contrato aprobado antes del código el 2026-12-18; recorrido validado por el usuario el 2026-12-21. Después se autorizó una [última publicación binaria excepcional en GitHub](../WORKFLOW.md#última-publicación-en-github) del mismo tag, sin cambiar estas reglas.

## Problema y alcance

La v1.14.0 mantiene asuntos de conversación sin fecha y recordatorios fechados compartidos opcionalmente. Son dos recorridos para una intención. Personas pasa a ser el catálogo; Para hablar es la agenda de los recordatorios de una persona, no otra entidad persistida.

## Reglas acordadas

1. **Personas** sustituye el nombre del área. Cada persona conserva identidad, etiquetas y adjuntos. Nombre o acrónimo manual, sin duplicar la referencia al cambiar mayúsculas; no es un directorio externo ni una evaluación automática de personas.
2. Desde su ficha se apunta **Qué quieres hablar** y **Recordarme el**, opcional. Se puede aportar una tarea o seguimiento como contexto, también cerrado. No se crea una tarea, revisión ni evento.
3. Sin fecha, el pendiente permanece en la agenda, sin señal de Focus Now. Con fecha, se ve también antes de ese día en la agenda y genera atención desde ese día inclusive. Una fecha pasada no vence trabajo ni elimina el pendiente.
4. Personas, Recordatorios y Focus Now consultan y modifican el mismo registro. Asociar persona basta para verlo en su agenda: desaparece la casilla de compartir.
5. Se atiende con nota opcional, se descarta con nota opcional o se cambia/quita la fecha. La edición permite adelantar; posponer exige una fecha futura y posterior a la vigente si existe. El historial conserva también asignar o retirar una fecha.
6. La ficha muestra pendientes e historial atendido, descartado y sin efecto. No muestra listas de tareas ni seguimientos de referencia. Los [vínculos de referencia](personas-referencia.md) siguen disponibles desde esas entidades y no crean conversaciones.
7. El vínculo contextual no gobierna la vida de un tema: cerrar o convertir la tarea no lo resuelve ni suprime su aviso. Eliminarla quita solo ese vínculo. Es distinto del destino de un aviso de tarea, que conserva sus reglas anteriores.
8. **Eliminar persona:** conserva sus recordatorios, fechas e históricos, quitándoles la persona. Si quedan pendientes sin fecha, exige antes atenderlos, descartarlos, fecharlos o reasignarlos. Los históricos ya resueltos sin fecha se conservan en Recordatorios. La comprobación y el borrado son atómicos.
9. Los formularios conservan lo escrito ante errores de validación/almacenamiento; los errores son explícitos. Ediciones y decisiones comprueban revisión, CSRF y restauración. Reenviar un alta no duplica el registro.

## Migración 026

- Reutilizar `reminders`; no mantener otro calendario, estado o lista de asuntos.
- Convertir todos los `person_followups`, incluidos resueltos: conservar texto, persona, fecha de creación, resolución, tarea contextual y etiquetas. Guardar su identificador de origen para reconocer enlaces/formularios antiguos; no confundirlo con la clave nueva del recordatorio.
- Conservar sin cambios los recordatorios previos, sus identificadores, fechas, notas, destinos, aplazamientos y etiquetas. **Todos** los que tienen persona aparecerán en su agenda, aunque antes no se compartieran: decisión expresa del usuario.
- No deduplicar por texto ni inventar fechas de aviso para los antiguos asuntos sin fecha.
- Las rutas antiguas de consulta llevan a Personas; un formulario antiguo de resolución no puede tomar una decisión sin la revisión actual.
- La actualización crea una copia consistente previa y conserva integridad referencial en una transacción. Las copias completas incluyen los datos unificados. Ejecutables anteriores no pueden abrir el esquema 026.

## Aceptación

| Caso | Resultado |
|---|---|
| Apuntar tema sin fecha, recargar y reiniciar | Un pendiente en Personas y Recordatorios; ninguno en Focus por ese tema. |
| Tema para mañana y avance hasta mañana | Visible desde el alta en la agenda; Focus solo desde mañana, incluso tras dejar pasar días. |
| Añadir, adelantar, retirar fecha y atender desde otra vista | Un solo registro; historial completo; desaparece de pendientes y queda su nota en el historial. |
| Dos pestañas o reenvío | Conflicto explícito ante revisión obsoleta; alta repetida no duplica. |
| Migrar base 025 con temas resueltos, etiquetas y avisos compartidos/no compartidos | Se preservan datos y estados; todos los avisos con persona participan, sin fusionar contenidos parecidos. |
| Cerrar, convertir o eliminar una tarea contextual | La conversación sigue pendiente; borrar la tarea solo retira contexto. Los avisos propios de tareas no cambian. |
| Eliminar persona con pendiente sin fecha | Se impide sin pérdida parcial; después de resolverlo, se conserva su histórico sin persona. |
| Móvil sin JavaScript y error de guardado | Alta, edición, decisiones y navegación funcionan; borrador recuperable y error visible. |
| Copia y restauración | Se recuperan agenda, históricos, etiquetas y adjuntos; formularios anteriores a restaurar no guardan. |

## Límites

No añade recurrencia de conversaciones, participantes de eventos, agenda automática de 1:1, sincronización externa, alarmas con GELM cerrado ni adjuntos a recordatorios. Los adjuntos de personas siguen funcionando. Sin persona, un alta o edición de recordatorio exige fecha. Un aviso destinado a una tarea o elemento también exige fecha; no confundirlo con una tarea meramente contextual.

Diseño y trazabilidad: [HU-20](../03_delivery/hu/HU-20-personas-agenda-unificada/hu.md). Reglas compartidas: [Recordatorios](recordatorios.md).
