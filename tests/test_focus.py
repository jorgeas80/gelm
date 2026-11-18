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
