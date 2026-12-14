import argparse
import sqlite3
import sys
import webbrowser
from pathlib import Path
from threading import Thread

from waitress import create_server

from . import create_app
from .backups import recover
from .db import default_path


def launch_browser(url):
    try:
        webbrowser.open(url)
    except (OSError, webbrowser.Error):
        pass


def main(*, open_browser=False, native_window=None):
    parser = argparse.ArgumentParser(description="GELM")
    parser.add_argument("--vista-previa", action="store_true", default=None,
                        help="Habilita la vista previa de fechas en Focus Now; automática en desarrollo.")
    parser.add_argument("--datos", type=Path, help="Directorio de datos alternativo.")
    parser.add_argument("--restaurar", type=Path,
                        help="Recuperar una copia .gelm en un directorio nuevo indicado con --datos.")
    parser.add_argument("--puerto", type=int, default=0 if native_window else 8765, help="Puerto local (0 elige uno libre).")
    parser.add_argument("--sin-navegador", action="store_true", help="Arrancar solo el servidor local.")
    args = parser.parse_args()
    path = args.datos / "gelm.sqlite3" if args.datos is not None else default_path()
    try:
        if args.restaurar is not None:
            if args.datos is None:
                parser.error("--restaurar requiere --datos con un directorio nuevo; no sobrescribe datos existentes.")
            with args.restaurar.open("rb") as source:
                recover(source, path)
        app = create_app(path, focus_preview=args.vista_previa)
        if native_window and not args.sin_navegador:
            from .desktop import run_desktop

            run_desktop(app, args.puerto, native_window)
            return
        server = create_server(app, host="127.0.0.1", port=args.puerto)
        url = f"http://127.0.0.1:{server.effective_port}/"
        build = app.config["RUNTIME_VERSION"]
        preview = "activada (solo lectura)" if app.config["FOCUS_PREVIEW"] else "desactivada"
        print(f"GELM v{build.version} · {build.mode}\n{build.details}\n"
              f"Vista previa de fechas: {preview}\n{url}\nDatos: {path}", flush=True)
        if open_browser and not args.sin_navegador:
            Thread(target=launch_browser, args=(url,), daemon=True).start()
        server.run()
    except (OSError, sqlite3.Error, RuntimeError) as exc:
        sys.exit(f"No se pudo iniciar GELM: {exc}")


if __name__ == "__main__":
    main()
