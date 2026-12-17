import re
from uuid import uuid4


def test_withdraw_preserves_history_and_removes_requirements(client, draft):
    data = draft(due="2026-11-25", item_title=["Certificado"], item_description=[""],
                 item_planned=["2026-11-20"])
    path = client.post("/tareas", data=data).location
    eid = re.search('data-item="([^"]+)"', client.get(path).text)[1]
    form = {"csrf": data["csrf"]}
    assert client.post(path + "/recordatorios", data=form | dict(
        key=uuid4().hex, text="Pedir certificado", item_id=eid, day="2026-11-20")).status_code == 303
    item = f"{path}/elementos/{eid}"
    assert "Pedir certificado" in client.get("/").text
    assert client.post(item + "/retirar", data=form | {"reason": " "}).status_code == 422
    for _ in range(2):
        assert client.post(item + "/retirar", data=form | {"reason": "Ya no hace falta"}).status_code == 303
    assert path not in client.get("/").text
    detail = client.get(path).text
    assert "Retirado · 2026-11-20" in detail and detail.count("Ya no hace falta") == 1
    assert "Sin efecto" in client.get(path + "?vista=notas").text
    assert client.post(item + "/completar", data=form).status_code == 409
    assert client.post(path + "/finalizar", data=form).status_code == 303
