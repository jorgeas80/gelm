# HU-01 · Plan de implementación

**Objetivo.** Crear y recuperar una Tarea real en el navegador local, ver sus señales de fecha y comprobar que el cierre persiste tras reiniciar. El [diseño aprobado](../plans/TECHNICAL_DOC.md) fija Python 3.12, Flask/Jinja, Waitress, SQLite, pytest y Playwright. El [PRD](../specs/PRD.md) define los criterios de aceptación.

| Orden | Entrega | Depende de | Estimación de trabajo |
|---|---|---|---|
| [TASK-01](TASK-01.md) | Abrir GELM con un almacén local vacío | — | 3 h |
| [TASK-02](TASK-02.md) | Preparar, revisar y confirmar una Tarea | 01 | 4 h |
| [TASK-03](TASK-03.md) | Proyectar las razones de atención al día local | 02 | 3 h |
| [TASK-04](TASK-04.md) | Completar un elemento y confirmar el cierre | 02, 03 | 3 h |
| [TASK-05](TASK-05.md) | [Adversarial] Verificar integridad y aislamiento de las operaciones | 02, 03, 04 | 3 h |
| [TASK-06](TASK-06.md) | Demostrar el recorrido completo tras reiniciar GELM | 01, 02, 03, 04, 05 | 3 h |

**Primer resultado visible:** tras TASK-02 se podrá introducir una Tarea propia, confirmar el borrador y recuperar su detalle. TASK-03 la hará aparecer en Focus Now cuando corresponda. TASK-04 completará el recorrido funcional y TASK-05 y TASK-06 aportarán la evidencia de integridad y reinicio.

## Ejecución y revisión

Cada ficha comienza pendiente. Preparar su brief antes de implementarla, comprobar el comportamiento desde las vías de entrada normales y registrar un commit por tarea en la rama de HU-01. Los archivos de las fichas son rutas previstas desde la raíz. Los comandos de prueba se ejecutarán en el entorno virtual del proyecto. Ninguna prueba utiliza el directorio de datos personal.

La revisión deberá vincular cada CA con el resultado ejecutado de su prueba, incluyendo el reinicio de un proceso real. Comprobar especialmente fechas locales, dobles envíos, títulos homónimos, escrituras parciales y aislamiento de fixtures. Integrar la historia y actualizar el catálogo del módulo después de la revisión.

## Verificación de la entrega

| Criterio | Resultado reproducible con pytest |
|---|---|
| CA-01 | `test_creation.py` y `e2e/test_task_lifecycle.py` verifican revisión, corrección, confirmación, prioridades, incorporación y conservación de texto. |
| CA-02 | `test_creation.py` rechaza una previsión posterior y admite igualdad. `test_integrity.py` fuerza un fallo tras la cabecera y verifica cero registros parciales. |
| CA-03 | `test_focus.py` comprueba seis tarjetas y dieciocho motivos, los grupos de prioridad y el orden por vencimiento. |
| CA-04 | `test_focus.py`, `test_completion.py` y Chromium cubren el día anterior, hoy y el retraso, incluso si la página termina de cargar después de medianoche. |
| CA-05 | `test_completion.py` comprueba el cierre con pendientes, el cierre aplazado, tardío y con lista vacía. `test_integrity.py` comprueba reenvíos sin cambiar las fechas reales. |
| CA-06 | `e2e/test_task_lifecycle.py` crea las tareas por formulario, cierra el proceso y consulta los ID, fechas y estados tras arrancar otro proceso sobre el mismo archivo. |

Los escenarios de navegador utilizan datos de staging y de un catálogo editorial. La suite compara byte a byte un almacén ordinario de control dentro de un directorio XDG temporal antes y después de las pruebas. El [README](../../../../../README.md) incluye los comandos para repetirlas.
