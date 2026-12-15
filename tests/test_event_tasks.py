import re
from contextlib import closing
from datetime import timedelta
from uuid import uuid4

import pytest
from werkzeug.datastructures import MultiDict

from gelm.db import connect


@pytest.mark.parametrize("due, warning", [
    ("2026-11-23", "Vence mañana y el evento depende de esta tarea"),
    ("2026-11-24", "Vence el mismo día que el evento"),
    ("2026-11-25", "Vence después del evento"),
])
def test_event_warning_lifecycle(client, draft, instant, due, warning):
    data = draft(due=due, item_title=[], item_description=[], item_planned=[])
    task = client.post("/tareas", data=data).location
    form = {"csrf": data["csrf"]}
    event = client.post("/eventos", data=form | dict(
        key=uuid4().hex, title="Demo", day="2026-11-24")).location
    response = client.post(event + "/tareas", data=form | {"task_id": task.split("/")[-1]})
    assert response.status_code == 303
    if due < "2026-11-24":
        assert task not in client.get("/").text
        instant[0] += timedelta(days=2)
    else:
        assert "event-warning" in client.get(event).text
    focus = client.get("/").text
    assert focus.count("data-task=") == 1 and warning in focus and "Demo" in focus
    assert client.post(task + "/finalizar", data=form).status_code == 303
    assert task not in client.get("/").text


def test_event_distinguishes_task_and_followup_links_and_closure(client, draft):
    data = draft(title="Preparar sala", due="2026-11-25",
                 item_title=[], item_description=[], item_planned=[])
    task = client.post("/tareas", data=data).location
    form = {"csrf": data["csrf"]}
    followup = client.post("/seguimiento/nuevo", data=form | dict(
        key=uuid4().hex, title="Confirmar asistentes", state="En espera")).location
    event = client.post("/eventos", data=form | dict(
        key=uuid4().hex, title="Reunión", day="2026-11-25")).location
    page = client.get(event).text
    assert "Vincular tareas" in page and "Vincular seguimientos" in page
    assert "Confirmar asistentes" in page and "Preparar sala · 2026-11-25" in page
    for path in (task, followup):
        for _ in range(2):
            assert client.post(event + "/tareas",
                               data=form | {"task_id": path.rsplit("/", 1)[1]}).status_code == 303
    page = client.get(event).text
    assert "Tareas vinculadas" in page and "Seguimientos vinculados" in page
    assert page.count(f'href="{task}"') == page.count(f'href="{followup}"') == 1
    assert "Seguimiento · sin compromiso de entrega" in page
    assert page.count("event-warning") == 1
    for path in (task, followup):
        assert client.post(path + "/finalizar", data=form).status_code == 303
    page = client.get(event).text
    assert "Finalizada · 2026-11-20" in page and "Cerrado · 2026-11-20" in page
    assert "Vincular tareas" not in page and "Vincular seguimientos" not in page
    assert "event-warning" not in page
    assert client.post(event + "/tareas/" + followup.rsplit("/", 1)[1] + "/desvincular",
                       data=form).status_code == 303
    page = client.get(event).text
    assert f'href="{task}"' in page and f'href="{followup}"' not in page


@pytest.fixture
def event_links(client, draft):
    data = draft(item_title=[], item_description=[], item_planned=[])
    form = {"csrf": data["csrf"]}
    paths = {
        "task": [client.post("/tareas", data=draft(title=title, item_title=[],
                                                 item_description=[], item_planned=[])).location
                 for title in ("Preparar sala", "Preparar material")],
        "followup": [client.post("/seguimiento/nuevo", data=form | dict(
            key=uuid4().hex, title=title, state="En espera")).location
                    for title in ("Confirmar asistentes", "Esperar presupuesto")],
    }
    event = client.post("/eventos", data=form | dict(
        key=uuid4().hex, title="Reunión", day="2026-11-25")).location
    return event, form, paths


def test_event_links_multiple_tasks_and_followups_in_separate_groups(app, client, event_links):
    event, form, paths = event_links
    for kind in ("task", "followup"):
        page = client.get(event).text
        group = re.search(f'<section aria-labelledby="event-{kind}">(.*?)</section>', page, re.S)[1]
        assert group.count('type="checkbox" name="task_id"') == 2
        assert all(path.rsplit("/", 1)[1] in group for path in paths[kind])
        assert all(path.rsplit("/", 1)[1] not in group for path in paths[
            "followup" if kind == "task" else "task"])
        payload = MultiDict(form | {"kind": kind})
        ids = [path.rsplit("/", 1)[1] for path in paths[kind]]
        payload.setlist("task_id", [*ids, ids[0]])
        for _ in range(2):
            assert client.post(event + "/tareas", data=payload).status_code == 303
    with closing(connect(app.config["DATABASE"])) as db:
        assert {row[0] for row in db.execute("SELECT task_id FROM event_tasks")} == {
            path.rsplit("/", 1)[1] for group in paths.values() for path in group}
    removed = paths["task"][0].rsplit("/", 1)[1]
    assert client.post(event + "/tareas/" + removed + "/desvincular", data=form).status_code == 303
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT count(*) FROM event_tasks").fetchone()[0] == 3


@pytest.mark.parametrize(("damage", "status"), [
    ("missing", 404), ("closed", 409), ("modality", 409), ("empty", 422), ("kind", 422),
])
def test_invalid_event_link_batch_does_not_save_partial_selection(app, client, event_links, damage, status):
    event, form, paths = event_links
    ids = [path.rsplit("/", 1)[1] for path in paths["task"]]
    payload = MultiDict(form | {"kind": "task"})
    if damage == "missing":
        ids[1] = uuid4().hex
    elif damage == "closed":
        assert client.post(paths["task"][1] + "/finalizar", data=form).status_code == 303
    elif damage == "modality":
        assert client.post(paths["task"][1] + "/seguimiento", data=form | dict(revision="0")).status_code == 303
    elif damage == "empty":
        ids = []
    else:
        payload["kind"] = "unknown"
    payload.setlist("task_id", ids)
    before = app.config["DATABASE"].read_bytes()
    assert client.post(event + "/tareas", data=payload).status_code == status
    assert app.config["DATABASE"].read_bytes() == before


def test_event_link_batch_storage_failure_rolls_back_all_links(app, client, event_links):
    event, form, paths = event_links
    payload = MultiDict(form | {"kind": "task"})
    payload.setlist("task_id", [path.rsplit("/", 1)[1] for path in paths["task"]])
    with closing(connect(app.config["DATABASE"])) as db:
        db.execute("""CREATE TRIGGER fail_second_event_link BEFORE INSERT ON event_tasks
                      WHEN (SELECT count(*) FROM event_tasks WHERE event_id=NEW.event_id)=1
                      BEGIN SELECT RAISE(ABORT, 'test rollback'); END""")
        assert client.post(event + "/tareas", data=payload).status_code == 503
        assert db.execute("SELECT count(*) FROM event_tasks").fetchone()[0] == 0
        db.execute("DROP TRIGGER fail_second_event_link")
    assert client.post(event + "/tareas", data=payload).status_code == 303
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT count(*) FROM event_tasks").fetchone()[0] == 2
