import json
import re
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import UTC, timedelta
from pathlib import Path
from threading import Barrier
from uuid import uuid4

import pytest

from gelm import create_app, dependencies, followups, memory, tags, tasks
from gelm.db import connect


@pytest.fixture
def followup(client):
    def create(**changes):
        html = client.get("/seguimiento/nuevo").text
        form = {name: re.search(f'name="{name}" value="([^"]+)"', html)[1] for name in ("csrf", "key")}
        form.update(title="Seguir la propuesta", description="", review_day="", state="En espera")
        form.update(changes)
        result = client.post("/seguimiento/nuevo", data=form)
        assert result.status_code == 303
        return result.location, form
    return create


def test_followup_has_own_space_without_invented_deadline_or_priority(app, client, followup):
    path, form = followup(description="Contexto https://example.com/consulta\n<script>alert(1)</script>")
    assert client.post("/seguimiento/nuevo", data=form).location == path
    assert client.post("/seguimiento/nuevo", data=form | dict(title="Distinto")).status_code == 409
    html = client.get(path).text
    assert 'name="due"' not in html and 'name="priority"' not in html
    assert 'href="https://example.com/consulta"' in html and "&lt;script&gt;" in html
    assert f'href="{path}"' in client.get("/seguimiento").text
    assert f'href="{path}"' not in client.get("/tareas").text
    assert 'data-followup="' not in client.get("/").text and "Todo al día" in client.get("/").text
    assert client.post(path + "/contenido", data=form | dict(
        field="title", title="Seguir la oferta", previous_change="0")).status_code == 303
    with closing(connect(app.config["DATABASE"])) as db:
        task = db.execute("SELECT * FROM tasks").fetchone()
        assert task["due"] is None and task["priority"] is None and task["is_followup"] == 1
        assert task["title"] == "Seguir la oferta"
    restarted = create_app(app.config["DATABASE"], app.config["CLOCK"]).test_client()
    assert f'href="{path}"' in restarted.get("/seguimiento").text


@pytest.mark.parametrize("kind", ["task", "followup"])
def test_context_tabs_keep_only_essential_content_in_detail(app, client, draft, followup, kind):
    if kind == "followup":
        path, form = followup()
    else:
        form = draft()
        path = client.post("/tareas", data=form).location
    expected = {"vinculos": "vinculos", "personas": "personas", "eventos": "eventos"}
    main = client.get(path).text
    assert 'id="lista"' in main
    assert all(f'id="{section}"' not in main for section in ("vinculos", "personas", "eventos", "memoria"))
    assert ('id="revisiones"' in main) == (kind == "followup")
    assert ('name="due"' in main and 'name="state"' in main and 'name="priority"' in main) == (kind == "task")
    assert 'id="notas"' not in main and 'id="recordatorios"' not in main
    assert client.get(path + "?vista=memoria").status_code == 404
    assert client.post("/configuracion/memoria", data=dict(csrf=form["csrf"], enabled="1")).status_code == 303
    expected["memoria"] = "memoria"
    if kind == "task":
        expected["notas"] = "notas"
    else:
        assert client.get(path + "?vista=notas").status_code == 404
    for selected, section_id in expected.items():
        response = client.get(path, query_string={"vista": selected})
        assert response.status_code == 200
        assert f'vista={selected}" aria-current="page"' in response.text
        assert f'id="{section_id}"' in response.text and 'id="lista"' not in response.text
        assert all(f'id="{other}"' not in response.text for other in expected.values() if other != section_id)
        assert 'id="revisiones"' not in response.text
    assert client.get(path + "?vista=inexistente").status_code == 404


def test_invalid_forms_and_csrf_preserve_uncommitted_followup(app, client, followup):
    path, form = followup()
    invalid = form | dict(key=uuid4().hex, title="", description="No perder este contexto", review_day="invalid")
    response = client.post("/seguimiento/nuevo", data=invalid)
    assert response.status_code == 422 and invalid["description"] in response.text and invalid["key"] in response.text
    assert client.post("/seguimiento/nuevo", data=invalid | dict(title="Título")).status_code == 422
    assert client.post("/seguimiento/nuevo", data=form | dict(key=uuid4().hex, state="Desconocido")).status_code == 422
    for endpoint in ("/seguimiento/nuevo", path + "/seguimiento", path + "/activar",
                     path + "/seguimiento/fecha", path + "/seguimiento/revision/review"):
        assert client.post(endpoint, data={}).status_code == 400
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT count(*) FROM tasks").fetchone()[0] == 1


