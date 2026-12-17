import re
import sqlite3
from contextlib import closing
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import pytest

from gelm import conversations, create_app, reminders, tags, tasks
from gelm.db import connect


def test_reminders_lifecycle(client, draft, instant, app):
    data = draft(due="2026-11-25", item_planned=["2026-11-25", "2026-11-25"])
    path = client.post("/tareas", data=data).location
    eid = re.search('data-item="([^"]+)"', client.get(path).text)[1]
    form = {"csrf": data["csrf"]}

    def schedule(text, target, day):
        payload = form | dict(key=uuid4().hex, text=text, item_id=target, day=day)
        for _ in range(2):
            assert client.post(path + "/recordatorios", data=payload).status_code == 303

    schedule("Consultar disponibilidad", eid, "2026-11-21")
    schedule("Confirmar hora", eid, "2026-11-21")
    schedule("Revisar el encargo", "", "2026-11-25")
    assert path not in client.get("/").text
    instant[0] += timedelta(days=2)
    html = client.get("/").text
    assert html.count('data-task="') == 1 and html.count("Consultar disponibilidad") == 1
    assert "Confirmar hora" in html and "Revisar el encargo" not in html
    detail = client.get(path + "?vista=notas").text
    # Match each action by its own reminder, independent of display order.
    def action(text, verb):
        rid = re.search(r'data-reminder="([^"]+)"[^>]*>\s*<h3>' + text, detail)[1]
        return f"{path}/recordatorios/{rid}/{verb}"

    snooze = action("Confirmar hora", "posponer")
    assert client.post(snooze, data=form | {"day": "2026-11-21"}).status_code == 422
    assert client.post(snooze, data=form | {"day": "2026-11-24"}).status_code == 303
    assert "Confirmar hora" not in client.get("/").text
    for _ in range(2):
        assert client.post(action("Consultar disponibilidad", "atender"),
                           data=form | {"note": "Entrega confirmada"}).status_code == 303
    assert path not in client.get("/").text
    manual = form | dict(key=uuid4().hex, text="Nota independiente")
    for _ in range(2):
        assert client.post(path + "/notas", data=manual).status_code == 303
    instant[0] += timedelta(days=3)
    assert "Confirmar hora" in client.get("/").text
    assert "Vence hoy" in client.get("/").text
    assert client.post(path + "/recordatorios", data=form | dict(key=uuid4().hex, text="Aviso", day="bad")).status_code == 422
    client.post(f"{path}/elementos/{eid}/completar", data=form)
    assert "Confirmar hora" not in client.get("/").text
    assert "Revisar el encargo" in client.get("/").text
    assert "Sin efecto" in client.get(path + "?vista=notas").text
    assert client.post(action("Confirmar hora", "atender"), data=form).status_code == 409
    for item in re.findall('data-item="([^"]+)"', client.get(path).text):
        client.post(f"{path}/elementos/{item}/completar", data=form)
    client.post(path + "/finalizar", data=form)
    reopened = create_app(app.config["DATABASE"], lambda: instant[0]).test_client()
    history = reopened.get(path + "?vista=notas").text
    assert history.count("Entrega confirmada") == history.count("Nota independiente") == 1
    assert history.count("Sin efecto") == 2 and "Atendido" in history
    assert path not in reopened.get("/").text


def test_wrong_owner_and_optional_note(client, draft):
    data = draft()
    first = client.post("/tareas", data=data).location
    second = client.post("/tareas", data=draft()).location
    eid = re.search('data-item="([^"]+)"', client.get(first).text)[1]
    form = {"csrf": data["csrf"]}
    rid = uuid4().hex
    payload = form | dict(key=rid, text="Comprobar", day=data["due"], item_id=eid)
    assert client.post(second + "/recordatorios", data=payload).status_code == 404
    assert client.post(first + "/recordatorios", data=payload).status_code == 303
    assert client.post(f"{second}/recordatorios/{rid}/atender", data=form).status_code == 404
    assert client.post(f"{first}/recordatorios/{rid}/atender", data=form).status_code == 303
    assert "Al atender «" not in client.get(first + "?vista=notas").text
    html = client.get("/").text
    assert "Recordatorio para hoy" not in html and "Previsto hoy" in html


