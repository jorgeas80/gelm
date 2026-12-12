import os
import sqlite3
import sys
import unicodedata
from contextlib import closing, contextmanager
from pathlib import Path

from flask import current_app, g, has_request_context
from werkzeug.exceptions import Conflict

from .clock import local_now


def default_path():
    if directory := os.environ.get("GELM_DATA_DIR"):
        return Path(directory) / "gelm.sqlite3"
    if sys.platform == "win32":
        root = os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local"
        return Path(root) / "GELM" / "gelm.sqlite3"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "GELM" / "gelm.sqlite3"
    root = os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share"
    return Path(root) / "gelm" / "gelm.sqlite3"


def connect(path):
    db = sqlite3.connect(path, timeout=2, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    return db


def prepare_search(db, query):
    def normalize(text):
        return unicodedata.normalize("NFC", text).casefold()

    db.create_function("search_text", 1, normalize, deterministic=True)
    return normalize(query)


@contextmanager
def write(db, *, guard_restore=True):
    db.execute("BEGIN IMMEDIATE")
    with db:
        if guard_restore and has_request_context() and "database_revision" in g:
            row = db.execute("SELECT value FROM settings WHERE key='restore_revision'").fetchone()
            if (row[0] if row else "") != g.database_revision:
                raise Conflict("Los datos se han restaurado. Vuelve a abrir la página antes de guardar.")
        yield


def initialize(path, *, clock=local_now, protect_migrations=True):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    migrations = sorted(Path(__file__).with_name("migrations").glob("*.sql"))
    with closing(connect(path)) as db:
        # SQLite requires this before BEGIN when rebuilding referenced tables.
        # Check all relationships before committing; runtime connections keep FK enforcement enabled.
        db.execute("PRAGMA foreign_keys=OFF")
        with write(db, guard_restore=False):
            version = db.execute("PRAGMA user_version").fetchone()[0]
            if version > len(migrations):
                raise RuntimeError("La base de datos pertenece a una versión posterior de GELM.")
            if protect_migrations and 0 < version < len(migrations):
                from .backups import BackupError, snapshot

                try:
                    snapshot(db, path, clock(), "migration")
                except (OSError, sqlite3.Error, BackupError) as error:
                    raise RuntimeError(f"No se creó la copia previa. No se actualizó la base de datos: {error}") from error
            for index, script in enumerate(migrations[version:], version + 1):
                statement = ""
                for line in script.read_text().splitlines(keepends=True):
                    statement += line
                    if sqlite3.complete_statement(statement):
                        db.execute(statement)
                        statement = ""
                if statement.strip():
                    raise RuntimeError(f"Migración incompleta: {script.name}")
                db.execute(f"PRAGMA user_version={index}")
            if version < len(migrations) and db.execute("PRAGMA foreign_key_check").fetchone():
                raise RuntimeError("La migración no conserva la integridad de los vínculos. No se guardaron cambios.")
            return db.execute("SELECT value FROM settings WHERE key='session_key'").fetchone()[0]


def database():
    if "db" not in g:
        g.db = connect(current_app.config["DATABASE"])
    return g.db


def close_database(error=None):
    if "db" in g:
        g.pop("db").close()
