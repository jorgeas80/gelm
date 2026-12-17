import hashlib
import json
from datetime import UTC, date
from itertools import zip_longest
from uuid import UUID, uuid4

from werkzeug.exceptions import BadRequest, Conflict, NotFound, UnprocessableEntity

from . import attachments, dependencies, person_links, tags
from .db import prepare_search, write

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
    row_keys = form.getlist("item_key")
    if row_keys:
        if len(row_keys) != len(rows) or len(set(row_keys)) != len(rows) or not all(row_keys):
            raise BadRequest("La lista del borrador no es válida.")
        for row, row_key in zip(rows, row_keys):
            row["key"] = row_key
            row["requires"] = form.getlist("require_" + row_key)
    draft = dict(key=key, title=form.get("title", "").strip(), description=form.get("description", ""),
                 priority=form.get("priority", "Media"), due=form.get("due", ""), rows=rows)
    selection = tags.read_selection(form)
    if selection["ids"] or selection["new"]:
        draft["tags"] = selection
    people = person_links.read_selection(form)
    if people:
        draft["people"] = people
    if form.get("attachment_token"):
        draft["attachment_token"] = form["attachment_token"]
    return draft


def valid_day(value):
    try:
        return date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def validate(draft):
    errors = {}
    try:
        tags.validate_selection(draft.get("tags"))
    except UnprocessableEntity as failure:
        errors["tags"] = failure.description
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
    keyed_rows = {row["key"]: row for row in draft["rows"] if "key" in row}
    graph = {key: row["requires"] for key, row in keyed_rows.items()}
    for key, row in keyed_rows.items():
        for prerequisite in row["requires"]:
            if prerequisite not in keyed_rows:
                errors["dependencies"] = "Selecciona requisitos de esta lista."
            elif key in dependencies.reachable(graph, prerequisite):
                errors["dependencies"] = "La lista contiene un ciclo de dependencias."
            elif keyed_rows[prerequisite]["planned"] > row["planned"]:
                errors["dependencies"] = f'La previsión del requisito debe caber en la de «{row["title"]}».'
    return errors


def create_task(db, draft, now, *, followup=False):
    with write(db):
        return insert_task(db, draft, now, followup=followup)


def insert_task(db, draft, now, *, followup=False):
    """Insert a task inside the caller's write transaction."""
    fingerprint = hashlib.sha256(json.dumps(draft, sort_keys=True).encode()).hexdigest()
    old = db.execute("SELECT id, fingerprint FROM tasks WHERE confirmation_key=?", (draft["key"],)).fetchone()
    if old:
        if old["fingerprint"] != fingerprint:
            raise Conflict("Ese borrador ya se confirmó con otros datos.")
        return old["id"]
    task_id = uuid4().hex
    day = now.date().isoformat()
    if followup:
        db.execute("""
            INSERT INTO tasks (id, confirmation_key, fingerprint, title, description,
                               created_at, created_day, is_followup, review_day, state)
            VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?, ?)
        """, (task_id, draft["key"], fingerprint, draft["title"], draft["description"],
              now.astimezone(UTC).isoformat(), day, draft["review_day"], draft["state"]))
    else:
        db.execute("""
            INSERT INTO tasks (id, confirmation_key, fingerprint, title, description, priority,
                               due, created_at, created_day) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (task_id, draft["key"], fingerprint, draft["title"], draft["description"],
              draft["priority"], draft["due"], now.astimezone(UTC).isoformat(), day))
    item_ids = [uuid4().hex for _ in draft["rows"]]
    db.executemany("""
        INSERT INTO items (id, task_id, position, title, description, planned, added_day)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, [(item_ids[i], task_id, i, row["title"], row["description"], row["planned"], day)
          for i, row in enumerate(draft["rows"])])
    by_key = {row.get("key"): (item_id, row["planned"])
              for item_id, row in zip(item_ids, draft["rows"])}
    for row in draft["rows"]:
        for prerequisite in dict.fromkeys(row.get("requires", ())):
            source_id, source_day = by_key[prerequisite]
            target_id, target_day = by_key[row["key"]]
            dependencies.insert(db, "item_dependencies", source_id, target_id, day,
                                source_day, target_day)
    tags.link_selection(db, "task", task_id, draft.get("tags"))
    person_links.link_selection(db, task_id, draft.get("people", []), day)
    attachments.claim(db, "task", task_id, draft.get("attachment_token"), now)
    return task_id


