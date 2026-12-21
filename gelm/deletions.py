import json
from collections import defaultdict

from flask import abort, url_for
from werkzeug.exceptions import UnprocessableEntity

from . import attachments, memory, tags

# Only these business records can be deleted. History and settings are immutable here.
RECORDS = {
    "task": ("tasks", "title", "tarea"),
    "item": ("items", "title", "elemento"),
    "reminder": ("reminders", "text", "recordatorio"),
    "note": ("notes", "text", "nota"),
    "goal": ("goals", "title", "objetivo"),
    "metric": ("metrics", "title", "métrica"),
    "measurement": ("measurements", "value", "medición"),
    "person": ("people", "reference", "persona"),
    "event": ("events", "title", "evento"),
    "tag": ("tags", "name", "etiqueta"),
    "memory": ("memory_entries", "title", "referencia"),
    "memory_note": ("memory_notes", "text", "nota de Memoria"),
}

# Children belong to the parent. Shared entities only lose their links.
CHILDREN = {
    "task": [("note", "task_id"), ("item", "task_id"), ("reminder", "task_id")],
    "item": [("reminder", "item_id")],
    "goal": [("metric", "goal_id")],
    "metric": [("measurement", "metric_id")],
    "memory": [("memory_note", "entry_id")],
}
RELATED = {
    "task": ("task_id", ("task_settings_changes", "task_content_history", "task_workflow_history", "task_completion_history",
                         "commitment_history", "goal_tasks", "event_tasks", "milestone_tasks", "memory_task_links",
                         "task_people")),
    "item": ("item_id", ("item_completion_history", "item_planning_history")),
    "reminder": ("reminder_id", ("postponements",)),
    "goal": ("goal_id", ("goal_reviews", "goal_tasks")),
    "event": ("event_id", ("event_tasks",)),
    "person": ("person_id", ("task_people",)),
    "tag": ("tag_id", ("tag_links",)),
    "memory": ("entry_id", ("memory_reviews", "memory_task_links")),
}
WARNINGS = {
    "task": "También se eliminarán sus elementos, recordatorios y notas. Los asuntos y demás entidades vinculadas se conservarán.",
    "item": "También se eliminarán sus recordatorios. Las notas se conservarán en la tarea.",
    "reminder": "Dejará de aparecer en todos los espacios. Las notas de la tarea se conservarán.",
    "goal": "También se eliminarán sus métricas y mediciones. Las tareas se conservarán.",
    "metric": "También se eliminarán todas sus mediciones.",
    "person": "Se eliminarán sus vínculos de referencia, no sus recordatorios, tareas ni seguimientos. Los recordatorios quedarán sin persona. Antes debes atender, descartar, fechar o reasignar los pendientes sin fecha.",
    "memory": "También se eliminarán sus notas. Las tareas se conservarán.",
    "tag": "Se quitará de todos los registros que la usan.",
}
RETURN_COLLECTIONS = {
    "tasks": ("web.listing", "Volver a todas las tareas"),
    "followups": ("web.followup_list", "Volver a Seguimiento"),
    "reminders": ("web.reminder_list", "Volver a Recordatorios"),
    "goals": ("web.goal_list", "Volver a Objetivos"),
    "people": ("web.people", "Volver a Personas"),
    "events": ("web.event_list", "Volver a Eventos"),
    "tags": ("web.tag_management", "Volver a Etiquetas"),
    "memory": ("memory.listing", "Volver a Memoria"),
    "settings": ("web.settings", "Volver a Configuración"),
}
RETURN_PARENTS = {
    "web.detail": ("tasks", "task_id", "tasks", "Volver a la tarea"),
    "web.goal_detail": ("goals", "goal_id", "goals", "Volver al objetivo"),
    "web.person": ("people", "person_id", "people", "Volver a la persona"),
    "memory.detail": ("memory_entries", "entry_id", "memory", "Volver a la referencia"),
}


def archive(db, kind, row, snapshot):
    key = row["id"]
    if kind in attachments.KINDS:
        attachments.archive(db, kind, key, snapshot)
    if kind == "task":
        for change in db.execute("SELECT id FROM task_workflow_history WHERE task_id=?", (key,)).fetchall():
            attachments.archive(db, "followup_note", change["id"], snapshot)
    table = RECORDS[kind][0]
    snapshot[table].append(dict(row))
    for child, field in CHILDREN.get(kind, ()):
        child_table = RECORDS[child][0]
        for record in db.execute(f"SELECT * FROM {child_table} WHERE {field}=?", (key,)).fetchall():
            archive(db, child, record, snapshot)

    if kind in RELATED:
        field, tables = RELATED[kind]
        for related in tables:
            rows = db.execute(f"DELETE FROM {related} WHERE {field}=? RETURNING *", (key,))
            snapshot[related].extend(map(dict, rows))
    if kind in ("task", "item"):
        links = kind + "_dependencies"
        rows = db.execute(f"DELETE FROM {links} WHERE prerequisite=? OR dependent=? RETURNING *", (key, key))
        snapshot[links].extend(map(dict, rows))
    if kind == "task":
        snapshot["reminder_context_links"].extend(map(dict, db.execute(
            "SELECT id,context_task_id FROM reminders WHERE context_task_id=?", (key,))))
        db.execute("UPDATE reminders SET context_task_id=NULL,revision=revision+1 WHERE context_task_id=?", (key,))
    elif kind == "person":
        snapshot["reminder_people"].extend(map(dict, db.execute(
            "SELECT id,person_id FROM reminders WHERE person_id=?", (key,))))
        db.execute("UPDATE reminders SET person_id=NULL,revision=revision+1 WHERE person_id=?", (key,))
    elif kind == "reminder":
        db.execute("UPDATE notes SET reminder_id=NULL WHERE reminder_id=?", (key,))
    links = db.execute("DELETE FROM tag_links WHERE entity_type=? AND entity_id=? RETURNING *", (kind, key))
    snapshot["tag_links"].extend(map(dict, links))
    db.execute(f"DELETE FROM {table} WHERE id=?", (key,))


