import re
from uuid import uuid4


def test_reopen_restores_pending_signals_and_keeps_history(client, draft):
    data = draft()
    path = client.post("/tareas", data=data).location
    eid = re.search('data-item="([^"]+)"', client.get(path).text)[1]
    form = {"csrf": data["csrf"]}
    for title in ("Aviso pendiente", "Aviso atendido"):
        rid = uuid4().hex
        assert client.post(path + "/recordatorios", data=form | dict(
            key=rid, text=title, day=data["due"], item_id=eid)).status_code == 303
    client.post(f"{path}/recordatorios/{rid}/atender", data=form)
    item = f"{path}/elementos/{eid}"
    assert client.post(item + "/completar", data=form).status_code == 303
    detail = client.get(path).text
    assert "Sin efecto" in client.get(path + "?vista=notas").text
    assert eid not in client.get("/").text
    mark = re.search('name="completed_at" value="([^"]+)"', detail)[1]
    for _ in range(2):
        assert client.post(item + "/desmarcar", data=form | {"completed_at": mark}).status_code == 303
    focus = client.get("/").text
    assert eid in focus and "Aviso pendiente" in focus and "Aviso atendido" not in focus
    detail = client.get(path + "?vista=historial").text
    assert detail.count(" · Desmarcado") == 1 and detail.count(" · Marcado") == 1
    assert client.post(path + "/finalizar", data=form).status_code == 409
