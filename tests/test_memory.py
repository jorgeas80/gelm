import re
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import timedelta
from pathlib import Path
from threading import Barrier
from uuid import uuid4

import pytest
from werkzeug.exceptions import NotFound

from gelm import create_app, memory, tasks
from gelm.db import connect
from tests.test_text_links import PageLinks


@pytest.fixture
def references(client):
    csrf = re.search('name="csrf" value="([^"]+)"', client.get("/configuracion").text)[1]
    assert client.post("/configuracion/memoria", data=dict(csrf=csrf, enabled="1")).status_code == 303

    def create(**changes):
        html = client.get("/memoria/nueva").text
        form = dict(csrf=csrf, key=re.search('name="key" value="([^"]+)"', html)[1],
                    title="Exportación de correos", body="Recurso disponible", links="", review_day="")
        form.update(changes)
        result = client.post("/memoria/nueva", data=form)
        assert result.status_code == 303
        return result.location, form
    return create


def test_module_disabled_by_default_and_all_mutations_need_csrf(client):
    csrf = re.search('name="csrf" value="([^"]+)"', client.get("/configuracion").text)[1]
    assert 'href="/memoria"' not in client.get("/").text
    for path in ("/memoria", "/memoria/nueva", "/memoria/missing", "/memoria/missing/editar"):
        assert client.get(path).status_code == 404
    assert client.post("/configuracion/memoria", data={"enabled": "1"}).status_code == 400
    assert client.post("/configuracion/memoria", data=dict(csrf=csrf, enabled="invalid")).status_code == 422
    assert client.get("/memoria").status_code == 404
    assert client.post("/configuracion/memoria", data=dict(csrf=csrf, enabled="1")).status_code == 303
    for path in ("/memoria/nueva", "/memoria/missing/editar", "/memoria/missing/notas",
                 "/memoria/missing/tareas", "/memoria/tareas/missing",
                 "/memoria/missing/tareas/missing/desvincular",
                 "/memoria/etiquetas/memory/missing", "/memoria/etiquetas/memory/missing/tag/quitar",
                 "/memoria/missing/revision/revisar"):
        assert client.post(path, data={}).status_code == 400


def test_disable_preserves_all_data_and_reopen_restores_links(app, client, draft, references, instant):
    path, form = references(review_day="2026-11-20")
    task_path = client.post("/tareas", data=draft()).location
    task_id = task_path.rsplit("/", 1)[1]
    csrf = {"csrf": form["csrf"]}
    assert client.post(path + "/notas", data=csrf | dict(key=uuid4().hex, text="Guía de uso")).status_code == 303
    entry_id = path.rsplit("/", 1)[1]
    assert client.post(f"/memoria/etiquetas/memory/{entry_id}", data=csrf | dict(
        name="Continuidad", without_color="1")).status_code == 303
    assert client.post(path + "/tareas", data=csrf | dict(task_id=task_id)).status_code == 303
    assert client.post(path + "/revision/posponer", data=csrf | dict(
        revision="0", next_day="2026-11-21", note="Esperar confirmación")).status_code == 303
    tables = ("memory_entries", "memory_notes", "memory_task_links", "memory_reviews", "tag_links")
    with closing(connect(app.config["DATABASE"])) as db:
        before = {table: [tuple(row) for row in db.execute(f"SELECT * FROM {table}")] for table in tables}
    assert client.post("/configuracion/memoria", data=csrf | dict(enabled="0")).status_code == 303
    for suffix in ("", "/editar"):
        assert client.get(path + suffix).status_code == 404
    for endpoint, data in ((path + "/editar", form | dict(revision="1")),
                           (path + "/notas", csrf | dict(key=uuid4().hex, text="Oculta")),
                           (path + "/revision/revisar", csrf | dict(revision="1")),
                           (path + "/tareas", csrf | dict(task_id=task_id)),
                           (f"/memoria/tareas/{task_id}", csrf | dict(entry_id=entry_id)),
                           (path + f"/tareas/{task_id}/desvincular", csrf),
                           (f"/memoria/etiquetas/memory/{entry_id}", csrf | dict(name="Otra")),
                           (f"/memoria/etiquetas/memory/{entry_id}/tag/quitar", csrf),
                           ("/memoria/nueva", form | dict(key=uuid4().hex))):
        assert client.post(endpoint, data=data).status_code == 404
    with closing(connect(app.config["DATABASE"])) as db:
        assert {table: [tuple(row) for row in db.execute(f"SELECT * FROM {table}")] for table in tables} == before
        with pytest.raises(NotFound):
            memory.create(db, form | dict(key=uuid4().hex), instant[0])
    reopened = create_app(app.config["DATABASE"], app.config["CLOCK"]).test_client()
    assert reopened.get("/memoria").status_code == 404
    assert reopened.get(task_path).status_code == 200
    assert "/memoria" not in reopened.get(task_path).text
    instant[0] += timedelta(days=2)
    assert "Memoria por revisar" not in reopened.get("/").text
    token = re.search('name="csrf" value="([^"]+)"', reopened.get("/configuracion").text)[1]
    assert reopened.post("/configuracion/memoria", data=dict(csrf=token, enabled="1")).status_code == 303
    page = reopened.get(path)
    assert page.status_code == 200
    for text in ("Guía de uso", "Continuidad", task_path, "Esperar confirmación"):
        assert text in page.text
    assert path in reopened.get(task_path).text
    assert "Memoria por revisar" in reopened.get("/").text


