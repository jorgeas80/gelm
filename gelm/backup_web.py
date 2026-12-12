import sqlite3
from threading import Lock

from flask import (Blueprint, abort, current_app, flash, g, redirect, render_template, request,
                   send_file, session, url_for)

from . import backups
from .db import database

pages = Blueprint("backups", __name__)


def install(app):
    app.extensions["backups"] = dict(lock=Lock(), attempt=None, error=None)
    app.register_blueprint(pages)

    @app.before_request
    def automatic_copy():
        if request.endpoint == "static":
            return
        state = app.extensions["backups"]
        now = app.config["CLOCK"]()
        db = database()
        key = (now.date().isoformat(), backups.setting(db, "backup_directory"), g.database_revision)
        with state["lock"]:
            if state["attempt"] == key:
                return
            state["attempt"] = key
            try:
                backups.daily(db, app.config["DATABASE"], now)
            except (OSError, sqlite3.Error, backups.BackupError):
                app.logger.exception("No se pudo completar la copia automática de GELM")
                state["error"] = ("No se pudo completar la copia automática. Revisa la carpeta de destino "
                                  "y el espacio disponible. Tus datos siguen disponibles; puedes reintentar "
                                  "la copia desde Configuración.")
            else:
                state["error"] = None

    @app.context_processor
    def backup_context():
        return dict(backup_warning=app.extensions["backups"]["error"])


def view(*, error=None, status=200, destination=None):
    db = database()
    path = current_app.config["DATABASE"]
    try:
        entries = backups.catalog(db, path)
    except (OSError, sqlite3.Error):
        current_app.logger.exception("No se pudo consultar la carpeta de copias de GELM")
        entries = None
        error = error or "No se pudo consultar la carpeta de copias. Comprueba su disponibilidad y permisos."
        status = 503
    return render_template("backups.html", entries=entries, kinds=backups.KINDS, error=error,
                           destination=backups.setting(db, "backup_directory") if destination is None else destination,
                           folder=backups.directory(db, path)), status


@pages.get("/configuracion/copias")
def settings():
    return view()


@pages.post("/configuracion/copias/crear")
def create():
    try:
        backups.create(database(), current_app.config["DATABASE"], current_app.config["CLOCK"]())
    except (OSError, sqlite3.Error, backups.BackupError):
        current_app.logger.exception("No se pudo crear la copia manual de GELM")
        return view(error="No se creó la copia. Comprueba el destino, sus permisos y el espacio disponible.",
                    status=503)
    flash("Copia de seguridad creada.")
    return redirect(url_for(".settings"), 303)


@pages.post("/configuracion/copias/destino")
def configure():
    value = request.form.get("directory", "")
    try:
        backups.configure(database(), current_app.config["DATABASE"], value, current_app.config["CLOCK"]())
    except backups.BackupError as error:
        return view(error=str(error), status=422, destination=value)
    except (OSError, sqlite3.Error):
        current_app.logger.exception("No se pudo guardar el destino de las copias de GELM")
        return view(error="No se cambió la carpeta de destino ni se confirmó su copia de prueba.",
                    status=503, destination=value)
    current_app.extensions["backups"].update(attempt=None, error=None)
    flash("Carpeta de destino guardada y copia de prueba creada.")
    return redirect(url_for(".settings"), 303)


@pages.post("/configuracion/copias/reintentar")
def retry():
    current_app.extensions["backups"]["attempt"] = None
    return redirect(url_for(".settings"), 303)


@pages.get("/configuracion/copias/<name>/descargar")
def download(name):
    if not backups.NAME.fullmatch(name):
        abort(404)
    path = backups.directory(database(), current_app.config["DATABASE"]) / name
    if path.is_symlink() or not path.is_file():
        abort(404)
    try:
        response = send_file(path, as_attachment=True, download_name=name, mimetype="application/octet-stream")
    except OSError:
        current_app.logger.exception("No se pudo descargar la copia de GELM")
        return view(error="No se pudo descargar la copia. Comprueba sus permisos y vuelve a consultar la lista.",
                    status=503)
    response.cache_control.no_store = True
    return response


@pages.post("/configuracion/copias/restaurar")
def restore():
    upload = request.files.get("backup")
    if request.form.get("confirm") != "restore" or not upload or not upload.filename:
        return view(error="Elige una copia de GELM y confirma que quieres sustituir los datos actuales.", status=422)
    try:
        path = current_app.config["DATABASE"]
        with backups.prepared_restore(upload.stream, path) as (copied, metadata):
            safety = backups.restore(database(), path, copied, current_app.config["CLOCK"]())
    except backups.BackupError as error:
        return view(error=str(error), status=422)
    except (OSError, sqlite3.Error):
        current_app.logger.exception("No se pudo restaurar la copia de GELM")
        return view(error="No se restauró la copia. Los datos actuales se conservan; comprueba el espacio "
                          "disponible, los permisos y que no haya otra operación en curso.", status=503)
    session.clear()
    current_app.extensions["backups"].update(attempt=None, error=None)
    flash(f"Datos restaurados desde la copia de {metadata['created_at']}. "
          f"Los datos anteriores se guardaron en {safety}.")
    return redirect(url_for(".settings"), 303)


@pages.errorhandler(409)
def stale_form(error):
    return render_template("invalid_change.html", message=error.description), 409


@pages.errorhandler(sqlite3.Error)
def storage_error(error):
    current_app.logger.exception("No se pudo acceder al almacén de GELM", exc_info=error)
    g.storage_unavailable = True
    return render_template("storage_error.html"), 503
