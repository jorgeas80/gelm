# TASK-01 · Abrir GELM con un almacén local vacío

**Estado:** implementada. **Depende de:** —. **Estimación:** 3 h. **Cobertura:** RF-04 · base de CA-06.

**Archivos previstos:** `pyproject.toml`, `requirements.lock`, `requirements-dev.lock`, `.gitignore`, `gelm/__init__.py`, `gelm/__main__.py`, `gelm/db.py`, `gelm/clock.py`, `gelm/templates/base.html`, `gelm/templates/focus.html`, `tests/conftest.py`, `tests/test_startup.py`, `README.md`.

**Contrato.** Exponer create_app(database_path, clock) y abrir una conexión SQLite por petición con claves foráneas activas. La configuración del lanzador resuelve el archivo XDG y la clave de sesión; el proceso de pruebas exige una ruta temporal. Cada operación obtiene una sola lectura del reloj.

- [x] Preparar una prueba del comportamiento: Un primer arranque en directorio temporal crea cero registros de negocio; un segundo arranque con la misma ruta conserva la base. Un archivo ilegible o de versión superior detiene el proceso; no se reinicializa.
- [x] Ejecutar `python -m pytest tests/test_startup.py -q` y comprobar qué parte del comportamiento falta.
- [x] Empaquetar recursos y dependencias fijadas. Arrancar Waitress en 127.0.0.1:8765 con página inicial vacía, privacidad del directorio y validación del host. Habilitar migraciones versionadas y CSRF en formularios, probar el rechazo de un esquema futuro sin alterar su contenido. Documentar instalación, inicio, parada y copia en frío.
- [x] Repetir la comprobación hasta obtener todas las pruebas de la ficha en verde. Ejecutar las verificaciones de las fichas anteriores si se modifica una ruta compartida.
- [x] Registrar la evidencia y el commit de TASK-01 en la rama de HU-01.

**Evidencia.** Tres pruebas de arranque superadas con SQLite temporal, incluido el rechazo de archivos dañados y versiones futuras.
