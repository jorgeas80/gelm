import re
from uuid import uuid4

import pytest


@pytest.mark.parametrize("source", ["title", "description", "item_title", "item_description", "note", "reminder"])
def test_search_includes_task_and_its_context(client, draft, source):
    changes = {source: "Un ÁRBOL singular"} if source not in ("note", "reminder") else {}
    if source.startswith("item_"):
        changes[source] = ["Un ÁRBOL singular", "Otro elemento"]
    data = draft(**changes)
    path = client.post("/tareas", data=data).location
    other = client.post("/tareas", data=draft()).location
    if source in ("note", "reminder"):
        form = dict(csrf=data["csrf"], key=uuid4().hex, text="Un ÁRBOL singular")
        route = "/notas" if source == "note" else "/recordatorios"
        assert client.post(path + route, data=form | {"day": "2026-11-25"}).status_code == 303
    page = client.get("/tareas", query_string={"q": "  a\u0301rBoL  "})
    assert page.status_code == 200 and path in page.text and other not in page.text
    assert "1 resultado." in page.text


def test_text_and_tag_filters_intersect_without_duplicates(app, client, draft):
    data = draft(description="Entrega prevista", item_title=["Entrega", "Entrega"],
                 item_description=["Entrega", "Entrega"])
    first = client.post("/tareas", data=data).location
    second = client.post("/tareas", data=draft(description="Entrega prevista")).location
    form = {"csrf": data["csrf"]}
    first_link = "/etiquetas/task/" + first.rsplit("/", 1)[1]
    assert client.post(first_link, data=form | {"name": "Equipo"}).status_code == 303
    detail = client.get(first).text
    tag_id = re.search(re.escape(first_link) + r'/([^"]+)/quitar', detail)[1]
    item_id = re.search('data-item="([^"]+)"', client.get(second).text)[1]
    assert client.post("/etiquetas/item/" + item_id, data=form | {"name": "Equipo"}).status_code == 303
    for route in ("/notas", "/recordatorios"):
        assert client.post(first + route, data=form | dict(
            key=uuid4().hex, text="Entrega", day="2026-11-25")).status_code == 303
    before = app.config["DATABASE"].read_bytes()
    for filters in ({"etiqueta": tag_id}, {"q": "entrega", "etiqueta": tag_id}):
        page = client.get("/tareas", query_string=filters).text
        assert page.count(f'href="{first}"') == 1
        assert f'href="{second}"' not in page
        assert f'value="{tag_id}" selected' in page
        assert "Limpiar filtros" in page
    assert app.config["DATABASE"].read_bytes() == before
    page = client.get("/tareas", query_string={"q": "inexistente", "etiqueta": tag_id}).text
    assert "0 resultados." in page and "No hay tareas abiertas que coincidan" in page
    assert first in client.get("/tareas").text and second in client.get("/tareas").text


@pytest.mark.parametrize("text", ["100%", "a_b", "' OR 1=1 --", "<script>"])
def test_search_treats_query_as_literal_text(client, draft, text):
    first = client.post("/tareas", data=draft(title="Buscar " + text)).location
    second = client.post("/tareas", data=draft(title="Cualquier otra tarea")).location
    page = client.get("/tareas", query_string={"q": text})
    assert page.status_code == 200 and f'href="{first}"' in page.text and f'href="{second}"' not in page.text
    if text == "<script>":
        assert '<script>' not in page.text and "&lt;script&gt;" in page.text


def test_search_includes_finished_tasks_and_historical_context(client, draft):
    data = draft(item_title=["Certificado"], item_description=["Referencia archivada"],
                 item_planned=["2026-11-20"])
    path = client.post("/tareas", data=data).location
    form = {"csrf": data["csrf"]}
    item_id = re.search('data-item="([^"]+)"', client.get(path).text)[1]
    assert client.post(f"{path}/elementos/{item_id}/retirar",
                       data=form | {"reason": "Ya no hace falta"}).status_code == 303
    assert client.post(path + "/finalizar", data=form).status_code == 303
    page = client.get("/tareas", query_string={"q": "referencia archivada"}).text
    assert path in page and "1 resultado." in page
    assert "<details open><summary>Finalizadas (1)</summary>" in page
    assert client.get("/tareas", query_string={"etiqueta": "no-existe"}).status_code == 422
