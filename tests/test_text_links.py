import re
from html.parser import HTMLParser
from uuid import uuid4

import pytest


class PageLinks(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.links = []
        self.tags = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        if tag == "a":
            self.links.append(dict(attrs))


@pytest.mark.parametrize("kind", ["task", "goal", "event"])
def test_descriptions_render_links_without_modifying_stored_text(app, client, draft, kind):
    text = "Primera línea\nConsulta https://example.com/manual?a=1&b=2.\nDespués."
    data = draft(description=text)
    if kind == "task":
        path = client.post("/tareas", data=data).location
    else:
        route = {"goal": "/objetivos", "event": "/eventos"}[kind]
        result = client.post(route, data=dict(
            csrf=data["csrf"], key=uuid4().hex, title="Referencia", description=text,
            state="En riesgo", day="2026-11-25"))
        assert result.status_code == 303
        path = result.location
    before = app.config["DATABASE"].read_bytes()
    detail = client.get(path).text
    link = next(link for link in PageLinks(detail).links
                if link.get("href") == "https://example.com/manual?a=1&b=2")
    assert link["target"] == "_blank"
    assert set(link["rel"].split()) == {"noopener", "noreferrer", "nofollow"}
    assert "Primera línea\nConsulta" in detail and "\nDespués." in detail
    assert app.config["DATABASE"].read_bytes() == before


def test_task_context_and_history_linkify_without_executing_html(client, draft):
    url = "https://example.com/manual"
    text = f'{url}\n<script>alert(1)</script> javascript:alert(1) data:text/html,test'
    data = draft(description=text, item_description=[text, ""])
    preview = client.post("/tareas/revisar", data=data)
    assert any(link.get("href") == url for link in PageLinks(preview.text).links)
    path = client.post("/tareas", data=data).location
    form = {"csrf": data["csrf"]}
    for route in ("/notas", "/recordatorios"):
        assert client.post(path + route, data=form | dict(
            key=uuid4().hex, text=text, day="2026-11-20")).status_code == 303
    for page in (client.get(path).text, client.get(path + "?vista=notas").text, client.get("/").text):
        parsed = PageLinks(page)
        assert any(link.get("href") == url for link in parsed.links)
        assert not any(link.get("href", "").startswith(("javascript:", "data:")) for link in parsed.links)
        assert "<script>alert(1)</script>" not in page
        assert "&lt;script&gt;alert(1)&lt;/script&gt;" in page
    assert client.post(path + "/contenido", data=form | dict(
        title=data["title"], description="Sin URL", previous_change="0")).status_code == 303
    detail = client.get(path).text
    history = client.get(path + "?vista=historial").text
    assert "Historial de título y descripción" in history
    assert f'href="{url}"' in history
    assert detail.count(f'href="{url}"') == 1
    assert client.get(path + "?vista=notas").text.count(f'href="{url}"') == 2
    textarea = re.search(r'<textarea name="description">\n(.*?)</textarea>', detail, re.S)[1]
    assert textarea == "Sin URL"
