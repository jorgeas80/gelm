import re
from contextlib import closing
from pathlib import Path
from uuid import uuid4

import pytest
from werkzeug.datastructures import MultiDict

from gelm import create_app
from gelm.db import connect


@pytest.fixture
def people(client, draft):
    token = draft()["csrf"]
    paths = [client.post("/personas", data={"csrf": token, "reference": name}).location
             for name in ("Ana", "Equipo B", "<Contacto>")]
    return {"csrf": token}, paths


def new_record(client, draft, people, followup, **changes):
    form, paths = people
    ids = [path.rsplit("/", 1)[1] for path in paths[:2]]
    if followup:
        payload = MultiDict(form | dict(key=uuid4().hex, title="Esperar acuerdo", state="En espera"))
        endpoint = "/seguimiento/nuevo"
    else:
        payload = draft(title="Preparar acuerdo", item_title=[], item_description=[], item_planned=[])
        endpoint = "/tareas"
    payload.setlist("person_id", [*ids, ids[0]])
    payload.update(changes)
    return endpoint, payload


@pytest.mark.parametrize("followup", [False, True])
def test_people_at_creation_are_atomic_idempotent_and_not_conversation_topics(app, client, draft, people, followup):
    endpoint, payload = new_record(client, draft, people, followup)
    if not followup:
        review = client.post("/tareas/revisar", data=payload)
        assert review.status_code == 200 and "Ana" in review.text and "Equipo B" in review.text
        edited = client.post("/tareas/nueva", data=payload)
        assert re.search(r'name="person_id" value="[^"]+" checked', edited.text)
    response = client.post(endpoint, data=payload)
    assert response.status_code == 303
    path = response.location
    assert client.post(endpoint, data=payload).location == path
    changed = MultiDict(payload)
    changed.setlist("person_id", [people[1][2].rsplit("/", 1)[1]])
    assert client.post(endpoint, data=changed).status_code == 409
    page = client.get(path + "?vista=personas").text
    assert all(f'href="{person}"' in page for person in people[1][:2])
    for person in people[1][:2]:
        page = client.get(person).text
        assert f'href="{path}"' not in page and "Sin asuntos pendientes." in page
        assert "Seguimientos de referencia" not in page and "Tareas de referencia" not in page
    listing = client.get("/personas").text
    assert listing.count("0 asuntos pendientes") == 3
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT count(*) FROM task_people").fetchone()[0] == 2
        assert db.execute("SELECT count(*) FROM reminders").fetchone()[0] == 0


@pytest.mark.parametrize("followup", [False, True])
@pytest.mark.parametrize("failure", ["invalid", "missing", "storage"])
def test_failed_creation_preserves_person_selection_without_partial_records(
        app, client, draft, people, followup, failure):
    endpoint, payload = new_record(client, draft, people, followup)
    expected = 422
    with closing(connect(app.config["DATABASE"])) as db:
        if failure == "invalid":
            payload["title"] = ""
        elif failure == "missing":
            missing = people[1][1].rsplit("/", 1)[1]
            db.execute("DELETE FROM people WHERE id=?", (missing,))
        else:
            expected = 503
            db.execute("""CREATE TRIGGER fail_person_link BEFORE INSERT ON task_people
                          WHEN (SELECT count(*) FROM task_people)=1
                          BEGIN SELECT RAISE(ABORT, 'test rollback'); END""")
        response = client.post(endpoint, data=payload)
        assert response.status_code == expected
        assert payload["key"] in response.text
        for person_id in set(payload.getlist("person_id")):
            assert f'name="person_id" value="{person_id}" checked' in response.text
        if failure == "missing":
            assert "Persona no disponible" in response.text
        assert db.execute("SELECT count(*) FROM tasks").fetchone()[0] == 0
        assert db.execute("SELECT count(*) FROM task_people").fetchone()[0] == 0
        if failure == "storage":
            db.execute("DROP TRIGGER fail_person_link")
            assert client.post(endpoint, data=payload).status_code == 303