def test_conversion_keeps_identity_content_and_relationships(app, client, draft, instant):
    form = draft(due="2026-11-25", item_planned=["2026-11-20", "2026-11-24"])
    path = client.post("/tareas", data=form).location
    dependent = client.post("/tareas", data=draft(due="2026-11-28",
        item_title=[], item_description=[], item_planned=[])).location
    task_id, other_id = path.rsplit("/", 1)[1], dependent.rsplit("/", 1)[1]
    csrf = {"csrf": form["csrf"]}
    assert client.post(path + "/notas", data=csrf | dict(
        key=uuid4().hex, text="Información que no se debe perder")).status_code == 303
    reminder_id = uuid4().hex
    assert client.post(path + "/recordatorios", data=csrf | dict(
        key=reminder_id, text="Consultar al equipo", day="2026-11-20")).status_code == 303
    assert client.post(dependent + "/vinculos/task", data=csrf | dict(prerequisite=task_id)).status_code == 303
    with closing(connect(app.config["DATABASE"])) as db:
        memory.configure(db, "1")
        entry = memory.create(db, dict(key=uuid4().hex, title="Recurso asociado"), instant[0])
        memory.link_task(db, entry, task_id, "2026-11-20")
        tag = tags.get_or_create(db, "Equipo", "")
        db.execute("INSERT INTO tag_links VALUES ('task', ?, ?)", (task_id, tag))
        tables = ("items", "notes", "reminders", "task_dependencies", "memory_task_links", "tag_links")
        before = {table: [tuple(row) for row in db.execute(f"SELECT * FROM {table}")] for table in tables}
    old_review = client.post(path + "/compromiso/revisar", data=csrf | dict(
        due="2026-11-26", previous_due="2026-11-25"))
    plan = re.search('name="plan" value="([^"]+)"', old_review.text)[1]
    assert client.get(path + "/seguimiento").status_code == 200
    assert client.post(path + "/seguimiento", data=csrf | dict(revision="0", review_day="")).location == path
    assert client.post(path + "/compromiso", data=csrf | dict(plan=plan)).status_code == 409
    assert client.post(path + "/organizacion", data=csrf | dict(field="priority", priority="Urgente")).status_code == 422
    assert f'data-task="{task_id}"' not in client.get("/").text
    assert client.post(dependent + "/finalizar", data=csrf).status_code == 409
    html = client.get(path).text
    assert "Equipo" in html and "Información que no se debe perder" not in html
    assert 'id="notas"' not in html and 'id="recordatorios"' not in html
    assert path not in client.get("/seguimiento", query_string=dict(q="Información que no se debe perder")).text
    assert path not in client.get("/seguimiento", query_string=dict(q="Consultar al equipo")).text
    assert client.post(path + f"/recordatorios/{reminder_id}/atender", data=csrf | dict(
        note="No crear una nota al atender un aviso antiguo")).status_code == 409
    invalid = csrf | dict(revision="1", due="2026-11-21", priority="Importante")
    response = client.post(path + "/activar", data=invalid)
    assert response.status_code == 422 and "El compromiso debe cubrir" in response.text
    assert 'value="2026-11-21"' in response.text
    assert client.post(path + "/activar", data=invalid | dict(due="2026-11-26")).location == path
    assert "Información que no se debe perder" in client.get(path + "?vista=notas").text
    assert f'href="{path}"' in client.get("/tareas").text and f'href="{path}"' not in client.get("/seguimiento").text
    history = client.get(path + "?vista=historial").text
    assert "Pasada a Seguimiento" in history and "2026-11-25" in history and "Activada como tarea" in history
    with closing(connect(app.config["DATABASE"])) as db:
        assert {table: [tuple(row) for row in db.execute(f"SELECT * FROM {table}")] for table in tables} == before
        assert db.execute("SELECT count(*) FROM tasks").fetchone()[0] == 2
        assert db.execute("SELECT is_followup, due FROM tasks WHERE id=?", (task_id,)).fetchone()["due"] == "2026-11-26"
        assert db.execute("SELECT dependent FROM task_dependencies").fetchone()[0] == other_id


