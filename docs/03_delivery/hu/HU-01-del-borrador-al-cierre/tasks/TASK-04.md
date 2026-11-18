# TASK-04 · Completar un elemento y confirmar el cierre

**Estado:** implementada. **Depende de:** 02, 03. **Estimación:** 3 h. **Cobertura:** RF-02, RF-03, RF-04 · CA-04, CA-05, CA-06.

**Archivos previstos:** `gelm/tasks.py`, `gelm/web.py`, `gelm/templates/task.html`, `gelm/templates/tasks.html`, `tests/test_completion.py`.

**Contrato.** POST /tareas/<id>/elementos/<eid>/completar y POST /tareas/<id>/finalizar son acciones independientes; cada escritura correcta redirige a una lectura.

- [x] Preparar una prueba del comportamiento: Cerrar con pendientes devuelve 409; un elemento ajeno devuelve 404. Tras marcar desaparece solo la razón atendida. Declinar y cerrar después guarda dos fechas distintas. Cubrir cierre manual vacío y tardío y recuperación de una finalizada fuera de Focus Now.
- [x] Ejecutar `python -m pytest tests/test_completion.py -q` y comprobar qué parte del comportamiento falta.
- [x] Validar pertenencia, releer requisitos con bloqueo de escritura y registrar el día real solo en la primera transición. Presentar el cierre al completar el último elemento. Si se declina, conservar el marcado y volver al detalle. Identificar cada elemento pendiente al rechazar el cierre.
- [x] Repetir la comprobación hasta obtener todas las pruebas de la ficha en verde. Ejecutar las verificaciones de las fichas anteriores si se modifica una ruta compartida.
- [x] Registrar la evidencia y el commit de TASK-04 en la rama de HU-01.

**Evidencia.** Doce pruebas acumuladas superadas. Cierre aplazado, elemento ajeno, cierre tardío y cierre con lista vacía verificados.
