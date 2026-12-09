# Ventana nativa de GELM Implementation Plan

> **For agentic workers:** Use superpowers:executing-plans.

**Goal:** Entregar paquetes de prueba de escritorio para Mac y Windows.
**Architecture:** Reutilizar el servidor local de GELM en un hilo y alojar la interfaz en una ventana pywebview.
**Tech Stack:** Python, Waitress, pywebview y PyInstaller.
**Spec:** [Ventana nativa](../specs/2026-12-09-ventana-nativa-design.md)

- [x] Cubrir el arranque en un puerto efímero y comprobar que el puerto se libera al cerrar la ventana.
- [x] Añadir el lanzador de escritorio, el icono y las variantes de empaquetado para macOS y Windows.
- [x] Validar en GitHub Actions el renderizado en la ventana y la persistencia tras reiniciar.
- [x] Publicar los paquetes como versión preliminar y verificar las descargas.