def test_followup_rejects_retired_state_and_date_controls(app, client, followup):
    path, form = followup()
    page = client.get(path).text
    assert 'name="state"' not in page and 'name="review_day"' not in page
    assert "Guardar fecha de revisión" not in page and "Posponer revisión" not in page
    assert client.post(path + "/organizacion", data=form | dict(field="state", state="En proceso")).status_code == 422
    assert client.post(path + "/seguimiento/fecha", data=form | dict(revision="0", review_day="2026-11-22")).status_code == 409
    assert client.post(path + "/seguimiento/revision/postpone", data=form | dict(
        revision="0", next_day="2026-11-22", note="Formulario anterior")).status_code == 409
    assert client.post(path + "/organizacion", data=form | dict(priority="Media", state="En espera")).status_code == 422
    with closing(connect(app.config["DATABASE"])) as db:
        row = db.execute("SELECT state, priority, review_day FROM tasks").fetchone()
        assert tuple(row) == ("En espera", None, None)
        assert not db.execute("SELECT * FROM task_settings_changes").fetchall()
        assert not db.execute("SELECT * FROM task_workflow_history").fetchall()


@pytest.mark.parametrize("text", ["", "  \n "])
def test_followup_note_requires_text_without_changing_current_review(app, client, followup, text):
    path, form = followup(review_day="2026-11-25")
    response = client.post(path + "/seguimiento/revision/review", data=form | dict(
        revision="0", note=text, next_day="2026-11-27"))
    assert response.status_code == 422 and "Escribe un texto" in response.text
    assert 'value="2026-11-27"' in response.text
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT review_day FROM tasks").fetchone()[0] == "2026-11-25"
        assert not db.execute("SELECT * FROM task_workflow_history").fetchall()


def test_due_followup_can_close_from_focus_without_creating_a_note(app, client, followup):
    path, form = followup(review_day="2026-11-20")
    page = client.get("/").text
    assert "Añadir nota" in page and "Cerrar seguimiento" in page
    assert "Posponer revisión" not in page and "En espera" not in page
    assert client.post(path + "/finalizar", data=form | {"revision": "0"}).status_code == 303
    assert path not in client.get("/").text
    with closing(connect(app.config["DATABASE"])) as db:
        assert not db.execute("SELECT * FROM task_workflow_history").fetchall()
        assert db.execute("SELECT finished_day FROM tasks").fetchone()[0] == "2026-11-20"


def test_adding_note_preserves_legacy_reviews_dates_and_postponements(app, client, followup, instant):
    path, form = followup(review_day="2026-11-25")
    with closing(connect(app.config["DATABASE"])) as db:
        task = db.execute("SELECT * FROM tasks").fetchone()
        for action in ("schedule", "review", "postpone"):
            followups.record(db, task, action, None, None, "2026-11-25", "", instant[0])
        before = [dict(row) for row in db.execute("SELECT * FROM task_workflow_history ORDER BY id")]
    history = client.get(path + "?vista=historial").text
    for label in ("Fecha de revisión modificada", "Revisión realizada", "Revisión pospuesta"):
        assert label in history
    assert client.post(path + "/seguimiento/revision/review", data=form | dict(
        revision="0", note="Primera nota con el nuevo recorrido", next_day="")).status_code == 303
    with closing(connect(app.config["DATABASE"])) as db:
        after = [dict(row) for row in db.execute("SELECT * FROM task_workflow_history ORDER BY id")]
        assert after[:-1] == before
        assert after[-1]["old_review_day"] == "2026-11-25" and after[-1]["new_review_day"] is None
        assert not db.execute("SELECT * FROM notes").fetchall()


