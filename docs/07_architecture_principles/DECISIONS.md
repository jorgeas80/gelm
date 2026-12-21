# Decisiones de arquitectura de GELM

| ID | Decisión | Estado y justificación |
|---|---|---|
| DEC-01 | Aplicación web local servida en un único proceso con Flask, Jinja y Waitress. | Aprobada para HU-01. [DD-01 en el diseño](../03_delivery/hu/HU-01-del-borrador-al-cierre/plans/TECHNICAL_DOC.md). |
| DEC-02 | SQLite en un archivo privado por usuario, con migraciones y escrituras transaccionales. | Aprobada para HU-01. [DD-02 en el diseño](../03_delivery/hu/HU-01-del-borrador-al-cierre/plans/TECHNICAL_DOC.md). |
| DEC-03 | Proyecciones calculadas para el día civil del usuario y reloj controlable en pruebas. | Aprobada para HU-01. [DD-03 en el diseño](../03_delivery/hu/HU-01-del-borrador-al-cierre/plans/TECHNICAL_DOC.md). |
| DEC-04 | Ventana pywebview en Windows/macOS sobre el servidor local; navegador en Linux. No sustituye Flask/Waitress ni mueve los datos. | Registro retrospectivo del diseño ya entregado. [Diseño histórico](../superpowers/specs/2026-12-09-ventana-nativa-design.md), [contrato actual de arranque](../05_modules/arranque-y-versiones.md). |
| DEC-05 | Adjuntos en SQLite, con pertenencia explícita y borradores temporales, no archivos externos que queden fuera de las copias. | Registro retrospectivo de v1.14.0. Simplifica copia/restauración atómica; aumenta el tamaño de la base y mantiene el límite de 20 MB por archivo. [Reglas y límites](../05_modules/adjuntos-y-capturas.md). |
| DEC-06 | Una sola entidad Recordatorio para la agenda de personas; tarea contextual separada del destino del aviso. | Aprobada antes de implementar HU-20, candidata v1.15.0. Evita dos ciclos de vida para una intención. Fecha nullable e histórico de cambios; sin motor genérico de actividades ni reuniones automáticas. [Contrato y migración](../05_modules/personas.md), [diseño previo](../03_delivery/hu/HU-20-personas-agenda-unificada/hu.md#diseño-previo). |

El registro conserva decisiones iniciales y añade las duraderas que afectan a entregas posteriores; no pretende reconstruir todas las decisiones históricas. Las fuentes y sus estados están en [el índice](../README.md). El proceso documental proporcional se define en [WORKFLOW](../WORKFLOW.md), no en los planes históricos.