def test_create_edit_validation_idempotence_and_safe_content(app, client, references):
    path, form = references(title="<b>Exportador</b>", body="<script>alert(1)</script>\nhttps://example.com/manual",
                            links="https://example.com/recurso\njavascript:alert(1)")
    html = client.get(path).text
    assert "&lt;b&gt;Exportador&lt;/b&gt;" in html and "&lt;script&gt;" in html
    assert '<script>alert(1)</script>' not in html and 'href="javascript:' not in html
    link = next(link for link in PageLinks(html).links if link.get("href") == "https://example.com/manual")
    assert link["target"] == "_blank" and set(link["rel"].split()) == {"noopener", "noreferrer", "nofollow"}
    assert 'href="https://example.com/recurso"' in html
    assert client.post("/memoria/nueva", data=form).location == path
    assert client.post("/memoria/nueva", data=form | dict(title="Distinto")).status_code == 409
    invalid = form | dict(key=uuid4().hex, title="", review_day="not-a-date")
    failed = client.post("/memoria/nueva", data=invalid)
    assert failed.status_code == 422 and invalid["key"] in failed.text and "&lt;script&gt;" in failed.text
    assert client.post("/memoria/nueva", data=invalid | dict(title="Válida")).status_code == 422
    edited = form | dict(revision="0", title="Nuevo título", review_day="2026-11-23")
    assert client.post(path + "/editar", data=edited | dict(title="")).status_code == 422
    assert client.post(path + "/editar", data=edited).status_code == 303
    assert client.post(path + "/editar", data=edited).status_code == 303
    assert client.post(path + "/editar", data=edited | dict(body="Edición antigua")).status_code == 409
    assert client.post(path + "/editar", data=edited | dict(revision="1", review_day="")).status_code == 303
    assert "Sin revisión programada" in client.get(path).text
    with closing(connect(app.config["DATABASE"])) as db:
        entry = db.execute("SELECT * FROM memory_entries").fetchone()
        assert entry["revision"] == 2 and entry["body"] == form["body"] and entry["review_day"] is None


def test_search_notes_links_review_notes_unicode_literal_and_tag_filter(app, client, references):
    path, form = references(title="E\u0301COLE", body="Contexto operativo", links="https://example.com/sharepoint",
                            review_day="2026-11-20")
    other, _ = references(title="Otro recurso", body="100aXX")
    entry_id = path.rsplit("/", 1)[1]
    note = dict(csrf=form["csrf"], key=uuid4().hex, text="ÍNDICE 100%_ 'literal'")
    assert client.post(path + "/notas", data=note).status_code == 303
    assert client.post(path + "/notas", data=note).status_code == 303
    assert client.post(path + "/notas", data=note | dict(text="Otro texto")).status_code == 409
    assert client.post(path + "/notas", data=note | dict(key=uuid4().hex)).status_code == 303
    assert client.post(f"/memoria/etiquetas/memory/{entry_id}", data=dict(
        csrf=form["csrf"], name="Continuidad", without_color="1")).status_code == 303
    assert client.post(path + "/revision/revisar", data=dict(
        csrf=form["csrf"], revision="0", note="Confirmado el respaldo")).status_code == 303
    for query in ("école", "OPERATIVO", "SHAREPOINT", "i\u0301ndice", "100%_", "'literal'", "RESPALDO"):
        html = client.get("/memoria", query_string=dict(q=query)).text
        assert "1 referencia." in html and f'href="{path}"' in html and f'href="{other}"' not in html
    with closing(connect(app.config["DATABASE"])) as db:
        tag_id = db.execute("SELECT id FROM tags").fetchone()[0]
    assert "1 referencia." in client.get("/memoria", query_string=dict(q="OPERATIVO", etiqueta=tag_id)).text
    assert "0 referencias." in client.get("/memoria", query_string=dict(q="Otro", etiqueta=tag_id)).text
    assert client.get("/memoria?etiqueta=missing").status_code == 422
    assert client.post(f"/memoria/etiquetas/task/{entry_id}", data=form).status_code == 404
    assert client.post(f"/memoria/etiquetas/memory/{entry_id}/{tag_id}/quitar", data=form).status_code == 303
    assert "0 referencias." in client.get("/memoria", query_string=dict(etiqueta=tag_id)).text


