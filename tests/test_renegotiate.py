import re
import sqlite3
from contextlib import closing
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import pytest
from werkzeug.datastructures import MultiDict

from gelm import create_app
from gelm.db import connect
from gelm.tasks import create_task, empty_draft


def review_plan(client, path, form, due="2026-11-20", previous_due="2026-11-21"):
    response = client.post(path + "/compromiso/revisar",
                           data=form | dict(due=due, previous_due=previous_due))
    assert response.status_code == 200
    return re.search('name="plan" value="([^"]+)"', response.text)[1]


def test_renegotiate_preserves_overdue_history(client, draft, instant):
    data = draft()
    task = client.post("/tareas", data=data).location
    instant[0] += timedelta(days=1)
    form = dict(csrf=data["csrf"], previous_due=data["due"])
    assert "Compromiso vencido" in client.get("/").text
    assert client.post(task + "/compromiso", data=form | {"due": "2026-11-19"}).status_code == 422
    for _ in range(2):
        assert client.post(task + "/compromiso", data=form | {"due": "2026-11-23"}).status_code == 303
    focus = client.get("/").text
    assert "Compromiso vencido" not in focus and "Previsión superada" in focus
    assert client.get(task + "?vista=historial").text.count("2026-11-20 → 2026-11-23") == 1


def test_joint_review_and_confirmation(app, client, draft, instant):
    data = draft(due="2026-11-21",
                 item_title=["Requisito", "Dependiente", "Para hoy", "Atrasado", "Completado", "Retirado"],
                 item_description=[""] * 6,
                 item_planned=["2026-11-21", "2026-11-21", "2026-11-20", "2026-11-19",
                               "2026-11-21", "2026-11-21"])
    path = client.post("/tareas", data=data).location
    with closing(connect(app.config["DATABASE"])) as db:
        ids = [row[0] for row in db.execute("SELECT id FROM items ORDER BY position")]
    form = {"csrf": data["csrf"]}
    assert client.post(f"{path}/elementos/{ids[4]}/completar", data=form).status_code == 303
    assert client.post(f"{path}/elementos/{ids[5]}/retirar",
                       data=form | {"reason": "Ya no hace falta"}).status_code == 303
    assert client.post(path + "/vinculos/item",
                       data=form | dict(prerequisite=ids[0], dependent=ids[1])).status_code == 303
    for item_id, day in ((ids[0], "2026-11-21"), ("", "2026-11-20")):
        assert client.post(path + "/recordatorios", data=form | dict(
            key=uuid4().hex, item_id=item_id, text="Aviso independiente", day=day)).status_code == 303
    with closing(connect(app.config["DATABASE"])) as db:
        before = db.execute("SELECT * FROM items ORDER BY id").fetchall()
        reminders = db.execute("SELECT * FROM reminders ORDER BY id").fetchall()
        links = db.execute("SELECT * FROM item_dependencies ORDER BY id").fetchall()
    before_bytes = app.config["DATABASE"].read_bytes()
    preview = client.post(path + "/compromiso/revisar",
                          data=form | dict(due="2026-11-20", previous_due="2026-11-21"))
    assert preview.status_code == 200
    assert "Requisito · 2026-11-21 → 2026-11-20" in preview.text
    assert "Dependiente · 2026-11-21 → 2026-11-20" in preview.text
    assert all(title not in preview.text for title in ("Para hoy", "Atrasado", "Completado", "Retirado"))
    assert client.get(path).status_code == 200  # Cancelar vuelve al detalle sin escribir.
    assert app.config["DATABASE"].read_bytes() == before_bytes
    plan = re.search('name="plan" value="([^"]+)"', preview.text)[1]
    for _ in range(2):
        assert client.post(path + "/compromiso", data=form | {"plan": plan}).status_code == 303
    with closing(connect(app.config["DATABASE"])) as db:
        after = db.execute("SELECT * FROM items ORDER BY id").fetchall()
        for old, new in zip(before, after, strict=True):
            expected = dict(old)
            if old["id"] in ids[:2]:
                expected["planned"] = "2026-11-20"
            assert dict(new) == expected
        assert db.execute("SELECT * FROM reminders ORDER BY id").fetchall() == reminders
        assert db.execute("SELECT * FROM item_dependencies ORDER BY id").fetchall() == links
        assert db.execute("SELECT count(*) FROM commitment_history").fetchone()[0] == 1
        history = db.execute("""SELECT h.*, c.changed_at, c.changed_day FROM item_planning_history h
                                JOIN commitment_history c ON c.id=h.commitment_id""").fetchall()
        assert len(history) == 2
        assert {row["item_id"] for row in history} == set(ids[:2])
        assert all(row["old_planned"] == "2026-11-21" and row["new_planned"] == "2026-11-20"
                   and row["changed_day"] == "2026-11-20" for row in history)
        assert len({row["changed_at"] for row in history}) == 1
    reopened = create_app(app.config["DATABASE"], lambda: instant[0]).test_client()
    detail = reopened.get(path + "?vista=historial").text
    assert "Historial de previsiones" in detail
    assert "Requisito · 2026-11-21 → 2026-11-20" in detail
    focus = reopened.get("/").text
    assert "Vence hoy" in focus and "Previsto hoy · Requisito" in focus
    assert "Previsión superada · Atrasado" in focus and "Recordatorio para hoy" in focus
    assert "Previsto hoy · Completado" not in focus and "Previsto hoy · Retirado" not in focus
    assert re.findall('data-item="([^"]+)"', reopened.get(path).text)[:4] == [ids[3], *ids[:3]]
    assert client.post(f"{path}/elementos/{ids[1]}/completar", data=form).status_code == 409
    assert client.post(f"{path}/elementos/{ids[0]}/completar", data=form).status_code == 303
    assert client.post(f"{path}/elementos/{ids[1]}/completar", data=form).status_code == 303


