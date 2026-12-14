from datetime import timedelta


def test_all_reasons_without_card_limit(client, draft, instant):
    ids = []
    for i, priority in enumerate(("Baja", "Importante", "Urgente", "Media", "Media", "Media")):
        result = client.post("/tareas", data=draft(priority=priority, title=f"Tarea {i}"))
        ids.append(result.location.split("/")[-1])
    html = client.get("/").text
    assert html.count('data-task="') == 6
    assert html.count("Vence hoy") == 6
    assert html.count("Previsto hoy") == 12
    assert html.index(ids[2]) < html.index(ids[1]) < html.index(ids[3]) < html.index(ids[0])
    instant[0] -= timedelta(days=1)
    assert 'data-task="' not in client.get("/").text
    instant[0] += timedelta(days=2)
    html = client.get("/").text
    assert html.count("Compromiso vencido") == 6
    assert html.count("Previsión superada") == 12


def test_early_item_signal_and_due_order(client, draft):
    late = client.post("/tareas", data=draft(due="2026-11-30")).location.split("/")[-1]
    early = client.post("/tareas", data=draft()).location.split("/")[-1]
    future = client.post("/tareas", data=draft(1)).location.split("/")[-1]
    html = client.get("/").text
    assert html.index(early) < html.index(late)
    assert future not in html
    assert future in client.get("/tareas").text


def test_preview_can_be_disabled(app, client):
    app.config["FOCUS_PREVIEW"] = False
    assert "Avanzar un día" not in client.get("/").text
    assert client.get("/desarrollo/focus/2026-11-21").status_code == 404


def test_read_only_preview_and_return(app, client, draft):
    import re

    app.config["FOCUS_PREVIEW"] = True
    data = draft(due="2026-11-21")
    detail = client.post("/tareas", data=data).location
    for eid in re.findall(r'data-item="([^"]+)"', client.get(detail).text):
        client.post(f"{detail}/elementos/{eid}/completar", data={"csrf": data["csrf"]})
    today = client.get("/").text
    assert 'data-task="' not in today
    assert 'href="/desarrollo/focus/2026-11-21"' in today
    before = app.config["DATABASE"].read_bytes()
    tomorrow = client.get("/desarrollo/focus/2026-11-21").text
    assert "Vence hoy" in tomorrow
    assert 'href="/desarrollo/focus/2026-11-22"' in tomorrow
    assert 'href="/">Volver a hoy' in tomorrow
    assert detail not in tomorrow and "/tareas/nueva" not in tomorrow
    assert "focus.js" not in tomorrow
    later = client.get("/desarrollo/focus/2026-11-22").text
    assert "Compromiso vencido" in later
    assert client.get("/").text == today
    assert app.config["DATABASE"].read_bytes() == before
    assert client.get("/desarrollo/focus/2026-02-30").status_code == 404
    assert client.get("/desarrollo/focus/9999-12-31").status_code == 200