def test_links_are_bidirectional_idempotent_and_do_not_delete_entities(app, client, draft, references):
    path, form = references()
    task_path = client.post("/tareas", data=draft()).location
    entry_id, task_id = path.rsplit("/", 1)[1], task_path.rsplit("/", 1)[1]
    assert client.post(f"/memoria/tareas/{task_id}", data=form | dict(entry_id=entry_id)).location == task_path + "#memoria"
    assert client.post(path + "/tareas", data=form | dict(task_id=task_id)).status_code == 303
    assert f'href="{path}"' in client.get(task_path).text
    assert f'href="{task_path}"' in client.get(path).text
    assert client.get(path + "/editar").status_code == 200
    assert client.post(path + "/tareas", data=form | dict(task_id="missing")).status_code == 404
    assert client.post("/memoria/missing/tareas", data=form | dict(task_id=task_id)).status_code == 404
    assert "No hay referencias disponibles que coincidan." in client.get(task_path + "?memoria_q=no-existe").text
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT count(*) FROM memory_task_links").fetchone()[0] == 1
    assert client.post(path + f"/tareas/{task_id}/desvincular",
                       data=form | dict(origin="task")).location == task_path + "#memoria"
    assert f'href="{path}"' not in client.get(task_path).text
    assert client.get(path).status_code == 200 and client.get(task_path).status_code == 200


def test_reviews_only_when_due_with_preview_staleness_and_history(app, client, draft, instant, references):
    app.config["FOCUS_PREVIEW"] = True
    path, form = references(review_day="2026-11-21")
    references(title="Referencia sin revisión")
    task_path = client.post("/tareas", data=draft()).location
    assert 'data-memory="' not in client.get("/").text
    preview = client.get("/desarrollo/focus/2026-11-21").text
    assert "Revisión para hoy" in preview and "/revision/revisar" not in preview
    assert f'href="{path}"' not in preview
    instant[0] += timedelta(days=2)
    html = client.get("/").text
    assert "Revisión pendiente" in html and "Todo al día" not in html
    assert html.index(f'href="{task_path}"') < html.index("Memoria por revisar") < html.index('data-memory="')
    assert "Referencia sin revisión" not in html
    payload = dict(csrf=form["csrf"], revision="0", next_day="2026-11-22", note="Esperar despliegue")
    assert client.post(path + "/revision/posponer", data=payload).status_code == 422
    assert client.post(path + "/revision/posponer", data=payload | dict(next_day="")).status_code == 422
    payload["next_day"] = "2026-11-24"
    assert client.post(path + "/revision/posponer", data=payload).status_code == 303
    assert client.post(path + "/revision/posponer", data=payload).status_code == 409
    assert client.post(path + "/editar", data=form | dict(revision="0", title="Cambio antiguo")).status_code == 409
    assert client.post(path + "/revision/revisar", data=payload | dict(revision="1")).status_code == 409
    assert 'data-memory="' not in client.get("/").text
    instant[0] += timedelta(days=3)
    assert client.post(path + "/revision/revisar", data=dict(
        csrf=form["csrf"], revision="1", note="Operativo https://example.com/estado")).status_code == 303
    assert 'data-memory="' not in client.get("/").text
    history = client.get(path).text.split("Historial de revisiones")[1]
    assert "Esperar despliegue" in history and "https://example.com/estado" in history
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT count(*) FROM memory_reviews").fetchone()[0] == 2
        assert db.execute("SELECT review_day FROM memory_entries WHERE id=?", (path.rsplit("/", 1)[1],)).fetchone()[0] is None


