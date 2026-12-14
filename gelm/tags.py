import re
import unicodedata
from itertools import zip_longest
from uuid import uuid4

from werkzeug.datastructures import MultiDict
from werkzeug.exceptions import Conflict, NotFound, UnprocessableEntity

from .db import write

# The second column selects the parent detail page for nested records.
ENTITIES = {
    "task": ("tasks", "id", "detail", "task_id"),
    "item": ("items", "task_id", "detail", "task_id"),
    "reminder": ("reminders", "task_id", "detail", "task_id"),
    "note": ("notes", "task_id", "detail", "task_id"),
    "event": ("events", "id", "event_detail", "event_id"),
    "milestone": ("milestones", "id", "milestone_detail", "milestone_id"),
    "goal": ("goals", "id", "goal_detail", "goal_id"),
    "measurement": ("measurements", "metric_id", "goal_detail", "goal_id"),
    "metric": ("metrics", "goal_id", "goal_detail", "goal_id"),
    "person": ("people", "id", "person", "person_id"),
    "topic": ("person_followups", "person_id", "person", "person_id"),
    "schedule": ("task_schedules", "id", "schedules.detail", "schedule_id"),
}

PALETTE = (("", "Sin color"), ("#e5e7eb", "Gris"), ("#f4dfcf", "Marrón"),
           ("#ffdfb5", "Naranja"), ("#f9edab", "Amarillo"), ("#d5ecda", "Verde"),
           ("#cde9f4", "Azul"), ("#e4d8f4", "Morado"), ("#f3d9e7", "Rosa"), ("#f6d5d5", "Rojo"))


def read_selection(form, *, required=False):
    form = MultiDict(form)
    selection = dict(ids=list(dict.fromkeys(form.getlist("tag_id"))),
                     new=[dict(name=name, color=color) for name, color in zip_longest(
                         form.getlist("tag_name"), form.getlist("tag_color"), fillvalue="") if name.strip()])
    if required and not any(selection.values()):
        raise UnprocessableEntity("Selecciona o escribe al menos una etiqueta.")
    return selection


def validate_selection(selection):
    for tag in (selection or {}).get("new", []):
        values(tag["name"], tag["color"])


def link_selection(db, kind, entity_id, selection, *, existing=False):
    if not selection or not (selection["ids"] or selection["new"]):
        return
    validate_selection(selection)
    selected = set(selection["ids"])
    for tag_id in selected:
        if not db.execute("SELECT 1 FROM tags WHERE id=?", (tag_id,)).fetchone():
            raise UnprocessableEntity("Una etiqueta seleccionada ya no existe. Revisa las etiquetas del borrador.")
    selected.update(get_or_create(db, tag["name"], tag["color"]) for tag in selection["new"])
    if existing:
        if selected != {tag["id"] for tag in linked(db, kind, entity_id)}:
            raise Conflict("El alta ya se guardó con otras etiquetas. Abre la ficha para modificarlas.")
        return
    db.executemany("INSERT INTO tag_links VALUES (?,?,?) ON CONFLICT DO NOTHING",
                   [(kind, entity_id, tag_id) for tag_id in selected])


def destination(db, kind, entity_id):
    entity = ENTITIES.get(kind)
    if entity is None:
        raise NotFound()
    table, owner, endpoint, argument = entity
    if kind == "measurement":
        row = db.execute("""SELECT m.goal_id FROM measurements v JOIN metrics m ON v.metric_id=m.id
                            WHERE v.id=?""", (entity_id,)).fetchone()
    else:
        row = db.execute(f"SELECT {owner} FROM {table} WHERE id=?", (entity_id,)).fetchone()
    if row is None:
        raise NotFound()
    if kind == "reminder" and row[0] is None:
        return "reminder_detail", {"rid": entity_id}
    return endpoint, {argument: row[0]}


def catalog(db):
    return db.execute("SELECT id, name, color FROM tags ORDER BY name_key").fetchall()


def linked(db, kind, entity_id):
    return db.execute("""SELECT t.id, t.name, t.color FROM tags t JOIN tag_links l ON l.tag_id=t.id
                         WHERE l.entity_type=? AND l.entity_id=? ORDER BY t.name_key""",
                      (kind, entity_id)).fetchall()


def values(name, color):
    name = unicodedata.normalize("NFC", name.strip())
    if not name or len(name) > 80:
        raise UnprocessableEntity("Introduce un nombre de entre 1 y 80 caracteres.")
    color = color.lower()
    if color and not re.fullmatch(r"#[0-9a-f]{6}", color):
        raise UnprocessableEntity("Selecciona un color válido.")
    return name, name.casefold(), color or None


def get_or_create(db, name, color):
    title, key, color = values(name, color)
    db.execute("""INSERT INTO tags VALUES (?, ?, ?, ?)
                  ON CONFLICT(name_key) DO NOTHING""", (uuid4().hex, title, key, color))
    return db.execute("SELECT id FROM tags WHERE name_key=?", (key,)).fetchone()["id"]


def rename(db, tag_id, name, color):
    title, key, color = values(name, color)
    with write(db):
        if db.execute("SELECT 1 FROM tags WHERE name_key=? AND id<>?", (key, tag_id)).fetchone():
            raise Conflict("Ya existe una etiqueta con ese nombre.")
        result = db.execute("UPDATE tags SET name=?, name_key=?, color=? WHERE id=?",
                            (title, key, color, tag_id))
        if not result.rowcount:
            raise NotFound()

def foreground(color):
    channels = [int(color[index:index + 2], 16) / 255 for index in (1, 3, 5)]
    linear = [value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
              for value in channels]
    luminance = sum(channel * weight for channel, weight in zip(linear, (0.2126, 0.7152, 0.0722)))
    return "#000" if luminance >= 0.179 else "#fff"
