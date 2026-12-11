import secrets
from importlib.resources import files
from pathlib import Path

from flask import Flask, abort, request, session

from .clock import local_now
from .db import close_database, default_path, initialize
from .memory_web import pages as memory_pages
from .web import pages


def create_app(database_path=None, clock=local_now, *, focus_preview=False):
    path = Path(database_path) if database_path is not None else default_path()
    app = Flask(__name__)
    app.jinja_env.policies.update({"urlize.target": "_blank", "urlize.rel": "noopener noreferrer nofollow"})
    app.config.update(DATABASE=path, CLOCK=clock, FOCUS_PREVIEW=focus_preview, SECRET_KEY=initialize(path),
                      APP_VERSION=files("gelm").joinpath("version.txt").read_text(encoding="ascii").strip(),
                      TRUSTED_HOSTS=["127.0.0.1", "localhost"], SESSION_COOKIE_SAMESITE="Strict")
    app.teardown_appcontext(close_database)
    app.register_blueprint(pages)
    app.register_blueprint(memory_pages)

    @app.before_request
    def protect_forms():
        if request.method == "POST":
            expected = session.get("csrf")
            if not expected or not secrets.compare_digest(expected.encode(), request.form.get("csrf", "").encode()):
                abort(400, "Formulario caducado. Vuelve a abrir la página.")
        elif "csrf" not in session:
            session["csrf"] = secrets.token_urlsafe(32)

    @app.after_request
    def private_pages(response):
        if response.mimetype == "text/html":
            response.cache_control.no_store = True
        return response

    return app
