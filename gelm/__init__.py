import secrets
from pathlib import Path

from flask import Flask, abort, g, request, session

from . import backups, runtime
from .attachment_web import pages as attachment_pages
from .backup_web import install as install_backups
from .clock import local_now
from .db import close_database, database, default_path, initialize
from .memory_web import pages as memory_pages
from .schedule_web import install as install_schedules
from .web import pages


def create_app(database_path=None, clock=local_now, *, focus_preview=None):
    path = Path(database_path) if database_path is not None else default_path()
    build = runtime.current()
    app = Flask(__name__)
    app.jinja_env.policies.update({"urlize.target": "_blank", "urlize.rel": "noopener noreferrer nofollow"})
    app.config.update(DATABASE=path, CLOCK=clock,
                      FOCUS_PREVIEW=build.development if focus_preview is None else focus_preview,
                      SECRET_KEY=initialize(path, clock=clock), APP_VERSION=build.version, RUNTIME_VERSION=build,
                      TRUSTED_HOSTS=["127.0.0.1", "localhost"], SESSION_COOKIE_SAMESITE="Strict")
    app.teardown_appcontext(close_database)
    app.register_blueprint(pages)
    app.register_blueprint(memory_pages)
    app.register_blueprint(attachment_pages)

    @app.before_request
    def protect_forms():
        if request.endpoint == "static":
            return
        g.database_revision = backups.setting(database(), "restore_revision")
        if request.method == "POST":
            if session.get("database_revision", "") != g.database_revision:
                abort(409, "Los datos se han restaurado. Vuelve a abrir la página antes de guardar.")
            expected = session.get("csrf")
            if not expected or not secrets.compare_digest(expected.encode(), request.form.get("csrf", "").encode()):
                abort(400, "Formulario caducado. Vuelve a abrir la página.")
        else:
            if "csrf" not in session or session.get("database_revision", "") != g.database_revision:
                session["csrf"] = secrets.token_urlsafe(32)
            session["database_revision"] = g.database_revision

    install_backups(app)
    install_schedules(app)

    @app.after_request
    def private_pages(response):
        if response.mimetype == "text/html":
            response.cache_control.no_store = True
        return response

    return app
