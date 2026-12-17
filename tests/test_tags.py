from uuid import uuid4

import re
import sqlite3
from contextlib import closing

import pytest
from werkzeug.datastructures import MultiDict

from gelm import memory, reminders, tags
from gelm.db import connect


@pytest.mark.parametrize("kind", ["note", "reminder"])
def test_task_note_and_reminder_tags_return_to_their_tab(client, draft, kind):
    data = draft(item_title=[], item_description=[], item_planned=[])
    path = client.post("/tareas", data=data).location
    key = uuid4().hex
    form = {"csrf": data["csrf"]}
    route = "/notas" if kind == "note" else "/recordatorios"
    assert client.post(path + route, data=form | dict(
        key=key, text="Consultar al equipo", day="2026-11-25")).status_code == 303
    endpoint = f"/etiquetas/{kind}/{key}"
    tagged = client.post(endpoint, data=form | {"name": "Equipo"})
    assert tagged.location == path + f"?vista=notas#etiquetas-{kind}-{key}"
    page = client.get(tagged.location).text
    assert "Consultar al equipo" in page and "tag-chip" in page
    assert 'id="lista"' not in page
    detach = re.search(re.escape(endpoint) + r'/[^"]+/quitar', page)[0]
    removed = client.post(detach, data=form)
    assert removed.location == tagged.location
    assert '<span class="tag-chip">Equipo</span>' not in client.get(removed.location).text


@pytest.mark.parametrize(("kind", "listing"), [
    ("task", "/tareas"), ("event", "/eventos"), ("goal", "/objetivos"), ("person", "/para-hablar"),
])
def test_tags_visible_on_their_list_entry(client, draft, kind, listing):
    data = draft(item_title=[], item_description=[], item_planned=[])
    form = {"csrf": data["csrf"]}
    paths = []
    for _ in range(2):
        if kind == "task":
            path = client.post(listing, data=draft(
                title="Mismo título", item_title=[], item_description=[], item_planned=[])).location
        elif kind == "person":
            path = client.post(listing, data=form | {"reference": f"Persona {len(paths)}"}).location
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
    def displayed(path):
        return "".join(re.findall(r'<p class="tag-chips">(.*?)</p>', client.get(path).text, re.S))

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
    assert "background-color:#ede1fd;color:#000\">ARGOS 2" not in displayed(task)
    assert "background-color:#ede1fd;color:#000\">ARGOS 2" in displayed(goal)
    assert client.post("/etiquetas/fake/" + metric_id, data=form | {"name": "En blanco"}).status_code == 404


@pytest.mark.parametrize("kind", ["task", "followup", "goal", "memory", "event"])
def test_creation_tags_are_atomic_reused_normalized_and_idempotent(app, client, draft, kind):
    with closing(connect(app.config["DATABASE"])) as db:
        memory.configure(db, "1")
        known = tags.get_or_create(db, "Equipo", "#cde9f4")
    form = draft(item_title=[], item_description=[], item_planned=[])
    form.setlist("tag_id", [known, known])
    form.setlist("tag_name", ["  EQUIPO ", "Revisio\u0301n", "REVISIÓN"])
    form.setlist("tag_color", ["#f6d5d5", "#d5ecda", ""])
    if kind == "task":
        route = "/tareas"
        review = client.post("/tareas/revisar", data=form)
        assert review.status_code == 200 and 'name="tag_id"' in review.text
        assert 'name="tag_name"' in review.text
        back = client.post("/tareas/nueva", data=form)
        assert known in back.text and "REVISIÓN" in back.text
    else:
        route = {"goal": "/objetivos", "memory": "/memoria/nueva",
                 "followup": "/seguimiento/nuevo", "event": "/eventos"}[kind]
        form["state"] = "En espera" if kind == "followup" else "En riesgo"
        form["day"] = "2026-11-25"
    first = client.post(route, data=form)
    assert first.status_code == 303
    assert client.post(route, data=form).location == first.location
    with closing(connect(app.config["DATABASE"])) as db:
        entity_id = first.location.rsplit("/", 1)[1]
        linked = tags.linked(db, "task" if kind == "followup" else kind, entity_id)
        assert {tag["name"] for tag in linked} == {"Equipo", "Revisión"}
        assert len(linked) == 2 and len(tags.catalog(db)) == 2
        assert next(tag for tag in linked if tag["id"] == known)["color"] == "#cde9f4"
    if kind in ("goal", "memory", "event"):
        changed = MultiDict(form)
        changed.setlist("tag_name", ["Otra"])
        changed.setlist("tag_color", [""])
        assert client.post(route, data=changed).status_code == 409
        with closing(connect(app.config["DATABASE"])) as db:
            assert len(tags.catalog(db)) == 2


