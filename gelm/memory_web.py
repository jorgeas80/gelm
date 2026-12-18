import sqlite3
from uuid import uuid4

from flask import Blueprint, abort, current_app, g, redirect, render_template, request, url_for
from werkzeug.exceptions import UnprocessableEntity

from . import memory, tags
from .attachment_web import prepare as prepare_attachments
from .db import database

pages = Blueprint("memory", __name__)


def available():
    if g.get("storage_unavailable"):
        return False
    if "memory_enabled" not in g:
        g.memory_enabled = memory.enabled(database())
    return g.memory_enabled


@pages.before_request
def require_module():
    if request.endpoint != "memory.configure" and not available():
        abort(404)


@pages.app_context_processor
def context():
    return dict(memory_enabled=available(),
                memory_due_reviews=lambda day: memory.due_reviews(database(), day) if available() else [],
                memory_for_task=lambda task_id, query: memory.for_task(database(), task_id, query))


@pages.post("/configuracion/memoria")
def configure():
    memory.configure(database(), request.form.get("enabled"))
    return redirect(url_for("web.settings", _anchor="memoria"), 303)


@pages.get("/memoria")
def listing():
    db = database()
    db.execute("BEGIN")
    query = request.args.get("q", "").strip()
    tag_id = request.args.get("etiqueta", "")
    catalog = tags.catalog(db)
    if tag_id and not any(tag["id"] == tag_id for tag in catalog):
        raise UnprocessableEntity("La etiqueta seleccionada ya no existe. Vuelve a Memoria.")
    return render_template("memory_list.html", entries=memory.search(db, query, tag_id),
                           query=query, selected_tag=tag_id, search_tags=catalog)


@pages.route("/memoria/nueva", methods=["GET", "POST"])
def new():
    form = request.form if request.method == "POST" else dict(
        key=uuid4().hex, title="", body="", links="", review_day="", revision="0")
    error = None
    if request.method == "POST":
        try:
            prepare_attachments(form)
            entry_id = memory.create(database(), form, current_app.config["CLOCK"]())
        except UnprocessableEntity as failure:
            error = failure.description
        else:
            return redirect(url_for(".detail", entry_id=entry_id), 303)
    return render_template("memory_form.html", form=form, entry=None, error=error), 422 if error else 200


@pages.get("/memoria/<entry_id>")
def detail(entry_id):
    return memory_detail(entry_id)


def memory_detail(entry_id, *, note_form=None, note_error=None):
    db = database()
    db.execute("BEGIN")
    entry = memory.get(db, entry_id)
    linked = db.execute("""SELECT t.* FROM tasks t JOIN memory_task_links l ON l.task_id=t.id
                           WHERE l.entry_id=? ORDER BY t.title, t.id""", (entry_id,)).fetchall()
    return render_template(
        "memory_detail.html", entry=entry, linked=linked,
        available_tasks=db.execute("""SELECT t.id, t.title, t.is_followup, t.finished_day FROM tasks t WHERE NOT EXISTS
            (SELECT 1 FROM memory_task_links l WHERE l.task_id=t.id AND l.entry_id=?)
            ORDER BY t.title, t.id""", (entry_id,)).fetchall(),
        notes=db.execute("SELECT * FROM memory_notes WHERE entry_id=? ORDER BY created_at DESC, id DESC",
                         (entry_id,)).fetchall(),
        review_history=db.execute("SELECT * FROM memory_reviews WHERE entry_id=? ORDER BY id DESC",
                                  (entry_id,)).fetchall(),
        note_key=uuid4().hex, note_form=note_form, note_error=note_error,
        today=current_app.config["CLOCK"]().date().isoformat())


@pages.route("/memoria/<entry_id>/editar", methods=["GET", "POST"])
def edit(entry_id):
    entry = memory.get(database(), entry_id)
    form = request.form if request.method == "POST" else dict(entry)
    error = None
    if request.method == "POST":
        try:
            memory.update(database(), entry_id, form, current_app.config["CLOCK"]())
        except UnprocessableEntity as failure:
            error = failure.description
        else:
            return redirect(url_for(".detail", entry_id=entry_id), 303)
    return render_template("memory_form.html", form=form, entry=entry, error=error), 422 if error else 200


