import io
import hashlib
import json
import re
import sqlite3
import zipfile
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path
from uuid import uuid4

import pytest
from flask import g
from werkzeug.exceptions import Conflict

from gelm import backups, create_app, dependencies, followups, goals, memory, reminders, tags, tasks
from gelm.db import connect, write


SCHEMA_VERSION = len(list((Path(__file__).parents[1] / "gelm" / "migrations").glob("*.sql")))


def csrf(client):
    return re.search(r'name="csrf" value="([^"]+)"', client.get("/configuracion/copias").text)[1]


def entries(app, kind=None):
    with closing(connect(app.config["DATABASE"])) as db:
        rows = backups.catalog(db, app.config["DATABASE"])
        return [row for row in rows if kind is None or row["kind"] == kind]


def rows(path):
    with closing(connect(path)) as db:
        tables = [row[0] for row in db.execute(
            "SELECT name FROM sqlite_schema WHERE type='table' AND name NOT GLOB 'sqlite_*'")]
        return {name: [tuple(row) for row in db.execute(f'SELECT * FROM "{name}" ORDER BY rowid')]
                for name in tables}


def restore(client, token, data):
    return client.post("/configuracion/copias/restaurar", data=dict(
        csrf=token, confirm="restore", backup=(io.BytesIO(data), "copia.gelm")))


def changed_archive(data, *, metadata=None, database=None):
    with zipfile.ZipFile(io.BytesIO(data)) as original:
        manifest = json.loads(original.read("manifest.json"))
        content = original.read("gelm.sqlite3") if database is None else database
    if metadata:
        manifest.update(metadata)
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as archive:
        archive.writestr("manifest.json", json.dumps(manifest))
        archive.writestr("gelm.sqlite3", content)
    return output.getvalue()


def test_daily_backup_once_per_local_day_and_restart(app, client, instant):
    path = app.config["DATABASE"]
    before = path.read_bytes()
    assert client.get("/").status_code == 200
    first = entries(app, "auto")
    assert len(first) == 1
    assert first[0]["day"] == "2026-11-20"
    for route in ("/", "/configuracion", "/configuracion/copias"):
        assert client.get(route).status_code == 200
    reopened = create_app(path, lambda: instant[0])
    assert reopened.test_client().get("/").status_code == 200
    assert len(entries(app, "auto")) == 1
    instant[0] += timedelta(days=1)
    assert client.get("/").status_code == 200
    assert len(entries(app, "auto")) == 2
    assert path.read_bytes() == before


