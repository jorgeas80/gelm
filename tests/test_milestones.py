from contextlib import closing
from uuid import uuid4

import pytest
from werkzeug.exceptions import Conflict

from gelm import milestones
from gelm.db import connect


def test_milestones_suspended_without_losing_data_or_affecting_events(app, client, draft):
    data = draft(due="2026-11-25", item_title=[], item_description=[], item_planned=[])
    path = client.post("/tareas", data=data).location
    task_id = path.rsplit("/", 1)[1]
    form = {"csrf": data["csrf"]}
    software, documentation, payment = (uuid4().hex for _ in range(3))
    with closing(connect(app.config["DATABASE"])) as db:
        for key, title, day in ((software, "Entrega de SW", "2026-11-24"),
                                (documentation, "Documentación ESA", "2026-11-23"),
                                (payment, "Pago parcial ESA", "2026-11-30")):
            milestones.create(db, key, dict(title=title, day=day))
        milestones.attach_prerequisite(db, documentation, software)
        milestones.attach_prerequisite(db, payment, documentation)
        with pytest.raises(Conflict):
            milestones.attach_prerequisite(db, software, payment)
        assert len(milestones.chain(db, payment)) == 2
        milestones.attach_task(db, documentation, task_id, "2026-11-20")
        before = app.config["DATABASE"].read_bytes()
        for route in ("/", "/tareas", path, "/objetivos", "/eventos", "/configuracion"):
            page = client.get(route)
            assert page.status_code == 200
            assert 'href="/hitos' not in page.text and "Documentación ESA" not in page.text
        assert 'data-task="' not in client.get("/").text
        for route in ("/hitos", f"/hitos/{software}"):
            assert client.get(route).status_code == 404
        assert client.post("/hitos", data=form).status_code == 404
        assert client.post(f"/hitos/{documentation}/tareas", data=form | {"task_id": task_id}).status_code == 404
        assert client.post(f"/etiquetas/milestone/{software}", data=form | {"name": "Oculto"}).status_code == 404
        assert app.config["DATABASE"].read_bytes() == before
        assert db.execute("SELECT count(*) FROM milestones").fetchone()[0] == 3
        assert db.execute("SELECT count(*) FROM milestone_tasks").fetchone()[0] == 1
    event = client.post("/eventos", data=form | dict(
        key=uuid4().hex, title="Demo", day="2026-11-25")).location
    assert client.post(event + "/tareas", data=form | {"task_id": task_id}).status_code == 303
    focus = client.get("/").text
    assert "Vence el mismo día que el evento" in focus and "hito" not in focus