def get_task(db, task_id):
    task = db.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
    if task is None:
        raise NotFound()
    return task


def task_items(db, task_id):
    return db.execute("SELECT * FROM items WHERE task_id=? ORDER BY position", (task_id,)).fetchall()


def search_tasks(db, query="", tag_id="", *, followup=False):
    query = prepare_search(db, query)
    return db.execute("""
        SELECT t.* FROM tasks t
        WHERE t.is_followup=:followup AND (:query='' OR instr(search_text(t.title), :query)>0
          OR instr(search_text(t.description), :query)>0
          OR EXISTS (SELECT 1 FROM items i WHERE i.task_id=t.id
              AND (instr(search_text(i.title), :query)>0 OR instr(search_text(i.description), :query)>0))
          OR (:followup=0 AND (
              EXISTS (SELECT 1 FROM notes n WHERE n.task_id=t.id AND instr(search_text(n.text), :query)>0)
              OR EXISTS (SELECT 1 FROM reminders r WHERE r.task_id=t.id AND instr(search_text(r.text), :query)>0)))
          OR EXISTS (SELECT 1 FROM task_workflow_history h WHERE h.task_id=t.id AND instr(search_text(h.note), :query)>0))
          AND (:tag_id='' OR EXISTS (SELECT 1 FROM tag_links l
              WHERE l.entity_type='task' AND l.entity_id=t.id AND l.tag_id=:tag_id))
        ORDER BY CASE WHEN :followup THEN t.review_day IS NULL END,
                 CASE WHEN :followup THEN t.review_day END, t.due, t.created_at, t.id
    """, {"query": query, "tag_id": tag_id, "followup": followup}).fetchall()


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
            blockers = dependencies.requirements(db, "item", item_id)
            if blockers:
                raise Conflict("Requisitos pendientes: " + ", ".join(blockers))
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
        dependents = dependencies.completed_dependents(db, item_id)
        if dependents:
            raise Conflict("Desmarca primero: " + ", ".join(row["title"] for row in dependents))
        db.execute("UPDATE items SET finished_at=NULL, finished_day=NULL WHERE id=?", (item_id,))
        record_item_completion(db, item_id, "reopened", now)


def record_task_completion(db, task_id, action, now):
    db.execute("""INSERT INTO task_completion_history
                  (task_id, action, at, day, is_followup, state, due, priority, review_day)
                  SELECT id, ?, ?, ?, is_followup, state, due, priority, review_day
                  FROM tasks WHERE id=?""",
               (action, now.astimezone(UTC).isoformat(), now.date().isoformat(), task_id))


def finish_task(db, task_id, now, *, expected_revision=None):
    with write(db):
        task = get_task(db, task_id)
        if task["finished_day"]:
            return []
        if expected_revision is not None and str(task["workflow_revision"]) != expected_revision:
            raise Conflict("El asunto cambió. Vuelve a abrir su ficha antes de cerrar.")
        pending = [row["title"] for row in task_items(db, task_id) if not row["finished_day"] and not row["withdrawn_day"]]
        pending.extend(dependencies.requirements(db, "task", task_id))
        if not pending:
            db.execute("UPDATE tasks SET finished_at=?, finished_day=?, workflow_revision=workflow_revision+1 WHERE id=?",
                       (now.astimezone(UTC).isoformat(), now.date().isoformat(), task_id))
            record_task_completion(db, task_id, "completed", now)
        return pending