def test_review_failure_rolls_back_history_and_allows_retry(app, client, references):
    path, form = references(review_day="2026-11-20")
    data = dict(csrf=form["csrf"], revision="0", note="Comprobado")
    with closing(connect(app.config["DATABASE"])) as db:
        db.execute("""CREATE TRIGGER fail_memory BEFORE UPDATE ON memory_entries
                      BEGIN SELECT RAISE(ABORT, 'test rollback'); END""")
        failed = client.post(path + "/revision/revisar", data=data)
        assert failed.status_code == 503 and "Almacén no disponible" in failed.text
        assert db.execute("SELECT count(*) FROM memory_reviews").fetchone()[0] == 0
        row = db.execute("SELECT review_day, revision FROM memory_entries").fetchone()
        assert tuple(row) == ("2026-11-20", 0)
        db.execute("DROP TRIGGER fail_memory")
    assert client.post(path + "/revision/revisar", data=data).status_code == 303
    assert "Todo al día" in client.get("/").text


@pytest.mark.parametrize("editing", [False, True])
def test_storage_failure_preserves_reference_form_for_retry(app, client, references, editing):
    path, form = references()
    endpoint = path + "/editar" if editing else "/memoria/nueva"
    payload = form | dict(key=uuid4().hex, revision="0", body="Contexto sin perder <b>texto</b>")
    with closing(connect(app.config["DATABASE"])) as db:
        db.execute(f"""CREATE TRIGGER fail_memory BEFORE {'UPDATE' if editing else 'INSERT'} ON memory_entries
                       BEGIN SELECT RAISE(ABORT, 'test rollback'); END""")
        failed = client.post(endpoint, data=payload)
        assert failed.status_code == 503 and "No se guardó la referencia" in failed.text
        assert "Contexto sin perder &lt;b&gt;texto&lt;/b&gt;" in failed.text
        assert f'name="revision" value="0"' in failed.text if editing else payload["key"] in failed.text
        db.execute("DROP TRIGGER fail_memory")
    assert client.post(endpoint, data=payload).status_code == 303


def test_error_pages_do_not_read_unavailable_module_settings(app, client, references):
    references()
    with closing(connect(app.config["DATABASE"])) as db:
        db.execute("DROP TABLE settings")
    for path in ("/", "/memoria"):
        response = client.get(path)
        assert response.status_code == 503 and "Almacén no disponible" in response.text


def test_concurrent_create_and_review_never_duplicate(app, client, references):
    path, form = references(review_day="2026-11-20")
    cookie = client.get_cookie("session")

    def submit(endpoint, payload, expected):
        ready = Barrier(2)

        def once():
            other = app.test_client()
            other.set_cookie("session", cookie.value)
            ready.wait(timeout=5)
            return other.post(endpoint, data=payload).status_code

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = [pool.submit(once) for _ in range(2)]
            assert sorted(result.result() for result in results) == expected

    submit("/memoria/nueva", form, [303, 303])
    submit(path + "/revision/revisar", dict(csrf=form["csrf"], revision="0"), [303, 409])
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT count(*) FROM memory_entries").fetchone()[0] == 1
        assert db.execute("SELECT count(*) FROM memory_reviews").fetchone()[0] == 1


def test_upgrade_from_previous_schema_keeps_existing_tasks_and_settings(tmp_path, draft, instant):
    path = tmp_path / "previous.sqlite3"
    migrations = sorted((Path(__file__).parents[1] / "gelm" / "migrations").glob("*.sql"))
    with closing(connect(path)) as db:
        previous = [script for script in migrations if script.name < "018"]
        for script in previous:
            db.executescript(script.read_text())
        db.execute(f"PRAGMA user_version={len(previous)}")
        task_id = tasks.create_task(db, tasks.read_draft(draft()), instant[0])
        before = dict(db.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone())
        secret = db.execute("SELECT value FROM settings WHERE key='session_key'").fetchone()[0]
    migrated = create_app(path)
    with closing(connect(path)) as db:
        after = db.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
        assert {key: after[key] for key in before} == before
        assert db.execute("SELECT value FROM settings WHERE key='session_key'").fetchone()[0] == secret
        assert not memory.enabled(db)
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []
    assert migrated.test_client().get(f"/tareas/{task_id}").status_code == 200
