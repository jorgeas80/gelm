from uuid import uuid4

import re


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