def reopen_task(db, task_id, form, now):
    with write(db):
        task = get_task(db, task_id)
        if not task["finished_day"] or str(task["workflow_revision"]) != form.get("revision"):
            raise Conflict("El asunto cambió. Vuelve a abrir su ficha antes de reabrirlo.")
        state = task["state"] if task["is_followup"] else form.get("state")
        if task["is_followup"] and form.get("state", state) != state:
            raise UnprocessableEntity("Reabrir un seguimiento no cambia su estado de trabajo conservado.")
        if state not in WORK_STATES:
            raise UnprocessableEntity("Selecciona un estado válido.")
        due, review = None, None
        if task["is_followup"]:
            review = form.get("review_day") or None
            if review and not valid_day(review):
                raise UnprocessableEntity("Introduce una fecha de revisión válida o déjala vacía.")
        else:
            due = form.get("due", "")
            if not valid_day(due) or due < now.date().isoformat():
                raise UnprocessableEntity("Elige un compromiso de hoy o posterior.")
            late = [row["title"] for row in task_items(db, task_id)
                    if not row["finished_day"] and not row["withdrawn_day"] and row["planned"] > due]
            if late:
                raise UnprocessableEntity("El compromiso debe cubrir las previsiones de: " + ", ".join(late))
        dependents = dependencies.completed_task_dependents(db, task_id)
        if dependents:
            raise Conflict("Reabre primero estos asuntos dependientes: " +
                           ", ".join(row["title"] for row in dependents))
        db.execute("""UPDATE reminders SET inactive_day=COALESCE(
                          (SELECT COALESCE(i.finished_day, i.withdrawn_day) FROM items i WHERE i.id=reminders.item_id), ?),
                          revision=revision+1
                      WHERE task_id=? AND attended_day IS NULL AND discarded_day IS NULL AND inactive_day IS NULL""",
                   (task["finished_day"], task_id))
        db.execute("""UPDATE tasks SET finished_at=NULL, finished_day=NULL, due=?, review_day=?,
                      state=?, workflow_revision=workflow_revision+1 WHERE id=?""",
                   (due, review, state, task_id))
        record_task_completion(db, task_id, "reopened", now)


def add_item(db, task_id, form, today):
    try:
        item_id = UUID(form.get("key", "")).hex
    except ValueError:
        raise UnprocessableEntity("Vuelve a abrir la tarea para añadir el elemento.") from None
    title = form.get("title", "").strip()
    description = form.get("description", "")
    planned = form.get("planned", "")
    prerequisites = set(form.getlist("prerequisites"))
    if not title or not valid_day(planned):
        raise UnprocessableEntity("Introduce un título y una fecha prevista válida.")
    if item_id in prerequisites:
        raise UnprocessableEntity("El elemento no puede depender de sí mismo.")

    with write(db):
        task = get_task(db, task_id)
        existing = db.execute("SELECT task_id, title, description, planned FROM items WHERE id=?",
                              (item_id,)).fetchone()
        if existing:
            recorded = {row["prerequisite"] for row in db.execute(
                "SELECT prerequisite FROM item_dependencies WHERE dependent=?", (item_id,))}
            if tuple(existing) != (task_id, title, description, planned) or recorded != prerequisites:
                raise Conflict("El formulario ya se guardó con otros datos. Abre un nuevo formulario.")
            return
        if task["finished_day"]:
            raise Conflict("La tarea ya está finalizada.")
        if task["due"] and today <= task["due"] < planned:
            raise UnprocessableEntity("La previsión supera el compromiso de la tarea (" + task["due"] + ").")
        available = {row["id"]: row for row in task_items(db, task_id) if not row["withdrawn_day"]}
        if prerequisites - available.keys():
            raise UnprocessableEntity("Selecciona requisitos vigentes de esta lista.")
        position = db.execute("SELECT COALESCE(MAX(position), -1) + 1 FROM items WHERE task_id=?",
                              (task_id,)).fetchone()[0]
        db.execute("""INSERT INTO items (id, task_id, position, title, description, planned, added_day)
                      VALUES (?, ?, ?, ?, ?, ?, ?)""",
                   (item_id, task_id, position, title, description, planned, today))
        for prerequisite in sorted(prerequisites):
            dependencies.insert(db, "item_dependencies", prerequisite, item_id, today,
                                available[prerequisite]["planned"], planned)


