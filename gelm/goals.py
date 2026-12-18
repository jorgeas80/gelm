import json
import operator
import re
from decimal import Decimal

from werkzeug.exceptions import Conflict, NotFound, UnprocessableEntity

from . import attachments, tags
from .clock import local_now
from .db import write
from .reminders import required_text
from .tasks import get_task, valid_day

STATES = ("En buen camino", "En riesgo", "Fuera de trayectoria", "Conseguido")
COMPARISONS = {
    "ge": ("Como mínimo", operator.ge),
    "le": ("Como máximo", operator.le),
    "gt": ("Mayor que", operator.gt),
    "lt": ("Menor que", operator.lt),
    "eq": ("Exactamente", operator.eq),
}


def goal(db, goal_id):
    row = db.execute("SELECT * FROM goals WHERE id=?", (goal_id,)).fetchone()
    if row is None:
        raise NotFound()
    return row


def add_goal(db, key, form, *, now=None):
    title = required_text(form.get("title", ""))
    description = form.get("description", "").strip()
    day = form.get("evaluation_day") or None
    state = form.get("state")
    if state not in STATES or (day and not valid_day(day)):
        raise UnprocessableEntity("Selecciona un estado y una fecha de evaluación válidos.")
    with write(db):
        inserted = db.execute("""INSERT INTO goals (id, title, description, state, evaluation_day)
                      VALUES (?, ?, ?, ?, ?) ON CONFLICT(id) DO NOTHING""",
                   (key, title, description, state, day))
        tags.link_selection(db, "goal", key, tags.read_selection(form), existing=not inserted.rowcount)
        attachments.claim(db, "goal", key, form.get("attachment_token"), now or local_now())


def update_goal(db, goal_id, state, day):
    if state not in STATES or (day and not valid_day(day)):
        raise UnprocessableEntity("Selecciona un estado y una fecha de evaluación válidos.")
    with write(db):
        goal(db, goal_id)
        db.execute("UPDATE goals SET state=?, evaluation_day=? WHERE id=?", (state, day or None, goal_id))


def link_task(db, goal_id, task_id):
    with write(db):
        goal(db, goal_id)
        get_task(db, task_id)
        existing = db.execute("SELECT goal_id FROM goal_tasks WHERE task_id=?", (task_id,)).fetchone()
        if existing and existing["goal_id"] != goal_id:
            raise Conflict("La tarea ya está vinculada a otro objetivo.")
        db.execute("INSERT INTO goal_tasks VALUES (?, ?) ON CONFLICT(task_id) DO NOTHING", (task_id, goal_id))


def unlink_task(db, goal_id, task_id):
    with write(db):
        goal(db, goal_id)
        get_task(db, task_id)
        db.execute("DELETE FROM goal_tasks WHERE goal_id=? AND task_id=?", (goal_id, task_id))


def parse_value(raw, kind):
    value = raw.strip()
    if kind == "boolean":
        if value in ("Sí", "No"):
            return value
        raise UnprocessableEntity("Selecciona Sí o No.")
    if not re.fullmatch(r"[+-]?(?:[0-9]+(?:[.,][0-9]+)?|[.,][0-9]+)", value):
        raise UnprocessableEntity("Introduce un valor numérico.")
    return Decimal(value.replace(",", ".")).to_eng_string()


def add_metric(db, goal_id, key, form):
    title = required_text(form.get("title", ""))
    description = form.get("description", "").strip()
    kind = form.get("kind")
    if kind not in ("number", "boolean"):
        raise UnprocessableEntity("Selecciona un tipo de valor.")
    unit = form.get("unit", "").strip() if kind == "number" else ""
    target = form.get("target", "").strip()
    comparison = None
    if target:
        comparison = "eq" if kind == "boolean" else form.get("comparison")
        if comparison not in COMPARISONS:
            raise UnprocessableEntity("Selecciona una condición para la meta.")
        target = parse_value(target, kind)
    with write(db):
        goal(db, goal_id)
        db.execute("""INSERT INTO metrics (id, goal_id, title, description, kind, unit, comparison, target)
                      VALUES (?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT(id) DO NOTHING""",
                   (key, goal_id, title, description, kind, unit, comparison, target or None))


def measure(db, goal_id, metric_id, key, form, day):
    with write(db):
        metric = db.execute("SELECT kind FROM metrics WHERE goal_id=? AND id=?",
                            (goal_id, metric_id)).fetchone()
        if metric is None:
            raise NotFound()
        value = parse_value(form.get("value", ""), metric["kind"])
        db.execute("""INSERT INTO measurements (id, metric_id, value, day, note)
                      VALUES (?, ?, ?, ?, ?) ON CONFLICT(id) DO NOTHING""",
                   (key, metric_id, value, day, form.get("note", "").strip()))


def metrics_for_goal(db, goal_id, cutoff):
    metrics = []
    for row in db.execute("SELECT * FROM metrics WHERE goal_id=? ORDER BY rowid", (goal_id,)):
        history = db.execute("""
            SELECT * FROM measurements WHERE metric_id=? ORDER BY day DESC, rowid DESC
        """, (row["id"],)).fetchall()
        evaluated = next((entry for entry in history if entry["day"] <= cutoff), None)
        met = None
        if evaluated and row["target"] is not None:
            convert = Decimal if row["kind"] == "number" else str
            met = COMPARISONS[row["comparison"]][1](convert(evaluated["value"]), convert(row["target"]))
        metrics.append(dict(row, history=history, evaluated=evaluated, met=met))
    return metrics


def due_reviews(db, day):
    return [
        dict(row, metrics=metrics_for_goal(db, row["id"], row["evaluation_day"]))
        for row in db.execute("""SELECT * FROM goals WHERE evaluation_day<=? AND state<>'Conseguido'
                                 ORDER BY evaluation_day, title, id""", (day,))
    ]


def record_review(db, goal_id, action, form, today):
    next_day = None
    state = "Conseguido"
    if action == "posponer":
        next_day = form.get("next_day", "")
        state = form.get("state")
        if not valid_day(next_day) or next_day <= today:
            raise UnprocessableEntity("Selecciona una fecha de revisión posterior a hoy.")
        if state not in STATES[:-1]:
            raise UnprocessableEntity("Selecciona un estado para el objetivo.")
    with write(db):
        current = goal(db, goal_id)
        evaluation_day = current["evaluation_day"]
        if (current["state"] == "Conseguido" or not evaluation_day
                or evaluation_day > today or evaluation_day != form.get("evaluation_day")):
            raise Conflict("La revisión ha cambiado. Vuelve a abrir Focus Now para comprobar su fecha.")
        snapshot = [
            dict(title=metric["title"], unit=metric["unit"], target=metric["target"],
                 comparison=metric["comparison"], met=metric["met"],
                 evaluated=dict(metric["evaluated"]) if metric["evaluated"] else None)
            for metric in metrics_for_goal(db, goal_id, evaluation_day)
        ]
        db.execute("""INSERT INTO goal_reviews
                      (goal_id, reviewed_day, evaluation_day, next_day, state, note, snapshot)
                      VALUES (?, ?, ?, ?, ?, ?, ?)""",
                   (goal_id, today, evaluation_day, next_day, state,
                    form.get("note", "").strip(), json.dumps(snapshot)))
        db.execute("UPDATE goals SET state=?, evaluation_day=? WHERE id=?",
                   (state, next_day or evaluation_day, goal_id))


def review_history(db, goal_id):
    return [
        dict(row, metrics=json.loads(row["snapshot"]))
        for row in db.execute("SELECT * FROM goal_reviews WHERE goal_id=? ORDER BY id DESC", (goal_id,))
    ]