@pytest.mark.parametrize("due", ["2026-11-20", "2026-11-23"])
@pytest.mark.parametrize("change", ["add", "complete", "withdraw", "commitment", "finish"])
def test_joint_confirmation_rejects_stale_review(app, client, draft, change, due):
    data = draft(due="2026-11-21", item_planned=["2026-11-21", "2026-11-21"])
    path = client.post("/tareas", data=data).location
    ids = re.findall('data-item="([^"]+)"', client.get(path).text)
    form = {"csrf": data["csrf"]}
    plan = review_plan(client, path, form, due=due)
    if change == "add":
        result = client.post(path + "/elementos", data=form | dict(
            key=uuid4().hex, title="Nuevo trabajo", planned="2026-11-21"))
    elif change == "complete":
        result = client.post(f"{path}/elementos/{ids[0]}/completar", data=form)
    elif change == "withdraw":
        result = client.post(f"{path}/elementos/{ids[0]}/retirar", data=form | {"reason": "Cancelado"})
    elif change == "commitment":
        result = client.post(path + "/compromiso",
                             data=form | dict(previous_due="2026-11-21", due="2026-11-24"))
    else:
        for item_id in ids:
            assert client.post(f"{path}/elementos/{item_id}/completar", data=form).status_code == 303
        result = client.post(path + "/finalizar", data=form)
    assert result.status_code == 303
    before = app.config["DATABASE"].read_bytes()
    dates = {f"planned_{ids[0]}": "2026-11-22", f"planned_{ids[1]}": due} if due > "2026-11-21" else {}
    assert client.post(path + "/compromiso", data=form | {"plan": plan} | dates).status_code == 409
    assert app.config["DATABASE"].read_bytes() == before


@pytest.mark.parametrize("due", ["2026-11-20", "2026-11-23"])
def test_joint_confirmation_rolls_back_all_changes(app, client, draft, due):
    data = draft(due="2026-11-21", item_planned=["2026-11-21", "2026-11-21"])
    path = client.post("/tareas", data=data).location
    form = {"csrf": data["csrf"]}
    plan = review_plan(client, path, form, due=due)
    confirmation = form | {"plan": plan}
    if due > data["due"]:
        with closing(connect(app.config["DATABASE"])) as db:
            ids = [row[0] for row in db.execute("SELECT id FROM items ORDER BY position")]
        confirmation |= {f"planned_{ids[0]}": "2026-11-22", f"planned_{ids[1]}": due}
    with closing(connect(app.config["DATABASE"])) as db:
        db.execute("""CREATE TRIGGER fail BEFORE UPDATE OF due ON tasks
                      BEGIN SELECT RAISE(ABORT, 'test rollback'); END""")
        failed = client.post(path + "/compromiso", data=confirmation)
        assert failed.status_code == 503
        assert "No se guardaron las fechas" in failed.text
        if due > data["due"]:
            assert f'name="planned_{ids[0]}"' in failed.text and 'value="2026-11-22"' in failed.text
        assert db.execute("SELECT due FROM tasks").fetchone()[0] == "2026-11-21"
        assert {row[0] for row in db.execute("SELECT planned FROM items")} == {"2026-11-21"}
        assert db.execute("SELECT count(*) FROM commitment_history").fetchone()[0] == 0
        assert db.execute("SELECT count(*) FROM item_planning_history").fetchone()[0] == 0
        db.execute("DROP TRIGGER fail")
    assert client.post(path + "/compromiso", data=confirmation).status_code == 303


