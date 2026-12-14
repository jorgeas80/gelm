import io
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import date, datetime, timedelta
from pathlib import Path
from threading import Barrier
from uuid import uuid4

import pytest
from werkzeug.datastructures import MultiDict
from werkzeug.exceptions import Conflict, UnprocessableEntity

from gelm import backups, create_app, deletions, schedules, tags, tasks
from gelm.db import connect, write


def weekly(**changes):
    return MultiDict(dict(key=uuid4().hex, title="Reservar sitio para la semana siguiente", description="Reserva",
                          priority="Media", frequency="weekly", weekday=["1", "3"], month_interval="3",
                          anchor_day="2026-11-20") | changes)


def quarterly(**changes):
    return weekly(**(dict(frequency="monthly", month_interval="3", title="Revisar features del PI") | changes))


def at(day):
    return datetime.fromisoformat(day + "T12:00:00+01:00")


def revision(db, key):
    return str(schedules.get(db, key)["revision"])


def token(client):
    client.get("/configuracion")
    with client.session_transaction() as session:
        return session["csrf"]


@pytest.mark.parametrize("anchor,interval,target,expected", [
    ("2026-12-14", 3, "2027-03-13", "2027-03-14"),
    ("2026-12-14", 3, "2027-03-14", "2027-03-14"),
    ("2026-12-14", 3, "2027-03-15", "2027-06-14"),
    ("2027-01-31", 1, "2027-02-01", "2027-02-28"),
    ("2027-01-31", 1, "2027-03-01", "2027-03-31"),
    ("2024-02-29", 12, "2025-01-01", "2025-02-28"),
    ("2024-02-29", 12, "2028-01-01", "2028-02-29"),
    ("9999-12-31", 3, "9999-12-31", "9999-12-31"),
])
def test_month_calendar_keeps_original_day_and_handles_short_months(anchor, interval, target, expected):
    rule = dict(anchor_day=anchor, month_interval=interval, frequency="monthly")
    assert schedules.slot_on_or_after(rule, date.fromisoformat(target)).isoformat() == expected
    expected_day = date.fromisoformat(expected)
    assert schedules.slot_on_or_before(rule, expected_day) == expected_day
    if expected_day > date.fromisoformat(anchor):
        assert schedules.slot_on_or_before(rule, expected_day - timedelta(days=1)) < expected_day


def test_weekly_independent_tasks_and_only_latest_after_absence(app, instant):
    with closing(connect(app.config["DATABASE"])) as db:
        key = schedules.create(db, weekly(), instant[0])
        assert schedules.get(db, key)["next_slot"] == "2026-11-24"
        assert schedules.generate(db, at("2026-11-23")) == []
        first, = schedules.generate(db, at("2026-11-24"))
        assert tasks.get_task(db, first)["due"] == "2026-11-24"
        second, = schedules.generate(db, at("2026-11-26"))
        assert second != first and not tasks.get_task(db, first)["finished_day"]
        assert schedules.generate(db, at("2026-11-26")) == []
        last, = schedules.generate(db, at("2026-12-12"))
        assert tasks.get_task(db, last)["due"] == "2026-12-10"
        assert db.execute("SELECT COUNT(*) FROM tasks").fetchone()[0] == 3
        assert schedules.get(db, key)["next_slot"] == "2026-12-15"
        assert schedules.generate(db, at("2026-11-24")) == []


