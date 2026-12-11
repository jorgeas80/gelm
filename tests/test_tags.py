from uuid import uuid4

import re

import pytest


@pytest.mark.parametrize(("kind", "listing"), [
    ("task", "/tareas"), ("event", "/eventos"), ("goal", "/objetivos"),
])
def test_tags_visible_on_their_list_entry(client, draft, kind, listing):
    data = draft(item_title=[], item_description=[], item_planned=[])
    form = {"csrf": data["csrf"]}
    paths = []
    for _ in range(2):
        if kind == "task":
            path = client.post(listing, data=draft(
                title="Mismo título", item_title=[], item_description=[], item_planned=[])).location
        else:
            path = client.post(listing, data=form | dict(
                key=uuid4().hex, title="Mismo título", state="En riesgo", day="2026-11-20")).location
        paths.append(path)
    link = "/etiquetas/" + kind + "/" + paths[0].rsplit("/", 1)[1]
    assert client.post(link, data=form | {"name": "Equipo", "color": "#000000"}).status_code == 303
    assert client.post(link, data=form | {"name": "<Sin color>"}).status_code == 303

    def entries():
        cards = re.findall(r'<article class="card(?: [^"]*)?">(.*?)</article>', client.get(listing).text, re.S)
        return [next(card for card in cards if f'href="{path}"' in card) for path in paths]

    tagged, untagged = entries()
    assert '<span class="tag-chip" style="background-color:#000000;color:#fff">Equipo</span>' in tagged
    assert '<span class="tag-chip">&lt;Sin color&gt;</span>' in tagged
    assert "tag-chip" not in untagged
    assert "entity-tags" not in tagged and "<form" not in tagged
    catalog = client.get("/gestion/etiquetas").text
    route = re.search(r'<summary>\s*<span[^>]*>Equipo</span>\s*</summary>\s*<form[^>]*action="([^"]+)"',
                      catalog)[1]
    tag_id = route.rsplit("/", 1)[1]
    assert client.post(route,
                       data=form | {"name": "Renombrada", "color": "#ffffff"}).status_code == 303
    assert "Renombrada" in entries()[0]
    assert client.post(link + "/" + tag_id + "/quitar", data=form).status_code == 303
    assert "Renombrada" not in entries()[0]
    if kind == "task":
        assert client.post(paths[0] + "/finalizar", data=form).status_code == 303
        assert '<span class="tag-chip">&lt;Sin color&gt;</span>' in entries()[0]


def test_reuse_recolor_and_detach_independently(client, draft):
    data = draft()
    task = client.post("/tareas", data=data).location
    form = {"csrf": data["csrf"]}
    goal_id = uuid4().hex
    goal = client.post("/objetivos", data=form | dict(
        key=goal_id, title="Fiabilidad", state="En riesgo")).location
    metric_id = uuid4().hex
    assert client.post(goal + "/metricas", data=form | dict(
        key=metric_id, title="Fallos", kind="number")).status_code == 303
    link = "/etiquetas/task/" + task.rsplit("/", 1)[1]
    metric_link = "/etiquetas/metric/" + metric_id
    assert client.post(link, data=form | {"name": "ARGOS", "color": "#d0efea"}).status_code == 303
    assert client.post(metric_link, data=form | {"name": "argos"}).status_code == 303
    assert client.post(link, data=form | {"name": "Patata"}).status_code == 303
    assert "background-color:#d0efea;color:#000\">ARGOS" in client.get(task).text and "background-color:#d0efea;color:#000\">ARGOS" in client.get(goal).text
    page = client.get("/gestion/etiquetas").text
    route = re.search(r'<summary>\s*<span[^>]*>ARGOS</span>\s*</summary>\s*<form[^>]*action="([^"]+)"', page)[1]
    tag_id = route.rsplit("/", 1)[1]
    assert client.post(route, data=form | {"name": "ARGOS 2", "color": "#ede1fd"}).status_code == 303
    assert "background-color:#ede1fd;color:#000\">ARGOS 2" in client.get(task).text
    assert "background-color:#ede1fd;color:#000\">ARGOS 2" in client.get(goal).text
    assert client.post(link + "/" + tag_id + "/quitar", data=form).status_code == 303
    assert "background-color:#ede1fd;color:#000\">ARGOS 2" not in client.get(task).text
    assert "background-color:#ede1fd;color:#000\">ARGOS 2" in client.get(goal).text
    assert client.post("/etiquetas/fake/" + metric_id, data=form | {"name": "En blanco"}).status_code == 404