def test_reviews_only_surface_on_their_date_and_keep_history(app, client, followup, instant):
    app.config["FOCUS_PREVIEW"] = True
    path, form = followup(review_day="2026-11-21")
    assert "Seguimientos por revisar" not in client.get("/").text
    preview = client.get("/desarrollo/focus/2026-11-21").text
    assert 'data-followup="' in preview and "/seguimiento/revision/" not in preview
    instant[0] += timedelta(days=2)
    html = client.get("/").text
    assert "Revisión pendiente" in html and "Todo al día" not in html and 'data-task="' not in html
    assert client.post(path + "/seguimiento/revision/unknown", data=form).status_code == 404
    payload = form | dict(revision="0", next_day="2026-11-22", note="Esperar confirmación")
    assert client.post(path + "/seguimiento/revision/review", data=payload).status_code == 422
    payload["next_day"] = "2026-11-23"
    assert client.post(path + "/seguimiento/revision/review", data=payload).status_code == 303
    assert client.post(path + "/seguimiento/revision/review", data=payload).status_code == 409
    assert "Seguimientos por revisar" not in client.get("/").text
    instant[0] += timedelta(days=2)
    assert client.post(path + "/seguimiento/revision/review", data=form | dict(
        revision="1", note="Confirmado https://example.com/resultado")).status_code == 303
    assert "Seguimientos por revisar" not in client.get("/").text
    assert f'href="{path}"' in client.get("/seguimiento").text
    assert "1 resultado." in client.get("/seguimiento?q=CONFIRMADO").text
    assert "0 resultados." in client.get("/tareas?q=CONFIRMADO").text
    history = client.get(path + "?vista=historial").text
    assert "Esperar confirmación" in history and 'href="https://example.com/resultado"' in history
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT finished_day FROM tasks").fetchone()[0] is None


def test_followups_reuse_checklists_tags_and_search_reviews(app, client, followup):
    path, form = followup(title="E\u0301COLE")
    assert client.post(path + "/elementos", data=form | dict(
        key=uuid4().hex, title="Comprobar oferta", description="Referencia", planned="2026-12-01")).status_code == 303
    assert client.post(path + "/seguimiento/revision/review", data=form | dict(
        revision="0", note="ÍNDICE 100%_")).status_code == 303
    with closing(connect(app.config["DATABASE"])) as db:
        task_id = path.rsplit("/", 1)[1]
        tag_id = tags.get_or_create(db, "Equipo", "")
        db.execute("INSERT INTO tag_links VALUES ('task', ?, ?)", (task_id, tag_id))
    for query in ("ÉCOLE", "OFERTA", "i\u0301ndice", "100%_"):
        html = client.get("/seguimiento", query_string=dict(q=query, etiqueta=tag_id)).text
        assert "1 resultado." in html and f'href="{path}"' in html
    assert "0 resultados." in client.get("/seguimiento", query_string=dict(q="No existe", etiqueta=tag_id)).text
    assert client.get("/seguimiento?etiqueta=missing").status_code == 422
    assert client.post(path + "/finalizar", data=form).status_code == 409
    item = re.search('data-item="([^"]+)"', client.get(path).text)[1]
    assert client.post(path + f"/elementos/{item}/retirar", data=form | dict(reason="No procede")).status_code == 303
    assert client.post(path + "/finalizar", data=form).status_code == 303
    assert client.get(path).status_code == 200
    assert "Cerrados (1)" in client.get("/seguimiento").text
    assert client.get(path + "/activar").status_code == 409
    assert 'data-followup="' not in client.get("/").text


@pytest.mark.parametrize("endpoint", ["note", "reminder", "linked_record"])
def test_followups_reject_new_notes_and_reminders(app, client, followup, endpoint):
    path, form = followup()
    task_id = path.rsplit("/", 1)[1]
    routes = {"note": path + "/notas", "reminder": path + "/recordatorios",
              "linked_record": "/recordatorios/nuevo"}
    response = client.post(routes[endpoint], data=form | dict(
        key=uuid4().hex, text="Usar revisiones", day="2026-11-25", task_id=task_id))
    assert response.status_code == 409 and "Añadir nota" in response.text
    assert f'<option value="{task_id}"' not in client.get("/recordatorios/nuevo").text
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT COUNT(*) FROM notes").fetchone()[0] == 0
        assert db.execute("SELECT COUNT(*) FROM reminders").fetchone()[0] == 0


