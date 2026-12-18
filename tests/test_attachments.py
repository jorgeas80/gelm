import hashlib
import io
import json
import re
from contextlib import closing
from datetime import timedelta
from uuid import uuid4

import pytest

from gelm import create_app
from gelm.db import connect


def controls(client, url="/tareas/nueva"):
    html = client.get(url).text
    return {name: re.search(fr'name="{name}" value="([^"]+)"', html)[1]
            for name in ("csrf", "attachment_token")}


def upload(client, form, content=b"contenido local", name="informe.txt"):
    return client.post("/adjuntos/borradores", data=form | {"files": (io.BytesIO(content), name)})


def attached(app):
    with closing(connect(app.config["DATABASE"])) as db:
        return [dict(row) for row in db.execute("""SELECT a.id,a.filename,a.size,a.sha256,b.entity_type,b.entity_id
            FROM attachments a JOIN attachment_batches b ON b.id=a.batch_id ORDER BY a.rowid""")]


def download_url(row):
    return f"/adjuntos/{row['entity_type']}/{row['entity_id']}/{row['id']}/descargar"


def test_task_files_survive_review_errors_edit_confirmation_and_restart(app, client, draft):
    data = draft()
    form = controls(client)
    data["attachment_token"] = form["attachment_token"]
    data["title"] = ""
    data["files"] = (io.BytesIO(b"captura de prueba"), "captura.png")
    invalid = client.post("/tareas/revisar", data=data)
    assert invalid.status_code == 422 and "captura.png" in invalid.text
    data.pop("files")
    data["title"] = "Una tarea con contexto"
    reviewed = client.post("/tareas/revisar", data=data)
    assert reviewed.status_code == 200 and "captura.png" in reviewed.text
    edited = client.post("/tareas/nueva", data=data)
    assert edited.status_code == 200 and form["attachment_token"] in edited.text
    result = client.post("/tareas", data=data)
    assert result.status_code == 303
    assert client.post("/tareas", data=data).location == result.location
    row, = attached(app)
    assert row["entity_type"] == "task" and row["entity_id"] == result.location.split("/")[-1]
    assert "captura.png" not in client.get(result.location).text
    assert "captura.png" in client.get(result.location + "?vista=adjuntos").text
    restarted = create_app(app.config["DATABASE"], app.config["CLOCK"]).test_client()
    response = restarted.get(download_url(row))
    assert response.data == b"captura de prueba"
    assert response.mimetype == "application/octet-stream"
    assert "attachment" in response.headers["Content-Disposition"]
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert "no-store" in response.headers["Cache-Control"]
    assert upload(client, form).status_code == 409


@pytest.mark.parametrize("kind", ["task", "goal", "event", "person", "memory", "note", "memory_note", "followup_note"])
def test_every_supported_creation_claims_files_atomically(app, client, draft, kind):
    task = client.post("/tareas", data=draft()).location
    form = controls(client)
    assert client.post("/configuracion/memoria", data={"csrf": form["csrf"], "enabled": "1"}).status_code == 303
    reference = client.post("/memoria/nueva", data={"csrf": form["csrf"], "key": uuid4().hex,
                                                   "title": "Referencia"}).location
    key = uuid4().hex
    payload = form | {"key": key}
    if kind == "task":
        endpoint, payload = "/seguimiento/nuevo", payload | {"title": "Seguimiento"}
    elif kind == "goal":
        endpoint, payload = "/objetivos", payload | {"title": "Objetivo", "state": "En riesgo"}
    elif kind == "event":
        endpoint, payload = "/eventos", payload | {"title": "Evento", "day": "2026-11-25"}
    elif kind == "person":
        endpoint, payload = "/para-hablar", payload | {"reference": "Ana"}
    elif kind == "memory":
        endpoint, payload = "/memoria/nueva", payload | {"title": "Otra referencia"}
    elif kind == "note":
        endpoint, payload = task + "/notas", payload | {"text": "Observación"}
    elif kind == "memory_note":
        endpoint, payload = reference + "/notas", payload | {"text": "Observación de Memoria"}
    else:
        followup = client.post("/seguimiento/nuevo", data={"csrf": form["csrf"], "key": uuid4().hex,
                                                          "title": "Asunto abierto"}).location
        endpoint = followup + "/seguimiento/revision/review"
        payload |= {"note": "Respuesta recibida", "revision": "0", "next_day": ""}
    payload["files"] = [(io.BytesIO(b"uno"), "uno.txt"), (io.BytesIO(b"dos"), "dos.pdf")]
    response = client.post(endpoint, data=payload)
    assert response.status_code == 303, response.text
    rows = attached(app)
    assert len(rows) == 2 and all(row["entity_type"] == kind for row in rows)
    assert [client.get(download_url(row)).data for row in rows] == [b"uno", b"dos"]
    assert "uno.txt" in client.get(response.location + ("?vista=adjuntos" if kind == "task" else "")).text
    payload.pop("files")
    repeated = client.post(endpoint, data=payload)
    assert repeated.status_code == (409 if kind == "followup_note" else 303)
    assert len(attached(app)) == 2


