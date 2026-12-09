from datetime import timedelta
from uuid import uuid4

import pytest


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
