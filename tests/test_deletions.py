import json
from contextlib import closing

import pytest

from gelm.db import connect


@pytest.fixture
def data(app, client):
    client.get("/")
    with client.session_transaction() as session:
        form = dict(csrf=session["csrf"], confirm="yes")
    with closing(connect(app.config["DATABASE"])) as db:
        db.executescript("""
            INSERT INTO tasks(id,confirmation_key,fingerprint,title,description,priority,due,created_at,created_day)
            VALUES ('t','k','f','Propuesta','','Media','2026-11-20','2026-11-19','2026-11-19');
            INSERT INTO items(id,task_id,position,title,description,planned,added_day)
            VALUES ('i','t',0,'Adjunto','','2026-11-20','2026-11-19');
            INSERT INTO people VALUES ('p','Ana','ana');
            INSERT INTO task_people VALUES ('t','p','2026-11-19');
            INSERT INTO reminders(id,text,context_task_id,person_id,created_day,initial_day,day)
            VALUES ('a','Preguntar','t','p','2026-11-19','2026-11-20','2026-11-20');
            INSERT INTO reminders(id,task_id,item_id,text,initial_day,day,person_id)
            VALUES ('r','t','i','Aviso','2026-11-19','2026-11-20','p');
            INSERT INTO postponements VALUES (1,'r','2026-11-19','2026-11-19','2026-11-20');
            INSERT INTO notes VALUES ('n','t','r','Comentario','2026-11-19','2026-11-19');
            INSERT INTO goals VALUES ('g','Meta','','En riesgo',NULL);
            INSERT INTO goal_tasks VALUES ('t','g');
            INSERT INTO metrics VALUES ('m','g','Visitas','','number','',NULL,NULL);
            INSERT INTO measurements VALUES ('v','m','10','2026-11-19','');
            INSERT INTO events VALUES ('e','Encuentro','','2026-11-21');
            INSERT INTO event_tasks VALUES ('e','t','2026-11-19');
            INSERT INTO tags VALUES ('z','Azul','azul',NULL);
            INSERT INTO tag_links VALUES ('reminder','r','z');
            INSERT INTO memory_entries VALUES ('b','Manual','','',NULL,0,'2026-11-19','2026-11-19');
            INSERT INTO memory_notes VALUES ('j','b','Pista','2026-11-19','2026-11-19');
            INSERT INTO memory_task_links VALUES ('b','t','2026-11-19');
        """)
        yield db, form


def test_task_confirmation_history_and_shared_records(client, instant, data):
    db, form = data
    path = "/eliminar/task/t"
    assert path in client.get("/tareas/t").text
    assert "Confirmar eliminación" in client.get(path).text
    assert client.post(path).status_code == 400
    assert client.post(path, data=dict(csrf=form["csrf"])).status_code == 400
    assert db.execute("SELECT id FROM tasks").fetchone()
    result = client.post(path, data=form | dict(reason="  <duplicada> ", deleted_at="ayer"))
    assert result.status_code == 303
    html = client.get(result.location).text
    assert "Propuesta" in html and "&lt;duplicada&gt;" in html
    assert 'data-deletion-return href="/tareas"' in html
    assert client.post(path, data=form).status_code == 404
    assert client.get("/tareas/t").status_code == 404
    row, = db.execute("SELECT * FROM deletions")
    assert row["reason"] == "<duplicada>" and row["deleted_at"] == instant[0].isoformat()
    snapshot = json.loads(row["snapshot"])
    assert snapshot["notes"][0]["reminder_id"] == "r"
    for table in ("tasks", "items", "notes", "postponements", "tag_links",
                  "goal_tasks", "event_tasks", "memory_task_links", "task_people"):
        assert snapshot[table] and not db.execute(f"SELECT * FROM {table}").fetchall()
    for table in ("goals", "events", "tags", "people", "memory_entries"):
        assert db.execute(f"SELECT * FROM {table}").fetchone()
    assert snapshot["reminders"][0]["id"] == "r"
    assert db.execute("SELECT id,context_task_id FROM reminders").fetchone()[:] == ("a", None)
    assert snapshot["reminder_context_links"] == [{"id": "a", "context_task_id": "t"}]
    assert not db.execute("PRAGMA foreign_key_check").fetchall()