def test_upgrade_existing_database(tmp_path, instant, scenarios):
    import sqlite3
    from contextlib import closing
    from pathlib import Path
    from gelm.tasks import create_task, empty_draft

    path = tmp_path / "old.sqlite3"
    scripts = Path(__file__).resolve().parents[1] / "gelm" / "migrations"
    with closing(sqlite3.connect(path)) as db:
        for version in (1, 2):
            db.executescript(next(scripts.glob(f"{version:03d}_*.sql")).read_text())
        db.execute("PRAGMA user_version=2")
        task = empty_draft() | scenarios[0]
        task["rows"] = task.pop("items")
        tid = create_task(db, task, instant[0])
    app = create_app(path)
    client = app.test_client()
    detail = client.get("/tareas/" + tid)
    assert detail.status_code == 200 and task["title"] in detail.text
    assert "Programar recordatorio" in client.get("/tareas/" + tid + "?vista=notas").text
    assert all(item["title"] in detail.text for item in task["rows"])


def test_preview_shows_only_due_reminder_and_leaves_database_untouched(app, client, draft):
    app.config["FOCUS_PREVIEW"] = True
    data = draft(1)
    path = client.post("/tareas", data=data).location
    form = dict(csrf=data["csrf"], key=uuid4().hex, text="Comprobar el plazo", day="2026-11-21")
    assert client.post(path + "/recordatorios", data=form).status_code == 303
    before = app.config["DATABASE"].read_bytes()
    assert "Comprobar el plazo" not in client.get("/").text
    page = client.get("/desarrollo/focus/2026-11-21").text
    assert "Recordatorio para hoy · Comprobar el plazo" in page and path not in page
    assert "Recordatorio pendiente · Comprobar el plazo" in client.get("/desarrollo/focus/2026-11-22").text
    assert app.config["DATABASE"].read_bytes() == before


def record_form(client, **changes):
    html = client.get("/recordatorios/nuevo").text
    form = {name: re.search(f'name="{name}" value="([^"]+)"', html)[1] for name in ("csrf", "key")}
    return form | dict(text="Preguntar por la propuesta", day="2026-11-21", context="") | changes


def test_standalone_reminder_has_date_not_deadline_and_persists_until_attended(app, client, instant):
    form = record_form(client, context="Contexto https://example.com/consulta\n<script>no</script>")
    result = client.post("/recordatorios/nuevo", data=form)
    assert result.status_code == 303
    path = result.location
    assert client.post("/recordatorios/nuevo", data=form).location == path
    assert client.post("/recordatorios/nuevo", data=form | dict(text="Otro")).status_code == 409
    assert path in client.get("/recordatorios").text and form["text"] not in client.get("/").text
    detail = client.get(path).text
    assert 'href="https://example.com/consulta"' in detail and "&lt;script&gt;" in detail
    assert 'name="priority"' not in detail and 'name="due"' not in detail
    instant[0] += timedelta(days=1)
    focus = client.get("/").text
    assert form["text"] in focus and "Todo al día" not in focus and 'data-task="' not in focus
    instant[0] += timedelta(days=30)
    assert form["text"] in client.get("/").text
    restarted = create_app(app.config["DATABASE"], app.config["CLOCK"]).test_client()
    assert form["text"] in restarted.get("/").text
    assert client.post(path + "/atender", data=dict(
        csrf=form["csrf"], revision="0", note="Consulta realizada")).status_code == 303
    assert form["text"] not in client.get("/").text and "Consulta realizada" in client.get(path).text
    assert path in client.get("/recordatorios?estado=atendidos").text
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT COUNT(*) FROM tasks").fetchone()[0] == 0
        assert db.execute("SELECT COUNT(*) FROM notes").fetchone()[0] == 0
        assert reminders.get_record(db, form["key"])["record_note"] == "Consulta realizada"


def test_person_context_is_not_automatically_a_topic_and_sharing_does_not_duplicate(app, client, instant):
    with closing(connect(app.config["DATABASE"])) as db:
        person_id = conversations.add_person(db, "Ana")
        conversations.add_followup(db, person_id, uuid4().hex, None, "Asunto sin fecha", "2026-11-20")
        conversations.add_followup(db, person_id, uuid4().hex, None, "Otro asunto sin fecha", "2026-11-20")
    form = record_form(client, person_id=person_id)
    path = client.post("/recordatorios/nuevo", data=form).location
    person = f"/para-hablar/{person_id}"
    assert form["text"] not in client.get(person).text
    assert "2 asuntos pendientes" in client.get("/para-hablar").text
    assert client.post(path + "/editar", data=form | dict(revision="0", show_in_talk="1")).status_code == 303
    assert form["text"] in client.get(person).text and form["text"] not in client.get("/").text
    assert "3 asuntos pendientes" in client.get("/para-hablar").text
    instant[0] += timedelta(days=1)
    assert form["text"] in client.get("/").text
    result = client.post(path + "/atender", data=dict(
        csrf=form["csrf"], revision="1", note="Hablado con Ana", origin_person=person_id))
    assert result.location == person
    assert form["text"] not in client.get(person).text and form["text"] not in client.get("/").text
    assert "2 asuntos pendientes" in client.get("/para-hablar").text and "Hablado con Ana" in client.get(path).text
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT COUNT(*) FROM reminders").fetchone()[0] == 1
        assert db.execute("SELECT COUNT(*) FROM person_followups").fetchone()[0] == 2


