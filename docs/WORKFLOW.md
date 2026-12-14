# De Discovery a una entrega de GELM

GELM adopta como referencia el [flujo SDD del taller de onext](https://github.com/onext-lab/taller-trgcon26-sdd/blob/main/docs/WORKFLOW.md) y su [mapa de documentación](https://github.com/onext-lab/taller-trgcon26-sdd/blob/main/docs/README.md). El repositorio privado de GELM en GitHub conserva los cambios del proyecto.

| Etapa | Artefacto en GELM | Qué permite comprobar |
|---|---|---|
| Discovery | Idea en `docs/02_discovery/ideas/` y feature en `docs/02_discovery/features/FEAT-NN-slug/feature.md` | Qué problema se resuelve y qué reglas se han acordado. |
| Casos de uso | Catálogo en `docs/05_modules/{módulo}/casos-de-uso/` | Qué ocurre en el recorrido principal, las alternativas y las excepciones. |
| Historias y sprint | Una historia por directorio en `docs/03_delivery/hu/`; selección de historias en `docs/01_roadmap/sprints/` | Qué parte puede probar el usuario en cada entrega y qué flujos cubre. |
| Preparación de cada historia | PRD con criterios de aceptación, diseño técnico y tareas dentro del directorio de la historia | Qué se demostrará, cómo se construirá y qué pruebas verificarán cada criterio. |
| Entrega | Código, pruebas y revisión por historia; actualización del catálogo del módulo y auditoría al cerrar el sprint | Que los recorridos prometidos funcionan en la aplicación y siguen documentados. |

## Punto de partida

La [feature de Tareas y Focus Now](02_discovery/features/FEAT-01-tareas-focus-now/feature.md) recoge el shaping ya aprobado. La primera versión se usará desde un navegador en un solo ordenador, con datos persistentes en el equipo. La elección de herramientas corresponde al diseño técnico.

El [catálogo de casos de uso](05_modules/tareas/casos-de-uso/README.md) identifica los flujos de la feature. La [primera historia demostrable](03_delivery/hu/HU-01-del-borrador-al-cierre/hu.md) cubre la creación de una Tarea, su aparición por fecha en Focus Now y la recuperación tras el cierre. Está seleccionada en el [sprint 01](01_roadmap/sprints/sprint-01.md). El recorrido de staging completo sigue siendo la referencia para las entregas posteriores.

Los ejemplos de staging ilustran los criterios. Los datos sintéticos que empleen las pruebas vivirán en fixtures de pruebas, aislados de los datos locales del usuario y del arranque habitual de GELM.

## Versionado y publicación

GELM usa SemVer: `MAJOR.MINOR.PATCH`. El incremento depende del cambio entregado, no del número de commits, historias o candidatas.

| Componente | Cuándo incrementarlo | Ejemplo desde 1.1.1 |
|---|---|---|
| Major | Cambios incompatibles en los flujos o contratos documentados, o en los datos sin una migración compatible. Requieren comunicar la ruptura y cómo actualizar. | 2.0.0 |
| Minor | Una capacidad nueva que conserva los flujos existentes y los datos del usuario. Los ajustes y correcciones incluidos no requieren otro incremento. | 1.2.0 |
| Patch | Correcciones y ajustes visuales sin capacidades nuevas ni rupturas de compatibilidad. | 1.1.2 |

Al incrementar major se reinician minor y patch a cero; al incrementar minor se reinicia patch. Por ejemplo, las etiquetas en listados se entregaron como ajuste visual en 1.1.1; poder editar el título y la descripción de una tarea es una capacidad nueva de 1.2.0.

Una migración automática que conserva los datos y el uso existente no exige un major. Esto no garantiza poder volver a un ejecutable anterior sobre una base ya migrada: antes de actualizar hay que cerrar GELM y copiar su directorio de datos.

Las candidatas usan el tag de la versión prevista con sufijo, como `v1.2.0-rc.1` y `v1.2.0-rc.2`. La estable sigue siendo `v1.2.0`, sin importar cuántas candidatas se hayan publicado. No se reutilizan ni desplazan tags publicados.

Los cambios se preparan en una rama y se integran mediante PR después de las comprobaciones. `gelm/version.txt` contiene la versión base prevista para la entrega: `pyproject.toml` obtiene de ella la versión del paquete y el empaquetado de macOS la usa en Acerca de GELM. Al preparar una release se actualiza ese archivo. En ejecución desde código fuente, las ramas distintas de `main` añaden `-dev` a la versión visible y muestran rama y commit; `main` limpio conserva la versión base, sin tener que modificar el archivo durante el merge. La vista previa de fechas se habilita automáticamente en desarrollo; en estable requiere `--vista-previa`. Las [reglas de arranque](05_modules/arranque-y-versiones.md) cubren cambios sin confirmar, tags, ausencia de Git y ejecutables.

La integración y publicación requieren la petición del usuario. **Cada release se publica en GitHub**, con el tag sobre el commit integrado en `main`, notas, los tres paquetes y sus sumas de comprobación; no basta con actualizar la versión o crear una etiqueta local. El workflow del tag publica únicamente si pasan las pruebas y las comprobaciones del empaquetado. Después se comprueban la release y sus archivos en GitHub.

Cada release debe actualizar `README.md` con las capacidades y las instrucciones vigentes, incluidas las precauciones de actualización y el ejemplo del tag. Cada implementación debe mantener la documentación afectada en `docs`: reglas, recorridos, limitaciones y decisiones relevantes. Las capacidades nuevas deben tener documentación funcional enlazada desde el README. Hay que distinguir expresamente lo implementado de las ideas de Discovery y las funciones suspendidas, y declarar los huecos documentales pendientes en vez de dar por completa la documentación.
