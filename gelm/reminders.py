from datetime import UTC
from uuid import UUID, uuid4

from werkzeug.exceptions import Conflict, NotFound, UnprocessableEntity

from . import attachments
from .clock import local_now
from .db import prepare_search, write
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


def require_regular_task(db, task_id):
    task = get_task(db, task_id)
    if task["is_followup"]:
        raise Conflict("En Seguimiento, utiliza Añadir nota con su próxima revisión opcional, no los avisos o notas de tarea.")
    return task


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
        if require_regular_task(db, task_id)["finished_day"]:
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


def add_note(db, task_id, key, text, now, *, attachment_token=None):
    text = required_text(text)
    with write(db):
        get_task(db, task_id)
        existing = db.execute("SELECT task_id, text, reminder_id FROM notes WHERE id=?", (key,)).fetchone()
        if existing:
            if tuple(existing) != (task_id, text, None):
                raise Conflict("El formulario ya se guardó con otros datos. Abre una nueva nota.")
            attachments.claim(db, "note", key, attachment_token, now)
            return
        insert_note(db, task_id, key, text, now)
        attachments.claim(db, "note", key, attachment_token, now)


def insert_note(db, task_id, key, text, now, reminder_id=None):
    require_regular_task(db, task_id)
    db.execute("""INSERT INTO notes (id, task_id, reminder_id, text, created_day, created_at)
                  VALUES (?, ?, ?, ?, ?, ?)""",
               (key, task_id, reminder_id, text, now.date().isoformat(), now.astimezone(UTC).isoformat()))


def attend(db, task_id, rid, note, now):
    with write(db):
        row = get_reminder(db, task_id, rid)
        _attend(db, row, note, now)


def _pending(row):
    if row["attended_day"] or row["discarded_day"] or row["target_finished"]:
        raise Conflict("El recordatorio ya no está pendiente. Vuelve a abrirlo.")


def _attend(db, row, note, now):
    note = note.strip()
    if row["attended_day"]:
        if note != row["record_note"]:
            raise Conflict("El aviso ya se atendió. Puedes guardar tu observación como nota independiente.")
        return
    _pending(row)
    db.execute("""UPDATE reminders SET attended_day=?, resolution_note=?, revision=revision+1 WHERE id=?""",
               (now.date().isoformat(), note if not row["task_id"] else "", row["id"]))
    if note and row["task_id"]:
        insert_note(db, row["task_id"], uuid4().hex, note, now, row["id"])


def postpone(db, task_id, rid, day, today):
    with write(db):
        row = get_reminder(db, task_id, rid)
        _postpone(db, row, day, today)


def _postpone(db, row, day, today):
    _pending(row)
    if day == row["day"] and day != row["initial_day"]:
        return
    if not valid_day(day) or day <= today or (row["day"] and day <= row["day"]):
        raise UnprocessableEntity("Elige un día posterior a hoy y a la fecha del aviso.")
    _change_day(db, row, day, today)


def _change_day(db, row, day, today):
    db.execute("INSERT INTO postponements (reminder_id, changed_day, old_day, new_day) VALUES (?,?,?,?)",
               (row["id"], today, row["day"], day))
    db.execute("UPDATE reminders SET day=?, revision=revision+1 WHERE id=?", (day, row["id"]))


def for_task(db, task_id):
    return db.execute("""SELECT * FROM reminder_status WHERE task_id=?
                         ORDER BY (attended_day IS NOT NULL OR discarded_day IS NOT NULL OR target_finished IS NOT NULL), day, id""",
                      (task_id,)).fetchall()


def notes_for_task(db, task_id):
    return db.execute("""SELECT n.*, r.text AS reminder_text FROM notes n
                         LEFT JOIN reminders r ON n.reminder_id=r.id
                         WHERE n.task_id=? ORDER BY n.created_at DESC, n.rowid DESC""", (task_id,)).fetchall()


def delays_for_task(db, task_id):
    return db.execute("""SELECT p.*, r.text FROM postponements p JOIN reminders r ON p.reminder_id=r.id
                         WHERE r.task_id=? ORDER BY p.id DESC""", (task_id,)).fetchall()


STATES = {"pendientes": "Pendientes", "atendidos": "Atendidos", "descartados": "Descartados",
          "sin-efecto": "Sin efecto"}


def get_record(db, rid):
    row = db.execute("SELECT * FROM reminder_status WHERE id=?", (rid,)).fetchone()
    if row is None:
        raise NotFound()
    return row


def record_state(row):
    if row["attended_day"]:
        return "atendidos"
    if row["discarded_day"]:
        return "descartados"
    return "sin-efecto" if row["target_finished"] else "pendientes"


