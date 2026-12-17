from datetime import UTC

from werkzeug.exceptions import Conflict, NotFound, UnprocessableEntity

from . import attachments, tags
from .db import prepare_search, write
from .reminders import form_key, required_text
from .tasks import get_task, valid_day


def enabled(db):
    return db.execute("SELECT value FROM settings WHERE key='memory_enabled'").fetchone()[0] == "1"


def configure(db, value):
    if value not in ("0", "1"):
        raise UnprocessableEntity("Selecciona si quieres activar o desactivar Memoria.")
    with write(db):
        db.execute("UPDATE settings SET value=? WHERE key='memory_enabled'", (value,))


def require_enabled(db):
    if not enabled(db):
        raise NotFound()


def get(db, entry_id):
    row = db.execute("SELECT * FROM memory_entries WHERE id=?", (entry_id,)).fetchone()
    if row is None:
        raise NotFound()
    return row


def values(form):
    title = required_text(form.get("title", ""))
    day = form.get("review_day") or None
    if day and not valid_day(day):
        raise UnprocessableEntity("Introduce una fecha de revisión válida o déjala vacía.")
    return title, form.get("body", ""), form.get("links", ""), day


def create(db, form, now):
    key = form_key(form.get("key", ""))
    content = values(form)
    timestamp = now.astimezone(UTC).isoformat()
    with write(db):
        require_enabled(db)
        existing = db.execute("SELECT title, body, links, review_day FROM memory_entries WHERE id=?",
                              (key,)).fetchone()
        if existing:
            if tuple(existing) != content:
                raise Conflict("El formulario ya se guardó con otros datos. Abre una nueva referencia.")
            tags.link_selection(db, "memory", key, tags.read_selection(form), existing=True)
            attachments.claim(db, "memory", key, form.get("attachment_token"), now)
            return key
        db.execute("""INSERT INTO memory_entries (id, title, body, links, review_day, created_at, updated_at)
                      VALUES (?, ?, ?, ?, ?, ?, ?)""", (key, *content, timestamp, timestamp))
        tags.link_selection(db, "memory", key, tags.read_selection(form))
        attachments.claim(db, "memory", key, form.get("attachment_token"), now)
    return key


def check_revision(entry, expected):
    if str(entry["revision"]) != expected:
        raise Conflict("La referencia cambió. Vuelve a abrirla antes de guardar.")


def update(db, entry_id, form, now):
    content = values(form)
    with write(db):
        require_enabled(db)
        entry = get(db, entry_id)
        if tuple(entry[key] for key in ("title", "body", "links", "review_day")) == content:
            return
        check_revision(entry, form.get("revision"))
        db.execute("""UPDATE memory_entries SET title=?, body=?, links=?, review_day=?,
                      revision=revision+1, updated_at=? WHERE id=?""",
                   (*content, now.astimezone(UTC).isoformat(), entry_id))


def search(db, query="", tag_id=""):
    query = prepare_search(db, query)
    return db.execute("""
        SELECT e.* FROM memory_entries e
        WHERE (:query='' OR instr(search_text(e.title), :query)>0
          OR instr(search_text(e.body), :query)>0 OR instr(search_text(e.links), :query)>0
          OR EXISTS (SELECT 1 FROM memory_notes n WHERE n.entry_id=e.id AND instr(search_text(n.text), :query)>0)
          OR EXISTS (SELECT 1 FROM memory_reviews r WHERE r.entry_id=e.id AND instr(search_text(r.note), :query)>0))
          AND (:tag_id='' OR EXISTS (SELECT 1 FROM tag_links t
              WHERE t.entity_type='memory' AND t.entity_id=e.id AND t.tag_id=:tag_id))
        ORDER BY e.title COLLATE NOCASE, e.id
    """, dict(query=query, tag_id=tag_id)).fetchall()


def add_note(db, entry_id, form, now):
    key = form_key(form.get("key", ""))
    text = required_text(form.get("text", ""))
    with write(db):
        require_enabled(db)
        get(db, entry_id)
        old = db.execute("SELECT entry_id, text FROM memory_notes WHERE id=?", (key,)).fetchone()
        if old:
            if tuple(old) != (entry_id, text):
                raise Conflict("La nota ya se guardó con otros datos. Abre un nuevo formulario.")
            attachments.claim(db, "memory_note", key, form.get("attachment_token"), now)
            return
        db.execute("""INSERT INTO memory_notes (id, entry_id, text, created_at, created_day)
                      VALUES (?, ?, ?, ?, ?)""",
                   (key, entry_id, text, now.astimezone(UTC).isoformat(), now.date().isoformat()))
        attachments.claim(db, "memory_note", key, form.get("attachment_token"), now)