@pytest.mark.parametrize("scheduled", ["", "2026-11-25"])
def test_ad_hoc_reviews_keep_creation_and_append_without_duplicate_notes(app, client, followup, instant, scheduled):
    path, form = followup(description="Ticket en espera", review_day=scheduled)
    with closing(connect(app.config["DATABASE"])) as db:
        before = dict(db.execute("SELECT * FROM tasks").fetchone())
    payload = form | dict(revision="0", next_day="2026-11-27",
                          note="Hablado con Ana https://example.com/ticket <script>")
    result = client.post(path + "/seguimiento/revision/review", data=payload)
    assert result.status_code == 303
    html = client.get(result.location).text
    assert "Notas del seguimiento" in html and "Hablado con Ana" in html
    assert 'href="https://example.com/ticket"' in html and "&lt;script&gt;" in html
    assert "Seguimientos por revisar" not in client.get("/").text
    with closing(connect(app.config["DATABASE"])) as db:
        first = dict(db.execute("SELECT * FROM task_workflow_history").fetchone())
        assert first["old_review_day"] == (scheduled or None) and first["new_review_day"] == "2026-11-27"
        assert first["changed_day"] == instant[0].date().isoformat()
    instant[0] += timedelta(days=1)
    assert client.post(path + "/seguimiento/revision/review", data=form | dict(
        revision="1", next_day="", note="Respuesta recibida; mantener abierto sin fecha")).status_code == 303
    html = client.get(path).text
    assert html.index("Respuesta recibida; mantener abierto sin fecha") < html.index("Hablado con Ana")
    assert "Cerrar seguimiento" in html
    with closing(connect(app.config["DATABASE"])) as db:
        task = db.execute("SELECT * FROM tasks").fetchone()
        for field in ("id", "created_at", "created_day", "description", "state"):
            assert task[field] == before[field]
        assert task["review_day"] is None and task["finished_day"] is None
        assert task["workflow_revision"] == 2
        assert dict(db.execute("SELECT * FROM task_workflow_history WHERE id=?", (first["id"],)).fetchone()) == first
        assert db.execute("SELECT COUNT(*) FROM task_workflow_history WHERE action='review'").fetchone()[0] == 2
        for table in ("notes", "reminders"):
            assert db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0] == 0


def test_early_note_preserves_invalid_form_and_retired_postpone_is_rejected(app, client, followup):
    path, form = followup(review_day="2026-11-25")
    assert "Añadir nota" in client.get(path).text
    assert "Posponer revisión" not in client.get(path).text
    payload = form | dict(revision="0", next_day="2026-11-20", note="No perder <lo acordado>")
    response = client.post(path + "/seguimiento/revision/review", data=payload)
    assert response.status_code == 422 and "posterior a hoy" in response.text
    assert "No perder &lt;lo acordado&gt;" in response.text and 'value="2026-11-20"' in response.text
    assert client.post(path + "/seguimiento/revision/postpone", data=payload | dict(
        next_day="2026-11-27")).status_code == 409
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT COUNT(*) FROM task_workflow_history").fetchone()[0] == 0
        assert db.execute("SELECT review_day FROM tasks").fetchone()[0] == "2026-11-25"


@pytest.mark.parametrize("transition", ["close", "activate"])
def test_reviews_reject_closed_or_activated_followups(app, client, followup, transition):
    path, form = followup()
    endpoint = "/finalizar" if transition == "close" else "/activar"
    assert client.post(path + endpoint, data=form | dict(
        revision="0", due="2026-11-25", priority="Media")).status_code == 303
    assert client.post(path + "/seguimiento/revision/review", data=form | dict(
        revision="1", next_day="2026-11-27", note="No guardar")).status_code == 409
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT COUNT(*) FROM task_workflow_history WHERE action='review'").fetchone()[0] == 0


def test_failed_review_rolls_back_and_preserves_note_for_retry(app, client, followup):
    path, form = followup(review_day="2026-11-25")
    payload = form | dict(revision="0", next_day="2026-11-27", note="Acuerdo que no se debe perder")
    with closing(connect(app.config["DATABASE"])) as db:
        db.execute("""CREATE TRIGGER fail_review BEFORE UPDATE ON tasks
                      BEGIN SELECT RAISE(ABORT, 'test review rollback'); END""")
        response = client.post(path + "/seguimiento/revision/review", data=payload)
        assert response.status_code == 503 and "No se guardó la nota" in response.text
        assert payload["note"] in response.text and 'value="2026-11-27"' in response.text
        assert db.execute("SELECT COUNT(*) FROM task_workflow_history").fetchone()[0] == 0
        assert tuple(db.execute("SELECT review_day,workflow_revision FROM tasks").fetchone()) == ("2026-11-25", 0)
        db.execute("DROP TRIGGER fail_review")
    assert client.post(path + "/seguimiento/revision/review", data=payload).status_code == 303


