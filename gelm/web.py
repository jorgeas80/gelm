import sqlite3

from flask import Blueprint, current_app, redirect, render_template, request, url_for

from . import tasks
from .db import database
from .focus import focus_rows, project_focus

pages = Blueprint("web", __name__)


@pages.get("/")
def focus():
    day = current_app.config["CLOCK"]().date().isoformat()
    return render_template("focus.html", day=day, groups=project_focus(focus_rows(database(), day), day))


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
