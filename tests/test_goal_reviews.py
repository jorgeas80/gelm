from datetime import timedelta
from uuid import uuid4


def test_goal_review_stays_pending_and_keeps_both_notes(app, client, draft, instant):
    app.config["FOCUS_PREVIEW"] = True
    form = {"csrf": draft()["csrf"]}
    path = client.post("/objetivos", data=form | dict(
        key=uuid4().hex, title="Mejorar fiabilidad", state="En buen camino",
        evaluation_day="2026-11-21")).location
    metric = uuid4().hex
    assert client.post(path + "/metricas", data=form | dict(
        key=metric, title="Fallos", kind="number", target="5", comparison="le")).status_code == 303
    measurements = path + f"/metricas/{metric}/mediciones"
    assert client.post(measurements, data=form | dict(key=uuid4().hex, value="8")).status_code == 303
    assert "Mejorar fiabilidad" not in client.get("/").text
    preview = client.get("/desarrollo/focus/2026-11-21").text
    assert "Revisión para hoy" in preview and "/revision/posponer" not in preview

    instant[0] += timedelta(days=2)
    assert "Revisión pendiente" in client.get("/").text
    assert client.post(measurements, data=form | dict(key=uuid4().hex, value="3")).status_code == 303
    postpone = form | dict(evaluation_day="2026-11-21", state="En riesgo", note="Revisar el despliegue")
    assert client.post(path + "/revision/posponer", data=postpone | {"next_day": "2026-11-22"}).status_code == 422
    assert client.post(path + "/revision/posponer", data=postpone | {"next_day": "2026-11-24"}).status_code == 303
    assert "Mejorar fiabilidad" not in client.get("/").text
    history = client.get(path).text.split("Historial de revisiones")[1]
    assert "En riesgo" in history and "Fuera de meta" in history and "Revisar el despliegue" in history

    instant[0] += timedelta(days=2)
    assert "Cumple la meta" in client.get("/").text
    assert client.post(path + "/revision/conseguir", data=form | dict(
        evaluation_day="2026-11-24", note="Resultado confirmado")).status_code == 303
    assert "Mejorar fiabilidad" not in client.get("/").text
    history = client.get(path).text.split("Historial de revisiones")[1]
    assert "Resultado confirmado" in history and "Revisar el despliegue" in history


def test_focus_shows_tasks_before_goal_reviews(client, draft):
    data = draft()
    assert client.post("/tareas", data=data).status_code == 303
    assert client.post("/objetivos", data=dict(
        csrf=data["csrf"], key=uuid4().hex, title="Objetivo en revisión",
        state="En riesgo", evaluation_day=data["due"])).status_code == 303
    html = client.get("/").text
    assert html.index("data-task=") < html.index("Objetivos por revisar") < html.index("data-goal=")
