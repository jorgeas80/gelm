from calendar import monthrange
from datetime import UTC, date, timedelta
from uuid import NAMESPACE_URL, uuid5

from werkzeug.datastructures import MultiDict
from werkzeug.exceptions import Conflict, NotFound, UnprocessableEntity

from . import tags, tasks
from .db import write
from .reminders import form_key, required_text

WEEKDAYS = ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo")
FIELDS = ("title", "description", "priority", "frequency", "month_interval", "weekdays", "anchor_day")


def get(db, schedule_id):
    row = db.execute("SELECT * FROM task_schedules WHERE id=?", (schedule_id,)).fetchone()
    if row is None:
        raise NotFound()
    return row


def _month_slot(anchor, months):
    index = (anchor.year - 1) * 12 + anchor.month - 1 + months
    if not 0 <= index < 9999 * 12:
        return None
    year, month = index // 12 + 1, index % 12 + 1
    return date(year, month, min(anchor.day, monthrange(year, month)[1]))


def slot_on_or_after(rule, day):
    anchor = date.fromisoformat(rule["anchor_day"])
    day = max(day, anchor)
    if rule["frequency"] == "weekly":
        for offset in range(7):
            if offset > (date.max - day).days:
                return None
            candidate = day + timedelta(days=offset)
            if rule["weekdays"] & (1 << candidate.weekday()):
                return candidate
    else:
        elapsed = (day.year - anchor.year) * 12 + day.month - anchor.month
        step = rule["month_interval"]
        index = elapsed // step
        candidate = _month_slot(anchor, index * step)
        if candidate < day:
            candidate = _month_slot(anchor, (index + 1) * step)
        return candidate
    return None


def slot_on_or_before(rule, day):
    anchor = date.fromisoformat(rule["anchor_day"])
    if day < anchor:
        return None
    if rule["frequency"] == "weekly":
        for offset in range(min(7, (day - anchor).days + 1)):
            candidate = day - timedelta(days=offset)
            if rule["weekdays"] & (1 << candidate.weekday()):
                return candidate
    else:
        elapsed = (day.year - anchor.year) * 12 + day.month - anchor.month
        step = rule["month_interval"]
        index = elapsed // step
        candidate = _month_slot(anchor, index * step)
        if candidate > day:
            candidate = _month_slot(anchor, (index - 1) * step) if index else None
        return candidate
    return None


def _after(rule, day):
    return slot_on_or_after(rule, day + timedelta(days=1)) if day < date.max else None


def _iso(day):
    return day.isoformat() if day is not None else None


def values(form):
    form = MultiDict(form)
    title = required_text(form.get("title", ""))
    priority, frequency = form.get("priority"), form.get("frequency")
    anchor = form.get("anchor_day", "")
    if priority not in tasks.PRIORITIES or frequency not in ("weekly", "monthly") or not tasks.valid_day(anchor):
        raise UnprocessableEntity("Selecciona prioridad, calendario y fecha de inicio válidos.")
    if frequency == "weekly":
        days = form.getlist("weekday")
        if not days or any(day not in tuple(map(str, range(7))) for day in days):
            raise UnprocessableEntity("Selecciona al menos un día de la semana.")
        weekdays, interval = sum(1 << int(day) for day in set(days)), 1
    else:
        raw = form.get("month_interval", "")
        if not raw.isascii() or not raw.isdecimal() or not 1 <= int(raw) <= 120:
            raise UnprocessableEntity("Indica un intervalo de entre 1 y 120 meses.")
        weekdays, interval = 0, int(raw)
    return dict(title=title, description=form.get("description", ""), priority=priority,
                frequency=frequency, month_interval=interval, weekdays=weekdays, anchor_day=anchor)


def create(db, form, now):
    key = form_key(form.get("key", ""))
    rule = values(form)
    with write(db):
        old = db.execute("SELECT * FROM task_schedules WHERE id=?", (key,)).fetchone()
        if old:
            if any(old[field] != rule[field] for field in FIELDS):
                raise Conflict("La programación ya se guardó con otros datos. Abre otra nueva.")
            tags.link_selection(db, "schedule", key, tags.read_selection(form), existing=True)
            return key
        if rule["anchor_day"] < now.date().isoformat():
            raise UnprocessableEntity("El inicio debe ser hoy o posterior. No se crean tareas anteriores al alta.")
        next_day = slot_on_or_after(rule, now.date())
        if next_day is None:
            raise UnprocessableEntity("No hay una fecha de aparición válida para este calendario.")
        db.execute("""INSERT INTO task_schedules
            (id,title,description,priority,frequency,month_interval,weekdays,anchor_day,next_slot,created_at)
            VALUES (?,?,?,?,?,?,?,?,?,?)""",
                   (key, *(rule[field] for field in FIELDS), next_day.isoformat(), now.astimezone(UTC).isoformat()))
        tags.link_selection(db, "schedule", key, tags.read_selection(form))
    return key


def _current(db, schedule_id, expected):
    row = get(db, schedule_id)
    if str(row["revision"]) != expected:
        raise Conflict("La programación cambió o generó una tarea. Vuelve a abrirla antes de guardar.")
    return row


