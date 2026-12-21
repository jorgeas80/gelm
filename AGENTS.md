# Instrucciones del repositorio

- Antes de cambiar comportamiento, leer `docs/README.md` y `docs/WORKFLOW.md`, localizar la referencia funcional vigente y fijar alcance y aceptación antes del código.
- Aplicar el proceso proporcional de `docs/WORKFLOW.md`: correcciones pequeñas no requieren toda la cadena de artefactos; cambios de dominio, recorridos o datos requieren contrato funcional y diseño/migración previos. No sustituir ese acuerdo por documentación escrita al terminar.
- Mantener una fuente funcional vigente por tema, identificada en `docs/README.md`. README resume y enlaza; Discovery y planes históricos no sustituyen ese contrato. Las decisiones permanentes deben quedar en archivos versionados, no solo en conversaciones.
- Al cambiar una regla, revisar también sus resúmenes, casos de uso, modelo, cuestiones abiertas y límites relacionados. Retirar o marcar expresamente lo superado; no añadir una corrección al final dejando instrucciones contradictorias como vigentes.
- Antes de preparar una PR, comprobar enlaces documentales con `python -m pytest -q tests/test_documentation.py` y revisar la coherencia semántica con los criterios de aceptación. El comprobador de enlaces no demuestra por sí solo esa coherencia.
- Trabajar en ramas y preparar la integración mediante PR; no implementar directamente en `main`.
- Actualizar `README.md` en cada release: capacidades entregadas, uso, actualización y ejemplo de versión cuando corresponda.
- Bitbucket es el repositorio principal. Publicar las versiones autorizadas como tags sobre el commit integrado en `main` y comprobarlos en el remoto; no exigir GitHub Releases ni ejecutables. GitHub conserva el histórico anterior. La publicación de versiones y la integración requieren la petición del usuario; ver `docs/WORKFLOW.md`.
- Mantener actualizada la documentación afectada por cada implementación en `docs`. Distinguir las funciones disponibles de las ideas de Discovery y de las funciones suspendidas; no presentar documentación parcial como completa.
- Documentar las reglas, los recorridos y las limitaciones de las capacidades nuevas, enlazando su documentación desde el README.
- No incluir bases de datos personales, copias de seguridad ni referencias visuales privadas en commits o publicaciones.
