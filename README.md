# GELM

GELM es una herramienta personal para dirigir la atención sobre trabajo, objetivos, compromisos y personas.

Su pregunta principal es:

> ¿Qué requiere mi atención ahora?

**Estado actual:** HU-01 en desarrollo, con arranque local disponible.

La [especificación de Tareas y Focus Now](docs/02_discovery/features/FEAT-01-tareas-focus-now/feature.md) recoge el comportamiento acordado y el recorrido de aceptación del entorno de staging. Es el punto de partida para construir la primera versión.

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

Para ejecutar las pruebas, instala `requirements-dev.lock` en el mismo entorno virtual y usa `.venv/bin/python -m pytest`.