def test_postpone_edit_date_discard_and_stale_tabs_never_overwrite(app, client):
    form = record_form(client, day="2026-11-20")
    path = client.post("/recordatorios/nuevo", data=form).location
    stale = dict(csrf=form["csrf"], revision="0")
    assert client.post(path + "/posponer", data=stale | dict(day="2026-11-20")).status_code == 422
    assert client.post(path + "/posponer", data=stale | dict(day="2026-11-23")).status_code == 303
    assert form["text"] not in client.get("/").text
    for action, extra in (("atender", {}), ("descartar", {}), ("editar", form), ("posponer", dict(day="2026-11-24"))):
        assert client.post(path + "/" + action, data=extra | stale).status_code == 409
    assert client.post(path + "/editar", data=form | dict(revision="1", day="2026-11-20")).status_code == 303
    assert form["text"] in client.get("/").text
    with closing(connect(app.config["DATABASE"])) as db:
        row = reminders.get_record(db, form["key"])
        revision = str(row["revision"])
        assert row["initial_day"] == "2026-11-20"
        assert [tuple(row) for row in db.execute(
            "SELECT old_day,new_day FROM postponements ORDER BY id")] == [
                ("2026-11-20", "2026-11-23"), ("2026-11-23", "2026-11-20")]
    assert client.post(path + "/descartar", data=dict(
        csrf=form["csrf"], revision=revision, note="Ya no procede")).status_code == 303
    assert "Ya no procede" in client.get(path).text and path in client.get("/recordatorios?estado=descartados").text
    assert form["text"] not in client.get("/").text
    assert client.post(path + "/atender", data=dict(csrf=form["csrf"], revision=revision)).status_code == 409


@pytest.mark.parametrize("changes", [dict(text=" "), dict(day="2026-02-30"), dict(day=""),
    dict(person_id="missing"), dict(show_in_talk="1"), dict(show_in_talk="invalid"), dict(key="invalid")])
def test_invalid_standalone_form_preserves_context_and_cannot_create(app, client, changes):
    form = record_form(client, context="No perder este borrador") | changes
    response = client.post("/recordatorios/nuevo", data=form)
    assert response.status_code == 422
    assert form["context"] in response.text and f'value="{form["key"]}"' in response.text
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT COUNT(*) FROM reminders").fetchone()[0] == 0


def test_record_routes_require_csrf_and_preview_is_read_only(app, client):
    form = record_form(client, context="Contexto solo lectura")
    path = client.post("/recordatorios/nuevo", data=form).location
    for endpoint in ("/recordatorios/nuevo", path + "/editar", path + "/atender", path + "/posponer", path + "/descartar"):
        assert client.post(endpoint, data={}).status_code == 400
    app.config["FOCUS_PREVIEW"] = True
    before = app.config["DATABASE"].read_bytes()
    assert form["text"] not in client.get("/desarrollo/focus/2026-11-20").text
    html = client.get("/desarrollo/focus/2026-11-21").text
    assert form["text"] in html and form["context"] in html and "Todo al día" not in html
    assert f'href="{path}"' not in html and f'action="{path}/' not in html
    assert app.config["DATABASE"].read_bytes() == before
    assert client.get("/recordatorios/missing").status_code == 404
    assert client.post(path + "/unknown", data=dict(csrf=form["csrf"])).status_code == 404


def test_storage_failure_is_logged_and_preserves_the_uncommitted_reminder(app, client, monkeypatch, caplog):
    form = record_form(client, context="Conservar este contexto")
    original = reminders.create_record

    def denied(db, values):
        db.set_authorizer(lambda action, table, column, schema, trigger:
                          sqlite3.SQLITE_DENY if action == sqlite3.SQLITE_INSERT and table == "reminders"
                          else sqlite3.SQLITE_OK)
        return original(db, values)

    monkeypatch.setattr(reminders, "create_record", denied)
    result = client.post("/recordatorios/nuevo", data=form)
    assert result.status_code == 503
    assert form["context"] in result.text and form["text"] in result.text
    assert "No se guardó" in result.text and "SQLITE_AUTH" in caplog.text
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT COUNT(*) FROM reminders").fetchone()[0] == 0


