import re
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import timedelta
from pathlib import Path
from threading import Barrier
from uuid import uuid4

import pytest

from gelm import backups, create_app, followups, tasks
from gelm.db import connect


def reopening(client, path, csrf, **changes):
    page = client.get(path + "/reabrir")
    assert page.status_code == 200
    revision = re.search('name="revision" value="([^"]+)"', page.text)[1]
    form = dict(csrf=csrf, revision=revision, due="2026-11-25", review_day="")
    if 'name="state"' in page.text:
        form["state"] = "En proceso"
    return form | changes


@pytest.fixture(params=["task", "followup"])
def closed_record(request, app, client, draft):
    data = draft(item_title=[], item_description=[], item_planned=[], priority="Importante")
    if request.param == "followup":
        path = client.post("/seguimiento/nuevo", data=dict(
            csrf=data["csrf"], key=uuid4().hex, title="Esperar acuerdo",
            review_day="2026-11-20")).location
        with closing(connect(app.config["DATABASE"])) as db:
            db.execute("UPDATE tasks SET state='En proceso' WHERE id=?", (path.rsplit("/", 1)[1],))
    else:
        path = client.post("/tareas", data=data).location
    assert client.post(path + "/finalizar", data={"csrf": data["csrf"]}).status_code == 303
    return path, data["csrf"], request.param


def test_reopen_preserves_identity_and_records_each_cycle(app, client, closed_record, instant):
    path, csrf, kind = closed_record
    task_id = path.rsplit("/", 1)[1]
    with closing(connect(app.config["DATABASE"])) as db:
        before = dict(tasks.get_task(db, task_id))
    instant[0] += timedelta(days=2)
    page = client.get(path + "/reabrir").text
    assert ('name="state"' not in page) == (kind == "followup")
    assert ('<option selected>Pendiente</option>' in page) == (kind == "task")
    date_field = "review_day" if kind == "followup" else "due"
    assert f'name="{date_field}" value=""' in page
    form = reopening(client, path, csrf)
    assert client.post(path + "/reabrir", data=form).location == path
    assert client.post(path + "/reabrir", data=form).status_code == 409
    with closing(connect(app.config["DATABASE"])) as db:
        after = tasks.get_task(db, task_id)
        for field in ("id", "created_at", "created_day", "title", "description", "priority", "is_followup"):
            assert after[field] == before[field]
        assert after["finished_at"] is None and after["finished_day"] is None
        assert after["state"] == "En proceso" and after["review_day"] is None
        assert after["due"] == (None if kind == "followup" else form["due"])
        assert [row[0] for row in db.execute(
            "SELECT action FROM task_completion_history WHERE task_id=? ORDER BY id", (task_id,))] == [
                "completed", "reopened"]
    assert client.post(path + "/finalizar", data={"csrf": csrf}).status_code == 303
    assert client.post(path + "/reabrir", data=form).status_code == 409
    again = reopening(client, path, csrf, review_day="2026-11-22")
    assert client.post(path + "/reabrir", data=again).status_code == 303
    history = client.get(path + "?vista=historial").text
    assert history.count(" · Reabierto" if kind == "followup" else " · Reabierta") == 2
    assert history.count(" · Cerrado" if kind == "followup" else " · Finalizada") == 2
    if kind == "followup":
        assert path in client.get("/").text


