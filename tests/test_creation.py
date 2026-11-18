import pytest


@pytest.mark.parametrize("changes", [{"title": "  "}, {"due": "2026-02-30"},
                                     {"item_planned": ["2026-11-20", "2026-11-21"]}])
def test_invalid_creation_preserves_fields(client, draft, scenarios, changes):
    data = draft(**changes)
    for route in ("/tareas/revisar", "/tareas"):
        response = client.post(route, data=data)
        assert response.status_code == 422
        assert scenarios[0]["items"][0]["title"] in response.text
    assert scenarios[0]["title"] not in client.get("/tareas").text


def test_review_edit_confirm(client, draft, scenarios):
    data = draft()
    assert "Confirmar tarea" in client.post("/tareas/revisar", data=data).text
    assert data["key"] in client.post("/tareas/nueva", data=data).text
    assert scenarios[0]["title"] not in client.get("/tareas").text
    result = client.post("/tareas", data=data)
    assert result.status_code == 303
    detail = client.get(result.location).text
    for value in ("Pendiente", data["priority"], data["title"], *data.getlist("item_title"), data["due"]):
        assert value in detail
    assert data["title"] in client.get("/tareas").text


def test_empty_list_default_priority(client, draft):
    data = draft(item_title=[], item_description=[], item_planned=[])
    del data["priority"]
    result = client.post("/tareas", data=data, follow_redirects=True)
    assert "Media" in result.text
    assert "Pendiente" in result.text
