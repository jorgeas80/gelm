# TASK-06 · Demostrar el recorrido completo tras reiniciar GELM

**Estado:** implementada. **Depende de:** 01, 02, 03, 04, 05. **Estimación:** 3 h. **Cobertura:** RF-01, RF-02, RF-03, RF-04 · CA-01, CA-02, CA-03, CA-04, CA-05, CA-06.

**Archivos previstos:** `tests/e2e/test_task_lifecycle.py`, `tests/e2e/conftest.py`, `tests/fixtures/task_scenarios.json`, `README.md`.

**Contrato.** El servidor de prueba arranca como proceso con archivo temporal y reloj controlado; Playwright opera los formularios desde el navegador. Un segundo proceso reabre exactamente el mismo archivo.

- [x] Preparar una prueba del comportamiento: Tras el reinicio se recuperan todos los registros confirmados y cero tarjetas finalizadas en Focus Now. Ejecutar la suite dos veces con datos temporales, comprobar el almacén de control intacto y un arranque limpio. Recoger resultados por CA para la revisión de la historia.
- [x] Ejecutar `python -m pytest tests/e2e/test_task_lifecycle.py -q` y comprobar qué parte del comportamiento falta.
- [x] Parametrizar el recorrido con dos fixtures explícitas distintas, una ajena a staging. Comprobar cambio de día con la página visible y al regresar a la ventana, alta inválida y corrección, declinar y confirmar cierre. Reiniciar y comparar ID, previsiones y días reales en Todas las tareas. Documentar los comandos reproducibles.
- [x] Repetir la comprobación hasta obtener todas las pruebas de la ficha en verde. Ejecutar las verificaciones de las fichas anteriores si se modifica una ruta compartida.
- [x] Registrar la evidencia y el commit de TASK-06 en la rama de HU-01.

**Evidencia.** Dos ejecuciones completas de pytest con 20 pruebas superadas en cada una. Chromium verificó ambos escenarios, el reinicio y la medianoche durante la carga.
