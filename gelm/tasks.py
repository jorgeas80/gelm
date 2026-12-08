import hashlib
import json
from datetime import UTC, date
from itertools import zip_longest
from uuid import UUID, uuid4

from werkzeug.exceptions import BadRequest, Conflict, NotFound, UnprocessableEntity

from .db import write

PRIORITIES = ("Urgente", "Importante", "Media", "Baja")
WORK_STATES = ("Pendiente", "En proceso", "En espera")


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


def complete_item(db, task_id, item_id, now):
    with write(db):
        task = get_task(db, task_id)
        item = db.execute("SELECT * FROM items WHERE task_id=? AND id=?", (task_id, item_id)).fetchone()
        if item is None:
            raise NotFound()
        if item["withdrawn_day"]:
            raise Conflict("El elemento está retirado.")
        if not item["finished_day"]:
            if task["finished_day"]:
                raise Conflict("La tarea ya está finalizada.")
            db.execute("UPDATE items SET finished_at=?, finished_day=? WHERE id=?",
                       (now.astimezone(UTC).isoformat(), now.date().isoformat(), item_id))
            record_item_completion(db, item_id, "completed", now)
        pending = db.execute("SELECT 1 FROM items WHERE task_id=? AND finished_day IS NULL AND withdrawn_day IS NULL LIMIT 1",
                             (task_id,)).fetchone()
        return not task["finished_day"] and pending is None


def record_item_completion(db, item_id, action, now):
    db.execute("""INSERT INTO item_completion_history (item_id, action, at, day)
                  VALUES (?, ?, ?, ?)""",
               (item_id, action, now.astimezone(UTC).isoformat(), now.date().isoformat()))


def reopen_item(db, task_id, item_id, completed_at, now):
    with write(db):
        task = get_task(db, task_id)
        item = db.execute("SELECT finished_at FROM items WHERE task_id=? AND id=?",
                          (task_id, item_id)).fetchone()
        if item is None:
            raise NotFound()
        if task["finished_day"]:
            raise Conflict("La tarea ya está finalizada.")
        if item["finished_at"] is None:
            return
        if item["finished_at"] != completed_at:
            raise Conflict("El elemento cambió. Vuelve a abrir la tarea para revisar el marcado.")
        db.execute("UPDATE items SET finished_at=NULL, finished_day=NULL WHERE id=?", (item_id,))
        record_item_completion(db, item_id, "reopened", now)


def finish_task(db, task_id, now):
    with write(db):
        task = get_task(db, task_id)
        if task["finished_day"]:
            return []
        pending = [row["title"] for row in task_items(db, task_id) if not row["finished_day"] and not row["withdrawn_day"]]
        if not pending:
            db.execute("UPDATE tasks SET finished_at=?, finished_day=? WHERE id=?",
                       (now.astimezone(UTC).isoformat(), now.date().isoformat(), task_id))
        return pending


def add_item(db, task_id, form, today):
    try:
        item_id = UUID(form.get("key", "")).hex
    except ValueError:
        raise UnprocessableEntity("Vuelve a abrir la tarea para añadir el elemento.") from None
    title = form.get("title", "").strip()
    description = form.get("description", "")
    planned = form.get("planned", "")
    if not title or not valid_day(planned):
        raise UnprocessableEntity("Introduce un título y una fecha prevista válida.")

    with write(db):
        task = get_task(db, task_id)
        existing = db.execute("SELECT task_id, title, description, planned FROM items WHERE id=?",
                              (item_id,)).fetchone()
        if existing:
            if tuple(existing) != (task_id, title, description, planned):
                raise Conflict("El formulario ya se guardó con otros datos. Abre un nuevo formulario.")
            return
        if task["finished_day"]:
            raise Conflict("La tarea ya está finalizada.")
        if today <= task["due"] < planned:
            raise UnprocessableEntity("La previsión supera el compromiso de la tarea (" + task["due"] + ").")
        position = db.execute("SELECT COALESCE(MAX(position), -1) + 1 FROM items WHERE task_id=?",
                              (task_id,)).fetchone()[0]
        db.execute("""INSERT INTO items (id, task_id, position, title, description, planned, added_day)
                      VALUES (?, ?, ?, ?, ?, ?, ?)""",
                   (item_id, task_id, position, title, description, planned, today))


def update_settings(db, task_id, state, priority, today):
    if state not in WORK_STATES or priority not in PRIORITIES:
        raise UnprocessableEntity("Selecciona un estado y una prioridad válidos.")
    with write(db):
        task = get_task(db, task_id)
        if task["finished_day"]:
            raise Conflict("La tarea ya está finalizada.")
        if (state, priority) == (task["state"], task["priority"]):
            return
        db.execute("""INSERT INTO task_settings_changes
                      (task_id, day, old_state, new_state, old_priority, new_priority)
                      VALUES (?, ?, ?, ?, ?, ?)""",
                   (task_id, today, task["state"], state, task["priority"], priority))
        db.execute("UPDATE tasks SET state=?, priority=? WHERE id=?", (state, priority, task_id))


def withdraw_item(db, task_id, item_id, reason, now):
    reason = reason.strip()
    if not reason:
        raise UnprocessableEntity("Indica por qué retiras el elemento.")
    with write(db):
        task = get_task(db, task_id)
        item = db.execute("SELECT * FROM items WHERE task_id=? AND id=?",
                          (task_id, item_id)).fetchone()
        if item is None:
            raise NotFound()
        if item["withdrawn_day"] and item["withdrawal_reason"] == reason:
            return
        if task["finished_day"] or item["finished_day"] or item["withdrawn_day"]:
            raise Conflict("Solo puedes retirar un elemento pendiente de una tarea abierta.")
        db.execute("""UPDATE items SET withdrawn_at=?, withdrawn_day=?, withdrawal_reason=?
                      WHERE id=?""",
                   (now.astimezone(UTC).isoformat(), now.date().isoformat(), reason, item_id))


def renegotiate_due(db, task_id, due, previous_due, now):
    today = now.date().isoformat()
    if not valid_day(due) or due < today:
        raise UnprocessableEntity("Elige una fecha de hoy o posterior.")
    with write(db):
        task = get_task(db, task_id)
        if task["finished_day"]:
            raise Conflict("La tarea ya está finalizada.")
        if task["due"] == due:
            return
        if task["due"] != previous_due:
            raise Conflict("El compromiso cambió. Vuelve a abrir la tarea.")
        blockers = [row["title"] for row in task_items(db, task_id)
                    if not row["finished_day"] and not row["withdrawn_day"] and row["planned"] > due]
        if blockers:
            raise UnprocessableEntity("La fecha debe cubrir la previsión de: " + ", ".join(blockers))
        db.execute("""INSERT INTO commitment_history (task_id, old_due, new_due, changed_at, changed_day)
                      VALUES (?, ?, ?, ?, ?)""",
                   (task_id, task["due"], due, now.astimezone(UTC).isoformat(), today))
        db.execute("UPDATE tasks SET due=? WHERE id=?", (due, task_id))
