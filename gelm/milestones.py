from werkzeug.exceptions import Conflict, NotFound, UnprocessableEntity

from .db import write
from .reminders import required_text
from .tasks import get_task, valid_day


def get(db, milestone_id):
    row = db.execute("SELECT * FROM milestones WHERE id=?", (milestone_id,)).fetchone()
    if row is None:
        raise NotFound()
    return row


def create(db, key, form):
    title = required_text(form.get("title", ""))
    day = form.get("day", "")
    if not valid_day(day):
        raise UnprocessableEntity("Introduce una fecha de hito válida.")
    with write(db):
        db.execute("""INSERT INTO milestones VALUES (?, ?, ?, ?)
                      ON CONFLICT(id) DO NOTHING""",
                   (key, title, form.get("description", "").strip(), day))


def chain(db, milestone_id):
    return db.execute("""
        WITH RECURSIVE ancestors(id) AS (
            VALUES (?)
            UNION
            SELECT d.prerequisite_id FROM milestone_dependencies d JOIN ancestors a ON a.id=d.milestone_id
        )
        SELECT child.id AS child_id, child.title AS child_title, child.day AS child_day,
               parent.id AS parent_id, parent.title AS parent_title, parent.day AS parent_day
        FROM ancestors a JOIN milestone_dependencies d ON d.milestone_id=a.id
        JOIN milestones child ON child.id=d.milestone_id
        JOIN milestones parent ON parent.id=d.prerequisite_id
        ORDER BY child.day, child.title, child.id, parent.day, parent.title, parent.id
    """, (milestone_id,)).fetchall()


def attach_prerequisite(db, milestone_id, prerequisite_id):
    with write(db):
        get(db, milestone_id)
        get(db, prerequisite_id)
        if prerequisite_id == milestone_id or any(
            row["parent_id"] == milestone_id for row in chain(db, prerequisite_id)
        ):
            raise Conflict("El vínculo crearía un ciclo entre hitos.")
        db.execute("""INSERT INTO milestone_dependencies VALUES (?, ?)
                      ON CONFLICT DO NOTHING""", (milestone_id, prerequisite_id))


def detach_prerequisite(db, milestone_id, prerequisite_id):
    with write(db):
        get(db, milestone_id)
        db.execute("DELETE FROM milestone_dependencies WHERE milestone_id=? AND prerequisite_id=?",
                   (milestone_id, prerequisite_id))


def attach_task(db, milestone_id, task_id, day):
    with write(db):
        get(db, milestone_id)
        get_task(db, task_id)
        db.execute("""INSERT INTO milestone_tasks VALUES (?, ?, ?)
                      ON CONFLICT DO NOTHING""", (milestone_id, task_id, day))


def detach_task(db, milestone_id, task_id):
    with write(db):
        get(db, milestone_id)
        db.execute("DELETE FROM milestone_tasks WHERE milestone_id=? AND task_id=?", (milestone_id, task_id))