def test_concurrent_ad_hoc_reviews_do_not_duplicate_history(app, client, followup):
    path, form = followup()
    cookie, ready = client.get_cookie("session"), Barrier(2)

    def submit():
        other = app.test_client()
        other.set_cookie("session", cookie.value)
        ready.wait(timeout=5)
        return other.post(path + "/seguimiento/revision/review", data=form | dict(
            revision="0", next_day="2026-11-27", note="Conversación de hoy")).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = [pool.submit(submit) for _ in range(2)]
        assert sorted(result.result() for result in results) == [303, 409]
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT COUNT(*) FROM task_workflow_history").fetchone()[0] == 1
        assert tuple(db.execute("SELECT review_day,workflow_revision FROM tasks").fetchone()) == ("2026-11-27", 1)


def test_relations_with_undated_followups_render_and_still_block_completion(client, draft, followup):
    path, form = followup()
    task_path = client.post("/tareas", data=draft(item_title=[], item_description=[], item_planned=[])).location
    assert client.post(task_path + "/vinculos/task", data=form | dict(prerequisite=path.rsplit("/", 1)[1])).status_code == 303
    assert client.get(task_path).status_code == 200
    assert client.post(task_path + "/finalizar", data=form).status_code == 409
    event = client.post("/eventos", data=form | dict(
        key=uuid4().hex, title="Reunión de seguimiento", day="2026-11-25")).location
    assert client.post(event + "/tareas", data=form | dict(task_id=path.rsplit("/", 1)[1])).status_code == 303
    html = client.get(event)
    assert html.status_code == 200 and "Seguimiento · sin compromiso de entrega" in html.text
    assert "None" not in html.text


def test_failed_transition_rolls_back_history_and_keeps_form(app, client, draft):
    form = draft()
    path = client.post("/tareas", data=form).location
    payload = dict(csrf=form["csrf"], revision="0", review_day="2026-11-23")
    with closing(connect(app.config["DATABASE"])) as db:
        db.execute("""CREATE TRIGGER fail_workflow BEFORE UPDATE ON tasks
                      BEGIN SELECT RAISE(ABORT, 'test rollback'); END""")
        response = client.post(path + "/seguimiento", data=payload)
        assert response.status_code == 503 and "No se guardó el cambio" in response.text
        assert 'value="2026-11-23"' in response.text
        assert db.execute("SELECT count(*) FROM task_workflow_history").fetchone()[0] == 0
        assert db.execute("SELECT is_followup FROM tasks").fetchone()[0] == 0
        db.execute("DROP TRIGGER fail_workflow")
    assert client.post(path + "/seguimiento", data=payload).status_code == 303


def test_concurrent_conversion_is_single_and_stale_active_form_is_rejected(app, client, draft):
    form = draft()
    path = client.post("/tareas", data=form).location
    cookie, ready = client.get_cookie("session"), Barrier(2)

    def submit():
        other = app.test_client()
        other.set_cookie("session", cookie.value)
        ready.wait(timeout=5)
        return other.post(path + "/seguimiento", data=dict(csrf=form["csrf"], revision="0")).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = [pool.submit(submit) for _ in range(2)]
        assert sorted(result.result() for result in results) == [303, 409]
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT count(*) FROM task_workflow_history").fetchone()[0] == 1
    other_path = client.post("/tareas", data=draft()).location
    assert client.post(other_path + "/organizacion", data=dict(
        csrf=form["csrf"], field="state", state="En espera")).status_code == 303
    assert client.post(other_path + "/seguimiento", data=dict(csrf=form["csrf"], revision="0")).status_code == 409


