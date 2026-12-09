"""Host the local GELM interface in the platform's web view."""
import os
import sys
from threading import Event, Thread

from waitress import create_server, wasyncore


def run_desktop(app, port, show_window):
    sockets = {}
    server = create_server(app, map=sockets, host="127.0.0.1", port=port)
    stopping = Event()

    def serve():
        while not stopping.is_set() and sockets:
            wasyncore.loop(timeout=0.25, count=1, map=sockets)

    worker = Thread(target=serve, name="GELM HTTP")
    worker.start()
    try:
        show_window(f"http://127.0.0.1:{server.effective_port}/")
    finally:
        stopping.set()
        try:
            server.pull_trigger()
        finally:
            worker.join()
            server.task_dispatcher.shutdown()
            server.close()
            wasyncore.close_all(sockets)


def show_native_window(url):
    import webview

    window = webview.create_window("GELM", url, width=1200, height=800,
                                   min_size=(760, 550), text_select=True)
    smoke = os.environ.get("GELM_SMOKE_WINDOW") == "1"
    rendered = Event()
    if smoke:
        def check_page():
            try:
                if window.evaluate_js("document.body.innerText.includes('Focus Now')"):
                    rendered.set()
            finally:
                window.destroy()

        window.events.loaded += check_page

    webview.start(gui="edgechromium" if sys.platform == "win32" else None)
    if smoke and not rendered.is_set():
        raise RuntimeError("La ventana de GELM no ha mostrado Focus Now.")
