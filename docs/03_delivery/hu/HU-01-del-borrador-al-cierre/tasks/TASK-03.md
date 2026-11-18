# TASK-03 · Proyectar las razones de atención al día local

**Estado:** implementada. **Depende de:** 02. **Estimación:** 3 h. **Cobertura:** RF-02, RF-04 · CA-03, CA-04.

**Archivos previstos:** `gelm/focus.py`, `gelm/web.py`, `gelm/templates/focus.html`, `gelm/static/focus.js`, `gelm/static/app.css`, `tests/test_focus.py`.

**Contrato.** GET / lee en una instantánea las Tareas abiertas y los elementos pendientes. project_focus(tasks, today) devuelve paneles y razones con los ID de sus entidades.

- [x] Preparar una prueba del comportamiento: Con más de cuatro candidatas se ven todas. Una Tarea con dos elementos para hoy y vencimiento hoy reúne tres razones. La víspera, hoy y mañana producen resultados distintos con los mismos datos; probar medianoche local distinta de UTC. Una Tarea abierta sin señales sigue accesible desde Todas las tareas.
- [x] Ejecutar `python -m pytest tests/test_focus.py -q` y comprobar qué parte del comportamiento falta.
- [x] Agrupar por ID antes de ordenar por prioridad, vencimiento, creación e ID. Incluir una razón por compromiso exigible y otra por cada elemento exigible. Refrescar la página al cambiar de día local y revalidarla al recuperar el foco, también tras suspensión.
- [x] Repetir la comprobación hasta obtener todas las pruebas de la ficha en verde. Ejecutar las verificaciones de las fichas anteriores si se modifica una ruta compartida.
- [x] Registrar la evidencia y el commit de TASK-03 en la rama de HU-01.

**Evidencia.** Diez pruebas acumuladas superadas. Seis tareas, dieciocho razones, medianoche local y acceso a tareas futuras.