def test_manual_download_and_complete_restore_preserve_history_and_safety_copy(app, client, draft, instant):
    task_path = client.post("/tareas", data=draft()).location
    token = csrf(client)
    with closing(connect(app.config["DATABASE"])) as db:
        task_id = task_path.split("/")[-1]
        tasks.update_content(db, task_id, "Guardar contexto", "Primero", "0", instant[0])
        reminders.add_note(db, task_id, uuid4().hex, "Nota que debe recuperarse", instant[0])
        memory.configure(db, "1")
        reference = memory.create(db, dict(key=uuid4().hex, title="Recurso conservado"), instant[0])
        memory.link_task(db, reference, task_id, "2026-11-20")
        tag = tags.get_or_create(db, "Importante", "")
        db.execute("INSERT INTO tag_links VALUES ('task',?,?)", (task_id, tag))
        goal = uuid4().hex
        goals.add_goal(db, goal, dict(title="Objetivo", state="En buen camino"))
        goals.link_task(db, goal, task_id)
        db.execute("INSERT INTO events VALUES ('event','Evento','','2026-11-25')")
        db.execute("INSERT INTO event_tasks VALUES ('event',?,'2026-11-20')", (task_id,))
        other = followups.create(db, dict(key=uuid4().hex, title="Seguimiento conservado"), instant[0])
        dependencies.register(db, task_id, "task", other, task_id, "2026-11-20")
        db.execute("INSERT INTO people VALUES ('person','Ana','ana')")
        db.execute("INSERT INTO task_people VALUES (?,'person','2026-11-20')", (task_id,))
        db.execute("INSERT INTO task_people VALUES (?,'person','2026-11-20')", (other,))
        reminder = reminders.create_record(db, dict(key=uuid4().hex, text="Aviso independiente",
            day="2026-11-20", context="Contexto recuperable", person_id="person"))
        reminders.record_action(db, reminder, "atender", dict(revision="0", note="Respuesta conservada"), instant[0])
        undated = reminders.create_record(db, dict(key=uuid4().hex, text="Hablar cuando se pueda",
            person_id="person", context_task_id=task_id), today="2026-11-20")
        db.execute("INSERT INTO tag_links VALUES ('reminder',?,?)", (undated, tag))
    before = rows(app.config["DATABASE"])
    assert client.post("/configuracion/copias/crear", data=dict(csrf=token)).status_code == 303
    manual = entries(app, "manual")[0]
    downloaded = client.get(f"/configuracion/copias/{manual['id']}/descargar")
    assert downloaded.status_code == 200
    assert "attachment" in downloaded.headers["Content-Disposition"]
    assert "no-store" in downloaded.headers["Cache-Control"]
    with closing(connect(app.config["DATABASE"])) as db:
        tasks.update_content(db, task_path.split("/")[-1], "Cambios posteriores", "Segundo", "1", instant[0])
    after_edit = rows(app.config["DATABASE"])
    stale = app.test_client()
    stale_csrf = csrf(stale)
    result = restore(client, token, downloaded.data)
    assert result.status_code == 303
    restored = rows(app.config["DATABASE"])
    for table in before.keys() - {"settings"}:
        assert restored[table] == before[table], table
    assert dict(restored["settings"])["session_key"] == dict(before["settings"])["session_key"]
    safety = entries(app, "restore")
    assert len(safety) == 1
    with safety[0]["path"].open("rb") as source, backups.prepared_restore(source, app.config["DATABASE"]) as (copy, _):
        assert rows(copy)["tasks"] == after_edit["tasks"]
    assert "Datos restaurados" in client.get(result.location).text
    assert stale.post(task_path + "/organizacion", data=dict(
        csrf=stale_csrf, field="state", state="En espera")).status_code == 409
    refreshed_csrf = csrf(stale)
    assert refreshed_csrf != stale_csrf
    assert stale.post(task_path + "/organizacion", data=dict(
        csrf=stale_csrf, field="state", state="En espera")).status_code == 400
    assert client.get(task_path).status_code == 200
    assert create_app(app.config["DATABASE"], lambda: instant[0]).test_client().get(task_path).status_code == 200


def test_destination_is_tested_before_saving_and_separates_profiles(app, client, tmp_path, instant, monkeypatch):
    token = csrf(client)
    original = entries(app)[0]["path"]
    target = tmp_path / "sincronizadas"
    assert client.post("/configuracion/copias/destino", data=dict(
        csrf=token, directory=str(target))).status_code == 303
    assert original.exists()
    with closing(connect(app.config["DATABASE"])) as db:
        assert backups.setting(db, "backup_directory") == str(target)
        assert backups.directory(db, app.config["DATABASE"]).parent == target
    second = create_app(tmp_path / "otro" / "gelm.sqlite3", lambda: instant[0])
    other = second.test_client()
    assert other.post("/configuracion/copias/destino", data=dict(
        csrf=csrf(other), directory=str(target))).status_code == 303
    with closing(connect(second.config["DATABASE"])) as db:
        assert backups.directory(db, second.config["DATABASE"]) != entries(app)[0]["path"].parent
    original_snapshot = backups.snapshot

    def fail(*args, **kwargs):
        raise OSError("disco lleno")

    monkeypatch.setattr(backups, "snapshot", fail)
    response = client.post("/configuracion/copias/destino", data=dict(
        csrf=token, directory=str(tmp_path / "imposible")))
    assert response.status_code == 503
    assert str(tmp_path / "imposible") in response.text
    with closing(connect(app.config["DATABASE"])) as db:
        assert backups.setting(db, "backup_directory") == str(target)
    monkeypatch.setattr(backups, "snapshot", original_snapshot)
    assert client.post("/configuracion/copias/destino", data=dict(
        csrf=token, directory="relativa")).status_code == 422


