from datetime import timedelta
from contextlib import closing
from uuid import uuid4

import pytest

from gelm.db import connect


@pytest.mark.parametrize("offset,status", [(-1, 422), (0, 422), (1, 303)])
def test_add_item_after_confirmation(client, draft, instant, offset, status):
    payload = draft()
    path = client.post("/tareas", data=payload).location
    instant[0] += timedelta(days=offset)
    data = dict(csrf=payload["csrf"], key=uuid4().hex, title="Verificar HTTPS",
                description="Comprobar el certificado", planned="2026-11-21")
    assert client.post(path + "/elementos", data=data).status_code == status
    if status == 422:
        assert data["title"] not in client.get(path).text
        data["planned"] = payload["due"]
    for _ in range(2):
        assert client.post(path + "/elementos", data=data).status_code == 303
    detail = client.get(path).text
    assert detail.count(data["title"]) >= 1
    assert detail.count('data-item="') == 3
    assert "Incorporación · " + instant[0].date().isoformat() in detail
    assert client.post(path + "/finalizar", data=data).status_code == 409


def test_new_item_and_requirements_are_atomic_and_idempotent(app, client, draft):
    data = draft()
    path = client.post("/tareas", data=data).location
    with closing(connect(app.config["DATABASE"])) as db:
        ids = [row[0] for row in db.execute("SELECT id FROM items ORDER BY position")]
    key = uuid4().hex
    form = dict(csrf=data["csrf"], key=key, title="Verificar entrega", description="\nNotas\n",
                planned=data["due"], prerequisites=ids)
    for _ in range(2):
        assert client.post(path + "/elementos", data=form).status_code == 303
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT count(*) FROM items").fetchone()[0] == 3
        links = db.execute("SELECT prerequisite FROM item_dependencies WHERE dependent=?", (key,)).fetchall()
        assert {row[0] for row in links} == set(ids)
    assert client.post(f"{path}/elementos/{key}/completar", data=form).status_code == 409
    assert client.post(path + "/elementos", data=form | {"prerequisites": ids[:1]}).status_code == 409
    for item_id in ids:
        assert client.post(f"{path}/elementos/{item_id}/completar", data=form).status_code == 303
    assert client.post(f"{path}/elementos/{key}/completar", data=form).status_code == 303


def test_new_item_rejects_foreign_withdrawn_and_invalid_requirements_without_writes(app, client, draft):
    data = draft()
    path = client.post("/tareas", data=data).location
    foreign_path = client.post("/tareas", data=draft()).location
    with closing(connect(app.config["DATABASE"])) as db:
        own = db.execute("SELECT id FROM items WHERE task_id=?", (path.rsplit("/", 1)[1],)).fetchone()[0]
        foreign = db.execute("SELECT id FROM items WHERE task_id=?", (foreign_path.rsplit("/", 1)[1],)).fetchone()[0]
    assert client.post(f"{path}/elementos/{own}/retirar", data=dict(
        csrf=data["csrf"], reason="No necesario")).status_code == 303
    key = uuid4().hex
    form = dict(csrf=data["csrf"], key=key, title="No guardar", planned=data["due"])
    before = app.config["DATABASE"].read_bytes()
    for prerequisite in (own, foreign, key, "inexistente"):
        response = client.post(path + "/elementos", data=form | {"prerequisites": prerequisite})
        assert response.status_code == 422
        assert "No guardar" in response.text
        assert app.config["DATABASE"].read_bytes() == before


def test_dependency_failure_rolls_back_new_item(app, client, draft):
    data = draft()
    path = client.post("/tareas", data=data).location
    key = uuid4().hex
    with closing(connect(app.config["DATABASE"])) as db:
        prerequisite = db.execute("SELECT id FROM items LIMIT 1").fetchone()[0]
        db.execute("""CREATE TRIGGER fail_requirement BEFORE INSERT ON item_dependencies
                      BEGIN SELECT RAISE(ABORT, 'test rollback'); END""")
        form = dict(csrf=data["csrf"], key=key, title="Atómico", planned=data["due"],
                    prerequisites=prerequisite)
        assert client.post(path + "/elementos", data=form).status_code == 503
        assert db.execute("SELECT 1 FROM items WHERE id=?", (key,)).fetchone() is None
