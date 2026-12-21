# De Discovery a una entrega de GELM

GELM adopta como referencia el [flujo SDD del taller de onext](https://github.com/onext-lab/taller-trgcon26-sdd/blob/main/docs/WORKFLOW.md) y su [mapa de documentación](https://github.com/onext-lab/taller-trgcon26-sdd/blob/main/docs/README.md). Bitbucket autoalojado es el repositorio principal; GitHub conserva el histórico anterior.

**Acuerdo vigente, 2026-12-18:** especificar antes de programar sigue siendo obligatorio; producir todos los artefactos siguientes para cualquier cambio no lo es. El [índice del corpus](README.md) identifica las referencias vigentes, propuestas y evidencias históricas. Las conversaciones ayudan a decidir, pero no son el registro permanente del contrato.

## Proceso proporcional

| Cambio | Antes del código | Entrega |
|---|---|---|
| Corrección localizada o ajuste visual, sin reglas ni datos nuevos | Problema, alcance y criterios breves; pueden quedar en la descripción de la PR. | Cambio acotado, pruebas pertinentes y corrección de la documentación afectada. No exige nueva feature, HU, PRD ni sprint. |
| Nueva capacidad, cambio de recorrido o de modelo/datos | Contrato funcional con reglas, alternativas, excepciones, límites y aceptación; diseño breve y migración cuando corresponda. Registrar el acuerdo en una HU y enlazar la referencia funcional, sin duplicarla. Resolver con el usuario las decisiones de comportamiento pendientes. | Implementar contra ese contrato, demostrar sus criterios y actualizar el estado documental. |
| Iniciativa amplia con varias entregas dependientes | Discovery, casos de uso, historias, planificación, PRD, diseño y tareas según la complejidad real. | La cadena completa de referencia de la tabla siguiente, con trazabilidad por entrega. |

No usar el tamaño del diff ni el número de versión para eludir shaping: un cambio pequeño en código puede alterar reglas o perder datos. Tampoco inventar retrospectivamente una especificación previa. Si falta trazabilidad histórica, declararlo.

## Cadena de referencia para iniciativas amplias

| Etapa | Artefacto en GELM | Qué permite comprobar |
|---|---|---|
| Discovery | Idea en `docs/02_discovery/ideas/` y feature en `docs/02_discovery/features/FEAT-NN-slug/feature.md` | Qué problema se resuelve y qué reglas se han acordado. |
| Casos de uso | Catálogo en `docs/05_modules/{módulo}/casos-de-uso/` | Qué ocurre en el recorrido principal, las alternativas y las excepciones. |
| Historias y sprint | Una historia por directorio en `docs/03_delivery/hu/`; selección de historias en `docs/01_roadmap/sprints/` | Qué parte puede probar el usuario en cada entrega y qué flujos cubre. |
| Preparación de cada historia | PRD con criterios de aceptación, diseño técnico y tareas dentro del directorio de la historia | Qué se demostrará, cómo se construirá y qué pruebas verificarán cada criterio. |
| Entrega | Código, pruebas y revisión por historia; actualización del catálogo del módulo y auditoría al cerrar el sprint | Que los recorridos prometidos funcionan en la aplicación y siguen documentados. |

## Corpus y coherencia

- **Una fuente vigente por tema.** Consultar [el índice](README.md). README es entrada y guía de uso, no otra especificación completa. Las especificaciones funcionales antiguas que siguen en `02_discovery/features` están identificadas expresamente; la carpeta por sí sola no determina el estado.
- **Estados explícitos.** Distinguir contrato aprobado pendiente, implementación candidata en rama, versión de código publicada mediante tag remoto, Discovery no comprometido, histórico y suspendido. Distinguir además los ejecutables históricos publicados de las versiones entregadas solo como código. No anunciar como publicada una candidata.
- **Actualizar, no acumular contradicciones.** Al sustituir una regla, corregir sus afirmaciones vigentes y enlazar el contrato desde los documentos históricos. No conservar dos instrucciones activas distintas y añadir al final una nota que obligue al lector a conciliarlas.
- **Antes de cada PR:** revisar alcance, fuente funcional, modelo y relaciones, casos de uso, resúmenes del README, límites, cuestiones abiertas y migración/copias. Actualizar solo los afectados; registrar qué se comprobó en la PR.
- **Verificación:** ejecutar las pruebas pertinentes y `python -m pytest -q tests/test_documentation.py`. Este último comprueba enlaces y anclas locales versionados; la revisión de reglas y escenarios sigue siendo humana.
- **Conservar historia sin confundirla con producto actual.** Las HU, sprints y planes cerrados explican su entrega, no todo GELM. No reescribir sus resultados de pruebas como si se hubieran ejecutado hoy. Cerrar cuestiones resueltas mediante un enlace al contrato, sin copiar otra vez sus reglas.
- **Decisiones técnicas duraderas:** registrar alternativas y consecuencias relevantes en [DECISIONS](07_architecture_principles/DECISIONS.md); los detalles de una entrega pueden permanecer en su HU.

La [plantilla de PR](../.github/PULL_REQUEST_TEMPLATE.md) aplica esta comprobación a cada cambio. En Bitbucket se usa su contenido al redactar la PR; no se presupone que el servidor reconozca automáticamente la ubicación heredada de GitHub.

## Punto de partida histórico

La [feature de Tareas y Focus Now](02_discovery/features/FEAT-01-tareas-focus-now/feature.md) recogió el shaping inicial. La primera versión se concibió para navegador en un solo ordenador. Actualmente GELM también tiene ventana nativa en Windows/macOS; las [reglas de arranque](05_modules/arranque-y-versiones.md) son la referencia vigente.

El [catálogo de casos de uso](05_modules/tareas/casos-de-uso/README.md) identifica los flujos de la feature. La [primera historia demostrable](03_delivery/hu/HU-01-del-borrador-al-cierre/hu.md) cubre la creación de una Tarea, su aparición por fecha en Focus Now y la recuperación tras el cierre. Está seleccionada en el [sprint 01](01_roadmap/sprints/sprint-01.md). El recorrido de staging completo sigue siendo la referencia para las entregas posteriores.

Los ejemplos de staging ilustran los criterios. Los datos sintéticos que empleen las pruebas vivirán en fixtures de pruebas, aislados de los datos locales del usuario y del arranque habitual de GELM.

## Repositorio y migración

**Acuerdo del usuario, 2026-12-21:** trasladar el código y los tags a Bitbucket, manteniendo el uso desde navegador. No se requiere migrar GitHub Releases, sus ejecutables ni configurar un CI nuevo.

- Principal, remoto `origin`: `ssh://git@nav-bitbucket.gmv.com:7999/gelm/gelm.git`.
- Histórico, remoto `github`: `https://github.com/jorgeas80/gelm.git`. No se borra ni modifica el repositorio de GitHub durante el traslado.
- Alcance inicial: `main`, `feat/personas-agenda-unificada` y los 32 tags existentes, con sus objetos e historial originales. Se comparan las referencias de origen y destino, incluidas las etiquetas anotadas. No se crea ninguna versión nueva.
- Instantánea del traslado: `main` se copió en `75299e38efdda762ee30ecf3afb6eb7b6ef14a0e` (v1.14.0). La implementación de Personas y el corpus se guardaron en su rama, con contrato previo `ed2dc83` e implementación `d756336`, sin integrarse durante la migración. El acuerdo y las instrucciones del traslado se añadieron después en esa misma rama.
- Otras ramas, PR, comentarios, incidencias, Actions, secretos, permisos y reglas del servidor no se trasladan. Las ramas anteriores permanecen en GitHub; en particular, `docs/identidad-entra-id` sigue siendo una propuesta independiente, no integrada ni incluida en el traslado.
- Los datos personales, copias, entornos locales y referencias visuales privadas no se incorporan a Git. Cambiar de remoto no cambia la base de datos ni ejecuta migraciones.

La migración se acepta cuando las ramas y los tags remotos coinciden con los objetos locales previstos, `origin` apunta a Bitbucket y `main` mantiene su historial. Es una copia explícita de referencias, sin `push --mirror`, borrados ni sobrescritura forzada. Antes de subir se comprueba que el destino sigue vacío; después se verifica su rama por defecto. La integración posterior mantiene el proceso de PR en Bitbucket y autorización del usuario.

**Resultado, 2026-12-21:** traslado completado mediante subida atómica. Se verificaron los objetos de ambas ramas y los 32 tags, incluidos los objetos anotados y sus commits. Tras seleccionar el usuario `main` como rama predeterminada en Bitbucket, el servidor anuncia ese `HEAD`; un clon nuevo completo selecciona `main`, conserva todos los tags y pasa `git fsck --full`. `origin` y el seguimiento de ambas ramas apuntan a Bitbucket; GitHub permanece sin cambios como remoto `github`. El clon temporal de comprobación se eliminó.

**Entrega posterior al traslado:** el usuario validó Personas y autorizó el 2026-12-21 integrar por PR el trabajo de `feat/personas-agenda-unificada` y publicar v1.15.0 como tag, sin binarios. La [HU-20](03_delivery/hu/HU-20-personas-agenda-unificada/hu.md) conserva contrato, decisiones y verificación. Durante el traslado no se creó ninguna versión nueva. Las referencias visuales privadas continúan únicamente en el equipo, fuera de commits.

### Última publicación en GitHub

Después de publicar el tag v1.15.0 en Bitbucket, el usuario autorizó el 2026-12-21 una **última integración por PR y release binaria en GitHub** antes de continuar exclusivamente el desarrollo en Bitbucket. Es una excepción de cierre, no un retorno a GitHub como repositorio principal.

- Llevar el historial ya validado a GitHub mediante una PR normal, sin modificar la antigua pila de PR integradas ni incorporar propuestas independientes.
- Publicar allí exactamente el mismo objeto del tag anotado v1.15.0, cuyo commit es `cf3641415a06fd9a1c28bbacfe54836407f60a4a`. No recrearlo, desplazarlo ni generar otra versión solo para añadir distribución binaria.
- Ejecutar el workflow del tag y comprobar los tres ejecutables, licencia y manifiesto SHA-256. La release solo se considera terminada tras verificar sus archivos reales.
- Los documentos de cierre son posteriores al tag inicial. Corrigen la expectativa anterior de entrega solo como código; la instantánea inmutable del tag conserva la decisión que existía al crearlo.
- Tras la PR revisada de GitHub, sincronizar su resultado con `main` de Bitbucket por avance rápido, sin cambios adicionales ni sobrescritura forzada, para conservar este acuerdo en el repositorio principal y evitar historias divergentes. No sustituye el proceso de PR en Bitbucket para el trabajo posterior.

La publicación binaria final no implica automatizar futuras releases, migrar GitHub Actions ni introducir un CI en Bitbucket. El flujo ordinario siguiente continúa siendo el de tags y ejecución desde código.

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

La integración y publicación de versiones requieren la petición del usuario. **La entrega ordinaria es el código identificado por un tag remoto en Bitbucket**, sobre el commit integrado en `main`, después de las pruebas pertinentes y la actualización documental. No basta con editar `gelm/version.txt` ni con crear una etiqueta local: se comprueba que el objeto del tag y su commit coinciden con los publicados en `origin`.

Los ejecutables y las GitHub Releases son opcionales, no un requisito para entregar una versión usada desde navegador. El workflow heredado `.github/workflows/build.yml` solo se ejecuta en GitHub; Bitbucket no lo interpreta y no se ha configurado un CI sustituto. Las pruebas deben ejecutarse expresamente mientras no exista esa automatización. No se suben tags nuevos a GitHub como parte del flujo ordinario.

Cada release debe actualizar `README.md` con las capacidades y las instrucciones vigentes, incluidas las precauciones de actualización y el ejemplo del tag. Cada implementación debe mantener la documentación afectada en `docs`: reglas, recorridos, limitaciones y decisiones relevantes. Las capacidades nuevas deben tener documentación funcional enlazada desde el README. Hay que distinguir expresamente lo implementado de las ideas de Discovery y las funciones suspendidas, y declarar los huecos documentales pendientes en vez de dar por completa la documentación.
