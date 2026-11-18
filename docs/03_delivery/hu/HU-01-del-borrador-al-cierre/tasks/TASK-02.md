# TASK-02 · Preparar, revisar y confirmar una Tarea

**Estado:** implementada. **Depende de:** 01. **Estimación:** 4 h. **Cobertura:** RF-01, RF-04 · CA-01, CA-02.

**Archivos previstos:** `gelm/migrations/001_tasks.sql`, `gelm/tasks.py`, `gelm/web.py`, `gelm/templates/draft.html`, `gelm/templates/review.html`, `gelm/templates/task.html`, `gelm/templates/tasks.html`, `gelm/templates/base.html`, `gelm/static/draft.js`, `gelm/__init__.py`, `tests/test_creation.py`.

**Contrato.** GET /tareas/nueva → POST /tareas/revisar → POST /tareas → 303 al detalle. GET /tareas y GET /tareas/<id> recuperan por ID. Conservar campos y clave de confirmación al volver al borrador.

- [x] Preparar una prueba del comportamiento: Aceptar lista vacía, prioridad Media u otra elegida e igualdad de fechas. Rechazar título vacío, fecha inválida o una fila posterior al compromiso. Corregirla y recuperar una única Tarea Pendiente con previsiones fijas.
- [x] Ejecutar `python -m pytest tests/test_creation.py -q` y comprobar qué parte del comportamiento falta.
- [x] Introducir cabecera y elementos con posición, previsión, fecha de alta y finalización opcional. Validar todas las filas antes del alta; responder 422 con el borrador corregible. Usar una transacción, SQL parametrizado y clave de confirmación única. Escapar títulos al renderizar. Enlazar la creación y Todas las tareas desde el inicio.
- [x] Repetir la comprobación hasta obtener todas las pruebas de la ficha en verde. Ejecutar las verificaciones de las fichas anteriores si se modifica una ruta compartida.
- [x] Registrar la evidencia y el commit de TASK-02 en la rama de HU-01.

**Evidencia.** Ocho pruebas acumuladas superadas. Alta, revisión, corrección, persistencia por ID y validación de todas las filas.
