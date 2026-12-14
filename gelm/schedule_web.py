import sqlite3
from uuid import uuid4

from flask import Blueprint, current_app, g, redirect, render_template, request, url_for
from werkzeug.exceptions import UnprocessableEntity

from . import schedules, tasks
from .db import database

pages = Blueprint("schedules", __name__)


def install(app):
    app.register_blueprint(pages)

    @app.before_request
    def automatic_tasks():
        if (request.method != "GET" or request.endpoint in (None, "static", "web.preview_focus")
                or request.blueprint == "backups"):
            return
        try:
            schedules.generate(database(), app.config["CLOCK"]())
        except sqlite3.Error:
            app.logger.exception("No se pudieron generar las tareas automáticas")
            g.schedule_warning = ("No se pudieron generar las tareas automáticas. No se confirmó ninguna "
                                  "aparición de este intento. Vuelve a abrir la página para reintentarlo.")


@pages.get("/tareas-automaticas")
def listing():
    return render_template("schedules.html", schedules=database().execute(
        "SELECT * FROM task_schedules ORDER BY paused,title,id").fetchall(),
        describe_schedule=schedules.description)


@pages.route("/tareas-automaticas/nueva", methods=["GET", "POST"])
def new():
    return form_view()


@pages.route("/tareas-automaticas/<schedule_id>/editar", methods=["GET", "POST"])
def edit(schedule_id):
    return form_view(schedule_id)


def form_view(schedule_id=None):
    db = database()
    record = schedules.get(db, schedule_id) if schedule_id else None
    if request.method == "POST":
        form = request.form
        days = form.getlist("weekday")
    elif record:
        form = dict(record)
        days = [str(index) for index in range(7) if record["weekdays"] & (1 << index)]
    else:
        form = dict(key=uuid4().hex, title="", description="", priority="Media", frequency="weekly",
                    month_interval="3", anchor_day=current_app.config["CLOCK"]().date().isoformat())
        days = []
    error, status = None, 200
    if request.method == "POST":
        try:
            if record:
                schedules.update(db, schedule_id, form, current_app.config["CLOCK"]())
            else:
                schedule_id = schedules.create(db, form, current_app.config["CLOCK"]())
        except UnprocessableEntity as failure:
            error, status = failure.description, 422
        except sqlite3.Error as failure:
            current_app.logger.error("Guardar tarea automática: %s", failure.sqlite_errorname)
            g.storage_unavailable = True
            error, status = "No se guardó la programación. Puedes volver a intentarlo.", 503
        else:
            return redirect(url_for(".detail", schedule_id=schedule_id), 303)
    return render_template("schedule_form.html", form=form, record=record, weekdays=schedules.WEEKDAYS,
                           selected_days=days, priorities=tasks.PRIORITIES, error=error), status


@pages.get("/tareas-automaticas/<schedule_id>")
def detail(schedule_id):
    db = database()
    db.execute("BEGIN")
    record = schedules.get(db, schedule_id)
    return render_template("schedule.html", schedule=record, describe_schedule=schedules.description,
                           occurrences=db.execute("""SELECT o.*,t.title,t.finished_day FROM task_occurrences o
                               LEFT JOIN tasks t ON t.id=o.task_id WHERE schedule_id=? ORDER BY slot_day DESC""",
                                                  (schedule_id,)).fetchall())


@pages.post("/tareas-automaticas/<schedule_id>/fecha")
def next_day(schedule_id):
    schedules.change_next(database(), schedule_id, request.form, current_app.config["CLOCK"]().date().isoformat())
    return redirect(url_for(".detail", schedule_id=schedule_id), 303)


@pages.post("/tareas-automaticas/<schedule_id>/pausa")
def pause(schedule_id):
    schedules.set_paused(database(), schedule_id, request.form, current_app.config["CLOCK"]())
    return redirect(url_for(".detail", schedule_id=schedule_id), 303)


@pages.errorhandler(409)
@pages.errorhandler(422)
def invalid_change(error):
    return render_template("schedule_error.html", message=error.description,
                           schedule_id=(request.view_args or {}).get("schedule_id")), error.code


@pages.errorhandler(sqlite3.Error)
def storage_error(error):
    current_app.logger.error("Acceso a tareas automáticas: %s", error.sqlite_errorname)
    g.storage_unavailable = True
    return render_template("storage_error.html"), 503
