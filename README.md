# GELM

GELM es una herramienta personal para dirigir la atención sobre trabajo, objetivos, compromisos y personas.

Su pregunta principal es:

> ¿Qué requiere mi atención ahora?

**Estado actual:** HU-01 y HU-02 integradas en `main`. Puedes gestionar tareas, programar recordatorios y conservar notas desde el navegador local.

La [especificación de Tareas y Focus Now](docs/02_discovery/features/FEAT-01-tareas-focus-now/feature.md) recoge el comportamiento acordado y el recorrido de aceptación del entorno de staging. La primera entrega permite confirmar una tarea, atenderla por fecha en Focus Now y recuperar sus fechas reales tras el cierre.

El [modelo de Discovery](docs/02_discovery/modelo-dominio.md) describe el dominio más amplio. Las [cuestiones abiertas](docs/02_discovery/cuestiones-abiertas.md) indican qué falta por decidir para otros slices. Las [capturas y el código de Figma Make](docs/02_discovery/prototypes/figma-make/README.md) se conservan como referencia del prototipo.

El [flujo de trabajo](docs/WORKFLOW.md) sitúa la feature en Discovery y describe cómo pasar de sus casos de uso a la primera historia ejecutable.

## Ejecutar GELM

Desde la raíz del repositorio, con Python 3.12 en Linux:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock
.venv/bin/python -m gelm
```

Abre http://127.0.0.1:8765/ y detén el servidor con Ctrl+C. El primer arranque crea un almacén vacío. Los datos se guardan en `$XDG_DATA_HOME/gelm/` o en `~/.local/share/gelm/` por defecto. Para hacer una copia, detén GELM y copia ese directorio completo.

## Probar el recorrido

Para validar los cambios de día durante el desarrollo, inicia GELM con `.venv/bin/python -m gelm --vista-previa`. En Focus Now, **Avanzar un día** muestra las señales de la fecha seleccionada sobre el estado actual de las tareas. La vista previa es de solo lectura. **Volver a hoy** recupera la vista de trabajo con la fecha real.

En **Nueva tarea**, introduce un compromiso para mañana y añade un elemento previsto para hoy. Revisa y confirma. En **Focus Now** verás la tarea con la razón correspondiente al elemento. Ábrela, marca el elemento y elige entre finalizar la tarea y mantenerla abierta. Puedes recuperar las tareas cerradas en **Todas las tareas → Finalizadas**.

Desde el detalle de una tarea, **Programar recordatorio** permite elegir toda la tarea o uno de sus elementos pendientes. Indica el texto y la fecha. Cuando aparezca en Focus Now, abre la tarea para atender o posponer el aviso. **Añadir nota** conserva contexto en el detalle, también después del cierre.

## Ejecutar las pruebas

```sh
.venv/bin/python -m pip install -r requirements-dev.lock
.venv/bin/python -m playwright install chromium
.venv/bin/python -m pytest -q
```

La suite usa directorios temporales. Las pruebas de navegador arrancan su propio servidor en un puerto local libre y repiten el recorrido con dos conjuntos de datos de `tests/fixtures/`. En un Linux sin las bibliotecas de Chromium, Playwright permite instalarlas con `.venv/bin/python -m playwright install-deps chromium`.
