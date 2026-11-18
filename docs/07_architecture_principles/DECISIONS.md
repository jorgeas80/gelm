# Decisiones de arquitectura de GELM

| ID | Decisión | Estado y justificación |
|---|---|---|
| DEC-01 | Aplicación web local servida en un único proceso con Flask, Jinja y Waitress. | Propuesta para HU-01. [DD-01 en el diseño](../03_delivery/hu/HU-01-del-borrador-al-cierre/plans/TECHNICAL_DOC.md). |
| DEC-02 | SQLite en un archivo privado por usuario, con migraciones y escrituras transaccionales. | Propuesta para HU-01. [DD-02 en el diseño](../03_delivery/hu/HU-01-del-borrador-al-cierre/plans/TECHNICAL_DOC.md). |
| DEC-03 | Proyecciones calculadas para el día civil del usuario y reloj controlable en pruebas. | Propuesta para HU-01. [DD-03 en el diseño](../03_delivery/hu/HU-01-del-borrador-al-cierre/plans/TECHNICAL_DOC.md). |