def set_tag(db, entry_id, form):
    with write(db):
        require_enabled(db)
        get(db, entry_id)
        if "name" in form:
            color = "" if "without_color" in form else form.get("color", "")
            tag_id = tags.get_or_create(db, form.get("name", ""), color)
            db.execute("INSERT INTO tag_links VALUES ('memory', ?, ?) ON CONFLICT DO NOTHING", (entry_id, tag_id))
        else:
            tags.link_selection(db, "memory", entry_id, tags.read_selection(form, required=True))


def remove_tag(db, entry_id, tag_id):
    with write(db):
        require_enabled(db)
        get(db, entry_id)
        db.execute("DELETE FROM tag_links WHERE entity_type='memory' AND entity_id=? AND tag_id=?",
                   (entry_id, tag_id))


def link_task(db, entry_id, task_id, day):
    link_tasks(db, entry_id, [task_id], day)


def link_tasks(db, entry_id, task_ids, day, *, kind=None):
    if kind not in (None, "task", "followup"):
        raise UnprocessableEntity("Selecciona tareas o seguimientos.")
    task_ids = list(dict.fromkeys(task_ids))
    if not task_ids:
        raise UnprocessableEntity("Selecciona al menos una tarea o un seguimiento.")
    with write(db):
        require_enabled(db)
        get(db, entry_id)
        selected = [get_task(db, task_id) for task_id in task_ids]
        if kind and any(bool(task["is_followup"]) != (kind == "followup") for task in selected):
            raise Conflict("La selección cambió de modalidad. Vuelve a abrir la referencia antes de vincular.")
        db.executemany("""INSERT INTO memory_task_links (entry_id, task_id, created_day)
                          VALUES (?, ?, ?) ON CONFLICT DO NOTHING""",
                       [(entry_id, task_id, day) for task_id in task_ids])


def unlink_task(db, entry_id, task_id):
    with write(db):
        require_enabled(db)
        get(db, entry_id)
        get_task(db, task_id)
        db.execute("DELETE FROM memory_task_links WHERE entry_id=? AND task_id=?", (entry_id, task_id))


def for_task(db, task_id, query=""):
    linked = db.execute("""SELECT e.* FROM memory_entries e JOIN memory_task_links l ON e.id=l.entry_id
                           WHERE l.task_id=? ORDER BY e.title COLLATE NOCASE, e.id""", (task_id,)).fetchall()
    ids = {row["id"] for row in linked}
    return dict(linked=linked, available=[row for row in search(db, query) if row["id"] not in ids], query=query)


def due_reviews(db, day):
    return db.execute("""SELECT * FROM memory_entries WHERE review_day<=?
                         ORDER BY review_day, title COLLATE NOCASE, id""", (day,)).fetchall()


def review(db, entry_id, action, form, now):
    if action not in ("revisar", "posponer"):
        raise NotFound()
    today = now.date().isoformat()
    next_day = form.get("next_day") or None
    if ((action == "posponer" and not next_day)
            or (next_day and (not valid_day(next_day) or next_day <= today))):
        raise UnprocessableEntity("La próxima revisión debe ser posterior a hoy.")
    with write(db):
        require_enabled(db)
        entry = get(db, entry_id)
        check_revision(entry, form.get("revision"))
        if not entry["review_day"] or entry["review_day"] > today:
            raise Conflict("Esta referencia no tiene una revisión pendiente.")
        timestamp = now.astimezone(UTC).isoformat()
        db.execute("""INSERT INTO memory_reviews
                      (entry_id, scheduled_day, reviewed_at, reviewed_day, next_day, action, note)
                      VALUES (?, ?, ?, ?, ?, ?, ?)""",
                   (entry_id, entry["review_day"], timestamp, today, next_day, action, form.get("note", "")))
        db.execute("""UPDATE memory_entries SET review_day=?, revision=revision+1, updated_at=? WHERE id=?""",
                   (next_day, timestamp, entry_id))