def update_content(db, task_id, title, description, previous_change, now, *, field=None):
    if field not in (None, "title", "description"):
        raise UnprocessableEntity("Selecciona el título o la descripción.")
    with write(db):
        task = get_task(db, task_id)
        if task["finished_day"]:
            raise Conflict("La tarea ya está finalizada.")
        if field == "title":
            description = task["description"]
        elif field == "description":
            title = task["title"]
        title = title.strip()
        if not title:
            raise UnprocessableEntity("Introduce un título para la tarea.")
        if (title, description) == (task["title"], task["description"]):
            return
        latest = db.execute("SELECT COALESCE(MAX(id), 0) FROM task_content_history WHERE task_id=?",
                            (task_id,)).fetchone()[0]
        if previous_change != str(latest):
            raise Conflict("El texto cambió. Vuelve a abrir la tarea antes de editarlo.")
        db.execute("""
            INSERT INTO task_content_history
                (task_id, old_title, new_title, old_description, new_description, changed_at, changed_day)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (task_id, task["title"], title, task["description"], description,
              now.astimezone(UTC).isoformat(), now.date().isoformat()))
        db.execute("UPDATE tasks SET title=?, description=? WHERE id=?", (title, description, task_id))


def update_settings(db, task_id, state, priority, today, *, field=None):
    if field not in (None, "state", "priority"):
        raise UnprocessableEntity("Selecciona un estado o una prioridad.")
    with write(db):
        task = get_task(db, task_id)
        if task["finished_day"]:
            raise Conflict("La tarea ya está finalizada.")
        if task["is_followup"]:
            raise UnprocessableEntity("Un seguimiento no tiene estado de trabajo ni prioridad elegibles. Actívalo como tarea para cambiarlos.")
        if field == "state":
            priority = task["priority"]
        elif field == "priority":
            state = task["state"]
        if state not in WORK_STATES or (not task["is_followup"] and priority not in PRIORITIES):
            raise UnprocessableEntity("Selecciona un estado y una prioridad válidos.")
        if (state, priority) == (task["state"], task["priority"]):
            return
        db.execute("""INSERT INTO task_settings_changes
                      (task_id, day, old_state, new_state, old_priority, new_priority)
                      VALUES (?, ?, ?, ?, ?, ?)""",
                   (task_id, today, task["state"], state, task["priority"], priority))
        db.execute("UPDATE tasks SET state=?, priority=?, workflow_revision=workflow_revision+1 WHERE id=?",
                   (state, priority, task_id))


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


def review_commitment(db, task_id, due, previous_due, now):
    today = now.date().isoformat()
    if not valid_day(due) or due < today:
        raise UnprocessableEntity("Elige una fecha de hoy o posterior.")
    task = get_task(db, task_id)
    if task["is_followup"]:
        raise Conflict("Activa el seguimiento como tarea antes de establecer un compromiso.")
    if task["finished_day"]:
        raise Conflict("La tarea ya está finalizada.")
    if task["due"] not in (previous_due, due):
        raise Conflict("El compromiso cambió. Vuelve a abrir la tarea.")
    pending = [row for row in task_items(db, task_id)
               if not row["finished_day"] and not row["withdrawn_day"]]
    return task, pending


def renegotiate_due(db, task_id, due, previous_due, now, *, expected_items=None, item_dates=None):
    with write(db):
        task, pending = review_commitment(db, task_id, due, previous_due, now)
        item_dates = item_dates or {}
        current_dates = {row["id"]: row["planned"] for row in pending}
        if task["due"] == due:
            if any(current_dates.get(item_id) != day for item_id, day in item_dates.items()):
                raise Conflict("Las previsiones cambiaron. Vuelve a revisar el compromiso y la lista.")
            return
        if expected_items is not None and expected_items != [[row["id"], row["planned"]] for row in pending]:
            raise Conflict("La lista cambió. Vuelve a revisar el compromiso y las previsiones.")
        if item_dates and (expected_items is None or due < task["due"]):
            raise UnprocessableEntity("Revisa el aplazamiento del compromiso para cambiar las previsiones.")
        if item_dates.keys() - current_dates.keys():
            raise UnprocessableEntity("Solo puedes cambiar elementos pendientes de esta lista.")
        planned = {item["id"]: item_dates.get(item["id"], min(item["planned"], due)) for item in pending}
        for item in pending:
            day = planned[item["id"]]
            if not valid_day(day) or day > due or (day != item["planned"] and day < now.date().isoformat()):
                raise UnprocessableEntity("La nueva previsión de «" + item["title"] +
                                          "» debe ser de hoy o posterior y no superar el compromiso.")
        affected = [row for row in pending if row["planned"] != planned[row["id"]]]
        if affected and expected_items is None:
            raise UnprocessableEntity("La fecha debe cubrir la previsión de: " +
                                      ", ".join(row["title"] for row in affected))
        change = db.execute("""
            INSERT INTO commitment_history (task_id, old_due, new_due, changed_at, changed_day)
            VALUES (?, ?, ?, ?, ?)
        """, (task_id, task["due"], due, now.astimezone(UTC).isoformat(), now.date().isoformat()))
        for item in affected:
            day = planned[item["id"]]
            db.execute("""INSERT INTO item_planning_history
                          (item_id, commitment_id, old_planned, new_planned) VALUES (?, ?, ?, ?)""",
                       (item["id"], change.lastrowid, item["planned"], day))
            db.execute("UPDATE items SET planned=? WHERE id=?", (day, item["id"]))
        db.execute("UPDATE tasks SET due=?, workflow_revision=workflow_revision+1 WHERE id=?", (due, task_id))
