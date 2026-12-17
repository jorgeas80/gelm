import re


def test_chain_signals_cycles_and_release(client, draft):
    data = draft(1, item_title=[], item_description=[], item_planned=[])
    paths = [client.post("/tareas", data=draft(1, title=title, item_title=[],
             item_description=[], item_planned=[])).location for title in ("Entrega", "Entorno", "Acceso")]
    form = {"csrf": data["csrf"]}

    def link(dependent, prerequisite):
        return client.post(dependent + "/vinculos/task",
                           data=form | {"prerequisite": prerequisite.split("/")[-1]})

    assert link(paths[0], paths[1]).status_code == 303
    assert link(paths[1], paths[2]).status_code == 303
    assert link(paths[2], paths[0]).status_code == 409
    assert paths[2] in client.get(paths[0] + "?vista=vinculos").text
    focus = client.get("/").text
    assert focus.count('data-task="') == 2 and "Bloquea · Entrega" in focus
    for index in (0, 1):
        assert client.post(paths[index] + "/finalizar", data=form).status_code == 409
    for path in reversed(paths):
        assert client.post(path + "/finalizar", data=form).status_code == 303
    assert 'data-task="' not in client.get("/").text


def test_draft_links_and_completion_order(client, draft):
    data = draft(item_key=["first", "second"], require_first=["second"], require_second=["first"])
    assert client.post("/tareas/revisar", data=data).status_code == 422
    del data["require_second"]
    assert client.post("/tareas/revisar", data=data).status_code == 200
    path = client.post("/tareas", data=data).location
    a, b = re.findall('data-item="([^"]+)"', client.get(path).text)
    form = {"csrf": data["csrf"]}
    assert client.post(f"{path}/elementos/{a}/completar", data=form).status_code == 409
    assert client.post(f"{path}/elementos/{b}/completar", data=form).status_code == 303
    assert client.post(f"{path}/elementos/{a}/completar", data=form).status_code == 303
    stamp = re.search('name="completed_at" value="([^"]+)"', client.get(path).text)[1]
    result = client.post(f"{path}/elementos/{b}/desmarcar", data=form | {"completed_at": stamp})
    assert result.status_code == 409
    assert "Desmarca primero" in result.text


def test_conflicting_dates_and_withdrawal(client, draft):
    data = draft(item_title=[], item_description=[], item_planned=[])
    early = client.post("/tareas", data=data).location
    late = client.post("/tareas", data=draft(1)).location
    form = {"csrf": data["csrf"]}
    route = early + "/vinculos/task"
    assert client.post(route, data=form | {"prerequisite": late.split("/")[-1]}).status_code == 303
    detail = client.get(early + "?vista=vinculos").text
    assert 'id="vinculos"' in detail and 'id="lista"' not in detail
    assert "Fechas al registrar el vínculo" in detail
    link = re.search(r'action="([^"]+/vinculos/task/[^"]+/retirar)"', detail)[1]
    assert client.post(link, data=form | {"reason": "Requisito externo cancelado"}).status_code == 303
    assert "Requisito externo cancelado" in client.get(early + "?vista=historial").text
    assert late not in client.get("/").text
    assert client.post(early + "/finalizar", data=form).status_code == 303
