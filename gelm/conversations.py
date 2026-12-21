from uuid import uuid4

from werkzeug.exceptions import NotFound

from . import attachments
from .clock import local_now
from .db import write
from .reminders import required_text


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