@pytest.mark.parametrize("kind,key,removed,destination", [
    ("goal", "g", ["goals", "metrics", "measurements", "goal_tasks"], "/objetivos"),
    ("metric", "m", ["metrics", "measurements"], "/objetivos/g"),
    ("measurement", "v", ["measurements"], "/objetivos/g"),
    ("event", "e", ["events", "event_tasks"], "/eventos"),
    ("tag", "z", ["tags", "tag_links"], "/gestion/etiquetas"),
    ("person", "p", ["people", "task_people"], "/personas"),
    ("reminder", "a", ["reminders"], "/personas/p"),
    ("item", "i", ["items", "reminders"], "/tareas/t"),
    ("reminder", "r", ["reminders", "postponements"], "/tareas/t"),
    ("note", "n", ["notes"], "/tareas/t"),
    ("memory_note", "j", ["memory_notes"], "/memoria/b"),
    ("memory", "b", ["memory_entries", "memory_notes", "memory_task_links"], "/memoria"),
])
def test_delete_without_reason(client, data, kind, key, removed, destination):
    db, form = data
    path = f"/eliminar/{kind}/{key}"
    if kind.startswith("memory"):
        assert client.post(path, data=form).status_code == 404
        db.execute("UPDATE settings SET value='1' WHERE key='memory_enabled'")
    assert client.get(path).status_code == 200
    result = client.post(path, data=form)
    assert result.status_code == 303
    history = client.get(result.location)
    assert history.status_code == 200
    assert f'data-deletion-return href="{destination}"' in history.text
    assert client.get(destination).status_code == 200
    row, = db.execute("SELECT * FROM deletions")
    assert row["reason"] == "" and row["kind"] == kind
    assert db.execute("SELECT id FROM tasks").fetchone()
    for table in removed:
        if table == "reminders":
            assert db.execute("SELECT * FROM reminders WHERE id=?", (key if kind == "reminder" else "r",)).fetchone() is None
        else:
            assert not db.execute(f"SELECT * FROM {table}").fetchall()
    if kind == "person":
        assert all(row[0] is None for row in db.execute("SELECT person_id FROM reminders"))
        assert json.loads(row["snapshot"])["task_people"][0]["task_id"] == "t"
    if kind in ("item", "note") or kind == "reminder" and key == "r":
        assert row["title"] in client.get("/tareas/t?vista=historial").text
    if kind == "item" or kind == "reminder" and key == "r":
        assert db.execute("SELECT reminder_id FROM notes").fetchone()[0] is None
    assert not db.execute("PRAGMA foreign_key_check").fetchall()


def test_log_failure_rolls_back(client, data):
    db, form = data
    db.execute("CREATE TRIGGER fail BEFORE INSERT ON deletions BEGIN SELECT RAISE(ABORT,'fallo'); END")
    assert client.post("/eliminar/task/t", data=form).status_code == 503
    assert db.execute("SELECT id FROM tasks").fetchone()
    assert db.execute("SELECT reminder_id FROM notes").fetchone()[0] == "r"
    assert db.execute("SELECT context_task_id FROM reminders WHERE id='a'").fetchone()[0] == "t"


def test_followup_removes_block_but_keeps_dependent_task(client, data):
    db, form = data
    db.executescript("""
        INSERT INTO tasks(id,confirmation_key,fingerprint,title,description,is_followup,created_at,created_day)
        VALUES ('f','k2','f2','Respuesta','',1,'2026-11-19','2026-11-19');
        INSERT INTO task_dependencies(id,prerequisite,dependent,created_day) VALUES ('d','f','t','2026-11-19');
    """)
    assert "Eliminar seguimiento" in client.get("/tareas/f").text
    response = client.post("/eliminar/task/f", data=form, follow_redirects=True)
    assert "Seguimiento" in response.text and "Respuesta" in response.text
    assert 'data-deletion-return href="/seguimiento"' in response.text
    assert not db.execute("SELECT * FROM task_dependencies").fetchall()
    assert db.execute("SELECT id FROM tasks").fetchone()[0] == "t"
    assert db.execute("SELECT label FROM deletions").fetchone()[0] == "seguimiento"


