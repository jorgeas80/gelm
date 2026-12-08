import re
from datetime import timedelta
from uuid import uuid4

from gelm import create_app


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
    detail = client.get(path).text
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
    assert "Sin efecto" in client.get(path).text
    assert client.post(action("Confirmar hora", "atender"), data=form).status_code == 409
    for item in re.findall('data-item="([^"]+)"', client.get(path).text):
        client.post(f"{path}/elementos/{item}/completar", data=form)
    client.post(path + "/finalizar", data=form)
    reopened = create_app(app.config["DATABASE"], lambda: instant[0]).test_client()
    history = reopened.get(path).text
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
    assert "Al atender «" not in client.get(first).text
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
    detail = app.test_client().get("/tareas/" + tid)
    assert detail.status_code == 200 and task["title"] in detail.text
    assert "Programar recordatorio" in detail.text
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
