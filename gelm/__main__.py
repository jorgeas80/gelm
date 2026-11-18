import argparse
import sqlite3
import sys

from waitress import serve

from . import create_app
from .db import default_path


def main():
    parser = argparse.ArgumentParser(description="GELM")
    parser.add_argument("--vista-previa", action="store_true",
                        help="Habilita la vista previa de fechas en Focus Now para desarrollo.")
    args = parser.parse_args()
    path = default_path()
    try:
        app = create_app(path, focus_preview=args.vista_previa)
        print(f"GELM · http://127.0.0.1:8765/\nDatos: {path}", flush=True)
        serve(app, host="127.0.0.1", port=8765)
    except (OSError, sqlite3.Error, RuntimeError) as exc:
        sys.exit(f"No se pudo iniciar GELM: {exc}")


if __name__ == "__main__":
    main()
