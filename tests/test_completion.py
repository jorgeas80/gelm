import re
from datetime import timedelta


def test_separate_completion_and_close(client, draft, instant):
    data = draft(due="2026-11-21")
    path = client.post("/tareas", data=data).location
    items = re.findall(r'data-item="([^"]+)"', client.get(path).text)
    form = {"csrf": data["csrf"]}
    blocked = client.post(path + "/finalizar", data=form)
    assert blocked.status_code == 409
    assert all(t in blocked.text for t in data.getlist("item_title"))
    mark = lambda eid: client.post(f"{path}/elementos/{eid}/completar", data=form)
    assert mark(items[0]).status_code == 303
    assert items[0] not in client.get("/").text
    assert items[1] in client.get("/").text
    offer = mark(items[1])
    assert "Mantener abierta" in client.get(offer.location).text
    assert "Pendiente" in client.get(path).text
    assert path not in client.get("/").text
    assert path in client.get("/tareas").text
    instant[0] += timedelta(days=3)
    assert path in client.get("/").text
    assert client.post(path + "/finalizar", data=form).status_code == 303
    detail = client.get(path).text
    assert "Finalizada · 2026-11-23" in detail and "fuera de plazo" in detail
    assert detail.count("Completado · 2026-11-20") == 2
    assert path not in client.get("/").text


def test_other_task_item_and_empty_close(client, draft):
    data = draft()
    owner = client.post("/tareas", data=data).location
    eid = re.search(r'data-item="([^"]+)"', client.get(owner).text)[1]
    empty = client.post("/tareas", data=draft(item_title=[], item_description=[], item_planned=[])).location
    form = {"csrf": data["csrf"]}
    assert client.post(f"{empty}/elementos/{eid}/completar", data=form).status_code == 404
    assert client.post(empty + "/finalizar", data=form).status_code == 303
    assert "Finalizada" in client.get(empty).text
    assert "Pendiente" in client.get(owner).text