def update(db, schedule_id, form, now):
    rule = values(form)
    with write(db):
        row = _current(db, schedule_id, form.get("revision"))
        changed_rule = any(row[field] != rule[field] for field in
                           ("frequency", "month_interval", "weekdays", "anchor_day"))
        next_slot, override = row["next_slot"], row["override_day"]
        if changed_rule:
            # A new calendar starts from today, never from already handled dates.
            last = db.execute("SELECT MAX(slot_day) FROM task_occurrences WHERE schedule_id=?",
                              (schedule_id,)).fetchone()[0]
            start = now.date()
            if last:
                last = date.fromisoformat(last)
                start = max(start, last + timedelta(days=1)) if last < date.max else None
            next_slot = _iso(slot_on_or_after(rule, start)) if start is not None else None
            override = None
        db.execute("""UPDATE task_schedules SET title=?,description=?,priority=?,frequency=?,
            month_interval=?,weekdays=?,anchor_day=?,next_slot=?,override_day=?,revision=revision+1 WHERE id=?""",
                   (*(rule[field] for field in FIELDS), next_slot, override, schedule_id))


def change_next(db, schedule_id, form, today):
    day = form.get("day", "")
    if not tasks.valid_day(day) or day < today:
        raise UnprocessableEntity("Elige hoy o un día posterior para la próxima aparición.")
    with write(db):
        row = _current(db, schedule_id, form.get("revision"))
        if row["next_slot"] is None:
            raise Conflict("El calendario ha llegado a su límite. Edita la programación.")
        following = _after(row, date.fromisoformat(row["next_slot"]))
        if following and day >= following.isoformat():
            raise UnprocessableEntity("La próxima aparición debe ser anterior a la siguiente fecha del calendario.")
        db.execute("UPDATE task_schedules SET override_day=?,revision=revision+1 WHERE id=?",
                   (None if day == row["next_slot"] else day, schedule_id))


def set_paused(db, schedule_id, form, now):
    value = form.get("paused")
    if value not in ("0", "1"):
        raise UnprocessableEntity("Selecciona si quieres pausar o reanudar la programación.")
    with write(db):
        row = _current(db, schedule_id, form.get("revision"))
        if int(value) == row["paused"]:
            return
        next_slot, override = row["next_slot"], row["override_day"]
        if value == "0" and next_slot and (override or next_slot) < now.date().isoformat():
            following = _after(row, date.fromisoformat(next_slot))
            next_slot = _iso(slot_on_or_after(row, max(now.date(), following))) if following else None
            override = None
        db.execute("""UPDATE task_schedules SET paused=?,next_slot=?,override_day=?,
            revision=revision+1 WHERE id=?""", (int(value), next_slot, override, schedule_id))


def generate(db, now):
    today = now.date().isoformat()
    condition = "paused=0 AND COALESCE(override_day,next_slot)<=?"
    if not db.execute(f"SELECT 1 FROM task_schedules WHERE {condition} LIMIT 1", (today,)).fetchone():
        return []
    created = []
    with write(db):
        for row in db.execute(f"SELECT * FROM task_schedules WHERE {condition} ORDER BY id", (today,)).fetchall():
            slot = date.fromisoformat(row["next_slot"])
            latest = slot_on_or_before(row, now.date())
            if latest is not None and latest > slot:
                slot, planned = latest, latest.isoformat()
            else:
                planned = row["override_day"] or row["next_slot"]
            exists = db.execute("SELECT 1 FROM task_occurrences WHERE schedule_id=? AND slot_day=?",
                                (row["id"], slot.isoformat())).fetchone()
            if not exists:
                draft = tasks.empty_draft() | dict(
                    key=uuid5(NAMESPACE_URL, f"gelm:schedule:{row['id']}:{slot}").hex,
                    title=row["title"], description=row["description"], priority=row["priority"], due=planned,
                    tags=dict(ids=[tag["id"] for tag in tags.linked(db, "schedule", row["id"])], new=[]))
                task_id = tasks.insert_task(db, draft, now)
                db.execute("""INSERT INTO task_occurrences
                    (schedule_id,slot_day,planned_day,task_id,created_at,created_day) VALUES (?,?,?,?,?,?)""",
                           (row["id"], slot.isoformat(), planned, task_id, now.astimezone(UTC).isoformat(), today))
                created.append(task_id)
            db.execute("""UPDATE task_schedules SET next_slot=?,override_day=NULL,revision=revision+1 WHERE id=?""",
                       (_iso(_after(row, slot)), row["id"]))
    return created


def for_task(db, task_id):
    return db.execute("""SELECT o.*,s.title AS schedule_title FROM task_occurrences o
        JOIN task_schedules s ON s.id=o.schedule_id WHERE o.task_id=?""", (task_id,)).fetchone()


def description(row):
    if row["frequency"] == "weekly":
        return "Cada semana · " + ", ".join(day for index, day in enumerate(WEEKDAYS) if row["weekdays"] & (1 << index))
    return f"Cada {row['month_interval']} {'mes' if row['month_interval'] == 1 else 'meses'} · desde {row['anchor_day']}"