def destination(db, kind, row):
    if kind == "tag":
        return url_for("web.tag_management")
    if kind in ("memory", "memory_note"):
        return url_for("memory.detail", entry_id=row["id"] if kind == "memory" else row["entry_id"])
    if kind == "reminder":
        return url_for("web.reminder_detail", rid=row["id"])
    endpoint, args = tags.destination(db, kind, row["id"])
    return url_for("web." + endpoint, **args)


def return_context(db, kind, row):
    if kind == "reminder" and not row["task_id"] and row["person_id"]:
        return dict(volver="web.person", origen=row["person_id"])
    if kind in ("item", "note", "metric", "measurement") or (
            kind == "reminder" and row["task_id"]):
        endpoint, args = tags.destination(db, kind, row["id"])
        origin, = args.values()
        return dict(volver="web." + endpoint, origen=origin)
    if kind == "memory_note":
        return dict(volver="memory.detail", origen=row["entry_id"])
    if kind == "task":
        return dict(volver="followups" if row["is_followup"] else "tasks")
    collection = {
        "reminder": "reminders", "goal": "goals", "person": "people",
        "event": "events", "tag": "tags", "memory": "memory",
    }[kind]
    return dict(volver=collection)


def return_link(db, context, origin=None):
    if context is None and origin is None:
        return None
    if (context not in RETURN_COLLECTIONS and context not in RETURN_PARENTS
            or context in RETURN_COLLECTIONS and origin is not None
            or context in RETURN_PARENTS and not origin):
        abort(400, "El destino de vuelta no es válido.")
    if context in ("memory", "memory.detail") and not memory.enabled(db):
        return return_link(db, "settings") | dict(unavailable=True)
    if context in RETURN_COLLECTIONS:
        endpoint, text = RETURN_COLLECTIONS[context]
        return dict(url=url_for(endpoint), text=text, unavailable=False)
    table, argument, fallback, text = RETURN_PARENTS[context]
    row = db.execute(f"SELECT * FROM {table} WHERE id=?", (origin,)).fetchone()
    if row is None:
        return return_link(db, fallback) | dict(unavailable=True)
    if context == "web.detail" and row["is_followup"]:
        text = "Volver al seguimiento"
    return dict(url=url_for(context, **{argument: origin}), text=text, unavailable=False)


def describe(db, kind, key):
    if kind not in RECORDS:
        abort(404)
    table, field, label = RECORDS[kind]
    if kind in ("memory", "memory_note") and not memory.enabled(db):
        abort(404)
    row = db.execute(f"SELECT * FROM {table} WHERE id=?", (key,)).fetchone()
    if not row:
        abort(404)
    if kind == "task" and row["is_followup"]:
        label = "seguimiento"
    title = row[field]
    if kind == "measurement":
        metric = db.execute("SELECT title FROM metrics WHERE id=?", (row["metric_id"],)).fetchone()
        title = f"{metric[0]} · {title} · {row['day']}"
    return row, label, title


def remove(db, kind, key, reason, now):
    row, label, title = describe(db, kind, key)
    if kind == "person" and db.execute("""SELECT 1 FROM reminders WHERE person_id=? AND day IS NULL
            AND attended_day IS NULL AND discarded_day IS NULL LIMIT 1""", (key,)).fetchone():
        raise UnprocessableEntity("Antes de eliminar esta persona, atiende, descarta, fecha o reasigna sus recordatorios pendientes sin fecha.")
    context = return_context(db, kind, row)
    snapshot = defaultdict(list)
    archive(db, kind, row, snapshot)
    task_id = row["task_id"] if kind in ("item", "note", "reminder") else None
    db.execute("""INSERT INTO deletions (kind, entity_id, label, title, task_id, deleted_at, reason, snapshot)
                  VALUES (?,?,?,?,?,?,?,?)""",
               (kind, key, label, title, task_id, now.isoformat(),
                reason.strip(), json.dumps(snapshot, ensure_ascii=False)))
    return context