def test_task_reopening_keeps_checklist_notes_and_old_reminders_inactive(app, client, draft, instant):
    data = draft(priority="Urgente", due="2026-11-21")
    path = client.post("/tareas", data=data).location
    items = re.findall('data-item="([^"]+)"', client.get(path).text)
    csrf = {"csrf": data["csrf"]}
    pending = []
    for item_id, title in (("", "Aviso antiguo de tarea"), (items[0], "Aviso antiguo de elemento"),
                           ("", "Aviso ya atendido"), ("", "Aviso descartado")):
        rid = uuid4().hex
        pending.append(rid)
        assert client.post(path + "/recordatorios", data=csrf | dict(
            key=rid, text=title, day="2026-11-20", item_id=item_id)).status_code == 303
    assert client.post(path + f"/recordatorios/{pending[2]}/atender",
                       data=csrf | dict(note="Conversación conservada")).status_code == 303
    assert client.post(f"/recordatorios/{pending[3]}/descartar",
                       data=csrf | dict(revision="0", note="No procede")).status_code == 303
    assert client.post(path + f"/elementos/{items[0]}/completar", data=csrf).status_code == 303
    assert client.post(path + f"/elementos/{items[1]}/retirar",
                       data=csrf | dict(reason="Ya no hace falta")).status_code == 303
    assert client.post(path + "/finalizar", data=csrf).status_code == 303
    with closing(connect(app.config["DATABASE"])) as db:
        before = {table: [tuple(row) for row in db.execute(f"SELECT * FROM {table}")]
                  for table in ("items", "notes", "item_completion_history")}
    instant[0] += timedelta(days=3)
    form = reopening(client, path, data["csrf"])
    assert client.post(path + "/reabrir", data=form).status_code == 303
    with closing(connect(app.config["DATABASE"])) as db:
        for table, rows in before.items():
            assert [tuple(row) for row in db.execute(f"SELECT * FROM {table}")] == rows
        reminders = {row["id"]: row for row in db.execute("SELECT * FROM reminder_status")}
        assert all(reminders[rid]["inactive_day"] == "2026-11-20" for rid in pending[:2])
        assert reminders[pending[2]]["attended_day"] == "2026-11-20"
        assert reminders[pending[3]]["discarded_day"] == "2026-11-20"
        completed_at = db.execute("SELECT finished_at FROM items WHERE id=?", (items[0],)).fetchone()[0]
    assert path not in client.get("/").text
    assert client.post(path + f"/elementos/{items[0]}/desmarcar",
                       data=csrf | dict(completed_at=completed_at)).status_code == 303
    focus = client.get("/").text
    assert "Aviso antiguo" not in focus and items[0] in focus
    assert client.post(path + f"/recordatorios/{pending[0]}/atender", data=csrf).status_code == 409
    assert client.post(path + "/recordatorios", data=csrf | dict(
        key=uuid4().hex, text="Aviso nuevo", day="2026-11-23")).status_code == 303
    assert "Aviso nuevo" in client.get("/").text
    assert "Conversación conservada" in client.get(path + "?vista=notas").text
    assert client.post(path + "/finalizar", data=csrf).status_code == 409


@pytest.mark.parametrize("damage,status", [("state", 422), ("stale", 409), ("missing", 409)])
def test_invalid_reopening_cannot_change_closed_record(app, client, closed_record, damage, status):
    path, csrf, _ = closed_record
    form = reopening(client, path, csrf)
    if damage == "state":
        form["state"] = "Desconocido"
    elif damage == "stale":
        form["revision"] = "999"
    else:
        del form["revision"]
    before = app.config["DATABASE"].read_bytes()
    result = client.post(path + "/reabrir", data=form)
    assert result.status_code == status
    assert app.config["DATABASE"].read_bytes() == before
    if status == 422:
        assert 'name="due" value="2026-11-25"' in result.text or 'name="review_day" value=""' in result.text


@pytest.mark.parametrize("kind,value", [("task", ""), ("task", "2026-11-19"),
                                       ("task", "2026-02-30"), ("followup", "invalid")])
def test_reopening_date_validation_preserves_form(app, client, draft, kind, value):
    data = draft(item_title=[], item_description=[], item_planned=[])
    if kind == "followup":
        path = client.post("/seguimiento/nuevo", data=dict(
            csrf=data["csrf"], key=uuid4().hex, title="Esperar respuesta")).location
    else:
        path = client.post("/tareas", data=data).location
    assert client.post(path + "/finalizar", data={"csrf": data["csrf"]}).status_code == 303
    form = reopening(client, path, data["csrf"])
    form["review_day" if kind == "followup" else "due"] = value
    before = app.config["DATABASE"].read_bytes()
    result = client.post(path + "/reabrir", data=form)
    assert result.status_code == 422
    assert ('<option selected>En proceso</option>' in result.text) == (kind == "task")
    assert f'name="{"review_day" if kind == "followup" else "due"}" value="{value}"' in result.text
    assert app.config["DATABASE"].read_bytes() == before