def test_draft_is_session_bound_removable_and_cannot_cross_entities(app, client, draft):
    task = client.post("/tareas", data=draft()).location
    form = controls(client)
    first = upload(client, form).json["files"][0]
    other = app.test_client()
    other_form = controls(other)
    assert upload(other, other_form | {"attachment_token": form["attachment_token"]}).status_code == 422
    assert client.post(f"/adjuntos/borradores/{first['id']}/quitar", data=form).status_code == 200
    assert not attached(app)
    assert upload(client, form, name="../../carpeta/<script>.html").status_code == 200
    result = client.post(f"/adjuntos/task/{task.split('/')[-1]}", data=form)
    assert result.status_code == 303
    row, = attached(app)
    assert row["filename"] == "<script>.html"
    assert "&lt;script&gt;.html" in client.get(result.location).text
    wrong = download_url(row).replace(row["entity_id"], "inexistente")
    assert client.get(wrong).status_code == 404
    assert client.get(download_url(row).replace("/task/", "/milestone/")).status_code == 404
    remove = download_url(row).replace("/descargar", "/eliminar")
    assert client.post(remove, data={"csrf": form["csrf"]}).status_code == 400
    assert client.post(remove, data={"confirm": "yes"}).status_code == 400
    assert client.post(remove, data={"csrf": form["csrf"], "confirm": "yes"}).status_code == 303
    assert client.get(download_url(row)).status_code == 404


def test_size_boundary_and_batch_rollback(app, client):
    from gelm.attachments import MAX_FILE_BYTES

    form = controls(client)
    exact = b"x" * MAX_FILE_BYTES
    assert upload(client, form, exact).status_code == 200
    row, = attached(app)
    assert row["size"] == MAX_FILE_BYTES and row["sha256"] == hashlib.sha256(exact).hexdigest()
    rejected = client.post("/adjuntos/borradores", data=form | {
        "files": [(io.BytesIO(b"aceptable"), "no-se-guarda.txt"),
                  (io.BytesIO(exact + b"x"), "demasiado.bin")]})
    assert rejected.status_code == 422 and "20 MB" in rejected.json["error"]
    assert len(attached(app)) == 1


def test_expired_drafts_are_explicit_and_never_lose_saved_files(app, client, draft, instant):
    form = controls(client)
    assert upload(client, form).status_code == 200
    saved_form = controls(client)
    data = draft()
    data["attachment_token"] = saved_form["attachment_token"]
    assert upload(client, saved_form, name="guardado.txt").status_code == 200
    saved = client.post("/tareas", data=data).location
    instant[0] += timedelta(days=2)
    assert upload(client, controls(client), name="nuevo.txt").status_code == 200
    stale = draft()
    stale["attachment_token"] = form["attachment_token"]
    rejected = client.post("/tareas", data=stale)
    assert rejected.status_code == 422 and "caducado" in rejected.text
    assert "guardado.txt" in client.get(saved + "?vista=adjuntos").text
    assert all(row["filename"] != "informe.txt" for row in attached(app))


def test_storage_failure_does_not_create_entity_or_lose_staged_files(app, client, draft):
    form = controls(client)
    assert upload(client, form).status_code == 200
    data = draft()
    data["attachment_token"] = form["attachment_token"]
    with closing(connect(app.config["DATABASE"])) as db:
        db.execute("""CREATE TRIGGER fail_claim BEFORE UPDATE ON attachment_batches
                      WHEN NEW.entity_id IS NOT NULL BEGIN SELECT RAISE(ABORT, 'claim failure'); END""")
        response = client.post("/tareas", data=data)
        assert response.status_code == 503 and data["title"] in response.text
        assert db.execute("SELECT COUNT(*) FROM tasks").fetchone()[0] == 0
        assert attached(app)[0]["entity_id"] is None
        db.execute("DROP TRIGGER fail_claim")
    assert client.post("/tareas", data=data).status_code == 303
    assert attached(app)[0]["entity_id"] is not None