def test_quarterly_programs_are_independent_and_dates_adjust_without_calendar_drift(app, instant):
    with closing(connect(app.config["DATABASE"])) as db:
        one = schedules.create(db, quarterly(title="Revisión proyecto A"), instant[0])
        two = schedules.create(db, quarterly(title="Revisión proyecto B"), instant[0])
        assert len(schedules.generate(db, instant[0])) == 2
        schedules.change_next(db, one, dict(revision=revision(db, one), day="2027-02-22"), "2026-11-20")
        schedules.change_next(db, two, dict(revision=revision(db, two), day="2027-02-18"), "2026-11-20")
        early, = schedules.generate(db, at("2027-02-18"))
        assert tasks.get_task(db, early)["title"] == "Revisión proyecto B"
        assert schedules.generate(db, at("2027-02-20")) == []
        later, = schedules.generate(db, at("2027-02-22"))
        assert tasks.get_task(db, later)["due"] == "2027-02-22"
        assert schedules.get(db, one)["next_slot"] == schedules.get(db, two)["next_slot"] == "2027-05-20"
        tasks.renegotiate_due(db, later, "2027-02-24", "2027-02-22", at("2027-02-22"))
        tasks.finish_task(db, later, at("2027-02-25"))
        assert schedules.get(db, one)["next_slot"] == "2027-05-20"
        assert db.execute("SELECT COUNT(*) FROM tasks").fetchone()[0] == 4
        assert len(schedules.generate(db, at("2028-01-01"))) == 2
        assert {row[0] for row in db.execute("SELECT next_slot FROM task_schedules")} == {"2028-02-20"}


def test_generation_copies_template_and_tags_not_changes_to_previous_tasks(app, instant):
    with closing(connect(app.config["DATABASE"])) as db:
        tag = tags.get_or_create(db, "Equipo", "#cde9f4")
        form = quarterly(tag_id=tag, description="Contexto https://example.com/consulta")
        key = schedules.create(db, form, instant[0])
        assert schedules.create(db, form, instant[0]) == key
        first, = schedules.generate(db, instant[0])
        tasks.update_content(db, first, "Título puntual", "Contexto puntual", "0", instant[0])
        db.execute("DELETE FROM tag_links WHERE entity_type='task' AND entity_id=?", (first,))
        second, = schedules.generate(db, at("2027-02-20"))
        row = tasks.get_task(db, second)
        assert (row["title"], row["description"], row["state"], row["priority"]) == (
            form["title"], form["description"], "Pendiente", "Media")
        assert [row["id"] for row in tags.linked(db, "task", second)] == [tag]
        assert tasks.task_items(db, second) == []
        assert schedules.for_task(db, first)["schedule_id"] == key
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []


def test_pausing_skips_paused_period_without_affecting_existing_tasks(app, instant):
    with closing(connect(app.config["DATABASE"])) as db:
        key = schedules.create(db, weekly(), instant[0])
        first, = schedules.generate(db, at("2026-11-24"))
        schedules.set_paused(db, key, dict(revision=revision(db, key), paused="1"), at("2026-11-24"))
        assert schedules.generate(db, at("2026-12-12")) == []
        schedules.set_paused(db, key, dict(revision=revision(db, key), paused="0"), at("2026-12-12"))
        assert schedules.get(db, key)["next_slot"] == "2026-12-15"
        assert schedules.generate(db, at("2026-12-12")) == []
        assert not tasks.get_task(db, first)["finished_day"]


@pytest.mark.parametrize("adjusted,resumed,expected", [
    ("2027-02-18", "2027-02-19", "2027-05-20"),
    ("2027-02-22", "2027-02-19", "2027-02-22"),
    ("2027-02-22", "2027-02-23", "2027-05-20"),
])
def test_resume_skips_expired_adjustment_but_preserves_future_one(app, instant, adjusted, resumed, expected):
    with closing(connect(app.config["DATABASE"])) as db:
        key = schedules.create(db, quarterly(), instant[0])
        schedules.generate(db, instant[0])
        schedules.change_next(db, key, dict(revision=revision(db, key), day=adjusted), "2026-11-20")
        schedules.set_paused(db, key, dict(revision=revision(db, key), paused="1"), instant[0])
        schedules.set_paused(db, key, dict(revision=revision(db, key), paused="0"), at(resumed))
        assert schedules.generate(db, at(resumed)) == []
        task, = schedules.generate(db, at(expected))
        assert tasks.get_task(db, task)["due"] == expected