@pytest.mark.parametrize("kind", ["task", "followup", "goal", "memory", "event"])
@pytest.mark.parametrize("damage", ["missing_id", "bad_color"])
def test_bad_creation_tags_preserve_both_object_draft_and_selection(app, client, draft, kind, damage):
    with closing(connect(app.config["DATABASE"])) as db:
        memory.configure(db, "1")
    form = draft(title="Conservar este borrador", description="Contexto conservado",
                 item_title=[], item_description=[], item_planned=[])
    form["state"] = "En espera" if kind == "followup" else "En riesgo"
    form["day"] = "2026-11-25"
    form["tag_name"] = "Nueva pendiente"
    form["tag_color"] = "#d5ecda"
    if damage == "missing_id":
        form["tag_id"] = "missing"
    else:
        form["tag_color"] = "red; background-image:url(https://example.com/no)"
    route = {"task": "/tareas", "followup": "/seguimiento/nuevo", "goal": "/objetivos",
             "memory": "/memoria/nueva", "event": "/eventos"}[kind]
    response = client.post(route, data=form)
    assert response.status_code == 422
    assert form["title"] in response.text and form["key"] in response.text and form["tag_name"] in response.text
    assert 'style="background-color:red;' not in response.text
    with closing(connect(app.config["DATABASE"])) as db:
        table = {"task": "tasks", "followup": "tasks", "goal": "goals",
                 "memory": "memory_entries", "event": "events"}[kind]
        assert db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0] == 0
        assert tags.catalog(db) == []


@pytest.mark.parametrize("kind", ["task", "followup", "goal", "memory", "event"])
def test_link_storage_failure_rolls_back_owner_and_catalog_and_preserves_form(app, client, draft, monkeypatch, kind):
    with closing(connect(app.config["DATABASE"])) as db:
        memory.configure(db, "1")
        known = tags.get_or_create(db, "Existente", "")
    original = tags.link_selection

    def fail_link(db, *args, **kwargs):
        db.set_authorizer(lambda action, table, column, schema, trigger:
                          sqlite3.SQLITE_DENY if action == sqlite3.SQLITE_INSERT and table == "tag_links"
                          else sqlite3.SQLITE_OK)
        return original(db, *args, **kwargs)

    monkeypatch.setattr(tags, "link_selection", fail_link)
    form = draft(title="No perder", item_title=[], item_description=[], item_planned=[])
    form.update(dict(state="En espera" if kind == "followup" else "En riesgo",
                     tag_name="Pendiente", tag_color="#d5ecda", tag_id=known, day="2026-11-25"))
    route = {"task": "/tareas", "followup": "/seguimiento/nuevo", "goal": "/objetivos",
             "memory": "/memoria/nueva", "event": "/eventos"}[kind]
    response = client.post(route, data=form)
    assert response.status_code == 503
    assert form["title"] in response.text and form["key"] in response.text and "Pendiente" in response.text
    assert f'name="tag_id" value="{known}"' in response.text
    with closing(connect(app.config["DATABASE"])) as db:
        table = {"task": "tasks", "followup": "tasks", "goal": "goals",
                 "memory": "memory_entries", "event": "events"}[kind]
        assert db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0] == 0
        assert [tag["name"] for tag in tags.catalog(db)] == ["Existente"]


@pytest.mark.parametrize("invalid", ["title", "day"])
def test_event_validation_preserves_fields_and_tags_until_retry(app, client, draft, invalid):
    with closing(connect(app.config["DATABASE"])) as db:
        known = tags.get_or_create(db, "Equipo", "")
    form = draft(title="Preparar presentación", description="Contexto del evento",
                 day="2026-11-25", tag_id=known, tag_name="Revisión", tag_color="#d5ecda")
    form[invalid] = ""
    response = client.post("/eventos", data=form)
    assert response.status_code == 422 and '<p role="alert"' in response.text
    assert f'name="key" value="{form["key"]}"' in response.text
    assert form["description"] in response.text and "Revisión" in response.text
    assert f'value="{known}" checked' in response.text
    if invalid == "title":
        assert 'name="day" value="2026-11-25"' in response.text
    else:
        assert form["title"] in response.text
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT COUNT(*) FROM events").fetchone()[0] == 0
        assert [tag["name"] for tag in tags.catalog(db)] == ["Equipo"]
    form["title"], form["day"] = "Preparar presentación", "2026-11-25"
    created = client.post("/eventos", data=form)
    assert created.status_code == 303
    event_id = created.location.rsplit("/", 1)[1]
    with closing(connect(app.config["DATABASE"])) as db:
        assert {tag["name"] for tag in tags.linked(db, "event", event_id)} == {"Equipo", "Revisión"}
    assert client.post(f"/etiquetas/event/{event_id}/{known}/quitar",
                       data={"csrf": form["csrf"]}).status_code == 303
    assert client.post("/eventos", data=form).status_code == 409
    with closing(connect(app.config["DATABASE"])) as db:
        assert [tag["name"] for tag in tags.linked(db, "event", event_id)] == ["Revisión"]


def test_tags_on_standalone_reminder_return_to_its_own_detail(app, client, draft):
    form = draft()
    with closing(connect(app.config["DATABASE"])) as db:
        rid = reminders.create_record(db, dict(key=uuid4().hex, text="Aviso", day="2026-11-20"))
    result = client.post("/etiquetas/reminder/" + rid, data=dict(csrf=form["csrf"], name="Contexto"))
    assert result.status_code == 303
    assert result.location.startswith("/recordatorios/" + rid)
    assert client.get(result.location).status_code == 200
