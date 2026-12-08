from datetime import UTC
from uuid import UUID, uuid4

from werkzeug.exceptions import Conflict, NotFound, UnprocessableEntity

from .db import write
from .tasks import get_task, valid_day


def form_key(value):
    try:
        return UUID(value).hex
    except ValueError:
        raise UnprocessableEntity("Vuelve a abrir el formulario para guardar.")


def required_text(value):
    if not value.strip():
        raise UnprocessableEntity("Escribe un texto antes de guardar.")
    return value.strip()


def schedule(db, task_id, form):
    key = form_key(form.get("key", ""))
    text = required_text(form.get("text", ""))
    day = form.get("day", "")
    item_id = form.get("item_id") or None
    if not valid_day(day):
        raise UnprocessableEntity("Introduce una fecha de aviso válida.")
    with write(db):
        existing = db.execute("SELECT task_id, item_id, text, initial_day FROM reminders WHERE id=?", (key,)).fetchone()
        if existing:
            if tuple(existing) != (task_id, item_id, text, day):
                raise Conflict("El formulario ya se guardó con otros datos. Abre un nuevo recordatorio.")
            return
        if get_task(db, task_id)["finished_day"]:
            raise Conflict("La tarea ya está finalizada.")
        if item_id:
            item = db.execute("SELECT finished_day, withdrawn_day FROM items WHERE task_id=? AND id=?", (task_id, item_id)).fetchone()
            if item is None:
                raise NotFound()
            if item["finished_day"] or item["withdrawn_day"]:
                raise Conflict("El elemento ya está completado o retirado.")
        db.execute("""INSERT INTO reminders (id, task_id, item_id, text, initial_day, day)
                      VALUES (?, ?, ?, ?, ?, ?)""", (key, task_id, item_id, text, day, day))


def get_reminder(db, task_id, rid):
    row = db.execute("SELECT * FROM reminder_status WHERE task_id=? AND id=?", (task_id, rid)).fetchone()
    if row is None:
        raise NotFound()
    return row


def add_note(db, task_id, key, text, now):
    text = required_text(text)
    with write(db):
        get_task(db, task_id)
        existing = db.execute("SELECT task_id, text, reminder_id FROM notes WHERE id=?", (key,)).fetchone()
        if existing:
            if tuple(existing) != (task_id, text, None):
                raise Conflict("El formulario ya se guardó con otros datos. Abre una nueva nota.")
            return
        insert_note(db, task_id, key, text, now)


def insert_note(db, task_id, key, text, now, reminder_id=None):
    db.execute("""INSERT INTO notes (id, task_id, reminder_id, text, created_day, created_at)
                  VALUES (?, ?, ?, ?, ?, ?)""",
               (key, task_id, reminder_id, text, now.date().isoformat(), now.astimezone(UTC).isoformat()))


def attend(db, task_id, rid, note, now):
    with write(db):
        row = get_reminder(db, task_id, rid)
        if row["attended_day"]:
            saved = db.execute("SELECT text FROM notes WHERE reminder_id=?", (rid,)).fetchone()
            if note.strip() != (saved["text"] if saved else ""):
                raise Conflict("El aviso ya se atendió. Puedes guardar tu observación como nota independiente.")
            return
        if row["target_finished"]:
            raise Conflict("El recordatorio ha quedado sin efecto.")
        db.execute("UPDATE reminders SET attended_day=? WHERE id=?", (now.date().isoformat(), rid))
        if note.strip():
            insert_note(db, task_id, uuid4().hex, note.strip(), now, rid)


def postpone(db, task_id, rid, day, today):
    with write(db):
        row = get_reminder(db, task_id, rid)
        if row["attended_day"] or row["target_finished"]:
            raise Conflict("Solo se puede posponer un recordatorio pendiente.")
        if day == row["day"] and day != row["initial_day"]:
            return
        if not valid_day(day) or day <= today or day <= row["day"]:
            raise UnprocessableEntity("Elige un día posterior a hoy y a la fecha del aviso.")
        db.execute("INSERT INTO postponements (reminder_id, changed_day, old_day, new_day) VALUES (?,?,?,?)",
                   (rid, today, row["day"], day))
        db.execute("UPDATE reminders SET day=? WHERE id=?", (day, rid))


def for_task(db, task_id):
    return db.execute("""SELECT * FROM reminder_status WHERE task_id=?
                         ORDER BY (attended_day IS NOT NULL OR target_finished IS NOT NULL), day, id""",
                      (task_id,)).fetchall()


def notes_for_task(db, task_id):
    return db.execute("""SELECT n.*, r.text AS reminder_text FROM notes n
                         LEFT JOIN reminders r ON n.reminder_id=r.id
                         WHERE n.task_id=? ORDER BY n.created_at DESC, n.rowid DESC""", (task_id,)).fetchall()


def delays_for_task(db, task_id):
    return db.execute("""SELECT p.*, r.text FROM postponements p JOIN reminders r ON p.reminder_id=r.id
                         WHERE r.task_id=? ORDER BY p.id DESC""", (task_id,)).fetchall()
