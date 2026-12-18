from uuid import uuid4

from werkzeug.exceptions import Conflict, NotFound

from . import attachments
from .clock import local_now
from .db import write
from .reminders import required_text
from .tasks import get_task


def get_person(db, person_id):
    person = db.execute("SELECT * FROM people WHERE id=?", (person_id,)).fetchone()
    if person is None:
        raise NotFound()
    return person


def add_person(db, reference, *, attachment_token=None, now=None):
    reference = required_text(reference)
    with write(db):
        db.execute("""INSERT INTO people VALUES (?, ?, ?)
                      ON CONFLICT(reference_key) DO NOTHING""",
                   (uuid4().hex, reference, reference.casefold()))
        person_id = db.execute("SELECT id FROM people WHERE reference_key=?",
                               (reference.casefold(),)).fetchone()["id"]
        attachments.claim(db, "person", person_id, attachment_token, now or local_now())
        return person_id


def add_followup(db, person_id, key, task_id, text, day):
    text = required_text(text)
    with write(db):
        get_person(db, person_id)
        if task_id:
            get_task(db, task_id)
        saved = db.execute("SELECT person_id, task_id, text FROM person_followups WHERE id=?",
                           (key,)).fetchone()
        if saved:
            if tuple(saved) != (person_id, task_id, text):
                raise Conflict("El formulario ya se guardó con otros datos.")
            return
        db.execute("""INSERT INTO person_followups (id, person_id, task_id, text, created_day)
                      VALUES (?, ?, ?, ?, ?)""", (key, person_id, task_id, text, day))


def resolve(db, person_id, followup_id, day):
    with write(db):
        changed = db.execute("""UPDATE person_followups SET resolved_day=COALESCE(resolved_day, ?)
                                WHERE person_id=? AND id=?""", (day, person_id, followup_id))
        if not changed.rowcount:
            raise NotFound()
