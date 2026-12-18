from contextlib import closing
from uuid import uuid4

import pytest

from gelm import create_app
from gelm.db import connect


def test_goal_task_link_is_visible_from_both_pages(client, draft):
    data = draft()
    task = client.post("/tareas", data=data).location
    form = {"csrf": data["csrf"]}
    goals = [client.post("/objetivos", data=form | dict(
        key=uuid4().hex, title=title, state="En riesgo")).location
        for title in ("Mejorar fiabilidad", "Otro objetivo")]
    payload = form | {"task_id": task.split("/")[-1]}
    assert client.post(goals[0] + "/tareas", data=payload).status_code == 303
    assert client.post(goals[1] + "/tareas", data=payload).status_code == 409
    assert f'href="{task}"' in client.get(goals[0]).text
    assert f'href="{goals[0]}"' in client.get(task).text


@pytest.mark.parametrize("state", ["open", "closed", "followup"])
def test_unlink_preserves_entities_frees_task_and_cannot_remove_a_new_goal(app, client, draft, state):
    data = draft(item_title=[], item_description=[], item_planned=[])
    task = client.post("/tareas", data=data).location
    form = {"csrf": data["csrf"]}
    goals = [client.post("/objetivos", data=form | dict(
        key=uuid4().hex, title=title, state="En riesgo")).location
        for title in ("Mejorar fiabilidad", "Otro objetivo")]
    task_id = task.rsplit("/", 1)[1]
    assert client.post(goals[0] + "/tareas", data=form | {"task_id": task_id}).status_code == 303
    if state == "closed":
        assert client.post(task + "/finalizar", data=form).status_code == 303
    elif state == "followup":
        assert client.post(task + "/seguimiento", data=form | {"revision": "0"}).status_code == 303
    with closing(connect(app.config["DATABASE"])) as db:
        tables = ("tasks", "goals", "items", "task_completion_history", "task_workflow_history")
        before = {table: [tuple(row) for row in db.execute(f"SELECT * FROM {table}")] for table in tables}
    endpoint = goals[0] + f"/tareas/{task_id}/desvincular"
    for _ in range(2):
        response = client.post(endpoint, data=form)
        assert response.status_code == 303 and response.location == goals[0] + "#tareas-vinculadas"
    page = client.get(goals[0]).text
    assert "Sin tareas vinculadas." in page
    assert f'<option value="{task_id}">' in page
    assert f'href="{goals[0]}"' not in client.get(task).text
    with closing(connect(app.config["DATABASE"])) as db:
        assert not db.execute("SELECT * FROM goal_tasks").fetchall()
        assert {table: [tuple(row) for row in db.execute(f"SELECT * FROM {table}")] for table in tables} == before
    assert client.post(goals[1] + "/tareas", data=form | {"task_id": task_id}).status_code == 303
    assert client.post(endpoint, data=form).status_code == 303
    restarted = create_app(app.config["DATABASE"], app.config["CLOCK"]).test_client()
    assert f'href="{goals[1]}"' in restarted.get(task).text
    assert f'href="{task}"' in restarted.get(goals[1]).text


def test_unlink_validates_endpoints_csrf_and_storage_rollback(app, client, draft):
    data = draft()
    task = client.post("/tareas", data=data).location
    task_id = task.rsplit("/", 1)[1]
    form = {"csrf": data["csrf"]}
    goal = client.post("/objetivos", data=form | dict(
        key=uuid4().hex, title="Mejorar fiabilidad", state="En riesgo")).location
    assert client.post(goal + "/tareas", data=form | {"task_id": task_id}).status_code == 303
    endpoint = goal + f"/tareas/{task_id}/desvincular"
    before = app.config["DATABASE"].read_bytes()
    assert client.post(endpoint, data={}).status_code == 400
    assert client.post(goal + "/tareas/missing/desvincular", data=form).status_code == 404
    assert client.post(f"/objetivos/missing/tareas/{task_id}/desvincular", data=form).status_code == 404
    assert client.get(endpoint).status_code == 405
    assert app.config["DATABASE"].read_bytes() == before
    with closing(connect(app.config["DATABASE"])) as db:
        db.execute("""CREATE TRIGGER fail_unlink BEFORE DELETE ON goal_tasks
                      BEGIN SELECT RAISE(ABORT, 'test unlink rollback'); END""")
        assert client.post(endpoint, data=form).status_code == 503
        assert db.execute("SELECT task_id FROM goal_tasks").fetchone()[0] == task_id
        db.execute("DROP TRIGGER fail_unlink")
    assert client.post(endpoint, data=form).status_code == 303
