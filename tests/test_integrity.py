import re
from contextlib import closing
from datetime import timedelta
from threading import Barrier
from concurrent.futures import ThreadPoolExecutor

import pytest

from gelm.db import connect


def test_concurrent_confirmation_and_key_reuse(app, client, draft):
    data = draft()
    cookie = client.get_cookie("session")
    ready = Barrier(2)

    def submit():
        other = app.test_client()
        other.set_cookie("session", cookie.value)
        ready.wait(timeout=5)
        result = other.post("/tareas", data=data.copy())
        assert result.status_code == 303
        return result.location

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = [pool.submit(submit) for _ in range(2)]
        assert results[0].result() == results[1].result()
    data["description"] += "!"
    assert client.post("/tareas", data=data).status_code == 409
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT count(*) FROM tasks").fetchone()[0] == 1
        assert db.execute("SELECT count(*) FROM items").fetchone()[0] == 2


@pytest.mark.parametrize("failure", ["busy", "after_header"])
def test_failed_write_then_retry(app, client, draft, failure):
    data = draft()
    with closing(connect(app.config["DATABASE"])) as db:
        if failure == "busy":
            db.execute("BEGIN IMMEDIATE")
        else:
            db.execute("""CREATE TRIGGER fail BEFORE INSERT ON items
                          BEGIN SELECT RAISE(ABORT, 'test rollback'); END""")
        failed = client.post("/tareas", data=data)
        assert failed.status_code == 503 and "No se guardó" in failed.text
        for value in (data["key"], data["title"], *data.getlist("item_title")):
            assert value in failed.text
        db.rollback()
        assert db.execute("SELECT count(*) FROM tasks").fetchone()[0] == 0
        assert db.execute("SELECT count(*) FROM items").fetchone()[0] == 0
        db.execute("DROP TRIGGER IF EXISTS fail")
    assert client.post("/tareas", data=data).status_code == 303


def test_same_titles_keep_separate_identities_and_original_dates(client, draft, instant):
    params = {"title": "<b>Informe</b>", "item_title": ["Revisar", "Revisar"]}
    data = draft(**params)
    one = client.post("/tareas", data=data).location
    two = client.post("/tareas", data=draft(**params)).location
    assert one != two
    detail = client.get(one).text
    assert "&lt;b&gt;Informe&lt;/b&gt;" in detail
    ids = re.findall('data-item="([^"]+)"', detail)
    form = {"csrf": data["csrf"]}
    urls = [f"{one}/elementos/{eid}/completar" for eid in ids]
    client.post(urls[0], data=form)
    html = client.get("/").text
    assert ids[0] not in html and ids[1] in html and one in html and two in html
    client.post(urls[1], data=form)
    assert client.post(one + "/finalizar", data=form).status_code == 303
    instant[0] += timedelta(days=1)
    for url in urls + [one + "/finalizar"]:
        assert client.post(url, data=form).status_code == 303
    detail = client.get(one).text
    assert detail.count("Completado · 2026-11-20") == 2
    assert "Finalizada · 2026-11-20" in detail
    assert "Pendiente" in client.get(two).text


def test_csrf_required_for_all_writes(app, client, draft):
    data = draft()
    path = client.post("/tareas", data=data).location
    eid = re.search('data-item="([^"]+)"', client.get(path).text)[1]
    for route in ("/tareas", "/tareas/revisar", path + "/finalizar", f"{path}/elementos/{eid}/completar"):
        assert app.test_client().post(route, data=data).status_code == 400
        assert client.post(route, data={}).status_code == 400
