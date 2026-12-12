# UC-01 · Confirmar una Tarea y sus previsiones

**Actor:** usuario de GELM. **Situación:** El usuario quiere descargar un compromiso de su memoria y comprobar que cabe en plazo.

| Flujo | Comportamiento observable |
|---|---|
| P | Prepara un borrador con título, vencimiento y elementos con sus previsiones. Revisa el conjunto y confirma. La Tarea comienza Pendiente, con prioridad Media por defecto. Cada elemento conserva su fecha de incorporación y quedan fijos su título y descripción. Las previsiones pueden adelantarse posteriormente mediante la renegociación conjunta de UC-05. |
| A1 | Puede corregir el borrador antes de confirmar, elegir otra prioridad o confirmar una lista vacía. |
| A2 · v1.8.0 | Selecciona varias etiquetas existentes o prepara nuevas desde el borrador. Se conservan al revisar, volver a editar o corregir errores. Solo se crean al confirmar junto con la Tarea, sin altas parciales. El alta directa de una Tarea en Seguimiento usa el mismo selector. |
| E1 | Una previsión posterior al compromiso impide confirmar. GELM identifica el elemento y permite corregir el borrador. La igualdad de fechas es válida. |
| E2 | Al confirmar vínculos entre elementos, un ciclo o una previsión del requisito posterior a la del dependiente impiden confirmar. |

La asignación de flujos a entregas figura en el [catálogo de Tareas](README.md).

La ampliación de etiquetado se detalla en [FEAT-04 · Etiquetado ágil](../../../02_discovery/features/FEAT-04-etiquetas-agiles/feature.md).
