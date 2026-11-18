---
sprint: 01
inicio: 2026-11-18
fin: 2026-11-19
estado: cerrado
base: 9a722de
---

# Sprint 01 · Primera Tarea de principio a fin

**Objetivo.** Poder registrar una Tarea propia en el navegador, reconocer por qué aparece hoy en Focus Now y recuperar su resultado al volver a abrir GELM en el mismo equipo. Las fechas indican la ventana de planificación del sprint.

### HU-01 · Del borrador al cierre

[Historia y criterios de aceptación](../../03_delivery/hu/HU-01-del-borrador-al-cierre/hu.md) · [Feature de origen](../../02_discovery/features/FEAT-01-tareas-focus-now/feature.md)

Única historia seleccionada. Sin dependencia de otras HU. La rama de entrega es `hu/HU-01-del-borrador-al-cierre`. En ella se preparan el PRD, el diseño, las tareas, la implementación y la revisión.

**Demostración de salida.** En una instalación local vacía, crear una Tarea con vencimiento mañana y un elemento previsto para hoy. Mostrar su razón en Focus Now, completarla y comprobar tras reiniciar que sigue accesible en Todas las tareas con sus fechas. Contrastar además la validación de previsiones y los flujos alternativos y de excepción de HU-01.

**Cierre.** HU-01 integrada en `main`. La [verificación por criterio](../../03_delivery/hu/HU-01-del-borrador-al-cierre/tasks/ROADMAP.md#verificación-de-la-entrega) recoge la cobertura de CA-01 a CA-06. La suite de integración pasó sus 22 pruebas, incluido el recorrido de cierre y reinicio en Chromium. El usuario validó la atención por previsión, la retirada de la tarjeta al completar el elemento y el avance de fecha en la vista previa de desarrollo. El [catálogo del módulo](../../05_modules/tareas/casos-de-uso/README.md) identifica los flujos entregados y los previstos para otras historias.
