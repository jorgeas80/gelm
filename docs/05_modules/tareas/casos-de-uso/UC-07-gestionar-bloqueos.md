# UC-07 · Registrar, seguir y retirar dependencias

**Actor:** usuario de GELM. **Situación:** El usuario descubre un requisito para dar un trabajo por terminado.

| Flujo | Comportamiento observable |
|---|---|
| P | Vincula dos Tareas o dos elementos de la misma lista. El requisito impide finalizar al dependiente y permite avanzar en él. Al completarlo se libera ese vínculo. |
| A1 | Descubre la dependencia tras la confirmación y las fechas son incompatibles. Se registra el vínculo con aviso y se mantienen las fechas originales. |
| A2 | Sigue varias ramas de cualquier profundidad hasta sus orígenes. Puede identificar trabajo interno viable aunque quede un bloqueo externo. Resolver una rama conserva las demás. |
| A3 | Retira solo el vínculo con motivo. Se conserva cuándo se creó y retiró, quién bloqueaba a quién y por qué dejó de ser requisito. |
| E1 | Se impiden ciclos y vínculos activos que dejarían un dependiente completado con un requisito pendiente. |

La asignación de flujos a entregas figura en el [catálogo de Tareas](README.md).
