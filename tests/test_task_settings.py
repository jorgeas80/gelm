def test_manual_state_and_priority_control_focus(client, draft):
    data = draft(due="2026-11-25", item_title=[], item_description=[], item_planned=[])
    detail = client.post("/tareas", data=data).location
    route = detail + "/organizacion"
    changes = dict(csrf=data["csrf"], state="En espera", priority="Urgente")
    assert detail not in client.get("/").text
    assert client.post(route, data=changes).status_code == 303
    focus = client.get("/").text
    assert detail in focus and "Urgente" in focus and "En espera" in focus
    assert client.post(route, data=changes | {"state": "Finalizada"}).status_code == 422
    assert client.post(route, data=changes | {"state": "En proceso"}).status_code == 303
    assert detail not in client.get("/").text
    assert "En proceso" in client.get(detail).text
    client.post(detail + "/finalizar", data=changes)
    assert client.post(route, data=changes).status_code == 409