@pytest.mark.parametrize("kind,key,title", [("memory", "b", "Manual"), ("memory_note", "j", "Pista")])
def test_disabled_memory_hides_previous_deletions(client, data, kind, key, title):
    db, form = data
    db.execute("UPDATE settings SET value='1' WHERE key='memory_enabled'")
    result = client.post(f"/eliminar/{kind}/{key}", data=form)
    assert result.status_code == 303
    db.execute("UPDATE settings SET value='0' WHERE key='memory_enabled'")
    history = client.get(result.location)
    assert history.status_code == 200
    assert title not in history.text
    assert 'data-deletion-return href="/configuracion"' in history.text
    assert "La ubicación anterior ya no está disponible." in history.text
    assert title not in client.get("/historial/eliminaciones").text
    assert client.post("/eliminar/milestone/m", data=form).status_code == 404
    assert client.post("/eliminar/deletions/1", data=form).status_code == 404


def test_return_context_survives_reload_without_cross_tab_state(client, data):
    db, form = data
    db.execute("""INSERT INTO reminders(id,text,initial_day,day)
                  VALUES ('s','Aviso independiente','2026-11-19','2026-11-20')""")
    reminder = client.post("/eliminar/reminder/s", data=form)
    item = client.post("/eliminar/item/i", data=form)
    for location, destination in ((reminder.location, "/recordatorios"), (item.location, "/tareas/t"),
                                  (reminder.location, "/recordatorios")):
        history = client.get(location)
        assert history.status_code == 200
        assert f'data-deletion-return href="{destination}"' in history.text
    assert "data-deletion-return" not in client.get("/historial/eliminaciones").text
    assert db.execute("SELECT COUNT(*) FROM deletions").fetchone()[0] == 2


@pytest.mark.parametrize("kind,key,parent,parent_key,destination", [
    ("item", "i", "task", "t", "/tareas"),
    ("metric", "m", "goal", "g", "/objetivos"),
    ("reminder", "a", "person", "p", "/personas"),
    ("memory_note", "j", "memory", "b", "/memoria"),
])
def test_return_uses_collection_when_parent_was_deleted(client, data, kind, key, parent, parent_key, destination):
    db, form = data
    db.execute("UPDATE settings SET value='1' WHERE key='memory_enabled'")
    result = client.post(f"/eliminar/{kind}/{key}", data=form)
    assert result.status_code == 303
    assert client.post(f"/eliminar/{parent}/{parent_key}", data=form).status_code == 303
    history = client.get(result.location)
    assert history.status_code == 200
    assert f'data-deletion-return href="{destination}"' in history.text
    assert "La ubicación anterior ya no está disponible." in history.text
    assert client.get(destination).status_code == 200


def test_item_returns_to_surviving_followup(client, data):
    db, form = data
    db.execute("UPDATE tasks SET is_followup=1,priority=NULL,due=NULL WHERE id='t'")
    response = client.post("/eliminar/item/i", data=form, follow_redirects=True)
    assert response.status_code == 200
    assert 'data-deletion-return href="/tareas/t"' in response.text
    assert "Volver al seguimiento" in response.text


@pytest.mark.parametrize("query", [
    "?volver=https://example.com",
    "?volver=//example.com",
    "?volver=desconocido",
    "?volver=web.detail",
    "?volver=tasks&origen=t",
    "?origen=t",
])
def test_invalid_return_context_is_rejected(client, query):
    assert client.get("/historial/eliminaciones" + query).status_code == 400


def test_person_deletion_protects_undated_pending_and_preserves_resolved_history(client, data):
    db, form = data
    db.execute("UPDATE reminders SET day=NULL,initial_day=NULL WHERE id='a'")
    blocked = client.post("/eliminar/person/p", data=form)
    assert blocked.status_code == 422 and "pendientes sin fecha" in blocked.text
    assert db.execute("SELECT id FROM people").fetchone()[0] == "p"
    assert db.execute("SELECT COUNT(*) FROM task_people").fetchone()[0] == 1
    assert db.execute("SELECT COUNT(*) FROM deletions").fetchone()[0] == 0
    assert client.post("/recordatorios/a/atender", data=form | dict(
        revision="0", note="Se habló del tema")).status_code == 303
    assert client.post("/eliminar/person/p", data=form).status_code == 303
    row = db.execute("SELECT * FROM reminders WHERE id='a'").fetchone()
    assert row["person_id"] is None and row["day"] is None and row["attended_day"] == "2026-11-20"
    assert "Se habló del tema" in client.get("/recordatorios/a").text
    assert "/recordatorios/a" in client.get("/recordatorios?estado=atendidos").text
    assert client.post("/recordatorios/r/atender", data=form | dict(revision="0")).status_code == 409
    assert not db.execute("PRAGMA foreign_key_check").fetchall()
