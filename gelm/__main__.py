import argparse
import sqlite3
import sys
import webbrowser
from pathlib import Path
from threading import Thread

from waitress import create_server

from . import create_app
from .db import default_path


def launch_browser(url):
    try:
        webbrowser.open(url)
    except (OSError, webbrowser.Error):
        pass


def main(*, open_browser=False):
    parser = argparse.ArgumentParser(description="GELM")
    parser.add_argument("--vista-previa", action="store_true",
                        help="Habilita la vista previa de fechas en Focus Now para desarrollo.")
    parser.add_argument("--datos", type=Path, help="Directorio de datos alternativo.")
    parser.add_argument("--puerto", type=int, default=8765, help="Puerto local (0 elige uno libre).")
    parser.add_argument("--sin-navegador", action="store_true", help="No abrir el navegador al iniciar.")
    args = parser.parse_args()
    path = args.datos / "gelm.sqlite3" if args.datos is not None else default_path()
    try:
        app = create_app(path, focus_preview=args.vista_previa)
        server = create_server(app, host="127.0.0.1", port=args.puerto)
        url = f"http://127.0.0.1:{server.effective_port}/"
        print(f"GELM · {url}\nDatos: {path}", flush=True)
        if open_browser and not args.sin_navegador:
            Thread(target=launch_browser, args=(url,), daemon=True).start()
        server.run()
    except (OSError, sqlite3.Error, RuntimeError) as exc:
        sys.exit(f"No se pudo iniciar GELM: {exc}")


if __name__ == "__main__":
    main()