def test_backup_restore_and_parent_deletion_cover_file_bytes(app, client, draft):
    from gelm import backups

    data = draft()
    form = controls(client)
    data["attachment_token"] = form["attachment_token"]
    assert upload(client, form, b"contenido recuperable").status_code == 200
    task = client.post("/tareas", data=data).location
    note_form = controls(client)
    note_key = uuid4().hex
    assert client.post(task + "/notas", data=note_form | {"key": note_key, "text": "Nota con archivo",
        "files": (io.BytesIO(b"documento de la nota"), "nota.txt")}).status_code == 303
    saved = attached(app)
    assert client.post("/configuracion/copias/crear", data={"csrf": form["csrf"]}).status_code == 303
    with closing(connect(app.config["DATABASE"])) as db:
        backup = next(row for row in backups.catalog(db, app.config["DATABASE"]) if row["kind"] == "manual")
    archive = backup["path"].read_bytes()
    assert client.post("/eliminar/task/" + task.split("/")[-1],
                       data={"csrf": form["csrf"], "confirm": "yes"}).status_code == 303
    assert not attached(app)
    with closing(connect(app.config["DATABASE"])) as db:
        snapshot = json.loads(db.execute("SELECT snapshot FROM deletions ORDER BY id DESC").fetchone()[0])
        assert len(snapshot["attachments"]) == 2
        assert all("content" not in item for item in snapshot["attachments"])
    restored = client.post("/configuracion/copias/restaurar", data={"csrf": form["csrf"], "confirm": "restore",
                           "backup": (io.BytesIO(archive), "copia.gelm")})
    assert restored.status_code == 303
    assert client.post("/adjuntos/borradores", data=form).status_code == 409
    assert [client.get(download_url(row)).data for row in saved] == [
        b"contenido recuperable", b"documento de la nota"]


def test_hidden_memory_cannot_expose_or_change_its_files(app, client):
    form = controls(client)
    assert client.post("/configuracion/memoria", data={"csrf": form["csrf"], "enabled": "1"}).status_code == 303
    reference = client.post("/memoria/nueva", data=form | {"key": uuid4().hex, "title": "Privado",
        "files": (io.BytesIO(b"contenido"), "referencia.txt")}).location
    note_form = controls(client)
    assert client.post(reference + "/notas", data=note_form | {"key": uuid4().hex, "text": "Nota",
        "files": (io.BytesIO(b"nota"), "nota.txt")}).status_code == 303
    rows = attached(app)
    assert client.post("/configuracion/memoria", data={"csrf": form["csrf"], "enabled": "0"}).status_code == 303
    for row in rows:
        assert client.get(download_url(row)).status_code == 404
        assert client.get(f"/adjuntos/{row['entity_type']}/{row['entity_id']}").status_code == 404
        assert client.post(download_url(row).replace("/descargar", "/eliminar"),
                           data={"csrf": form["csrf"], "confirm": "yes"}).status_code == 404
    assert attached(app) == rows
    assert client.post("/configuracion/memoria", data={"csrf": form["csrf"], "enabled": "1"}).status_code == 303
    assert client.post("/eliminar/memory/" + reference.split("/")[-1],
                       data={"csrf": form["csrf"], "confirm": "yes"}).status_code == 303
    assert not attached(app)


def test_converting_and_deleting_followup_preserves_then_removes_note_files(app, client):
    form = controls(client)
    task = client.post("/seguimiento/nuevo", data=form | {"key": uuid4().hex, "title": "Conversación",
        "files": (io.BytesIO(b"general"), "general.txt")}).location
    note_form = controls(client)
    assert client.post(task + "/seguimiento/revision/review", data=note_form | {
        "note": "Reunión celebrada", "revision": "0", "next_day": "",
        "files": (io.BytesIO(b"acta"), "acta.pdf")}).status_code == 303
    rows = attached(app)
    assert client.post(task + "/activar", data={"csrf": form["csrf"], "revision": "1",
        "due": "2026-11-25", "priority": "Media"}).status_code == 303
    assert [client.get(download_url(row)).data for row in rows] == [b"general", b"acta"]
    assert client.post("/eliminar/task/" + task.split("/")[-1],
                       data={"csrf": form["csrf"], "confirm": "yes"}).status_code == 303
    assert not attached(app)