@pytest.fixture
def postponement(app, client, draft):
    data = draft(due="2026-11-21",
                 item_title=["Preparar", "Revisar", "Completado", "Retirado"],
                 item_description=[""] * 4,
                 item_planned=["2026-11-19", "2026-11-21", "2026-11-21", "2026-11-21"])
    path = client.post("/tareas", data=data).location
    with closing(connect(app.config["DATABASE"])) as db:
        ids = [row[0] for row in db.execute("SELECT id FROM items ORDER BY position")]
    form = {"csrf": data["csrf"]}
    assert client.post(f"{path}/elementos/{ids[2]}/completar", data=form).status_code == 303
    assert client.post(f"{path}/elementos/{ids[3]}/retirar",
                       data=form | {"reason": "Ya no hace falta"}).status_code == 303
    assert client.post(path + "/vinculos/item",
                       data=form | dict(prerequisite=ids[0], dependent=ids[1])).status_code == 303
    assert client.post(path + "/recordatorios", data=form | dict(
        key=uuid4().hex, item_id=ids[0], text="Aviso", day="2026-11-20")).status_code == 303
    return path, ids, form


def test_postponement_reviews_individual_dates_and_preserves_other_data(app, client, postponement, instant):
    path, ids, form = postponement
    with closing(connect(app.config["DATABASE"])) as db:
        before = db.execute("SELECT * FROM items ORDER BY id").fetchall()
        reminders = db.execute("SELECT * FROM reminders").fetchall()
        links = db.execute("SELECT * FROM item_dependencies").fetchall()
    before_bytes = app.config["DATABASE"].read_bytes()
    preview = client.post(path + "/compromiso/revisar",
                          data=form | dict(due="2026-11-25", previous_due="2026-11-21"))
    assert preview.status_code == 200
    for item_id in ids[:2]:
        assert f'name="planned_{item_id}"' in preview.text
    assert all(f'name="planned_{item_id}"' not in preview.text for item_id in ids[2:])
    assert app.config["DATABASE"].read_bytes() == before_bytes
    plan = re.search('name="plan" value="([^"]+)"', preview.text)[1]
    dates = {f"planned_{ids[0]}": "2026-11-22", f"planned_{ids[1]}": "2026-11-24"}
    for _ in range(2):
        assert client.post(path + "/compromiso", data=form | {"plan": plan} | dates).status_code == 303
    with closing(connect(app.config["DATABASE"])) as db:
        for old, new in zip(before, db.execute("SELECT * FROM items ORDER BY id"), strict=True):
            assert dict(new) == dict(old) | {"planned": dates.get("planned_" + old["id"], old["planned"])}
        assert db.execute("SELECT * FROM reminders").fetchall() == reminders
        assert db.execute("SELECT * FROM item_dependencies").fetchall() == links
        assert db.execute("SELECT due FROM tasks").fetchone()[0] == "2026-11-25"
        assert db.execute("SELECT count(*) FROM commitment_history").fetchone()[0] == 1
        history = db.execute("SELECT item_id,old_planned,new_planned FROM item_planning_history").fetchall()
        assert {tuple(row) for row in history} == {
            (ids[0], "2026-11-19", "2026-11-22"), (ids[1], "2026-11-21", "2026-11-24")}
    assert "Previsión superada · Preparar" not in client.get("/").text
    instant[0] += timedelta(days=2)
    assert "Previsto hoy · Preparar" in client.get("/").text
    changed = dates | {f"planned_{ids[0]}": "2026-11-23"}
    assert client.post(path + "/compromiso", data=form | {"plan": plan} | changed).status_code == 409


def test_postponement_can_keep_all_item_dates_including_overdue(app, client, postponement):
    path, ids, form = postponement
    plan = review_plan(client, path, form, due="2026-11-25")
    dates = {f"planned_{ids[0]}": "2026-11-19", f"planned_{ids[1]}": "2026-11-21"}
    assert client.post(path + "/compromiso", data=form | {"plan": plan} | dates).status_code == 303
    with closing(connect(app.config["DATABASE"])) as db:
        assert dict(db.execute("SELECT id,planned FROM items")) == {
            ids[0]: "2026-11-19", **dict.fromkeys(ids[1:], "2026-11-21")}
        assert db.execute("SELECT count(*) FROM item_planning_history").fetchone()[0] == 0
    assert "Previsión superada · Preparar" in client.get("/").text


@pytest.mark.parametrize("day", ["", "2026-02-30", "2026-11-18", "2026-11-26"])
def test_postponement_date_errors_preserve_selection_and_allow_retry(app, client, postponement, day):
    path, ids, form = postponement
    plan = review_plan(client, path, form, due="2026-11-25")
    dates = {f"planned_{ids[0]}": day, f"planned_{ids[1]}": "2026-11-23"}
    before = app.config["DATABASE"].read_bytes()
    response = client.post(path + "/compromiso", data=form | {"plan": plan} | dates)
    assert response.status_code == 422 and '<p role="alert"' in response.text
    assert f'value="{day}"' in response.text and 'value="2026-11-23"' in response.text
    assert app.config["DATABASE"].read_bytes() == before
    dates[f"planned_{ids[0]}"] = "2026-11-22"
    assert client.post(path + "/compromiso", data=form | {"plan": plan} | dates).status_code == 303