@pytest.mark.parametrize("opened,expected,next_slot", [
    ("2027-02-23", "2027-02-22", "2027-05-20"),
    ("2027-05-21", "2027-05-20", "2027-08-20"),
])
def test_absence_uses_adjustment_only_until_later_nominal_occurrence_is_due(app, instant, opened, expected, next_slot):
    with closing(connect(app.config["DATABASE"])) as db:
        key = schedules.create(db, quarterly(), instant[0])
        schedules.generate(db, instant[0])
        schedules.change_next(db, key, dict(revision=revision(db, key), day="2027-02-22"), "2026-11-20")
        task, = schedules.generate(db, at(opened))
        assert tasks.get_task(db, task)["due"] == expected
        assert schedules.get(db, key)["next_slot"] == next_slot
        assert db.execute("SELECT COUNT(*) FROM task_occurrences").fetchone()[0] == 2


def test_revisions_conflict_after_generation_and_calendar_edit_does_not_repeat_today(app, instant):
    with closing(connect(app.config["DATABASE"])) as db:
        form = quarterly()
        key = schedules.create(db, form, instant[0])
        schedules.generate(db, instant[0])
        for action in (lambda: schedules.update(db, key, form | dict(revision="0"), instant[0]),
                       lambda: schedules.change_next(db, key, dict(revision="0", day="2027-02-22"), "2026-11-20"),
                       lambda: schedules.set_paused(db, key, dict(revision="0", paused="1"), instant[0])):
            with pytest.raises(Conflict):
                action()
        edit = MultiDict(form)
        edit["revision"] = revision(db, key)
        edit["month_interval"] = "1"
        schedules.update(db, key, edit, instant[0])
        assert schedules.get(db, key)["next_slot"] == "2026-12-20"
        assert schedules.generate(db, instant[0]) == []
        edit["revision"] = revision(db, key)
        edit["title"] = "Nuevo contenido"
        schedules.update(db, key, edit, instant[0])
        assert schedules.get(db, key)["next_slot"] == "2026-12-20"
        assert db.execute("SELECT title FROM tasks").fetchone()[0] != "Nuevo contenido"


@pytest.mark.parametrize("changes", [dict(title=" "), dict(priority="bad"), dict(frequency="bad"),
    dict(anchor_day="2026-02-30"), dict(anchor_day="2026-11-19"), dict(weekday=[]), dict(weekday=["9"]),
    dict(frequency="monthly", month_interval="0"), dict(frequency="monthly", month_interval="121"),
    dict(frequency="monthly", month_interval="1.5"), dict(tag_id="missing")])
def test_invalid_programming_preserves_draft_without_partial_template(app, client, changes):
    form = weekly(description="Conservar borrador", **changes)
    form["csrf"] = token(client)
    response = client.post("/tareas-automaticas/nueva", data=form)
    assert response.status_code == 422
    assert form["description"] in response.text and form["key"] in response.text
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT COUNT(*) FROM task_schedules").fetchone()[0] == 0


def test_next_day_validation_disallows_overlap_and_past(app, instant):
    with closing(connect(app.config["DATABASE"])) as db:
        key = schedules.create(db, weekly(), instant[0])
        for day in ("bad", "2026-11-19", "2026-11-26", "2026-12-01"):
            with pytest.raises(UnprocessableEntity):
                schedules.change_next(db, key, dict(revision="0", day=day), "2026-11-20")
        assert schedules.get(db, key)["override_day"] is None


def test_two_connections_generate_each_occurrence_once(app, instant):
    path = app.config["DATABASE"]
    with closing(connect(path)) as db:
        schedules.create(db, quarterly(), instant[0])
    barrier = Barrier(2)

    def generate():
        with closing(connect(path)) as db:
            barrier.wait(timeout=5)
            return schedules.generate(db, instant[0])

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: generate(), range(2)))
    assert sorted(map(len, results)) == [0, 1]
    with closing(connect(path)) as db:
        assert db.execute("SELECT COUNT(*) FROM tasks").fetchone()[0] == 1
        assert db.execute("SELECT COUNT(*) FROM task_occurrences").fetchone()[0] == 1


