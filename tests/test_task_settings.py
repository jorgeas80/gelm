import re
import sqlite3
from contextlib import closing
from datetime import UTC, timedelta
from pathlib import Path

from gelm import create_app
from gelm.db import connect
from gelm.tasks import create_task, empty_draft


def content_form(client, path, csrf, **changes):
    detail = client.get(path).text
    version = re.search('name="previous_change" value="([^"]+)"', detail)[1]
    return dict(csrf=csrf, previous_change=version, **changes)


def test_manual_state_and_priority_control_focus(client, draft, instant):
    data = draft(due="2026-11-25", item_title=[], item_description=[], item_planned=[])
    detail = client.post("/tareas", data=data).location
    route = detail + "/organizacion"
    changes = dict(csrf=data["csrf"], state="En espera", priority="Urgente")
    assert detail not in client.get("/").text
    assert client.post(route, data=changes).status_code == 303
    assert detail not in client.get("/").text
    instant[0] += timedelta(days=5)
    focus = client.get("/").text
    assert detail in focus and "Urgente" in focus and "En espera" in focus and "Vence hoy" in focus
    assert client.post(route, data=changes | {"state": "Finalizada"}).status_code == 422
    assert client.post(route, data=changes | {"state": "En proceso"}).status_code == 303
    focus = client.get("/").text
    assert detail in focus and "Vence hoy" in focus and "En espera" not in focus
    assert "En proceso" in client.get(detail).text
    client.post(detail + "/finalizar", data=changes)
    assert client.post(route, data=changes).status_code == 409


def test_edit_content_preserves_task_and_checklist(app, client, draft, instant):
    data = draft()
    path = client.post("/tareas", data=data).location
    with closing(connect(app.config["DATABASE"])) as db:
        before = dict(db.execute("SELECT * FROM tasks").fetchone())
        items = db.execute("SELECT * FROM items ORDER BY position").fetchall()
    description = "\nContexto <script>literal</script>\nSegunda línea\n"
    form = content_form(client, path, data["csrf"], title="  <b>Entrega corregida</b>  ",
                        description=description)
    for _ in range(2):
        assert client.post(path + "/contenido", data=form).status_code == 303
    with closing(connect(app.config["DATABASE"])) as db:
        expected = before | {"title": "<b>Entrega corregida</b>", "description": description}
        assert dict(db.execute("SELECT * FROM tasks").fetchone()) == expected
        assert db.execute("SELECT * FROM items ORDER BY position").fetchall() == items
        history = db.execute("SELECT * FROM task_content_history").fetchall()
        assert len(history) == 1
        assert history[0]["old_title"] == data["title"]
        assert history[0]["new_title"] == expected["title"]
        assert history[0]["old_description"] == data["description"]
        assert history[0]["new_description"] == description
        assert history[0]["changed_at"] == instant[0].astimezone(UTC).isoformat()
        assert history[0]["changed_day"] == instant[0].date().isoformat()
    reopened = create_app(app.config["DATABASE"], lambda: instant[0]).test_client()
    assert "<h1>&lt;b&gt;Entrega corregida&lt;/b&gt;</h1>" in reopened.get(path).text
    for route in ("/", "/tareas"):
        page = reopened.get(route).text
        assert "&lt;b&gt;Entrega corregida&lt;/b&gt;" in page and data["title"] not in page
    detail = reopened.get(path).text
    assert "Historial de título y descripción" not in detail
    assert "Historial de título y descripción" in reopened.get(path + "?vista=historial").text
    assert "&lt;script&gt;literal&lt;/script&gt;" in detail and "<script>literal</script>" not in detail
    assert client.post("/tareas", data=data).location == path


def test_empty_title_preserves_form_without_writing(app, client, draft):
    data = draft()
    path = client.post("/tareas", data=data).location
    form = content_form(client, path, data["csrf"], title=" \t ", description="Contexto por guardar")
    before = app.config["DATABASE"].read_bytes()
    result = client.post(path + "/contenido", data=form)
    assert result.status_code == 422
    assert 'role="alert"' in result.text and "Introduce un título" in result.text
    assert "Contexto por guardar" in result.text
    assert 'name="previous_change" value="0"' in result.text
    assert app.config["DATABASE"].read_bytes() == before


def test_stale_content_form_and_unrelated_settings(app, client, draft):
    data = draft()
    path = client.post("/tareas", data=data).location
    first = content_form(client, path, data["csrf"], title="Primera corrección", description="Uno")
    stale = first | {"title": "Desde otra pestaña"}
    assert client.post(path + "/contenido", data=first).status_code == 303
    before = app.config["DATABASE"].read_bytes()
    assert client.post(path + "/contenido", data=stale).status_code == 409
    assert app.config["DATABASE"].read_bytes() == before
    current = content_form(client, path, data["csrf"], title=data["title"], description="")
    assert client.post(path + "/organizacion", data=dict(
        csrf=data["csrf"], state="En espera", priority="Urgente")).status_code == 303
    assert client.post(path + "/contenido", data=current).status_code == 303
    assert client.post(path + "/contenido", data=stale).status_code == 409
    with closing(connect(app.config["DATABASE"])) as db:
        task = db.execute("SELECT * FROM tasks").fetchone()
        assert task["title"] == data["title"] and task["description"] == ""
        assert task["state"] == "En espera" and task["priority"] == "Urgente"
        assert db.execute("SELECT count(*) FROM task_content_history").fetchone()[0] == 2