@pages.post("/memoria/<entry_id>/notas")
def add_note(entry_id):
    try:
        prepare_attachments(request.form)
        memory.add_note(database(), entry_id, request.form, current_app.config["CLOCK"]())
    except UnprocessableEntity as failure:
        return memory_detail(entry_id, note_form=request.form, note_error=failure.description), 422
    except sqlite3.Error as failure:
        current_app.logger.error("Nota y adjuntos de Memoria: %s", failure.sqlite_errorname)
        g.storage_unavailable = True
        return memory_detail(entry_id, note_form=request.form,
                             note_error="No se guardó la nota. Puedes volver a intentarlo."), 503
    return redirect(url_for(".detail", entry_id=entry_id, _anchor="notas-memoria"), 303)


@pages.post("/memoria/etiquetas/<kind>/<entity_id>")
def attach_tag(kind, entity_id):
    if kind != "memory":
        abort(404)
    memory.set_tag(database(), entity_id, request.form)
    return redirect(url_for(".detail", entry_id=entity_id, _anchor=f"etiquetas-memory-{entity_id}"), 303)


@pages.post("/memoria/etiquetas/<kind>/<entity_id>/<tag_id>/quitar")
def detach_tag(kind, entity_id, tag_id):
    if kind != "memory":
        abort(404)
    memory.remove_tag(database(), entity_id, tag_id)
    return redirect(url_for(".detail", entry_id=entity_id, _anchor=f"etiquetas-memory-{entity_id}"), 303)


@pages.post("/memoria/<entry_id>/tareas")
def attach_task(entry_id):
    kind = request.form.get("kind")
    memory.link_tasks(database(), entry_id, request.form.getlist("task_id"),
                      current_app.config["CLOCK"]().date().isoformat(), kind=kind)
    anchor = "seguimientos-memoria" if kind == "followup" else "tareas-memoria"
    return redirect(url_for(".detail", entry_id=entry_id, _anchor=anchor), 303)


@pages.post("/memoria/tareas/<task_id>")
def attach_to_task(task_id):
    memory.link_task(database(), request.form.get("entry_id"), task_id,
                     current_app.config["CLOCK"]().date().isoformat())
    return redirect(url_for("web.detail", task_id=task_id, vista="memoria", _anchor="memoria"), 303)


@pages.post("/memoria/<entry_id>/tareas/<task_id>/desvincular")
def detach_task(entry_id, task_id):
    memory.unlink_task(database(), entry_id, task_id)
    if request.form.get("origin") == "task":
        return redirect(url_for("web.detail", task_id=task_id, vista="memoria", _anchor="memoria"), 303)
    anchor = "seguimientos-memoria" if request.form.get("kind") == "followup" else "tareas-memoria"
    return redirect(url_for(".detail", entry_id=entry_id, _anchor=anchor), 303)


@pages.post("/memoria/<entry_id>/revision/<action>")
def review(entry_id, action):
    memory.review(database(), entry_id, action, request.form, current_app.config["CLOCK"]())
    return redirect(url_for(".detail", entry_id=entry_id, _anchor="revisiones-memoria"), 303)


@pages.errorhandler(409)
@pages.errorhandler(422)
def invalid_change(error):
    return render_template("memory_error.html", message=error.description,
                           entry_id=(request.view_args or {}).get("entry_id")), error.code


@pages.errorhandler(sqlite3.Error)
def storage_error(error):
    current_app.logger.error("Acceso a Memoria: %s", error.sqlite_errorname)
    g.storage_unavailable = True
    if request.method == "POST" and request.endpoint in ("memory.new", "memory.edit"):
        entry = dict(id=request.view_args["entry_id"]) if request.endpoint == "memory.edit" else None
        return render_template("memory_form.html", form=request.form, entry=entry,
                               error="No se guardó la referencia. Puedes volver a intentarlo."), 503
    return render_template("storage_error.html"), 503