def test_generation_failure_rolls_back_tasks_occurrences_and_pointer(app, client, instant, monkeypatch, caplog):
    with closing(connect(app.config["DATABASE"])) as db:
        key = schedules.create(db, quarterly(), instant[0])
    original = tasks.insert_task

    def fail(db, draft, now):
        task = original(db, draft, now)
        db.execute("""INSERT INTO task_occurrences
            (schedule_id,slot_day,planned_day,task_id,created_at,created_day)
            VALUES ('missing','2026-11-20','2026-11-20',?,?,'2026-11-20')""", (task, now.isoformat()))
        return task

    monkeypatch.setattr(tasks, "insert_task", fail)
    response = client.get("/")
    assert response.status_code == 200 and "No se pudieron generar las tareas automáticas" in response.text
    assert "No se pudieron generar" in caplog.text
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT COUNT(*) FROM tasks").fetchone()[0] == 0
        assert db.execute("SELECT COUNT(*) FROM task_occurrences").fetchone()[0] == 0
        assert schedules.get(db, key)["next_slot"] == "2026-11-20"
    monkeypatch.setattr(tasks, "insert_task", original)
    assert 'data-task="' in client.get("/").text
    assert "Creada · 2026-11-20" in client.get("/tareas-automaticas/" + key).text


def test_get_materializes_current_tasks_preview_is_read_only_and_restart_idempotent(app, client, instant):
    with closing(connect(app.config["DATABASE"])) as db:
        key = schedules.create(db, quarterly(), instant[0])
    app.config["FOCUS_PREVIEW"] = True
    before = app.config["DATABASE"].read_bytes()
    assert client.get("/desarrollo/focus/2027-02-20").status_code == 200
    assert app.config["DATABASE"].read_bytes() == before
    assert 'data-task="' in client.get("/").text
    restarted = create_app(app.config["DATABASE"], app.config["CLOCK"]).test_client()
    assert restarted.get("/").status_code == 200
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT COUNT(*) FROM tasks").fetchone()[0] == 1
        assert schedules.get(db, key)["next_slot"] == "2027-02-20"


def test_delete_generated_task_keeps_occurrence_and_does_not_stop_future_creation(app, client, instant):
    with closing(connect(app.config["DATABASE"])) as db:
        key = schedules.create(db, quarterly(), instant[0])
        first, = schedules.generate(db, instant[0])
    csrf = token(client)
    assert client.post("/eliminar/task/" + first, data=dict(csrf=csrf, confirm="yes")).status_code == 303
    assert "Tarea eliminada" in client.get("/tareas-automaticas/" + key).text
    with closing(connect(app.config["DATABASE"])) as db:
        assert schedules.generate(db, instant[0]) == []
        assert db.execute("SELECT task_id FROM task_occurrences").fetchone()[0] is None
        assert len(schedules.generate(db, at("2027-02-20"))) == 1
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []


def test_schedules_backup_restore_includes_pauses_overrides_and_deleted_occurrences(app, instant):
    path = app.config["DATABASE"]
    with closing(connect(path)) as db:
        form = quarterly(tag_name="Planificación")
        key = schedules.create(db, form, instant[0])
        task, = schedules.generate(db, instant[0])
        schedules.change_next(db, key, dict(revision=revision(db, key), day="2027-02-22"), "2026-11-20")
        schedules.set_paused(db, key, dict(revision=revision(db, key), paused="1"), instant[0])
        with write(db):
            deletions.remove(db, "task", task, "", instant[0])
        tables = ("task_schedules", "task_occurrences", "tag_links")
        before = {table: [tuple(row) for row in db.execute(f"SELECT * FROM {table}")] for table in tables}
        name = backups.create(db, path, instant[0])
        archive = (backups.directory(db, path) / name).read_bytes()
        schedules.set_paused(db, key, dict(revision=revision(db, key), paused="0"), at("2027-04-20"))
        with backups.prepared_restore(io.BytesIO(archive), path) as (copied, _):
            backups.restore(db, path, copied, instant[0])
        for table in tables:
            assert [tuple(row) for row in db.execute(f"SELECT * FROM {table}")] == before[table]
        assert schedules.get(db, key)["override_day"] == "2027-02-22"
        assert schedules.generate(db, at("2028-01-01")) == []


