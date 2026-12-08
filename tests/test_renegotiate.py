from datetime import timedelta


def test_renegotiate_preserves_overdue_history(client, draft, instant):
    data = draft()
    task = client.post("/tareas", data=data).location
    instant[0] += timedelta(days=1)
    form = dict(csrf=data["csrf"], previous_due=data["due"])
    assert "Compromiso vencido" in client.get("/").text
    assert client.post(task + "/compromiso", data=form | {"due": "2026-11-19"}).status_code == 422
    for _ in range(2):
        assert client.post(task + "/compromiso", data=form | {"due": "2026-11-23"}).status_code == 303
    focus = client.get("/").text
    assert "Compromiso vencido" not in focus and "Previsión superada" in focus
    assert client.get(task).text.count("2026-11-20 → 2026-11-23") == 1
