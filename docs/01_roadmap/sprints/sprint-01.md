---
sprint: 01
inicio: 2026-11-18
fin: 2026-11-19
estado: en curso
base: 9a722de
---

# Sprint 01 · Primera Tarea de principio a fin

**Objetivo.** Poder registrar una Tarea propia en el navegador, reconocer por qué aparece hoy en Focus Now y recuperar su resultado al volver a abrir GELM en el mismo equipo. Las fechas indican la ventana de planificación del sprint.

### HU-01 · Del borrador al cierre

[Historia y criterios de aceptación](../../03_delivery/hu/HU-01-del-borrador-al-cierre/hu.md) · [Feature de origen](../../02_discovery/features/FEAT-01-tareas-focus-now/feature.md)

Única historia seleccionada. Sin dependencia de otras HU. La rama de entrega es `hu/HU-01-del-borrador-al-cierre`. En ella se preparan el PRD, el diseño, las tareas, la implementación y la revisión.

**Demostración de salida.** En una instalación local vacía, crear una Tarea con vencimiento mañana y un elemento previsto para hoy. Mostrar su razón en Focus Now, completarla y comprobar tras reiniciar que sigue accesible en Todas las tareas con sus fechas. Contrastar además la validación de previsiones y los flujos alternativos y de excepción de HU-01.

**Cierre.** Revisar la correspondencia entre criterios y pruebas ejecutadas, integrar la historia, sincronizar el catálogo del módulo y auditar el sprint. El resto de FEAT-01 queda en el [catálogo de casos de uso](../../05_modules/tareas/casos-de-uso/README.md) para entregas posteriores.
