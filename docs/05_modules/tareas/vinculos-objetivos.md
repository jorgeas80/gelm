# Tareas vinculadas a objetivos

**Estado:** vincular tareas y consultar la relación desde ambas fichas ya está disponible. **Quitar vínculo** está implementado en la candidata **1.13.2-dev**, pendiente de validación del usuario, integración y publicación.

## Recorrido

1. Abre el objetivo y ve a **Tareas vinculadas**.
2. Para asociar una tarea existente, abre **Vincular tarea**, elige una y pulsa **Guardar vínculo**.
3. Si la asociación era incorrecta, pulsa **Quitar vínculo** junto a la tarea. Regresas al mismo apartado y la tarea queda disponible para asociarla a ese u otro objetivo.
4. Abre la tarea para comprobar su objetivo actual. Después de desvincularla deja de mostrar el objetivo anterior.

## Reglas y límites

- Se retira únicamente la relación seleccionada. No elimina ni modifica la tarea, sus fechas, elementos, notas, estado o historial, ni el objetivo, sus métricas o revisiones.
- Una tarea solo puede pertenecer a un objetivo. Para cambiarlo, retira primero el vínculo anterior. La operación también sirve para tareas finalizadas y asuntos convertidos en seguimientos, como la vinculación existente.
- Reenviar una retirada no causa un error ni elimina una asociación posterior con otro objetivo: la operación comprueba ambos identificadores.
- Si no existe la tarea o el objetivo, se muestra un error. Un fallo de almacenamiento conserva la relación y se notifica; no hay una retirada parcial.
- Es una acción explícita desde la ficha del objetivo, sin confirmación adicional, igual que los vínculos a eventos o personas. No hay deshacer ni historial específico de cambios de objetivo; se puede volver a vincular.
- Funciona sin JavaScript y en móvil. No añade selección de objetivo durante el alta, ni cambios en el resto de las pestañas de tareas.

## Compatibilidad

Se reutiliza `goal_tasks`. No hay migraciones ni cambios en copias respecto a v1.13.1: esquema 024. Las copias completas conservan las relaciones que existan al realizarlas. Cierra GELM y guarda una copia completa antes de actualizar o probar una candidata sobre tus datos; para aislarla usa `--datos RUTA_DE_PRUEBA`.
