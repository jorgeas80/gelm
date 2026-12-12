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
            INSERT INTO person_followups VALUES ('a','p','t','Preguntar','2026-11-19',NULL);
            INSERT INTO reminders(id,task_id,item_id,text,initial_day,day,person_id,show_in_talk)
            VALUES ('r','t','i','Aviso','2026-11-19','2026-11-20','p',1);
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
    assert client.post(path, data=form).status_code == 404
    assert client.get("/tareas/t").status_code == 404
    row, = db.execute("SELECT * FROM deletions")
    assert row["reason"] == "<duplicada>" and row["deleted_at"] == instant[0].isoformat()
    snapshot = json.loads(row["snapshot"])
    assert snapshot["notes"][0]["reminder_id"] == "r"
    for table in ("tasks", "items", "reminders", "notes", "postponements", "tag_links",
                  "goal_tasks", "event_tasks", "memory_task_links"):
        assert snapshot[table] and not db.execute(f"SELECT * FROM {table}").fetchall()
    for table in ("goals", "events", "tags", "people", "memory_entries"):
        assert db.execute(f"SELECT * FROM {table}").fetchone()
    assert db.execute("SELECT task_id FROM person_followups").fetchone()[0] is None
    assert not db.execute("PRAGMA foreign_key_check").fetchall()


@pytest.mark.parametrize("kind,key,removed", [
    ("goal", "g", ["goals", "metrics", "measurements", "goal_tasks"]),
    ("metric", "m", ["metrics", "measurements"]), ("measurement", "v", ["measurements"]),
    ("event", "e", ["events", "event_tasks"]), ("tag", "z", ["tags", "tag_links"]),
    ("person", "p", ["people", "person_followups"]), ("topic", "a", ["person_followups"]),
    ("item", "i", ["items", "reminders"]), ("reminder", "r", ["reminders", "postponements"]),
    ("note", "n", ["notes"]), ("memory_note", "j", ["memory_notes"]),
    ("memory", "b", ["memory_entries", "memory_notes", "memory_task_links"]),
])
def test_delete_without_reason(client, data, kind, key, removed):
    db, form = data
    path = f"/eliminar/{kind}/{key}"
    if kind.startswith("memory"):
        assert client.post(path, data=form).status_code == 404
        db.execute("UPDATE settings SET value='1' WHERE key='memory_enabled'")
    assert client.get(path).status_code == 200
    assert client.post(path, data=form).status_code == 303
    row, = db.execute("SELECT * FROM deletions")
    assert row["reason"] == "" and row["kind"] == kind
    assert db.execute("SELECT id FROM tasks").fetchone()
    for table in removed:
        assert not db.execute(f"SELECT * FROM {table}").fetchall()
    if kind == "person":
        assert tuple(db.execute("SELECT person_id,show_in_talk FROM reminders").fetchone()) == (None, 0)
    if kind in ("item", "note", "reminder"):
        assert row["title"] in client.get("/tareas/t?vista=historial").text
    if kind in ("item", "reminder"):
        assert db.execute("SELECT reminder_id FROM notes").fetchone()[0] is None
    assert not db.execute("PRAGMA foreign_key_check").fetchall()


def test_log_failure_rolls_back(client, data):
    db, form = data
    db.execute("CREATE TRIGGER fail BEFORE INSERT ON deletions BEGIN SELECT RAISE(ABORT,'fallo'); END")
    assert client.post("/eliminar/task/t", data=form).status_code == 503
    assert db.execute("SELECT id FROM tasks").fetchone()
    assert db.execute("SELECT reminder_id FROM notes").fetchone()[0] == "r"
    assert db.execute("SELECT task_id FROM person_followups").fetchone()[0] == "t"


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
    assert not db.execute("SELECT * FROM task_dependencies").fetchall()
    assert db.execute("SELECT id FROM tasks").fetchone()[0] == "t"
    assert db.execute("SELECT label FROM deletions").fetchone()[0] == "seguimiento"


def test_disabled_memory_hides_previous_deletions(client, data):
    db, form = data
    db.execute("UPDATE settings SET value='1' WHERE key='memory_enabled'")
    assert client.post("/eliminar/memory/b", data=form).status_code == 303
    db.execute("UPDATE settings SET value='0' WHERE key='memory_enabled'")
    assert "Manual" not in client.get("/historial/eliminaciones").text
    assert client.post("/eliminar/milestone/m", data=form).status_code == 404
    assert client.post("/eliminar/deletions/1", data=form).status_code == 404