@pytest.fixture
def previous_database(tmp_path, draft, instant):
    path = tmp_path / "previous.sqlite3"
    migrations = sorted((Path(__file__).parents[1] / "gelm" / "migrations").glob("*.sql"))
    with closing(connect(path)) as db:
        previous = [script for script in migrations if script.name < "019"]
        for script in previous:
            db.executescript(script.read_text())
        db.execute(f"PRAGMA user_version={len(previous)}")
        one = tasks.create_task(db, tasks.read_draft(draft()), instant[0])
        two = tasks.create_task(db, tasks.read_draft(draft()), instant[0])
        db.execute("""INSERT INTO reminders(id,task_id,text,initial_day,day)
                      VALUES (?,?,'Avisar','2026-11-21','2026-11-21')""", (uuid4().hex, one))
        db.execute("""INSERT INTO notes(id,task_id,text,created_day,created_at)
                      VALUES (?,?,'Contexto previo',?,?)""",
                   (uuid4().hex, one, instant[0].date().isoformat(), instant[0].astimezone(UTC).isoformat()))
        dependencies.register(db, two, "task", one, two, "2026-11-20")
        tasks.update_content(db, one, "Título revisado", "Contexto previo", "0", instant[0])
        db.execute("""INSERT INTO task_settings_changes
            (task_id, day, old_state, new_state, old_priority, new_priority)
            VALUES (?, '2026-11-20', 'Pendiente', 'En espera', 'Media', 'Importante')""", (one,))
        db.execute("UPDATE tasks SET state='En espera', priority='Importante' WHERE id=?", (one,))
        change = db.execute("""INSERT INTO commitment_history (task_id, old_due, new_due, changed_at, changed_day)
            VALUES (?, '2026-11-19', '2026-11-20', '2026-11-20T12:00:00Z', '2026-11-20')""", (one,))
        item = db.execute("SELECT id FROM items WHERE task_id=? ORDER BY position LIMIT 1", (one,)).fetchone()[0]
        db.execute("""INSERT INTO item_planning_history (item_id, commitment_id, old_planned, new_planned)
            VALUES (?, ?, '2026-11-19', '2026-11-20')""", (item, change.lastrowid))
        memory.configure(db, "1")
        entry = memory.create(db, dict(key=uuid4().hex, title="Memoria previa"), instant[0])
        memory.link_task(db, entry, one, "2026-11-20")
        tag = tags.get_or_create(db, "Previo", "")
        db.execute("INSERT INTO tag_links VALUES ('task', ?, ?)", (one, tag))
        db.execute("INSERT INTO people VALUES ('person','Ana','ana')")
        db.execute("""INSERT INTO person_followups VALUES
                      ('topic','person',?,'Conversación previa','2026-11-19',NULL)""", (one,))
        db.execute("INSERT INTO tag_links VALUES ('topic','topic',?)", (tag,))
    return path


def test_upgrade_preserves_every_previous_row_and_enforces_foreign_keys(previous_database):
    path = previous_database
    with closing(connect(path)) as db:
        names = [row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")]
        before = {name: [dict(row) for row in db.execute(f"SELECT * FROM {name}")] for name in names}
    app = create_app(path)
    with closing(connect(path)) as db:
        topics = {row["id"]: row["legacy_topic_id"] for row in db.execute(
            "SELECT id,legacy_topic_id FROM reminders WHERE legacy_topic_id IS NOT NULL")}
        for name, old_rows in before.items():
            if name == "person_followups":
                after = [dict(row) for row in db.execute("""SELECT legacy_topic_id AS id,person_id,
                    context_task_id AS task_id,text,created_day,attended_day AS resolved_day
                    FROM reminders WHERE legacy_topic_id IS NOT NULL""")]
            elif name == "reminders":
                after = [dict(row) for row in db.execute("SELECT * FROM reminders WHERE legacy_topic_id IS NULL")]
            else:
                after = [dict(row) for row in db.execute(f"SELECT * FROM {name}")]
            if name == "tag_links":
                for row in after:
                    if row["entity_type"] == "reminder" and row["entity_id"] in topics:
                        row.update(entity_type="topic", entity_id=topics[row["entity_id"]])
            assert len(after) == len(old_rows)
            if old_rows:
                keys = old_rows[0].keys()
                assert sorted(json.dumps(row, sort_keys=True) for row in old_rows) == sorted(
                    json.dumps({key: row[key] for key in keys}, sort_keys=True) for row in after)
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []
        assert db.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        with pytest.raises(sqlite3.IntegrityError):
            db.execute("INSERT INTO notes(id, task_id, text, created_day, created_at) VALUES ('bad','missing','','','')")
    assert app.test_client().get("/").status_code == 200


def test_invalid_old_relationship_aborts_migration_without_changing_database(previous_database):
    path = previous_database
    with closing(connect(path)) as db:
        db.execute("PRAGMA foreign_keys=OFF")
        db.execute("INSERT INTO notes(id, task_id, text, created_day, created_at) VALUES ('bad','missing','','','')")
    before = path.read_bytes()
    with pytest.raises(RuntimeError, match="integridad"):
        create_app(path)
    assert path.read_bytes() == before