def test_reference_links_can_be_added_removed_and_kept_across_workflows(app, client, draft, people):
    form, persons = people
    path = client.post("/tareas", data=draft(
        due="2026-11-25", item_title=[], item_description=[], item_planned=[])).location
    payload = MultiDict(form)
    payload.setlist("person_id", [person.rsplit("/", 1)[1] for person in persons])
    for _ in range(2):
        response = client.post(path + "/personas", data=payload)
        assert response.status_code == 303 and response.location == path + "?vista=personas#personas"
    assert "&lt;Contacto&gt;" in client.get(path + "?vista=personas").text
    assert client.post(path + "/seguimiento", data=form | {"revision": "0"}).status_code == 303
    page = client.get(persons[0]).text
    assert f'href="{path}"' not in page and "Sin asuntos pendientes." in page
    assert client.post(path + "/finalizar", data=form).status_code == 303
    assert "Seguimientos de referencia" not in client.get(persons[0]).text
    removed = persons[0].rsplit("/", 1)[1]
    assert client.post(path + "/personas/" + removed + "/desvincular", data=form).status_code == 303
    assert f'href="{path}"' not in client.get(persons[0]).text
    assert f'href="{persons[1]}"' in client.get(path + "?vista=personas").text
    assert client.post(path + "/personas", data=form | {"person_id": removed}).status_code == 303
    assert client.post(path + "/reabrir", data=form | {
        "revision": "2", "review_day": ""}).status_code == 303
    assert client.post(path + "/activar", data=form | {
        "revision": "3", "priority": "Media", "due": "2026-11-25"}).status_code == 303
    assert all(f'href="{person}"' in client.get(path + "?vista=personas").text for person in persons)
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT count(*) FROM task_people").fetchone()[0] == 3


def test_invalid_person_batches_and_csrf_do_not_change_links(app, client, draft, people):
    form, persons = people
    path = client.post("/tareas", data=draft(
        item_title=[], item_description=[], item_planned=[])).location
    valid_id = persons[0].rsplit("/", 1)[1]
    invalid = MultiDict(form)
    invalid.setlist("person_id", [valid_id, uuid4().hex])
    assert client.post(path + "/personas", data=invalid).status_code == 422
    assert client.post(path + "/personas", data=form).status_code == 422
    assert client.post("/tareas/missing/personas", data=form | {"person_id": valid_id}).status_code == 404
    assert client.post(path + "/personas", data={"person_id": valid_id}).status_code == 400
    assert client.post(path + "/personas/missing/desvincular", data=form).status_code == 404
    assert client.post(path + "/personas/" + valid_id + "/desvincular").status_code == 400
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT count(*) FROM task_people").fetchone()[0] == 0
    assert client.post(path + "/personas", data=form | {"person_id": valid_id}).status_code == 303


def test_reference_batch_storage_failure_rolls_back(app, client, draft, people):
    form, persons = people
    path = client.post("/tareas", data=draft(
        item_title=[], item_description=[], item_planned=[])).location
    payload = MultiDict(form)
    payload.setlist("person_id", [person.rsplit("/", 1)[1] for person in persons])
    with closing(connect(app.config["DATABASE"])) as db:
        db.execute("""CREATE TRIGGER fail_reference_batch BEFORE INSERT ON task_people
                      WHEN (SELECT count(*) FROM task_people)=1
                      BEGIN SELECT RAISE(ABORT, 'test rollback'); END""")
        assert client.post(path + "/personas", data=payload).status_code == 503
        assert db.execute("SELECT count(*) FROM task_people").fetchone()[0] == 0
        db.execute("DROP TRIGGER fail_reference_batch")
    assert client.post(path + "/personas", data=payload).status_code == 303


def test_upgrade_does_not_infer_references_from_existing_topics(tmp_path, instant):
    path = tmp_path / "previous.sqlite3"
    scripts = sorted((Path(__file__).parents[1] / "gelm" / "migrations").glob("*.sql"))
    with closing(connect(path)) as db:
        for script in scripts:
            if script.name < "024":
                db.executescript(script.read_text())
        db.execute("PRAGMA user_version=23")
        db.executescript("""
            INSERT INTO people VALUES ('person','Ana','ana');
            INSERT INTO tasks(id,confirmation_key,fingerprint,title,description,priority,due,created_at,created_day)
            VALUES ('task','key','fingerprint','Anterior','','Media','2026-11-20','2026-11-19','2026-11-19');
            INSERT INTO person_followups VALUES ('topic','person','task','Consultar','2026-11-19',NULL);
        """)
        before = {table: [tuple(row) for row in db.execute(f"SELECT * FROM {table}")]
                  for table in ("people", "tasks")}
    create_app(path, lambda: instant[0])
    create_app(path, lambda: instant[0])
    with closing(connect(path)) as db:
        for table, rows in before.items():
            assert [tuple(row) for row in db.execute(f"SELECT * FROM {table}")] == rows
        assert db.execute("SELECT count(*) FROM task_people").fetchone()[0] == 0
        topic = db.execute("SELECT * FROM reminders WHERE legacy_topic_id='topic'").fetchone()
        assert topic["person_id"] == "person" and topic["context_task_id"] == "task"
        assert topic["text"] == "Consultar" and topic["created_day"] == "2026-11-19"
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
