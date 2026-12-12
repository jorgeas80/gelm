import hashlib
import json
import os
import re
import secrets
import shutil
import sqlite3
import tempfile
import time
import zipfile
import zlib
from contextlib import closing, contextmanager
from datetime import date, datetime, timezone
from functools import lru_cache
from importlib.resources import files
from pathlib import Path
from uuid import uuid4

from .db import connect, initialize, write

NAME = re.compile(r"gelm-(auto|manual|migration|restore)-\d{8}T\d{12}Z-[0-9a-f]{32}\.gelm")
KINDS = {"auto": "Automática", "manual": "Manual", "migration": "Antes de actualizar",
         "restore": "Antes de restaurar"}


class BackupError(RuntimeError):
    pass


def setting(db, key, default=""):
    row = db.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    return row[0] if row else default


def profile(db):
    return hashlib.sha256(setting(db, "session_key").encode()).hexdigest()[:20]


def directory(db, path, destination=None):
    root = setting(db, "backup_directory") if destination is None else destination
    return (Path(root) if root else path.parent / "backups") / profile(db)


def _readonly(path):
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True, timeout=2, isolation_level=None)
    db.execute("PRAGMA trusted_schema=OFF")
    return db


def _schema(db):
    return tuple((kind, name, table, re.sub(r"\s+", " ", sql).strip())
                 for kind, name, table, sql in db.execute("""
                     SELECT type, name, tbl_name, sql FROM sqlite_schema
                     WHERE name NOT GLOB 'sqlite_*' ORDER BY type, name
                 """))


@lru_cache(maxsize=32)
def _expected_schema(version):
    with closing(sqlite3.connect(":memory:")) as db:
        for script in sorted(Path(__file__).with_name("migrations").glob("*.sql"))[:version]:
            db.executescript(script.read_text())
        return _schema(db)


def validate_database(path):
    try:
        with closing(_readonly(path)) as db:
            version = db.execute("PRAGMA user_version").fetchone()[0]
            supported = len(list(Path(__file__).with_name("migrations").glob("*.sql")))
            if not 1 <= version <= supported:
                raise BackupError("La copia no pertenece a una versión compatible de GELM.")
            if _schema(db) != _expected_schema(version):
                raise BackupError("La estructura de la copia no corresponde a GELM.")
            if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                raise BackupError("La copia no supera la comprobación de integridad.")
            if db.execute("PRAGMA foreign_key_check").fetchone():
                raise BackupError("La copia no conserva la integridad de sus vínculos.")
            if not setting(db, "session_key"):
                raise BackupError("La copia no contiene la configuración de GELM.")
            return version
    except sqlite3.DatabaseError as error:
        raise BackupError("No se puede leer la base de datos de la copia; puede estar dañada.") from error


def _metadata(archive):
    if sorted(archive.namelist()) != ["gelm.sqlite3", "manifest.json"]:
        raise BackupError("El archivo no es una copia completa de GELM.")
    if archive.getinfo("manifest.json").file_size > 16384:
        raise BackupError("El manifiesto de la copia no es válido.")
    try:
        data = json.loads(archive.read("manifest.json"))
        if not isinstance(data, dict):
            raise ValueError
        expected = {"format", "format_version", "created_at", "day", "app_version", "schema_version",
                    "kind", "profile", "sha256"}
        if (set(data) != expected or data["format"] != "GELM"
                or type(data["format_version"]) is not int or data["format_version"] != 1):
            raise ValueError
        if (datetime.fromisoformat(data["created_at"]).tzinfo is None
                or date.fromisoformat(data["day"]).isoformat() != data["day"]
                or data["kind"] not in KINDS or type(data["schema_version"]) is not int
                or not re.fullmatch(r"[0-9a-f]{20}", data["profile"])
                or not re.fullmatch(r"[0-9a-f]{64}", data["sha256"])
                or not re.fullmatch(r"\d+\.\d+\.\d+(?:-[A-Za-z0-9.-]+)?", data["app_version"])):
            raise ValueError
        return data
    except (ValueError, TypeError, KeyError) as error:
        raise BackupError("El manifiesto de la copia no es válido.") from error