def test_reopening_respects_closed_dependents_and_stale_close_form(app, client, draft, closed_record):
    path, csrf, _ = closed_record
    dependent = client.post("/tareas", data=draft(title="Entregar resultado", item_title=[],
                                                 item_description=[], item_planned=[])).location
    assert client.post(dependent + "/vinculos/task",
                       data=dict(csrf=csrf, prerequisite=path.rsplit("/", 1)[1])).status_code == 303
    assert client.post(dependent + "/finalizar", data={"csrf": csrf}).status_code == 303
    form = reopening(client, path, csrf)
    failed = client.post(path + "/reabrir", data=form)
    assert failed.status_code == 409 and "Reabre primero" in failed.text and "Entregar resultado" in failed.text
    assert client.post(dependent + "/reabrir", data=reopening(client, dependent, csrf)).status_code == 303
    assert client.post(path + "/reabrir", data=form).status_code == 303
    assert client.post(dependent + "/finalizar", data={"csrf": csrf}).status_code == 409
    assert client.post(path + "/finalizar", data=dict(csrf=csrf, revision="0")).status_code == 409
    assert client.get(path + "/reabrir").status_code == 409
    with closing(connect(app.config["DATABASE"])) as db:
        assert tasks.get_task(db, path.rsplit("/", 1)[1])["finished_day"] is None
    for record in (path, dependent):
        assert client.post(record + "/finalizar", data={"csrf": csrf}).status_code == 303
    with closing(connect(app.config["DATABASE"])) as db:
        db.execute("UPDATE task_dependencies SET withdrawn_day='2026-11-20', reason='No es requisito'")
    assert client.post(path + "/reabrir", data=reopening(client, path, csrf)).status_code == 303
    with closing(connect(app.config["DATABASE"])) as db:
        assert tasks.get_task(db, dependent.rsplit("/", 1)[1])["finished_day"] is not None


def test_reopening_history_failure_rolls_back_everything_and_preserves_form(app, client, closed_record):
    path, csrf, kind = closed_record
    task_id = path.rsplit("/", 1)[1]
    form = reopening(client, path, csrf)
    with closing(connect(app.config["DATABASE"])) as db:
        db.execute("""INSERT INTO reminders(id,task_id,text,initial_day,day)
                      VALUES ('old',?,'Aviso anterior','2026-11-20','2026-11-20')""", (task_id,))
        db.execute("""CREATE TRIGGER fail_reopening BEFORE INSERT ON task_completion_history
                      WHEN NEW.action='reopened' BEGIN SELECT RAISE(ABORT,'test rollback'); END""")
        before = {table: [tuple(row) for row in db.execute(f"SELECT * FROM {table}")]
                  for table in ("tasks", "reminders", "task_completion_history")}
        failed = client.post(path + "/reabrir", data=form)
        assert failed.status_code == 503 and "No se guardó la reapertura" in failed.text
        assert f'name="revision" value="{form["revision"]}"' in failed.text
        assert ('<option selected>En proceso</option>' in failed.text) == (kind == "task")
        for table, rows in before.items():
            assert [tuple(row) for row in db.execute(f"SELECT * FROM {table}")] == rows
        db.execute("DROP TRIGGER fail_reopening")
    assert client.post(path + "/reabrir", data=form).status_code == 303


def test_concurrent_reopening_records_once(app, client, closed_record):
    path, csrf, _ = closed_record
    form = reopening(client, path, csrf)
    cookie = client.get_cookie("session")
    ready = Barrier(2)

    def submit():
        other = app.test_client()
        other.set_cookie("session", cookie.value)
        ready.wait(timeout=5)
        return other.post(path + "/reabrir", data=form).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = [pool.submit(submit) for _ in range(2)]
        assert sorted(result.result() for result in results) == [303, 409]
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT count(*) FROM task_completion_history WHERE action='reopened'").fetchone()[0] == 1
    assert client.post(path + "/reabrir", data={}).status_code == 400
    assert client.get("/tareas/missing/reabrir").status_code == 404