def test_scheduling_routes_csrf_revision_and_template_edit(app, client, instant):
    csrf = token(client)
    form = weekly(csrf=csrf)
    result = client.post("/tareas-automaticas/nueva", data=form)
    assert result.status_code == 303
    path = result.location
    assert client.post("/tareas-automaticas/nueva", data=form).location == path
    assert "Martes, Jueves" in client.get(path).text
    for endpoint in ("/tareas-automaticas/nueva", path + "/editar", path + "/fecha", path + "/pausa"):
        assert client.post(endpoint).status_code == 400
    assert client.post(path + "/fecha", data=dict(csrf=csrf, revision="0", day="2026-11-23")).status_code == 303
    assert client.post(path + "/pausa", data=dict(csrf=csrf, revision="0", paused="1")).status_code == 409
    form["revision"] = "1"
    form["title"] = "Reservar con antelación"
    assert client.post(path + "/editar", data=form).status_code == 303
    assert "Reservar con antelación" in client.get("/tareas-automaticas").text
    assert client.get("/tareas-automaticas/missing").status_code == 404
    assert client.post("/etiquetas/schedule/" + path.rsplit("/", 1)[1], data=dict(
        csrf=csrf, name="Equipo")).status_code == 303


def test_storage_error_preserves_program_draft_and_rolls_back_tags(app, client, monkeypatch, caplog):
    csrf = token(client)
    original = schedules.create

    def denied(db, form, now):
        db.set_authorizer(lambda action, table, column, schema, trigger:
                          sqlite3.SQLITE_DENY if action == sqlite3.SQLITE_INSERT and table == "tag_links"
                          else sqlite3.SQLITE_OK)
        return original(db, form, now)

    monkeypatch.setattr(schedules, "create", denied)
    form = weekly(csrf=csrf, tag_name="Equipo", description="Conservar descripción")
    response = client.post("/tareas-automaticas/nueva", data=form)
    assert response.status_code == 503
    assert form["description"] in response.text and form["title"] in response.text and form["key"] in response.text
    assert "Equipo" in response.text and "SQLITE_AUTH" in caplog.text
    with closing(connect(app.config["DATABASE"])) as db:
        assert db.execute("SELECT COUNT(*) FROM task_schedules").fetchone()[0] == 0
        assert tags.catalog(db) == []


def test_calendar_exhaustion_is_explicit_and_never_overflows(app):
    now = at("9999-12-31")
    with closing(connect(app.config["DATABASE"])) as db:
        key = schedules.create(db, quarterly(anchor_day="9999-12-31"), now)
        assert len(schedules.generate(db, now)) == 1
        assert schedules.get(db, key)["next_slot"] is None
        assert schedules.generate(db, now) == []


def test_migration_from_v19_preserves_tasks_and_creates_empty_schedule_catalog(tmp_path, instant):
    path = tmp_path / "v19.sqlite3"
    scripts = Path(__file__).parents[1] / "gelm" / "migrations"
    with closing(connect(path)) as db:
        db.execute("PRAGMA foreign_keys=OFF")
        for script in sorted(scripts.glob("*.sql")):
            if script.name[:3] < "022":
                db.executescript(script.read_text())
        db.execute("PRAGMA user_version=21")
        draft = tasks.empty_draft() | dict(title="Tarea existente", priority="Media", due="2026-11-20")
        key = tasks.create_task(db, draft, instant[0])
        before = tuple(tasks.get_task(db, key))
    app = create_app(path, lambda: instant[0])
    assert app.test_client().get("/tareas-automaticas").status_code == 200
    with closing(connect(path)) as db:
        assert tuple(tasks.get_task(db, key)) == before
        assert db.execute("SELECT COUNT(*) FROM task_schedules").fetchone()[0] == 0
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []
        assert {row["kind"] for row in backups.catalog(db, path)} == {"auto", "migration"}