def _digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def catalog(db, path):
    folder = directory(db, path)
    if not folder.exists():
        return []
    entries = []
    for candidate in folder.iterdir():
        if not NAME.fullmatch(candidate.name):
            continue
        entry = dict(id=candidate.name, path=candidate, created_at="", kind="", error=None)
        try:
            if candidate.is_symlink():
                raise BackupError("La copia es un enlace; no se utilizará.")
            with zipfile.ZipFile(candidate) as archive:
                entry.update(_metadata(archive))
        except (BackupError, zipfile.BadZipFile, RuntimeError, NotImplementedError, zlib.error) as error:
            entry["error"] = str(error)
        entries.append(entry)
    return sorted(entries, key=lambda entry: (entry["created_at"], entry["id"]), reverse=True)


def snapshot(db, path, now, kind, *, destination=None):
    folder = directory(db, path, destination)
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    stamp = now.astimezone(timezone.utc)
    name = f"gelm-{kind}-{stamp.strftime('%Y%m%dT%H%M%S%fZ')}-{uuid4().hex}.gelm"
    with tempfile.TemporaryDirectory(prefix=".gelm-backup-", dir=path.parent) as temporary:
        temporary = Path(temporary)
        copied = temporary / "gelm.sqlite3"
        deadline = time.monotonic() + 30

        def progress(status, remaining, total):
            if time.monotonic() > deadline:
                raise BackupError("La copia ha tardado demasiado. Vuelve a intentarlo.")

        # A separate reader also works while the caller holds the writer lock.
        with closing(_readonly(path)) as source, closing(sqlite3.connect(copied)) as target:
            source.backup(target, pages=128, progress=progress, sleep=0.05)
        version = validate_database(copied)
        metadata = dict(format="GELM", format_version=1, created_at=stamp.isoformat(),
                        day=now.date().isoformat(),
                        app_version=files("gelm").joinpath("version.txt").read_text(encoding="ascii").strip(),
                        schema_version=version, kind=kind, profile=profile(db), sha256=_digest(copied))
        packaged = temporary / name
        with zipfile.ZipFile(packaged, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.write(copied, "gelm.sqlite3")
            archive.writestr("manifest.json", json.dumps(metadata, ensure_ascii=True))
        with zipfile.ZipFile(packaged) as archive:
            if archive.testzip() is not None:
                raise BackupError("No se pudo verificar el archivo de la copia.")
        with tempfile.TemporaryDirectory(prefix=".gelm-publish-", dir=folder) as publishing:
            pending = Path(publishing) / "backup.tmp"
            with packaged.open("rb") as source, pending.open("xb") as output:
                shutil.copyfileobj(source, output, length=1024 * 1024)
                output.flush()
                os.fsync(output.fileno())
            pending.chmod(0o600)
            pending.replace(folder / name)
    return name


def create(db, path, now):
    with write(db):
        return snapshot(db, path, now, "manual")


def _prune(db, path):
    automatic = [entry for entry in catalog(db, path)
                 if not entry["error"] and entry["kind"] == "auto" and entry["profile"] == profile(db)]
    days, weeks, keep = set(), set(), set()
    for entry in automatic:
        day = date.fromisoformat(entry["day"])
        week = day.isocalendar()[:2]
        if (day not in days and len(days) < 7) or (week not in weeks and len(weeks) < 4):
            keep.add(entry["id"])
        days.add(day)
        weeks.add(week)
    for entry in automatic:
        if entry["id"] not in keep:
            entry["path"].unlink()


def daily(db, path, now):
    with write(db):
        entries = catalog(db, path)
        if not any(not entry["error"] and entry["kind"] == "auto"
                   and entry["profile"] == profile(db) and entry["day"] == now.date().isoformat()
                   for entry in entries):
            snapshot(db, path, now, "auto")
        _prune(db, path)


def configure(db, path, value, now):
    value = value.strip()
    if value:
        candidate = Path(value).expanduser()
        if not candidate.is_absolute():
            raise BackupError("Indica una ruta absoluta o deja el campo vacío para usar la carpeta local.")
        value = str(candidate)
    with write(db):
        snapshot(db, path, now, "manual", destination=value)
        db.execute("""INSERT INTO settings (key, value) VALUES ('backup_directory', ?)
                      ON CONFLICT(key) DO UPDATE SET value=excluded.value""", (value,))


@contextmanager
def prepared_restore(stream, path):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".gelm-restore-", dir=path.parent) as temporary:
        copied = Path(temporary) / "gelm.sqlite3"
        try:
            with zipfile.ZipFile(stream) as archive:
                metadata = _metadata(archive)
                with archive.open("gelm.sqlite3") as source, copied.open("xb") as target:
                    shutil.copyfileobj(source, target, length=1024 * 1024)
                copied.chmod(0o600)
        except BackupError:
            raise
        except (zipfile.BadZipFile, RuntimeError, NotImplementedError, EOFError, zlib.error) as error:
            raise BackupError("No se pudo leer la copia de GELM. El archivo puede estar dañado.") from error
        if _digest(copied) != metadata["sha256"]:
            raise BackupError("La suma SHA-256 no coincide. La copia está dañada o se ha modificado.")
        if validate_database(copied) != metadata["schema_version"]:
            raise BackupError("La versión del manifiesto no coincide con la base de datos.")
        initialize(copied, protect_migrations=False)
        validate_database(copied)
        yield copied, metadata