def test_closure_and_history_are_atomic_after_reopening(app, client, closed_record):
    path, csrf, _ = closed_record
    assert client.post(path + "/reabrir", data=reopening(client, path, csrf)).status_code == 303
    with closing(connect(app.config["DATABASE"])) as db:
        db.execute("""CREATE TRIGGER fail_closure BEFORE INSERT ON task_completion_history
                      WHEN NEW.action='completed' BEGIN SELECT RAISE(ABORT,'test rollback'); END""")
        assert client.post(path + "/finalizar", data={"csrf": csrf}).status_code == 503
        assert tasks.get_task(db, path.rsplit("/", 1)[1])["finished_day"] is None
        assert db.execute("SELECT count(*) FROM task_completion_history").fetchone()[0] == 2
        db.execute("DROP TRIGGER fail_closure")
    for _ in range(2):
        assert client.post(path + "/finalizar", data={"csrf": csrf}).status_code == 303
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT count(*) FROM task_completion_history").fetchone()[0] == 3


def test_upgrade_keeps_existing_closures_without_inventing_timestamps(tmp_path, draft, instant):
    path = tmp_path / "previous.sqlite3"
    scripts = sorted((Path(__file__).parents[1] / "gelm" / "migrations").glob("*.sql"))
    with closing(connect(path)) as db:
        for script in scripts:
            if script.name < "023":
                db.executescript(script.read_text())
        db.execute("PRAGMA user_version=22")
        task = tasks.create_task(db, tasks.read_draft(draft(
            due="2026-11-22", item_planned=["2026-11-20", "2026-11-22"])), instant[0])
        followup = followups.create(db, dict(key=uuid4().hex, title="Asunto previo"), instant[0])
        db.execute("UPDATE tasks SET finished_at=?, finished_day=? WHERE id=?",
                   (instant[0].isoformat(), "2026-11-20", task))
        db.execute("UPDATE tasks SET finished_day='2026-11-20' WHERE id=?", (followup,))
        before = [dict(row) for row in db.execute("SELECT * FROM tasks ORDER BY id")]
    migrated = create_app(path, lambda: instant[0])
    create_app(path, lambda: instant[0])
    with closing(connect(path)) as db:
        assert [dict(row) for row in db.execute("SELECT * FROM tasks ORDER BY id")] == before
        history = {row["task_id"]: row for row in db.execute("SELECT * FROM task_completion_history")}
        assert set(history) == {task, followup}
        assert history[task]["at"] == instant[0].isoformat()
        assert history[followup]["at"] is None
        assert all(row["action"] == "completed" and row["day"] == "2026-11-20" for row in history.values())
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
    assert backups.validate_database(path) == len(scripts)
    client = migrated.test_client()
    csrf = re.search('name="csrf" value="([^"]+)"', client.get(f"/tareas/{task}").text)[1]
    form = reopening(client, f"/tareas/{task}", csrf, due="2026-11-20")
    failed = client.post(f"/tareas/{task}/reabrir", data=form)
    assert failed.status_code == 422 and "El compromiso debe cubrir las previsiones" in failed.text


def test_backup_restore_and_deletion_include_reopening_data(app, client, closed_record, instant):
    path, csrf, _ = closed_record
    task_id = path.rsplit("/", 1)[1]
    with closing(connect(app.config["DATABASE"])) as db:
        db.execute("""INSERT INTO reminders(id,task_id,text,initial_day,day)
                      VALUES ('old',?,'Aviso anterior','2026-11-20','2026-11-20')""", (task_id,))
    assert client.post(path + "/reabrir", data=reopening(client, path, csrf)).status_code == 303
    with closing(connect(app.config["DATABASE"])) as db:
        history = [tuple(row) for row in db.execute("SELECT * FROM task_completion_history")]
        name = backups.create(db, app.config["DATABASE"], instant[0])
        archive = backups.directory(db, app.config["DATABASE"]) / name
        db.execute("UPDATE tasks SET title='Cambio posterior' WHERE id=?", (task_id,))
        with archive.open("rb") as source, backups.prepared_restore(source, app.config["DATABASE"]) as (copy, _):
            backups.restore(db, app.config["DATABASE"], copy, instant[0])
        assert [tuple(row) for row in db.execute("SELECT * FROM task_completion_history")] == history
        assert db.execute("SELECT inactive_day FROM reminders WHERE id='old'").fetchone()[0] == "2026-11-20"
    csrf = re.search('name="csrf" value="([^"]+)"', client.get(path).text)[1]
    assert client.post("/eliminar/task/" + task_id, data=dict(csrf=csrf, confirm="yes")).status_code == 303
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT count(*) FROM task_completion_history").fetchone()[0] == 0
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
