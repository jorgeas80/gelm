"""Host the local GELM interface in the platform's web view."""
import json
import os
import sys
from threading import Event, Thread
from time import monotonic, sleep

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
    last_page = None
    if smoke:
        loaded = Event()
        window.events.loaded += loaded.set

        def check_page():
            nonlocal last_page
            try:
                if loaded.wait(timeout=20):
                    deadline = monotonic() + 20
                    while monotonic() < deadline:
                        last_page = window.evaluate_js("""({
                            ready: document.readyState === 'complete'
                                && window.location.href === """ + json.dumps(url) + """
                                && !!document.querySelector('main time[datetime]')
                                && !!document.querySelector('main h1'),
                            url: window.location.href,
                            title: document.title,
                            body: document.body && document.body.innerText.slice(0, 500)
                        })""")
                        if isinstance(last_page, dict) and last_page.get("ready") is True:
                            rendered.set()
                            break
                        sleep(0.1)
            finally:
                window.destroy()

    webview.start(check_page if smoke else None, gui="edgechromium" if sys.platform == "win32" else None)
    if smoke and not rendered.is_set():
        raise RuntimeError(f"La ventana de GELM no ha mostrado Focus Now. Respuesta: {last_page!r}")
