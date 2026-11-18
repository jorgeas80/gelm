# TASK-05 · [Adversarial] Verificar integridad y aislamiento de las operaciones

**Estado:** implementada. **Depende de:** 02, 03, 04. **Estimación:** 3 h. **Cobertura:** RF-01, RF-02, RF-03, RF-04 · CA-01, CA-02, CA-03, CA-04, CA-05, CA-06.

**Archivos previstos:** `tests/test_integrity.py`, `tests/conftest.py`, `gelm/db.py`, `gelm/tasks.py`, `gelm/web.py`.

**Contrato.** Ejercitar las rutas normales con conexiones separadas a un mismo SQLite temporal. Endurecer en el módulo responsable únicamente los fallos detectados.

- [x] Preparar una prueba del comportamiento: Cero altas parciales. Reenvío idéntico recupera el mismo ID y otro contenido con esa clave es rechazado. Un fallo recuperable permite reintentar con los campos conservados. Las fechas reales sobreviven a reenvíos. El detalle escapa texto y muestra cada elemento real.
- [x] Ejecutar `python -m pytest tests/test_integrity.py -q` y comprobar qué parte del comportamiento falta.
- [x] Forzar rollback después de escribir cabecera, reenvío de alta idéntica y alterada, bloqueo temporal de escritura y marcado/cierre repetidos. Cubrir sesión sin CSRF, títulos duplicados o con marcado HTML e independencia de las señales de elementos homónimos.
- [x] Repetir la comprobación hasta obtener todas las pruebas de la ficha en verde. Ejecutar las verificaciones de las fichas anteriores si se modifica una ruta compartida.
- [x] Registrar la evidencia y el commit de TASK-05 en la rama de HU-01.

**Evidencia.** Diecisiete pruebas acumuladas superadas. Rollback bajo bloqueo y tras insertar cabecera, confirmación concurrente, CSRF y reenvíos idempotentes.
