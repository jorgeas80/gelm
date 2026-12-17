from datetime import UTC

from werkzeug.exceptions import Conflict, NotFound, UnprocessableEntity

from . import person_links, tags, tasks
from .db import write
from .reminders import form_key, required_text

ACTIONS = {"followup": "Pasada a Seguimiento", "activate": "Activada como tarea",
           "schedule": "Fecha de revisión modificada", "review": "Revisión realizada",
           "postpone": "Revisión pospuesta"}


def review_day(value):
    day = value or None
    if day and not tasks.valid_day(day):
        raise UnprocessableEntity("Introduce una fecha de revisión válida o déjala vacía.")
    return day


def create(db, form, now):
    state = form.get("state", "En espera")
    if state not in tasks.WORK_STATES:
        raise UnprocessableEntity("Selecciona un estado válido.")
    draft = dict(key=form_key(form.get("key", "")), title=required_text(form.get("title", "")),
                 description=form.get("description", ""), state=state,
                 review_day=review_day(form.get("review_day")), rows=[], is_followup=True)
    selection = tags.read_selection(form)
    if selection["ids"] or selection["new"]:
        draft["tags"] = selection
    people = person_links.read_selection(form)
    if people:
        draft["people"] = people
    return tasks.create_task(db, draft, now, followup=True)


def current(db, task_id, expected, *, followup):
    task = tasks.get_task(db, task_id)
    if task["finished_day"]:
        raise Conflict("La tarea ya está finalizada.")
    if bool(task["is_followup"]) != followup or str(task["workflow_revision"]) != expected:
        raise Conflict("La organización de la tarea cambió. Vuelve a abrirla antes de guardar.")
    return task


def record(db, task, action, day, priority, next_review, note, now):
    db.execute("""INSERT INTO task_workflow_history
        (task_id, action, old_due, new_due, old_priority, new_priority,
         old_review_day, new_review_day, note, changed_at, changed_day)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (task["id"], action, task["due"], day, task["priority"], priority,
         task["review_day"], next_review, note, now.astimezone(UTC).isoformat(), now.date().isoformat()))


def move(db, task_id, form, now):
    day = review_day(form.get("review_day"))
    with write(db):
        task = current(db, task_id, form.get("revision"), followup=False)
        record(db, task, "followup", None, None, day, "", now)
        db.execute("""UPDATE tasks SET is_followup=1, due=NULL, priority=NULL,
                      review_day=?, workflow_revision=workflow_revision+1 WHERE id=?""", (day, task_id))


def activate(db, task_id, form, now):
    due, priority = form.get("due", ""), form.get("priority")
    if not tasks.valid_day(due) or due < now.date().isoformat() or priority not in tasks.PRIORITIES:
        raise UnprocessableEntity("Elige una prioridad y un compromiso de hoy o posterior.")
    with write(db):
        task = current(db, task_id, form.get("revision"), followup=True)
        late = [row["title"] for row in tasks.task_items(db, task_id)
                if not row["finished_day"] and not row["withdrawn_day"] and row["planned"] > due]
        if late:
            raise UnprocessableEntity("El compromiso debe cubrir las previsiones de: " + ", ".join(late))
        record(db, task, "activate", due, priority, None, "", now)
        db.execute("""UPDATE tasks SET is_followup=0, due=?, priority=?, review_day=NULL,
                      workflow_revision=workflow_revision+1 WHERE id=?""", (due, priority, task_id))


def schedule(db, task_id, form, now):
    day = review_day(form.get("review_day"))
    with write(db):
        task = current(db, task_id, form.get("revision"), followup=True)
        if task["review_day"] == day:
            return
        record(db, task, "schedule", None, None, day, "", now)
        db.execute("UPDATE tasks SET review_day=?, workflow_revision=workflow_revision+1 WHERE id=?", (day, task_id))


def due_reviews(db, day):
    return db.execute("""SELECT * FROM tasks WHERE is_followup=1 AND finished_day IS NULL AND review_day<=?
                         ORDER BY review_day, created_at, id""", (day,)).fetchall()


def review(db, task_id, action, form, now):
    if action not in ("review", "postpone"):
        raise NotFound()
    today = now.date().isoformat()
    day = review_day(form.get("next_day"))
    if (action == "postpone" and not day) or (day and day <= today):
        raise UnprocessableEntity("La próxima revisión debe ser posterior a hoy.")
    with write(db):
        task = current(db, task_id, form.get("revision"), followup=True)
        if action == "postpone" and (not task["review_day"] or task["review_day"] > today):
            raise Conflict("El seguimiento no tiene una revisión pendiente.")
        record(db, task, action, None, None, day, form.get("note", ""), now)
        db.execute("UPDATE tasks SET review_day=?, workflow_revision=workflow_revision+1 WHERE id=?", (day, task_id))
