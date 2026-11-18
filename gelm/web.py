import sqlite3
from datetime import date, timedelta

from flask import Blueprint, abort, current_app, redirect, render_template, request, url_for

from . import tasks
from .db import database
from .focus import focus_rows, project_focus

pages = Blueprint("web", __name__)


@pages.get("/")
def focus():
    return focus_view(current_app.config["CLOCK"]().date(), preview=False)


@pages.get("/desarrollo/focus/<day>")
def preview_focus(day):
    if not current_app.config["FOCUS_PREVIEW"] or not tasks.valid_day(day):
        abort(404)
    return focus_view(date.fromisoformat(day), preview=True)


def focus_view(viewed_day, *, preview):
    next_day = None
    if current_app.config["FOCUS_PREVIEW"] and viewed_day < date.max:
        next_day = viewed_day + timedelta(days=1)
    day = viewed_day.isoformat()
    return render_template("focus.html", day=day, preview=preview, next_day=next_day,
                           groups=project_focus(focus_rows(database(), day), day))


def draft_view(draft, errors=None, status=200):
    return render_template("draft.html", draft=draft, errors=errors or {},
                           priorities=tasks.PRIORITIES), status


@pages.route("/tareas/nueva", methods=["GET", "POST"])
def new():
    draft = tasks.read_draft(request.form) if request.method == "POST" else tasks.empty_draft()
    return draft_view(draft)


@pages.post("/tareas/revisar")
def review():
    draft = tasks.read_draft(request.form)
    errors = tasks.validate(draft)
    if errors:
        return draft_view(draft, errors, 422)
    return render_template("review.html", draft=draft)


@pages.post("/tareas")
def create():
    draft = tasks.read_draft(request.form)
    errors = tasks.validate(draft)
    if errors:
        return draft_view(draft, errors, 422)
    try:
        task_id = tasks.create_task(database(), draft, current_app.config["CLOCK"]())
    except sqlite3.Error as exc:
        current_app.logger.error("Alta de tarea: %s", exc.sqlite_errorname)
        return draft_view(draft, {"save": "No se guardó la tarea. Puedes volver a intentarlo."}, 503)
    return redirect(url_for(".detail", task_id=task_id), 303)


@pages.get("/tareas")
def listing():
    rows = database().execute("SELECT * FROM tasks ORDER BY due, created_at, id").fetchall()
    return render_template("tasks.html", rows=rows)


@pages.get("/tareas/<task_id>")
def detail(task_id):
    db = database()
    db.execute("BEGIN")
    return render_template("task.html", task=tasks.get_task(db, task_id), rows=tasks.task_items(db, task_id))


@pages.post("/tareas/<task_id>/elementos/<item_id>/completar")
def complete(task_id, item_id):
    offer = tasks.complete_item(database(), task_id, item_id, current_app.config["CLOCK"]())
    location = url_for(".detail", task_id=task_id, cierre="1" if offer else None)
    return redirect(location, 303)


@pages.post("/tareas/<task_id>/finalizar")
def finish(task_id):
    pending = tasks.finish_task(database(), task_id, current_app.config["CLOCK"]())
    if pending:
        return render_template("conflict.html", task_id=task_id, pending=pending), 409
    return redirect(url_for(".detail", task_id=task_id), 303)


@pages.errorhandler(sqlite3.Error)
def storage_error(error):
    current_app.logger.error("Acceso a tareas: %s", error.sqlite_errorname)
    return render_template("storage_error.html"), 503