@pytest.mark.parametrize("scope", ["foreign", "completed", "withdrawn", "unsigned", "advance", "duplicate"])
def test_postponement_rejects_unreviewed_or_ineligible_item_dates(app, client, draft, postponement, scope):
    path, ids, form = postponement
    plan = review_plan(client, path, form, due="2026-11-20" if scope == "advance" else "2026-11-25")
    item_id = ids[0]
    if scope == "foreign":
        other = client.post("/tareas", data=draft()).location.rsplit("/", 1)[1]
        with closing(connect(app.config["DATABASE"])) as db:
            item_id = db.execute("SELECT id FROM items WHERE task_id=?", (other,)).fetchone()[0]
    elif scope in ("completed", "withdrawn"):
        item_id = ids[2 if scope == "completed" else 3]
    payload = MultiDict(form | {"plan": plan, f"planned_{item_id}": "2026-11-22"})
    if scope == "unsigned":
        del payload["plan"]
        payload.update(dict(due="2026-11-25", previous_due="2026-11-21"))
    elif scope == "duplicate":
        payload.add(f"planned_{item_id}", "2026-11-23")
    before = app.config["DATABASE"].read_bytes()
    assert client.post(path + "/compromiso", data=payload).status_code == 422
    assert app.config["DATABASE"].read_bytes() == before


def test_review_validation_and_signed_scope(app, client, draft, instant):
    data = draft(due="2026-11-21", item_planned=["2026-11-21", "2026-11-21"])
    path = client.post("/tareas", data=data).location
    other = client.post("/tareas", data=draft()).location
    form = {"csrf": data["csrf"]}
    for due in ("", "2026-02-30", "2026-11-19"):
        assert client.post(path + "/compromiso/revisar",
                           data=form | dict(due=due, previous_due="2026-11-21")).status_code == 422
    plan = review_plan(client, path, form)
    assert client.post(path + "/compromiso", data=form | {"plan": plan + "x"}).status_code == 422
    assert client.post(other + "/compromiso", data=form | {"plan": plan}).status_code == 404
    assert client.post(path + "/compromiso", data={"plan": plan}).status_code == 400
    assert client.post(path + "/compromiso/revisar", data={"due": "2026-11-20"}).status_code == 400
    before = app.config["DATABASE"].read_bytes()
    instant[0] += timedelta(days=1)
    assert client.post(path + "/compromiso", data=form | {"plan": plan}).status_code == 422
    assert app.config["DATABASE"].read_bytes() == before


def test_review_without_affected_items_and_unchanged_commitment(app, client, draft):
    data = draft(due="2026-11-21", item_planned=["2026-11-21", "2026-11-21"])
    path = client.post("/tareas", data=data).location
    form = {"csrf": data["csrf"]}
    unchanged = review_plan(client, path, form, due="2026-11-21")
    assert client.post(path + "/compromiso", data=form | {"plan": unchanged}).status_code == 303
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT count(*) FROM commitment_history").fetchone()[0] == 0
    plan = review_plan(client, path, form, due="2026-11-23")
    assert client.post(path + "/compromiso", data=form | {"plan": plan}).status_code == 303
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT count(*) FROM commitment_history").fetchone()[0] == 1
        assert db.execute("SELECT count(*) FROM item_planning_history").fetchone()[0] == 0


def test_upgrade_preserves_existing_dates_without_inventing_history(tmp_path, instant, scenarios):
    path = tmp_path / "previous.sqlite3"
    scripts = Path(__file__).resolve().parents[1] / "gelm" / "migrations"
    with closing(sqlite3.connect(path)) as db:
        for script in sorted(scripts.glob("*.sql")):
            if script.name.startswith("016_"):
                break
            db.executescript(script.read_text())
        db.execute("PRAGMA user_version=15")
        draft = empty_draft() | scenarios[0]
        draft["rows"] = draft.pop("items")
        task_id = create_task(db, draft, instant[0])
    app = create_app(path)
    assert app.test_client().get("/tareas/" + task_id).status_code == 200
    with closing(connect(path)) as db:
        assert db.execute("SELECT due FROM tasks").fetchone()[0] == draft["due"]
        assert [row[0] for row in db.execute("SELECT planned FROM items ORDER BY position")] == [
            item["planned"] for item in draft["rows"]]
        assert db.execute("SELECT count(*) FROM item_planning_history").fetchone()[0] == 0