def _values(db, form):
    text = required_text(form.get("text", ""))
    day = form.get("day") or None
    task_id, person_id = form.get("task_id") or None, form.get("person_id") or None
    context_task_id = form.get("context_task_id") or None
    if day is None:
        if not person_id or task_id:
            raise UnprocessableEntity("Para dejarlo sin fecha, elige una persona y no una tarea como destino del aviso.")
    elif not valid_day(day):
        raise UnprocessableEntity("Introduce una fecha de aviso válida.")
    if task_id and get_task(db, task_id)["finished_day"]:
        raise UnprocessableEntity("Elige una tarea abierta o deja el recordatorio sin tarea.")
    if context_task_id:
        if not db.execute("SELECT 1 FROM tasks WHERE id=?", (context_task_id,)).fetchone():
            raise UnprocessableEntity("La tarea o seguimiento de contexto ya no está disponible. Revisa el vínculo.")
        if task_id:
            raise UnprocessableEntity("Elige una tarea como destino del aviso o como contexto, no ambas.")
    if person_id and not db.execute("SELECT 1 FROM people WHERE id=?", (person_id,)).fetchone():
        raise UnprocessableEntity("La persona ya no está disponible.")
    return text, day, form.get("context", ""), task_id, person_id, context_task_id


def create_record(db, form, *, today=None):
    key = form_key(form.get("key", ""))
    with write(db):
        values = _values(db, form)
        saved = db.execute("""SELECT text,initial_day,context,task_id,person_id,context_task_id
                                 FROM reminders WHERE id=?""", (key,)).fetchone()
        if saved:
            if tuple(saved) != values:
                raise Conflict("El formulario ya se guardó con otros datos. Abre un nuevo recordatorio.")
            return key
        text, day, context, task_id, person_id, context_task_id = values
        if task_id:
            require_regular_task(db, task_id)
        db.execute("""INSERT INTO reminders
            (id,text,initial_day,day,context,task_id,person_id,context_task_id,created_day)
            VALUES (?,?,?,?,?,?,?,?,?)""",
                   (key, text, day, day, context, task_id, person_id, context_task_id,
                    today or local_now().date().isoformat()))
    return key


def _current(db, rid, form):
    row = get_record(db, rid)
    _pending(row)
    if str(row["revision"]) != form.get("revision"):
        raise Conflict("El recordatorio ha cambiado. Vuelve a abrirlo antes de guardar.")
    return row


def update_record(db, rid, form, today):
    with write(db):
        row = _current(db, rid, form)
        text, day, context, task_id, person_id, context_task_id = _values(db, form)
        if task_id != row["task_id"]:
            raise UnprocessableEntity("El destino de un recordatorio guardado no se cambia. Crea otro si lo necesitas.")
        if day != row["day"]:
            _change_day(db, row, day, today)
        db.execute("""UPDATE reminders SET text=?,context=?,person_id=?,context_task_id=?,revision=revision+1
                         WHERE id=?""", (text, context, person_id, context_task_id, rid))


def record_action(db, rid, action, form, now):
    if action not in ("atender", "posponer", "descartar"):
        raise NotFound()
    with write(db):
        row = _current(db, rid, form)
        if action == "atender":
            _attend(db, row, form.get("note", ""), now)
        elif action == "posponer":
            _postpone(db, row, form.get("day", ""), now.date().isoformat())
        else:
            db.execute("""UPDATE reminders SET discarded_day=?,resolution_note=?,revision=revision+1 WHERE id=?""",
                          (now.date().isoformat(), form.get("note", "").strip(), rid))


def search_records(db, state="pendientes", query=""):
    clauses = {
        "pendientes": "attended_day IS NULL AND discarded_day IS NULL AND target_finished IS NULL",
        "atendidos": "attended_day IS NOT NULL",
        "descartados": "discarded_day IS NOT NULL",
        "sin-efecto": "attended_day IS NULL AND discarded_day IS NULL AND target_finished IS NOT NULL"}
    if state not in clauses:
        raise UnprocessableEntity("Selecciona un estado de recordatorio válido.")
    query = prepare_search(db, query)
    return db.execute(f"""SELECT * FROM reminder_status WHERE {clauses[state]}
        AND (instr(search_text(text),?)>0 OR instr(search_text(context),?)>0
             OR instr(search_text(COALESCE(person_reference,'')),?)>0
             OR instr(search_text(COALESCE(task_title,'')),?)>0
             OR instr(search_text(COALESCE(context_task_title,'')),?)>0)
        ORDER BY day IS NULL,day,id""", (query,) * 5).fetchall()


def due_records(db, day):
    return db.execute("""SELECT * FROM reminder_status WHERE task_id IS NULL AND day<=?
        AND attended_day IS NULL AND discarded_day IS NULL ORDER BY day,id""", (day,)).fetchall()


def for_person(db, person_id):
    return db.execute("""SELECT * FROM reminder_status WHERE person_id=?
        ORDER BY day IS NULL,day,id""", (person_id,)).fetchall()
