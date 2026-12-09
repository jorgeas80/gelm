from uuid import uuid4


def test_milestone_chain_and_shared_task_warning(client, draft):
    data = draft(due="2026-11-25")
    task = client.post("/tareas", data=data).location
    form = {"csrf": data["csrf"]}

    def create(route, title, day):
        response = client.post(route, data=form | dict(key=uuid4().hex, title=title, day=day))
        assert response.status_code == 303
        return response.location

    software = create("/hitos", "Entrega de SW", "2026-11-24")
    documentation = create("/hitos", "Documentación ESA", "2026-11-23")
    payment = create("/hitos", "Pago parcial ESA", "2026-11-30")

    def prerequisite(child, parent):
        return client.post(child + "/requisitos", data=form | {"prerequisite_id": parent.rsplit("/", 1)[1]})

    assert prerequisite(documentation, software).status_code == 303
    assert prerequisite(payment, documentation).status_code == 303
    assert prerequisite(software, payment).status_code == 409
    chain = client.get(payment).text
    assert f'href="{software}"' in chain and f'href="{documentation}"' in chain
    assert "El requisito está fechado después del hito" in chain

    event = create("/eventos", "Demo", "2026-11-25")
    task_id = task.rsplit("/", 1)[1]
    for path in (documentation, event):
        assert client.post(path + "/tareas", data=form | {"task_id": task_id}).status_code == 303
    focus = client.get("/").text
    assert focus.count("data-task=") == 1
    assert "Vence después del hito" in focus and "Vence el mismo día que el evento" in focus
    assert "La tarea vence después del hito" in client.get(documentation).text
    assert client.post(documentation + f"/tareas/{task_id}/desvincular", data=form).status_code == 303
    focus = client.get("/").text
    assert "Vence después del hito" not in focus and "Vence el mismo día que el evento" in focus