def test_retention_keeps_seven_days_four_weeks_and_all_safety_and_manual_copies(app, instant):
    path = app.config["DATABASE"]
    with closing(connect(path)) as db:
        manual = backups.create(db, path, instant[0])
        for day in range(45):
            backups.daily(db, path, instant[0] + timedelta(days=day))
        automatic = backups.catalog(db, path)
        daily = [entry for entry in automatic if entry["kind"] == "auto"]
        newest = instant[0].date() + timedelta(days=44)
        assert {newest - timedelta(days=day) for day in range(7)} <= {
            date.fromisoformat(entry["day"]) for entry in daily}
        assert len({date.fromisoformat(entry["day"]).isocalendar()[:2] for entry in daily}) == 4
        assert len(daily) <= 11
        assert manual in {entry["id"] for entry in automatic}


@pytest.mark.parametrize("damage", ["not_zip", "checksum", "future", "manifest", "extra_file"])
def test_invalid_backup_never_changes_live_data(app, client, damage):
    token = csrf(client)
    archive = entries(app)[0]["path"].read_bytes()
    if damage == "not_zip":
        archive = b"no es una copia"
    elif damage == "checksum":
        archive = changed_archive(archive, database=b"damaged")
    elif damage == "future":
        archive = changed_archive(archive, metadata=dict(schema_version=999))
    elif damage == "manifest":
        archive = changed_archive(archive, metadata=dict(created_at="sin fecha"))
    else:
        target = io.BytesIO(archive)
        with zipfile.ZipFile(target, "a") as output:
            output.writestr("../fuera.txt", "no extraer")
        archive = target.getvalue()
    before = app.config["DATABASE"].read_bytes()
    assert restore(client, token, archive).status_code == 422
    assert app.config["DATABASE"].read_bytes() == before
    assert entries(app, "restore") == []
    assert list(app.config["DATABASE"].parent.glob(".gelm-restore-*")) == []


def test_missing_confirmation_and_csrf_are_rejected(client):
    token = csrf(client)
    assert client.post("/configuracion/copias/crear").status_code == 400
    assert client.post("/configuracion/copias/restaurar", data=dict(csrf=token)).status_code == 422
    assert client.get("/configuracion/copias/invalid.gelm/descargar").status_code == 404


def test_automatic_failure_is_visible_logged_and_can_be_retried(app, client, monkeypatch, caplog):
    original = backups.snapshot

    def fail(*args, **kwargs):
        raise OSError("sin espacio")

    monkeypatch.setattr(backups, "snapshot", fail)
    response = client.get("/")
    assert response.status_code == 200
    assert "No se pudo completar la copia automática" in response.text
    assert "sin espacio" in caplog.text
    assert entries(app) == []
    monkeypatch.setattr(backups, "snapshot", original)
    token = csrf(client)
    assert client.post("/configuracion/copias/reintentar", data=dict(csrf=token)).status_code == 303
    assert "No se pudo completar la copia automática" not in client.get("/").text
    assert len(entries(app, "auto")) == 1


