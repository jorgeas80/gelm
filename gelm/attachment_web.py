import io
import sqlite3

from flask import Blueprint, abort, current_app, g, jsonify, redirect, render_template, request, send_file, url_for
from werkzeug.exceptions import UnprocessableEntity

from . import attachments
from .db import database, write

pages = Blueprint("attachments", __name__)


def prepare(form):
    attachments.stage(database(), form.get("attachment_token", ""), request.files.getlist("files"),
                      current_app.config["CLOCK"](), remove=form.getlist("discard_attachment"))
    return form


def destination(db, kind, key):
    row = attachments.require_entity(db, kind, key)
    if kind == "task":
        return url_for("web.detail", task_id=key, vista="adjuntos")
    if kind in ("note", "followup_note"):
        return url_for("web.detail", task_id=row["task_id"],
                       vista="notas" if kind == "note" else None,
                       _anchor="notas" if kind == "note" else "revisiones")
    if kind in ("memory", "memory_note"):
        return url_for("memory.detail", entry_id=key if kind == "memory" else row["entry_id"],
                       _anchor="adjuntos" if kind == "memory" else "notas-memoria")
    endpoint, argument = {
        "goal": ("web.goal_detail", "goal_id"), "event": ("web.event_detail", "event_id"),
        "person": ("web.person", "person_id"),
    }[kind]
    return url_for(endpoint, **{argument: key}, _anchor="adjuntos")


@pages.app_context_processor
def controls():
    return dict(attachment_token=attachments.token_for,
                attachment_expired=lambda token: attachments.expired(database(), token, current_app.config["CLOCK"]())
                if not g.get("storage_unavailable") else False,
                pending_attachments=lambda token: attachments.pending(database(), token)
                if not g.get("storage_unavailable") else [],
                entity_attachments=lambda kind, key: attachments.for_entity(database(), kind, key))


@pages.post("/adjuntos/borradores")
def stage():
    token = request.form.get("attachment_token", "")
    prepare(request.form)
    return jsonify(files=[dict(row) for row in attachments.pending(database(), token)])


@pages.post("/adjuntos/borradores/<attachment_id>/quitar")
def discard(attachment_id):
    token = request.form.get("attachment_token", "")
    attachments.discard(database(), token, attachment_id)
    return jsonify(files=[dict(row) for row in attachments.pending(database(), token)])


@pages.route("/adjuntos/<kind>/<key>", methods=["GET", "POST"])
def detail(kind, key):
    db = database()
    row = attachments.require_entity(db, kind, key)
    form, error, status = request.form, None, 200
    if request.method == "POST":
        try:
            prepare(form)
            token = form.get("attachment_token", "")
            if not token or not attachments.pending(db, token):
                raise UnprocessableEntity("Selecciona al menos un archivo para adjuntar.")
            with write(db):
                attachments.claim(db, kind, key, token, current_app.config["CLOCK"]())
        except UnprocessableEntity as failure:
            error, status = failure.description, 422
        else:
            return redirect(destination(db, kind, key), 303)
    return render_template("attachment_detail.html", kind=kind, key=key, row=row, form=form,
                           back=destination(db, kind, key), error=error), status


@pages.get("/adjuntos/<kind>/<key>/<attachment_id>/descargar")
def download(kind, key, attachment_id):
    row = attachments.get(database(), kind, key, attachment_id, content=True)
    response = send_file(io.BytesIO(row["content"]), mimetype="application/octet-stream", as_attachment=True,
                         download_name=row["filename"], max_age=0)
    response.cache_control.no_store = True
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Content-Security-Policy"] = "sandbox; default-src 'none'"
    return response


@pages.post("/adjuntos/<kind>/<key>/<attachment_id>/eliminar")
def remove(kind, key, attachment_id):
    if request.form.get("confirm") != "yes":
        abort(400, "Confirma la eliminación del archivo.")
    db = database()
    with write(db):
        attachments.get(db, kind, key, attachment_id)
        db.execute("DELETE FROM attachments WHERE id=?", (attachment_id,))
    return redirect(destination(db, kind, key), 303)


@pages.errorhandler(409)
@pages.errorhandler(422)
def invalid_change(error):
    if request.endpoint in ("attachments.stage", "attachments.discard"):
        return jsonify(error=error.description), error.code
    return render_template("invalid_change.html", message=error.description), error.code


@pages.errorhandler(sqlite3.Error)
def storage_error(error):
    current_app.logger.error("Acceso a adjuntos: %s", error.sqlite_errorname)
    g.storage_unavailable = True
    if request.endpoint in ("attachments.stage", "attachments.discard"):
        return jsonify(error="No se guardaron los adjuntos. Puedes volver a intentarlo."), 503
    return render_template("storage_error.html"), 503