def restore(db, path, copied, now):
    db.execute("PRAGMA foreign_keys=OFF")
    try:
        db.execute("ATTACH DATABASE ? AS restored", (str(copied.resolve()),))
        try:
            with write(db):
                preserved = {key: setting(db, key) for key in ("session_key", "backup_directory")}
                safety = snapshot(db, path, now, "restore")
                tables = [row[0] for row in db.execute("""
                    SELECT name FROM sqlite_schema WHERE type='table' AND name NOT GLOB 'sqlite_*'
                    ORDER BY name
                """)]
                for table in tables:
                    quoted = '"' + table.replace('"', '""') + '"'
                    db.execute(f"DELETE FROM main.{quoted}")
                    db.execute(f"INSERT INTO main.{quoted} SELECT * FROM restored.{quoted}")
                for key, value in preserved.items():
                    db.execute("""INSERT INTO settings (key, value) VALUES (?, ?)
                                  ON CONFLICT(key) DO UPDATE SET value=excluded.value""", (key, value))
                db.execute("""INSERT INTO settings (key, value) VALUES ('restore_revision', ?)
                              ON CONFLICT(key) DO UPDATE SET value=excluded.value""", (uuid4().hex,))
                if db.execute("PRAGMA foreign_key_check").fetchone():
                    raise BackupError("La restauración no conserva la integridad de los vínculos. No se guardó.")
                return safety
        finally:
            db.execute("DETACH DATABASE restored")
    finally:
        db.execute("PRAGMA foreign_keys=ON")


def recover(stream, path):
    if path.exists() or any(path.with_name(path.name + suffix).exists()
                           for suffix in ("-wal", "-shm", "-journal")):
        raise BackupError("La recuperación necesita un directorio nuevo, sin otra base de datos de GELM.")
    with prepared_restore(stream, path) as (copied, metadata):
        with closing(connect(copied)) as db, write(db, guard_restore=False):
            db.execute("DELETE FROM settings WHERE key IN ('backup_directory', 'restore_revision')")
            db.execute("UPDATE settings SET value=? WHERE key='session_key'", (secrets.token_hex(32),))
        # Linking publishes the complete file without ever replacing existing data.
        os.link(copied, path)
    return metadata