def test_restore_refuses_without_safety_backup_and_rolls_back_copy_errors(app, client, draft, instant, monkeypatch):
    client.post("/tareas", data=draft())
    token = csrf(client)
    original = backups.snapshot
    archive = entries(app)[0]["path"].read_bytes()
    before = rows(app.config["DATABASE"])

    def fail(*args, **kwargs):
        raise OSError("no hay espacio")

    monkeypatch.setattr(backups, "snapshot", fail)
    assert restore(client, token, archive).status_code == 503
    assert rows(app.config["DATABASE"]) == before
    monkeypatch.setattr(backups, "snapshot", original)
    path = app.config["DATABASE"]
    with backups.prepared_restore(io.BytesIO(archive), path) as (copied, _), closing(connect(path)) as db:
        db.set_authorizer(lambda action, table, column, schema, trigger:
                          sqlite3.SQLITE_DENY if action == sqlite3.SQLITE_INSERT and table == "items"
                          else sqlite3.SQLITE_OK)
        with pytest.raises(sqlite3.DatabaseError):
            backups.restore(db, path, copied, instant[0])
        db.set_authorizer(None)
        assert db.execute("PRAGMA foreign_keys").fetchone()[0] == 1
    assert rows(path) == before
    assert len(entries(app, "restore")) == 1


def test_inflight_write_detects_restore_even_after_csrf_was_checked(app, client, instant):
    csrf(client)
    path = app.config["DATABASE"]
    archive = entries(app)[0]["path"].read_bytes()
    with backups.prepared_restore(io.BytesIO(archive), path) as (copied, _), closing(connect(path)) as db:
        with app.test_request_context("/tareas", method="POST"):
            g.database_revision = ""
            backups.restore(db, path, copied, instant[0])
            with pytest.raises(Conflict, match="restaurado"):
                with write(db):
                    db.execute("UPDATE settings SET value='1' WHERE key='memory_enabled'")
        assert backups.setting(db, "memory_enabled") == "0"


def test_migration_creates_original_backup_and_stops_if_it_cannot(app, tmp_path, instant, monkeypatch):
    path = tmp_path / "anterior.sqlite3"
    migrations = sorted((Path(__file__).parents[1] / "gelm" / "migrations").glob("*.sql"))
    with closing(connect(path)) as db:
        for script in migrations[:-1]:
            db.executescript(script.read_text())
        db.execute(f"PRAGMA user_version={len(migrations) - 1}")
        db.execute("""INSERT INTO memory_entries (id,title,body,links,created_at,updated_at)
                      VALUES ('m','Antes de migrar','Contexto','','2026-11-20','2026-11-20')""")
    before_bytes, before_rows = path.read_bytes(), rows(path)
    upgraded = create_app(path, lambda: instant[0])
    copies = entries(upgraded, "migration")
    assert len(copies) == 1
    with zipfile.ZipFile(copies[0]["path"]) as archive:
        assert json.loads(archive.read("manifest.json"))["schema_version"] == len(migrations) - 1
        raw = tmp_path / "copia-anterior.sqlite3"
        raw.write_bytes(archive.read("gelm.sqlite3"))
    assert rows(raw) == before_rows
    with copies[0]["path"].open("rb") as source, backups.prepared_restore(source, path) as (compatible, _):
        assert backups.validate_database(compatible) == SCHEMA_VERSION
        assert rows(compatible)["memory_entries"] == before_rows["memory_entries"]
    failed = tmp_path / "sin-copia.sqlite3"
    failed.write_bytes(before_bytes)

    def fail(*args, **kwargs):
        raise OSError("sin espacio")

    monkeypatch.setattr(backups, "snapshot", fail)
    with pytest.raises(RuntimeError, match="No se actualizó"):
        create_app(failed)
    assert failed.read_bytes() == before_bytes


@pytest.mark.parametrize("damage", ["future", "schema", "foreign_key", "corrupt"])
def test_rejects_bad_database_even_with_matching_sha256(app, client, tmp_path, damage):
    token = csrf(client)
    archive = entries(app)[0]["path"].read_bytes()
    copied = tmp_path / "alterada.sqlite3"
    with zipfile.ZipFile(io.BytesIO(archive)) as source:
        copied.write_bytes(source.read("gelm.sqlite3"))
    version = SCHEMA_VERSION
    if damage == "corrupt":
        copied.write_bytes(b"not sqlite")
    else:
        with closing(sqlite3.connect(copied, isolation_level=None)) as db:
            if damage == "future":
                db.execute("PRAGMA user_version=999")
                version = 999
            elif damage == "schema":
                db.execute("CREATE TABLE unrelated(secret TEXT)")
            else:
                db.execute("""INSERT INTO notes (id,task_id,text,created_day,created_at)
                              VALUES ('bad','missing','','','')""")
    content = copied.read_bytes()
    altered = changed_archive(archive, database=content, metadata=dict(
        sha256=hashlib.sha256(content).hexdigest(), schema_version=version))
    before = app.config["DATABASE"].read_bytes()
    assert restore(client, token, altered).status_code == 422
    assert app.config["DATABASE"].read_bytes() == before


