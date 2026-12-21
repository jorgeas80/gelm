# Ventana nativa de GELM

**Estado: diseño histórico de aquella entrega.** La ventana nativa ya se distribuye; no está pendiente aquella primera preliminar. La referencia de ejecución es [Arranque y versiones](../../05_modules/arranque-y-versiones.md); el proceso vigente está en [WORKFLOW](../../WORKFLOW.md). La actualización automática sigue fuera del alcance implementado.

La primera entrega de escritorio empaqueta la interfaz actual como `GELM.app` para Apple Silicon y como ejecutable para Windows x64, con un icono que reutiliza la G de la aplicación y el menú básico de macOS. El ejecutable de Linux sigue abriendo el navegador. La actualización automática se tratará en otra entrega.

pywebview permite reutilizar Python y el empaquetado actual. Se consideró un contenedor separado, que permitiría controlar más aspectos del escritorio con otro ejecutable y otra cadena de compilación. Se eligió pywebview para mantener un único punto de entrada por paquete.

La ventana apunta al servidor local en un puerto libre y se apoya en WebKit en macOS y WebView2 en Windows. Al salir, se detiene el servidor. Se conserva la ubicación de SQLite. La primera descarga se publica como versión preliminar para validarla en equipos reales.
