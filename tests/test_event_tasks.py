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
    assert "Vincular tarea o seguimiento" in page and "Tarea o seguimiento</label>" in page
    assert "Confirmar asistentes · Seguimiento" in page and "Preparar sala · 2026-11-25" in page
    for path in (task, followup):
        for _ in range(2):
            assert client.post(event + "/tareas",
                               data=form | {"task_id": path.rsplit("/", 1)[1]}).status_code == 303
    page = client.get(event).text
    assert "Tareas y seguimientos del evento" in page
    assert page.count(f'href="{task}"') == page.count(f'href="{followup}"') == 1
    assert "Seguimiento · sin compromiso de entrega" in page
    assert page.count("event-warning") == 1
    for path in (task, followup):
        assert client.post(path + "/finalizar", data=form).status_code == 303
    page = client.get(event).text
    assert "Finalizada · 2026-11-20" in page and "Cerrado · 2026-11-20" in page
    assert "Vincular tarea o seguimiento" not in page
    assert "event-warning" not in page
    assert client.post(event + "/tareas/" + followup.rsplit("/", 1)[1] + "/desvincular",
                       data=form).status_code == 303
    page = client.get(event).text
    assert f'href="{task}"' in page and f'href="{followup}"' not in page
