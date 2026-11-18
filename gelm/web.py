from flask import Blueprint, render_template

pages = Blueprint("web", __name__)


@pages.get("/")
def focus():
    return render_template("focus.html")