def test_content_edit_rejects_closed_missing_and_unprotected_requests(app, client, draft):
    data = draft(item_title=[], item_description=[], item_planned=[])
    path = client.post("/tareas", data=data).location
    form = content_form(client, path, data["csrf"], title="Nuevo título", description="")
    assert app.test_client().post(path + "/contenido", data=form).status_code == 400
    assert client.post(path + "/contenido", data=form | {"csrf": ""}).status_code == 400
    assert client.post("/tareas/inexistente/contenido", data=form).status_code == 404
    assert client.post(path + "/contenido", data=form).status_code == 303
    assert client.post(path + "/finalizar", data={"csrf": data["csrf"]}).status_code == 303
    before = app.config["DATABASE"].read_bytes()
    assert client.post(path + "/contenido", data=form | {"title": "No cambiar"}).status_code == 409
    assert app.config["DATABASE"].read_bytes() == before
    detail = client.get(path).text
    assert 'aria-label="Editar título"' not in detail
    assert "Historial de título y descripción" in client.get(path + "?vista=historial").text


def test_content_and_history_roll_back_together(app, client, draft):
    data = draft()
    path = client.post("/tareas", data=data).location
    form = content_form(client, path, data["csrf"], title="Corregido", description="Nuevo contexto")
    with closing(connect(app.config["DATABASE"])) as db:
        db.execute("""CREATE TRIGGER fail BEFORE UPDATE OF title ON tasks
                      BEGIN SELECT RAISE(ABORT, 'test rollback'); END""")
        assert client.post(path + "/contenido", data=form).status_code == 503
        task = db.execute("SELECT title, description FROM tasks").fetchone()
        assert tuple(task) == (data["title"], data["description"])
        assert db.execute("SELECT count(*) FROM task_content_history").fetchone()[0] == 0
        db.execute("DROP TRIGGER fail")
    assert client.post(path + "/contenido", data=form).status_code == 303


def test_upgrade_content_history_preserves_existing_tasks(tmp_path, instant, scenarios):
    path = tmp_path / "previous.sqlite3"
    scripts = Path(__file__).resolve().parents[1] / "gelm" / "migrations"
    with closing(sqlite3.connect(path)) as db:
        for script in sorted(scripts.glob("*.sql")):
            if script.name.startswith("017_"):
                break
            db.executescript(script.read_text())
        db.execute("PRAGMA user_version=16")
        draft = empty_draft() | scenarios[0]
        draft["rows"] = draft.pop("items")
        task_id = create_task(db, draft, instant[0])
    app = create_app(path)
    client = app.test_client()
    detail = client.get("/tareas/" + task_id).text
    assert draft["title"] in detail and 'aria-label="Editar título"' in detail
    with closing(connect(path)) as db:
        task = db.execute("SELECT * FROM tasks").fetchone()
        assert task["title"] == draft["title"] and task["description"] == draft["description"]
        assert task["due"] == draft["due"]
        assert db.execute("SELECT count(*) FROM task_content_history").fetchone()[0] == 0


def test_inline_fields_preserve_other_values_and_detect_stale_edits(app, client, draft):
    data = draft(description="\nContexto que debe conservarse\n")
    path = client.post("/tareas", data=data).location
    first = content_form(client, path, data["csrf"], field="title", title="Título inline")
    stale = first | {"field": "description", "description": "Desde otra pestaña"}
    assert client.post(path + "/contenido", data=first).status_code == 303
    assert client.post(path + "/contenido", data=stale).status_code == 409
    description = content_form(client, path, data["csrf"], field="description", description="")
    assert client.post(path + "/contenido", data=description).status_code == 303
    form = {"csrf": data["csrf"]}
    assert client.post(path + "/organizacion", data=form | dict(
        field="priority", priority="Urgente")).status_code == 303
    assert client.post(path + "/organizacion", data=form | dict(
        field="state", state="En espera")).status_code == 303
    with closing(connect(app.config["DATABASE"])) as db:
        task = db.execute("SELECT * FROM tasks").fetchone()
        history = db.execute("SELECT * FROM task_content_history ORDER BY id").fetchall()
        assert history[0]["new_description"] == data["description"]
        assert task["title"] == "Título inline" and task["description"] == ""
        assert task["state"] == "En espera" and task["priority"] == "Urgente"
        assert len(history) == 2
    assert client.post(path + "/contenido", data=first | {"field": "due"}).status_code == 422
    assert client.post(path + "/organizacion", data=form | {"field": "due"}).status_code == 422
