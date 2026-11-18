import hashlib
import json
from datetime import UTC, date
from itertools import zip_longest
from uuid import UUID, uuid4

from werkzeug.exceptions import BadRequest, Conflict, NotFound

from .db import write

PRIORITIES = ("Urgente", "Importante", "Media", "Baja")


def empty_draft():
    return dict(key=uuid4().hex, title="", description="", priority="Media", due="", rows=[])


def read_draft(form):
    key = form.get("key", "")
    try:
        UUID(key)
    except ValueError:
        raise BadRequest("La clave del borrador no es válida.")
    fields = ("title", "description", "planned")
    columns = (form.getlist("item_" + field) for field in fields)
    rows = [dict(zip(fields, values)) for values in zip_longest(*columns, fillvalue="")]
    return dict(key=key, title=form.get("title", "").strip(), description=form.get("description", ""),
                priority=form.get("priority", "Media"), due=form.get("due", ""), rows=rows)


def valid_day(value):
    try:
        return date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def validate(draft):
    errors = {}
    if not draft["title"]:
        errors["title"] = "Introduce un título."
    if draft["priority"] not in PRIORITIES:
        errors["priority"] = "Selecciona una prioridad válida."
    if not valid_day(draft["due"]):
        errors["due"] = "Introduce una fecha de vencimiento válida."
    for index, row in enumerate(draft["rows"]):
        if not row["title"].strip():
            errors[f"title_{index}"] = "Introduce el título del elemento."
        if not valid_day(row["planned"]):
            errors[f"planned_{index}"] = "Introduce una fecha prevista válida."
        elif "due" not in errors and row["planned"] > draft["due"]:
            errors[f"planned_{index}"] = "La previsión supera el vencimiento de la tarea."
    return errors


def create_task(db, draft, now):
    fingerprint = hashlib.sha256(json.dumps(draft, sort_keys=True).encode()).hexdigest()
    with write(db):
        old = db.execute("SELECT id, fingerprint FROM tasks WHERE confirmation_key=?", (draft["key"],)).fetchone()
        if old:
            if old["fingerprint"] != fingerprint:
                raise Conflict("Ese borrador ya se confirmó con otros datos.")
            return old["id"]
        task_id = uuid4().hex
        day = now.date().isoformat()
        db.execute("""
            INSERT INTO tasks (id, confirmation_key, fingerprint, title, description, priority,
                               due, created_at, created_day) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (task_id, draft["key"], fingerprint, draft["title"], draft["description"],
              draft["priority"], draft["due"], now.astimezone(UTC).isoformat(), day))
        db.executemany("""
            INSERT INTO items (id, task_id, position, title, description, planned, added_day)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, [(uuid4().hex, task_id, i, row["title"], row["description"], row["planned"], day)
              for i, row in enumerate(draft["rows"])])
        return task_id


def get_task(db, task_id):
    task = db.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
    if task is None:
        raise NotFound()
    return task


def task_items(db, task_id):
    return db.execute("SELECT * FROM items WHERE task_id=? ORDER BY position", (task_id,)).fetchall()