def test_linked_reminders_keep_target_rules_and_followup_suppression(app, client, draft, instant):
    task = client.post("/tareas", data=draft(
        due="2026-11-25", item_title=[], item_description=[], item_planned=[])).location
    form = record_form(client, text="Aviso de tarea", day="2026-11-20", task_id=task.rsplit("/", 1)[1])
    path = client.post("/recordatorios/nuevo", data=form).location
    focus = client.get("/").text
    assert 'data-task="' in focus and 'data-standalone-reminder="' not in focus
    assert client.post(path + "/editar", data=form | dict(task_id="", revision="0")).status_code == 422
    assert client.post(task + "/seguimiento", data=dict(csrf=form["csrf"], revision="0", review_day="")).status_code == 303
    assert form["text"] not in client.get("/").text
    assert client.post(task + "/finalizar", data=dict(csrf=form["csrf"])).status_code == 303
    assert path in client.get("/recordatorios?estado=sin-efecto").text
    assert client.post(path + "/atender", data=dict(csrf=form["csrf"], revision="0")).status_code == 409


def test_search_uses_literal_normalized_text_context_and_person(app, client):
    with closing(connect(app.config["DATABASE"])) as db:
        person_id = conversations.add_person(db, "Ana")
    form = record_form(client, text="Envío 100%", context="Revisar RECURSO", person_id=person_id)
    path = client.post("/recordatorios/nuevo", data=form).location
    for query in ("ENVI%CC%81O", "100%25", "recurso", "ANA"):
        assert path in client.get("/recordatorios?q=" + query).text
    assert path not in client.get("/recordatorios?q=_").text
    assert client.get("/recordatorios?estado=unknown").status_code == 422


def test_upgrade_v16_preserves_reminder_notes_postponements_tags_and_targets(tmp_path, instant, scenarios):
    path = tmp_path / "v16.sqlite3"
    scripts = Path(__file__).parents[1] / "gelm" / "migrations"
    pending, attended = uuid4().hex, uuid4().hex
    with closing(connect(path)) as db:
        db.execute("PRAGMA foreign_keys=OFF")
        for script in sorted(scripts.glob("*.sql")):
            if script.name[:3] < "020":
                db.executescript(script.read_text())
        db.execute("PRAGMA user_version=19")
        task = tasks.empty_draft() | scenarios[0]
        task["rows"] = task.pop("items")
        task_id = tasks.create_task(db, task, instant[0])
        item = db.execute("SELECT id FROM items LIMIT 1").fetchone()[0]
        db.execute("""INSERT INTO reminders VALUES (?,?,?,?,?,?,?)""",
                   (pending, task_id, item, "Recordar elemento", "2026-11-19", "2026-11-20", None))
        db.execute("INSERT INTO reminders VALUES (?,?,?,?,?,?,?)",
                   (attended, task_id, None, "Ya atendido", "2026-11-19", "2026-11-19", "2026-11-20"))
        reminders.insert_note(db, task_id, uuid4().hex, "Nota anterior", instant[0], attended)
        db.execute("""INSERT INTO postponements (reminder_id,changed_day,old_day,new_day)
                      VALUES (?,'2026-11-19','2026-11-19','2026-11-20')""", (pending,))
        tag = tags.get_or_create(db, "Anterior", "")
        db.execute("INSERT INTO tag_links VALUES ('reminder',?,?)", (pending, tag))
    upgraded = create_app(path, lambda: instant[0])
    assert upgraded.test_client().get("/recordatorios/" + pending).status_code == 200
    with closing(connect(path)) as db:
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []
        assert reminders.get_record(db, pending)["item_id"] == item
        assert reminders.get_record(db, attended)["record_note"] == "Nota anterior"
        assert len(reminders.delays_for_task(db, task_id)) == 1
        assert db.execute("SELECT entity_id FROM tag_links WHERE tag_id=?", (tag,)).fetchone()[0] == pending
        assert len(reminders.for_task(db, task_id)) == 2
        with pytest.raises(sqlite3.IntegrityError):
            db.execute("""INSERT INTO reminders (id,item_id,text,initial_day,day)
                          VALUES ('invalid',?,'Aviso','2026-11-20','2026-11-20')""", (item,))