def test_recover_to_new_directory_when_original_database_is_unreadable(app, client, tmp_path):
    csrf(client)
    archive = entries(app)[0]["path"].read_bytes()
    broken = tmp_path / "rota" / "gelm.sqlite3"
    broken.parent.mkdir()
    broken.write_bytes(b"datos averiados que no se deben destruir")
    before = broken.read_bytes()
    with pytest.raises(backups.BackupError, match="directorio nuevo"):
        backups.recover(io.BytesIO(archive), broken)
    assert broken.read_bytes() == before
    target = tmp_path / "recuperada" / "gelm.sqlite3"
    backups.recover(io.BytesIO(archive), target)
    assert backups.validate_database(target) == SCHEMA_VERSION
    assert create_app(target).test_client().get("/").status_code == 200
    assert broken.read_bytes() == before
    with closing(connect(target)) as db:
        assert backups.setting(db, "backup_directory") == ""
        assert backups.setting(db, "session_key") != app.config["SECRET_KEY"]


def test_cli_recovery_requires_new_explicit_directory(app, client, tmp_path, monkeypatch):
    from types import SimpleNamespace

    from gelm import __main__ as cli

    csrf(client)
    source = entries(app)[0]["path"]
    monkeypatch.setattr("sys.argv", ["gelm", "--restaurar", str(source)])
    with pytest.raises(SystemExit) as failure:
        cli.main()
    assert failure.value.code == 2
    target = tmp_path / "recuperacion-cli"
    monkeypatch.setattr("sys.argv", ["gelm", "--datos", str(target), "--restaurar", str(source)])
    monkeypatch.setattr(cli, "create_server", lambda *args, **kwargs:
                        SimpleNamespace(effective_port=8765, run=lambda: None))
    cli.main()
    assert backups.validate_database(target / "gelm.sqlite3") == SCHEMA_VERSION


def test_snapshot_includes_uncheckpointed_wal_data(app, instant):
    path = app.config["DATABASE"]
    with closing(connect(path)) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA wal_autocheckpoint=0")
        with write(db):
            db.execute("INSERT INTO settings VALUES ('wal_context', 'Debe recuperarse')")
        assert path.with_name(path.name + "-wal").stat().st_size > 0
        name = backups.create(db, path, instant[0])
        archive = backups.directory(db, path) / name
        with archive.open("rb") as source, backups.prepared_restore(source, path) as (copied, _):
            with closing(connect(copied)) as restored:
                assert backups.setting(restored, "wal_context") == "Debe recuperarse"


def test_unreadable_copy_is_reported_without_deleting_it(app, client, instant, monkeypatch):
    from gelm import backup_web

    csrf(client)
    copy = entries(app)[0]
    copy["path"].write_bytes(b"copia averiada")
    instant[0] += timedelta(days=8)
    response = client.get("/configuracion/copias")
    assert response.status_code == 200
    assert "Se conserva sin eliminar" in response.text
    assert copy["path"].exists()
    readable = entries(app, "auto")[0]

    def fail(*args, **kwargs):
        raise PermissionError("sin permiso")

    monkeypatch.setattr(backup_web, "send_file", fail)
    result = client.get(f"/configuracion/copias/{readable['id']}/descargar")
    assert result.status_code == 503
    assert "No se pudo descargar" in result.text
