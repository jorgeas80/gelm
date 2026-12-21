import sqlite3
from datetime import date, timedelta
from uuid import uuid4

from werkzeug.exceptions import UnprocessableEntity

from flask import Blueprint, abort, current_app, g, redirect, render_template, request, url_for
from itsdangerous import BadSignature, URLSafeSerializer

from . import attachments, conversations, deletions, dependencies, followups, goals, memory, milestones, person_links, reminders, schedules, tags, tasks
from .attachment_web import prepare as prepare_attachments
from .db import database, write
from .focus import GROUPINGS, focus_rows, project_focus

pages = Blueprint("web", __name__)

DETAIL_SECTIONS = {
    "adjuntos": ("Adjuntos", "task_attachments.html"),
    "vinculos": ("Requisitos", "dependencies.html"),
    "personas": ("Personas", "task_people.html"),
    "eventos": ("Eventos", "task_event_links.html"),
    "memoria": ("Memoria", "memory_task_links.html"),
    "notas": ("Notas y recordatorios", "reminders.html"),
}


@pages.before_request
def suspend_milestones():
    if (request.path == "/hitos" or request.path.startswith("/hitos/")
            or (request.view_args or {}).get("kind") == "milestone"):
        abort(404)


@pages.get("/")
def focus():
    return focus_view(current_app.config["CLOCK"]().date(), preview=False)


@pages.get("/configuracion")
def settings():
    return render_template("settings.html")


@pages.route("/eliminar/<kind>/<key>", methods=["GET", "POST"])
def delete_entity(kind, key):
    db = database()
    if request.method != "POST":
        db.execute("BEGIN")
        row, label, title = deletions.describe(db, kind, key)
        warning = deletions.WARNINGS.get(kind, "")
        if kind in attachments.KINDS:
            warning += " Se eliminarán sus archivos adjuntos y los de las notas que se eliminen. Sus bytes solo se recuperan desde una copia anterior."
        return render_template("delete.html", label=label, title=title, warning=warning,
                               cancel=deletions.destination(db, kind, row))
    if request.form.get("confirm") != "yes":
        abort(400)
    with write(db):
        context = deletions.remove(db, kind, key, request.form.get("reason", ""), current_app.config["CLOCK"]())
    return redirect(url_for(".deletion_history", **context), 303)


@pages.get("/historial/eliminaciones")
def deletion_history():
    db = database()
    db.execute("BEGIN")
    return_link = deletions.return_link(db, request.args.get("volver"), request.args.get("origen"))
    rows = db.execute("""SELECT label,title,deleted_at,reason FROM deletions
                         WHERE ? OR kind NOT IN ('memory','memory_note') ORDER BY id DESC""",
                      (memory.enabled(db),)).fetchall()
    return render_template("deletions.html", deletions=rows, return_link=return_link)


@pages.get("/recordatorios")
def reminder_list():
    state, query = request.args.get("estado", "pendientes"), request.args.get("q", "").strip()
    return render_template("reminder_list.html", records=reminders.search_records(database(), state, query),
                           states=reminders.STATES, selected_state=state, query=query)


@pages.route("/recordatorios/nuevo", methods=["GET", "POST"])
def new_reminder():
    return reminder_form()


@pages.route("/recordatorios/<rid>/editar", methods=["GET", "POST"])
def edit_reminder(rid):
    return reminder_form(rid)


def reminder_form(rid=None):
    db = database()
    record = reminders.get_record(db, rid) if rid else None
    if record and reminders.record_state(record) != "pendientes":
        abort(409, "Solo se puede editar un recordatorio pendiente.")
    people = db.execute("SELECT id,reference FROM people ORDER BY reference_key").fetchall()
    candidates = db.execute("""SELECT id,title FROM tasks WHERE finished_day IS NULL AND is_followup=0
                               ORDER BY title,id""").fetchall()
    form = request.form if request.method == "POST" else (dict(record) if record else dict(
        key=uuid4().hex, text="", context="", day="", task_id="",
        context_task_id="", person_id=request.args.get("persona", "")))
    origin_person = request.values.get("origin_person", "")
    error, status = None, 200
    if request.method == "POST":
        try:
            if record:
                reminders.update_record(db, rid, form, current_app.config["CLOCK"]().date().isoformat())
            else:
                rid = reminders.create_record(db, form, today=current_app.config["CLOCK"]().date().isoformat())
        except UnprocessableEntity as failure:
            error, status = failure.description, 422
        except sqlite3.Error as failure:
            current_app.logger.error("Guardar recordatorio: %s", failure.sqlite_errorname)
            g.storage_unavailable = True
            error, status = "No se guardó el recordatorio. Puedes volver a intentarlo.", 503
        else:
            if record and origin_person == record["person_id"]:
                updated = reminders.get_record(db, rid)
                if updated["person_id"]:
                    return redirect(url_for(".person", person_id=updated["person_id"]), 303)
            return redirect(url_for(".reminder_detail", rid=rid), 303)
    return render_template("reminder_form.html", form=form, record=record, people=people,
                           origin_person=origin_person, candidates=candidates, error=error), status


@pages.get("/recordatorios/<rid>")
def reminder_detail(rid):
    db = database()
    db.execute("BEGIN")
    record = reminders.get_record(db, rid)
    return render_template("reminder_detail.html", record=record,
                           record_state=reminders.record_state(record), states=reminders.STATES,
                           history=db.execute("SELECT * FROM postponements WHERE reminder_id=? ORDER BY id DESC",
                                              (rid,)).fetchall())


@pages.post("/recordatorios/<rid>/<action>")
def act_reminder(rid, action):
    record = reminders.get_record(database(), rid)
    reminders.record_action(database(), rid, action, request.form, current_app.config["CLOCK"]())
    if record["person_id"] and request.form.get("origin_person") == record["person_id"]:
        return redirect(url_for(".person", person_id=record["person_id"]), 303)
    return redirect(url_for(".reminder_detail", rid=rid), 303)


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
    grouping = request.args.get("agrupar", "prioridad")
    if grouping not in GROUPINGS:
        grouping = "prioridad"
    db = database()
    db.execute("BEGIN")
    groups = project_focus(focus_rows(db, day), day, grouping)
    return render_template("focus.html", day=day, preview=preview, next_day=next_day,
                           groups={label: cards for label, cards in groups.items() if cards},
                           grouping=grouping, groupings=GROUPINGS, reviews=goals.due_reviews(db, day),
                           followup_reviews=followups.due_reviews(db, day),
                           due_reminders=reminders.due_records(db, day),
                           goal_states=goals.STATES[:-1], comparisons=goals.COMPARISONS)


def draft_view(draft, errors=None, status=200):
    return render_template("draft.html", draft=draft, errors=errors or {},
                           people_catalog=reference_people(),
                           priorities=tasks.PRIORITIES), status


def reference_people():
    return [] if g.get("storage_unavailable") else person_links.catalog(database())


def draft_errors(draft):
    errors = tasks.validate(draft)
    try:
        person_links.selected(database(), draft.get("people", []))
    except UnprocessableEntity as failure:
        errors["people"] = failure.description
    return errors


@pages.route("/tareas/nueva", methods=["GET", "POST"])
def new():
    draft = tasks.read_draft(request.form) if request.method == "POST" else tasks.empty_draft()
    return draft_view(draft)


@pages.post("/tareas/revisar")
def review():
    draft = tasks.read_draft(request.form)
    try:
        prepare_attachments(request.form)
    except UnprocessableEntity as failure:
        return draft_view(draft, {"save": failure.description}, 422)
    except sqlite3.Error as failure:
        current_app.logger.error("Adjuntos del borrador: %s", failure.sqlite_errorname)
        g.storage_unavailable = True
        return draft_view(draft, {"save": "No se prepararon los adjuntos. Puedes volver a intentarlo."}, 503)
    errors = draft_errors(draft)
    if errors:
        return draft_view(draft, errors, 422)
    return render_template("review.html", draft=draft,
                           selected_people=person_links.selected(database(), draft.get("people", [])))


@pages.post("/tareas")
def create():
    draft = tasks.read_draft(request.form)
    errors = draft_errors(draft)
    if errors:
        return draft_view(draft, errors, 422)
    try:
        prepare_attachments(request.form)
        task_id = tasks.create_task(database(), draft, current_app.config["CLOCK"]())
    except UnprocessableEntity as failure:
        return draft_view(draft, {"save": failure.description}, 422)
    except sqlite3.Error as exc:
        current_app.logger.error("Alta de tarea: %s", exc.sqlite_errorname)
        g.storage_unavailable = True
        return draft_view(draft, {"save": "No se guardó la tarea. Puedes volver a intentarlo."}, 503)
    return redirect(url_for(".detail", task_id=task_id), 303)


@pages.get("/tareas")
def listing():
    return task_listing(followup=False)


@pages.get("/seguimiento")
def followup_list():
    return task_listing(followup=True)


def task_listing(*, followup):
    db = database()
    query = request.args.get("q", "").strip()
    tag_id = request.args.get("etiqueta", "")
    catalog = tags.catalog(db)
    if tag_id and not any(tag["id"] == tag_id for tag in catalog):
        raise UnprocessableEntity("La etiqueta seleccionada ya no existe. Vuelve a Todas las tareas.")
    rows = tasks.search_tasks(db, query, tag_id, followup=followup)
    return render_template("tasks.html", rows=rows, query=query, selected_tag=tag_id,
                           search_tags=catalog, followup=followup)


@pages.route("/seguimiento/nuevo", methods=["GET", "POST"])
def new_followup():
    form = request.form if request.method == "POST" else dict(
        key=uuid4().hex, title="", description="", review_day="", state="En espera")
    error, status = None, 200
    if request.method == "POST":
        try:
            prepare_attachments(form)
            task_id = followups.create(database(), form, current_app.config["CLOCK"]())
        except UnprocessableEntity as failure:
            error, status = failure.description, 422
        except sqlite3.Error as failure:
            current_app.logger.error("Alta de seguimiento: %s", failure.sqlite_errorname)
            g.storage_unavailable = True
            error, status = "No se guardó el seguimiento. Puedes volver a intentarlo.", 503
        else:
            return redirect(url_for(".detail", task_id=task_id), 303)
    return render_template("followup_form.html", form=form, error=error, task=None,
                           people_catalog=reference_people(), selected_people=person_links.read_selection(form),
                           operation="new", states=tasks.WORK_STATES, priorities=tasks.PRIORITIES), status


@pages.route("/tareas/<task_id>/seguimiento", methods=["GET", "POST"])
def move_to_followup(task_id):
    return workflow_form(task_id, activate=False)


@pages.route("/tareas/<task_id>/activar", methods=["GET", "POST"])
def activate_task(task_id):
    return workflow_form(task_id, activate=True)


def workflow_form(task_id, *, activate):
    task = tasks.get_task(database(), task_id)
    if task["finished_day"] or bool(task["is_followup"]) != activate:
        abort(409, "Esta tarea ya no está disponible para ese cambio. Vuelve a abrirla.")
    form = request.form if request.method == "POST" else dict(
        revision=task["workflow_revision"], due="", priority="Media", review_day="")
    error, status = None, 200
    if request.method == "POST":
        try:
            operation = followups.activate if activate else followups.move
            operation(database(), task_id, form, current_app.config["CLOCK"]())
        except UnprocessableEntity as failure:
            error, status = failure.description, 422
        except sqlite3.Error as failure:
            current_app.logger.error("Cambio de modalidad de tarea: %s", failure.sqlite_errorname)
            g.storage_unavailable = True
            error, status = "No se guardó el cambio. Puedes volver a intentarlo.", 503
        else:
            return redirect(url_for(".detail", task_id=task_id), 303)
    return render_template("followup_form.html", form=form, error=error, task=task,
                           operation="activate" if activate else "move",
                           states=tasks.WORK_STATES, priorities=tasks.PRIORITIES), status


@pages.post("/tareas/<task_id>/seguimiento/fecha")
def schedule_followup(task_id):
    tasks.get_task(database(), task_id)
    abort(409, "Para cambiar la próxima revisión, utiliza Añadir nota en el seguimiento.")


@pages.post("/tareas/<task_id>/seguimiento/revision/<action>")
def review_followup(task_id, action):
    try:
        prepare_attachments(request.form)
        followups.review(database(), task_id, action, request.form, current_app.config["CLOCK"]())
    except UnprocessableEntity as failure:
        error, status = failure.description, 422
    except sqlite3.Error as failure:
        current_app.logger.error("Nota de seguimiento: %s", failure.sqlite_errorname)
        g.storage_unavailable = True
        error, status = "No se guardó la nota. Puedes volver a intentarlo.", 503
    else:
        return redirect(url_for(".detail", task_id=task_id, _anchor="revisiones"), 303)
    return task_detail(task_id, review_form=request.form, review_error=error), status


@pages.get("/tareas/<task_id>")
def detail(task_id):
    return task_detail(task_id)


def task_detail(task_id, *, item_form=None, item_error=None, content_form=None, content_error=None,
                review_form=None, review_error=None, note_form=None, note_error=None):
    db = database()
    db.execute("BEGIN")
    task = tasks.get_task(db, task_id)
    sections = {key: value for key, value in DETAIL_SECTIONS.items()
                if (key != "notas" or not task["is_followup"]) and (key != "memoria" or memory.enabled(db))}
    view = request.args.get("vista", "notas" if note_error else "detalle")
    if view not in ("detalle", "historial") and view not in sections:
        abort(404)
    descending = request.args.get("orden") == "desc"
    rows = sorted(tasks.task_items(db, task_id), key=lambda row: row["planned"], reverse=descending)
    chains = dependencies.chains(db, task_id)
    blocked_items = {}
    for edge in dependencies.active_edges(db, "item"):
        blocked_items.setdefault(edge["dependent"], []).append(edge["prerequisite_title"])
    return render_template("task.html", task=task, rows=rows, descending=descending, view=view, sections=sections,
                           linked_goal=db.execute("""SELECT o.id, o.title FROM goals o JOIN goal_tasks g
                                                     ON o.id=g.goal_id WHERE g.task_id=?""", (task_id,)).fetchone(),
                           links=dependencies.detail_links(db, task_id),
                           chains=chains, actionable=dependencies.actionable_items(
                               db, {task_id, *(edge["prerequisite"] for edge in chains)}),
                           blocked_items=blocked_items,
                           candidates=db.execute("SELECT id, title FROM tasks WHERE id<>? ORDER BY title, id",
                                                 (task_id,)).fetchall(),
                           commitments=db.execute("SELECT * FROM commitment_history WHERE task_id=? ORDER BY id DESC",
                                                  (task_id,)).fetchall(),
                           planning_history=db.execute("""
                               SELECT h.old_planned, h.new_planned, i.title, c.changed_at, c.changed_day
                               FROM item_planning_history h JOIN items i ON i.id=h.item_id
                               JOIN commitment_history c ON c.id=h.commitment_id
                               WHERE i.task_id=? ORDER BY c.id DESC, h.id
                           """, (task_id,)).fetchall(),
                           reminders=reminders.for_task(db, task_id), notes=reminders.notes_for_task(db, task_id),
                           delays=reminders.delays_for_task(db, task_id),
                           reminder_key=uuid4().hex, note_key=uuid4().hex,
                           item_form=item_form, item_error=item_error, item_key=uuid4().hex,
                           content_form=content_form, content_error=content_error,
                           review_form=review_form, review_error=review_error,
                           note_form=note_form, note_error=note_error,
                           content_history=db.execute(
                               "SELECT * FROM task_content_history WHERE task_id=? ORDER BY id DESC",
                               (task_id,)).fetchall(),
                           states=tasks.WORK_STATES, priorities=tasks.PRIORITIES,
                           item_history=db.execute("""
                               SELECT h.action, h.day, i.title
                               FROM item_completion_history h JOIN items i ON i.id=h.item_id
                               WHERE i.task_id=? ORDER BY h.id DESC
                           """, (task_id,)).fetchall(),
                           settings_history=db.execute(
                               "SELECT * FROM task_settings_changes WHERE task_id=? ORDER BY id DESC",
                               (task_id,)).fetchall(),
                           deletions=db.execute(
                               "SELECT label,title,deleted_at,reason FROM deletions WHERE task_id=? ORDER BY id DESC",
                               (task_id,)).fetchall(),
                           workflow_history=db.execute(
                               "SELECT * FROM task_workflow_history WHERE task_id=? ORDER BY id DESC",
                               (task_id,)).fetchall(),
                           completion_history=db.execute(
                               "SELECT * FROM task_completion_history WHERE task_id=? ORDER BY id DESC",
                               (task_id,)).fetchall(),
                           workflow_actions=followups.ACTIONS,
                           automatic_origin=schedules.for_task(db, task_id),
                           reference_people=person_links.for_task(db, task_id),
                           people_catalog=person_links.catalog(db),
                           linked_events=db.execute("""
                               SELECT e.* FROM events e JOIN event_tasks l ON l.event_id=e.id
                               WHERE l.task_id=? ORDER BY e.day, e.title, e.id
                           """, (task_id,)).fetchall(),
                           available_events=db.execute("""
                               SELECT e.* FROM events e WHERE NOT EXISTS
                               (SELECT 1 FROM event_tasks WHERE event_id=e.id AND task_id=?)
                               ORDER BY e.day, e.title, e.id
                           """, (task_id,)).fetchall(),
                           today=current_app.config["CLOCK"]().date().isoformat())


@pages.post("/tareas/<task_id>/personas")
def attach_task_people(task_id):
    people = person_links.read_selection(request.form)
    if not people:
        abort(422, "Selecciona al menos una persona de referencia.")
    db = database()
    with write(db):
        tasks.get_task(db, task_id)
        person_links.link_selection(db, task_id, people, current_app.config["CLOCK"]().date().isoformat())
    return redirect(url_for(".detail", task_id=task_id, vista="personas", _anchor="personas"), 303)


@pages.post("/tareas/<task_id>/personas/<person_id>/desvincular")
def detach_task_person(task_id, person_id):
    db = database()
    with write(db):
        tasks.get_task(db, task_id)
        conversations.get_person(db, person_id)
        db.execute("DELETE FROM task_people WHERE task_id=? AND person_id=?", (task_id, person_id))
    return redirect(url_for(".detail", task_id=task_id, vista="personas", _anchor="personas"), 303)


@pages.post("/tareas/<task_id>/vinculos/<kind>")
def add_dependency(task_id, kind):
    if kind not in ("task", "item"):
        abort(404)
    dependencies.register(database(), task_id, kind, request.form.get("prerequisite"),
                          request.form.get("dependent"), current_app.config["CLOCK"]().date().isoformat())
    return redirect(url_for(".detail", task_id=task_id, vista="vinculos" if kind == "task" else None,
                            _anchor="lista" if kind == "item" else "vinculos"), 303)


@pages.post("/tareas/<task_id>/vinculos/<kind>/<link_id>/retirar")
def withdraw_dependency(task_id, kind, link_id):
    if kind not in ("task", "item"):
        abort(404)
    dependencies.withdraw(database(), task_id, kind, link_id, request.form.get("reason", ""),
                          current_app.config["CLOCK"]().date().isoformat())
    return redirect(url_for(".detail", task_id=task_id, vista="vinculos" if kind == "task" else None,
                            _anchor="lista" if kind == "item" else "vinculos"), 303)


def commitment_serializer():
    return URLSafeSerializer(current_app.secret_key, salt="commitment-review")


def commitment_review_view(task, pending, plan, *, form=None, error=None, status=200):
    due = plan["due"]
    return render_template("commitment_review.html", task=task, due=due, pending=pending,
                           editable=due > plan["previous_due"] and bool(pending),
                           affected=[row for row in pending if row["planned"] > due and due != plan["previous_due"]],
                           plan=commitment_serializer().dumps(plan), form=form or {}, error=error), status


@pages.post("/tareas/<task_id>/compromiso/revisar")
def review_commitment(task_id):
    db = database()
    db.execute("BEGIN")
    due = request.form.get("due", "")
    task, pending = tasks.review_commitment(db, task_id, due, request.form.get("previous_due"),
                                           current_app.config["CLOCK"]())
    plan = dict(task_id=task_id, previous_due=task["due"], due=due,
                pending=[[row["id"], row["planned"]] for row in pending])
    return commitment_review_view(task, pending, plan)


@pages.post("/tareas/<task_id>/compromiso")
def renegotiate(task_id):
    if "plan" in request.form:
        try:
            plan = commitment_serializer().loads(request.form["plan"])
        except BadSignature:
            abort(422, "La revisión no es válida. Vuelve a abrir la tarea y revisar el compromiso.")
        if plan["task_id"] != task_id:
            abort(404)
        task, pending = tasks.review_commitment(database(), task_id, plan["due"], plan["previous_due"],
                                               current_app.config["CLOCK"]())
        try:
            dates = {key.removeprefix("planned_"): value for key, value in request.form.items()
                     if key.startswith("planned_")}
            if any(len(request.form.getlist("planned_" + item_id)) != 1 for item_id in dates):
                raise UnprocessableEntity("Envía una sola previsión por elemento.")
            tasks.renegotiate_due(database(), task_id, plan["due"], plan["previous_due"],
                                  current_app.config["CLOCK"](), expected_items=plan["pending"], item_dates=dates)
        except UnprocessableEntity as failure:
            return commitment_review_view(task, pending, plan, form=request.form,
                                          error=failure.description, status=422)
        except sqlite3.Error as failure:
            current_app.logger.error("Renegociar compromiso: %s", failure.sqlite_errorname)
            g.storage_unavailable = True
            return commitment_review_view(task, pending, plan, form=request.form,
                                          error="No se guardaron las fechas. Puedes volver a intentarlo.", status=503)
    else:
        if any(key.startswith("planned_") for key in request.form):
            abort(422, "Revisa primero el nuevo compromiso y las previsiones.")
        tasks.renegotiate_due(database(), task_id, request.form.get("due", ""),
                              request.form.get("previous_due"), current_app.config["CLOCK"]())
    return redirect(url_for(".detail", task_id=task_id), 303)


@pages.post("/tareas/<task_id>/contenido")
def update_content(task_id):
    try:
        tasks.update_content(database(), task_id, request.form.get("title", ""),
                             request.form.get("description", ""), request.form.get("previous_change"),
                             current_app.config["CLOCK"](), field=request.form.get("field"))
    except UnprocessableEntity as error:
        return task_detail(task_id, content_form=request.form, content_error=error.description), 422
    return redirect(url_for(".detail", task_id=task_id), 303)


@pages.post("/tareas/<task_id>/organizacion")
def update_settings(task_id):
    tasks.update_settings(database(), task_id, request.form.get("state"), request.form.get("priority"),
                          current_app.config["CLOCK"]().date().isoformat(), field=request.form.get("field"))
    return redirect(url_for(".detail", task_id=task_id), 303)


@pages.post("/tareas/<task_id>/elementos")
def add_item(task_id):
    today = current_app.config["CLOCK"]().date().isoformat()
    try:
        tasks.add_item(database(), task_id, request.form, today)
    except UnprocessableEntity as error:
        return task_detail(task_id, item_form=request.form, item_error=error.description), 422
    return redirect(url_for(".detail", task_id=task_id, _anchor="lista"), 303)


@pages.post("/tareas/<task_id>/recordatorios")
def schedule(task_id):
    reminders.schedule(database(), task_id, request.form)
    return redirect(url_for(".detail", task_id=task_id, vista="notas", _anchor="recordatorios"), 303)


@pages.post("/tareas/<task_id>/recordatorios/<rid>/atender")
def attend(task_id, rid):
    reminders.attend(database(), task_id, rid, request.form.get("note", ""), current_app.config["CLOCK"]())
    return redirect(url_for(".detail", task_id=task_id, vista="notas", _anchor="recordatorios"), 303)


@pages.post("/tareas/<task_id>/recordatorios/<rid>/posponer")
def postpone(task_id, rid):
    today = current_app.config["CLOCK"]().date().isoformat()
    reminders.postpone(database(), task_id, rid, request.form.get("day", ""), today)
    return redirect(url_for(".detail", task_id=task_id, vista="notas", _anchor="recordatorios"), 303)


@pages.post("/tareas/<task_id>/notas")
def note(task_id):
    try:
        key = reminders.form_key(request.form.get("key", ""))
        prepare_attachments(request.form)
        reminders.add_note(database(), task_id, key, request.form.get("text", ""), current_app.config["CLOCK"](),
                           attachment_token=request.form.get("attachment_token"))
    except UnprocessableEntity as failure:
        return task_detail(task_id, note_form=request.form, note_error=failure.description), 422
    except sqlite3.Error as failure:
        current_app.logger.error("Nota y adjuntos de tarea: %s", failure.sqlite_errorname)
        g.storage_unavailable = True
        return task_detail(task_id, note_form=request.form,
                           note_error="No se guardó la nota. Puedes volver a intentarlo."), 503
    return redirect(url_for(".detail", task_id=task_id, vista="notas", _anchor="notas"), 303)



@pages.post("/tareas/<task_id>/elementos/<item_id>/completar")
def complete(task_id, item_id):
    offer = tasks.complete_item(database(), task_id, item_id, current_app.config["CLOCK"]())
    location = url_for(".detail", task_id=task_id, cierre="1" if offer else None)
    return redirect(location, 303)


@pages.post("/tareas/<task_id>/elementos/<item_id>/desmarcar")
def reopen_item(task_id, item_id):
    tasks.reopen_item(database(), task_id, item_id, request.form.get("completed_at"),
                      current_app.config["CLOCK"]())
    return redirect(url_for(".detail", task_id=task_id, _anchor="lista"), 303)


@pages.post("/tareas/<task_id>/elementos/<item_id>/retirar")
def withdraw_item(task_id, item_id):
    tasks.withdraw_item(database(), task_id, item_id, request.form.get("reason", ""),
                        current_app.config["CLOCK"]())
    return redirect(url_for(".detail", task_id=task_id, _anchor="lista"), 303)


@pages.post("/tareas/<task_id>/finalizar")
def finish(task_id):
    pending = tasks.finish_task(database(), task_id, current_app.config["CLOCK"](),
                                expected_revision=request.form.get("revision"))
    if pending:
        return render_template("conflict.html", task_id=task_id, pending=pending), 409
    return redirect(url_for(".detail", task_id=task_id), 303)


@pages.route("/tareas/<task_id>/reabrir", methods=["GET", "POST"])
def reopen_task(task_id):
    task = tasks.get_task(database(), task_id)
    if not task["finished_day"]:
        abort(409, "El asunto ya está abierto. Vuelve a su ficha.")
    form = request.form if request.method == "POST" else dict(
        revision=task["workflow_revision"], due="", review_day="",
        state="En espera" if task["is_followup"] else "Pendiente")
    error, status = None, 200
    if request.method == "POST":
        try:
            tasks.reopen_task(database(), task_id, form, current_app.config["CLOCK"]())
        except UnprocessableEntity as failure:
            error, status = failure.description, 422
        except sqlite3.Error as failure:
            current_app.logger.error("Reapertura de tarea o seguimiento: %s", failure.sqlite_errorname)
            g.storage_unavailable = True
            error, status = "No se guardó la reapertura. Puedes volver a intentarlo.", 503
        else:
            return redirect(url_for(".detail", task_id=task_id), 303)
    return render_template("task_reopen.html", task=task, form=form, error=error,
                           states=tasks.WORK_STATES,
                           today=current_app.config["CLOCK"]().date().isoformat()), status


@pages.errorhandler(409)
@pages.errorhandler(422)
def invalid_change(error):
    return render_template("invalid_change.html", message=error.description,
                           task_id=request.view_args.get("task_id"), goal_id=request.view_args.get("goal_id"),
                           person_id=request.view_args.get("person_id") or (
                               request.view_args.get("key") if request.view_args.get("kind") == "person" else None),
                           rid=request.view_args.get("rid"),
                           milestone_id=request.view_args.get("milestone_id")), error.code


@pages.errorhandler(sqlite3.Error)
def storage_error(error):
    current_app.logger.error("Acceso a tareas: %s", error.sqlite_errorname)
    g.storage_unavailable = True
    return render_template("storage_error.html"), 503


@pages.get("/para-hablar")
@pages.get("/personas")
def people():
    if request.path == "/para-hablar":
        return redirect(url_for(".people"), 308)
    return people_view()


def people_view(form=None, error=None, status=200):
    return render_template("people.html", people=database().execute("""
        SELECT p.*, (SELECT COUNT(*) FROM reminder_status r WHERE r.person_id=p.id
           AND r.attended_day IS NULL AND r.discarded_day IS NULL AND r.target_finished IS NULL) AS pending
        FROM people p ORDER BY p.reference_key
    """).fetchall(), form=form or {}, error=error), status


@pages.post("/para-hablar")
@pages.post("/personas")
def add_person():
    try:
        prepare_attachments(request.form)
        person_id = conversations.add_person(database(), request.form.get("reference", ""),
                                             attachment_token=request.form.get("attachment_token"),
                                             now=current_app.config["CLOCK"]())
    except UnprocessableEntity as failure:
        return people_view(request.form, failure.description, 422)
    except sqlite3.Error as failure:
        current_app.logger.error("Alta de persona y adjuntos: %s", failure.sqlite_errorname)
        g.storage_unavailable = True
        return people_view(request.form, "No se guardó la persona. Puedes volver a intentarlo.", 503)
    return redirect(url_for(".person", person_id=person_id), 303)


@pages.get("/para-hablar/<person_id>")
@pages.get("/personas/<person_id>")
def person(person_id):
    if request.path.startswith("/para-hablar/"):
        conversations.get_person(database(), person_id)
        return redirect(url_for(".person", person_id=person_id), 308)
    db = database()
    db.execute("BEGIN")
    return person_view(person_id)


def person_view(person_id, form=None, error=None, status=200):
    db = database()
    records = reminders.for_person(db, person_id)
    pending = [row for row in records if reminders.record_state(row) == "pendientes"]
    history = sorted((row for row in records if reminders.record_state(row) != "pendientes"),
                     key=lambda row: (row["attended_day"] or row["discarded_day"] or row["target_finished"], row["id"]),
                     reverse=True)
    return render_template("person.html", person=conversations.get_person(db, person_id),
                           form=form if form is not None else dict(key=uuid4().hex, text="", day="", context_task_id=""),
                           error=error, pending=pending, history=history, record_state=reminders.record_state,
                           states=reminders.STATES,
                           candidates=db.execute("SELECT id,title FROM tasks ORDER BY title,id").fetchall()), status


@pages.post("/personas/<person_id>/recordatorios")
def add_person_reminder(person_id):
    conversations.get_person(database(), person_id)
    form = request.form.to_dict() | {"person_id": person_id, "task_id": ""}
    try:
        reminders.create_record(database(), form, today=current_app.config["CLOCK"]().date().isoformat())
    except UnprocessableEntity as failure:
        return person_view(person_id, form, failure.description, 422)
    except sqlite3.Error as failure:
        current_app.logger.error("Guardar tema de conversación: %s", failure.sqlite_errorname)
        g.storage_unavailable = True
        return person_view(person_id, form, "No se guardó el tema. Puedes volver a intentarlo.", 503)
    return redirect(url_for(".person", person_id=person_id), 303)


@pages.post("/para-hablar/<person_id>/asuntos")
def add_followup(person_id):
    conversations.get_person(database(), person_id)
    abort(409, "Los asuntos se gestionan ahora como recordatorios en Personas. Vuelve a abrir la persona antes de guardar.")


@pages.post("/para-hablar/<person_id>/asuntos/<followup_id>/resolver")
def resolve_followup(person_id, followup_id):
    conversations.get_person(database(), person_id)
    abort(409, "Para atender este tema, vuelve a abrir Personas y utiliza el recordatorio con su revisión actual.")


@pages.get("/etiquetas/topic/<topic_id>")
@pages.get("/eliminar/topic/<topic_id>")
def legacy_topic(topic_id):
    row = database().execute("SELECT id FROM reminders WHERE legacy_topic_id=?", (topic_id,)).fetchone()
    if row is None:
        abort(404)
    if request.path.startswith("/eliminar/"):
        return redirect(url_for(".delete_entity", kind="reminder", key=row["id"]), 308)
    return redirect(url_for(".reminder_detail", rid=row["id"]), 308)


@pages.get("/objetivos")
def goal_list():
    return goal_form_view(dict(key=uuid4().hex, title="", description="", state=goals.STATES[0], evaluation_day=""))


def goal_form_view(form, error=None, status=200):
    rows = [] if g.get("storage_unavailable") else database().execute("SELECT * FROM goals ORDER BY rowid DESC").fetchall()
    return render_template("goals.html", goals=rows,
                           states=goals.STATES, form=form, error=error), status


@pages.post("/objetivos")
def create_goal():
    try:
        prepare_attachments(request.form)
        key = reminders.form_key(request.form.get("key", ""))
        goals.add_goal(database(), key, request.form, now=current_app.config["CLOCK"]())
    except UnprocessableEntity as failure:
        return goal_form_view(request.form, failure.description, 422)
    except sqlite3.Error as failure:
        current_app.logger.error("Alta de objetivo: %s", failure.sqlite_errorname)
        g.storage_unavailable = True
        return goal_form_view(request.form, "No se guardó el objetivo. Puedes volver a intentarlo.", 503)
    return redirect(url_for(".goal_detail", goal_id=key), 303)


@pages.get("/objetivos/<goal_id>")
def goal_detail(goal_id):
    db = database()
    db.execute("BEGIN")
    goal = goals.goal(db, goal_id)
    today = current_app.config["CLOCK"]().date().isoformat()
    cutoff = goal["evaluation_day"] or today
    metrics = goals.metrics_for_goal(db, goal_id, cutoff)
    return render_template("goal.html", goal=goal, cutoff=cutoff, states=goals.STATES,
                           comparisons=goals.COMPARISONS, metrics=metrics, key=uuid4().hex, reviews=goals.review_history(db, goal_id),
                           measurement_keys={metric["id"]: uuid4().hex for metric in metrics},
                           linked=db.execute("""SELECT t.id, t.title FROM tasks t JOIN goal_tasks g
                                               ON t.id=g.task_id WHERE g.goal_id=? ORDER BY t.title""",
                                             (goal_id,)).fetchall(),
                           available=db.execute("""SELECT t.id, t.title FROM tasks t WHERE NOT EXISTS
                                                  (SELECT 1 FROM goal_tasks g WHERE g.task_id=t.id)
                                                  ORDER BY t.title""").fetchall())


@pages.post("/objetivos/<goal_id>/estado")
def update_goal(goal_id):
    goals.update_goal(database(), goal_id, request.form.get("state"), request.form.get("evaluation_day"))
    return redirect(url_for(".goal_detail", goal_id=goal_id), 303)


@pages.post("/objetivos/<goal_id>/tareas")
def attach_goal_task(goal_id):
    goals.link_task(database(), goal_id, request.form.get("task_id"))
    return redirect(url_for(".goal_detail", goal_id=goal_id, _anchor="tareas-vinculadas"), 303)


@pages.post("/objetivos/<goal_id>/tareas/<task_id>/desvincular")
def detach_goal_task(goal_id, task_id):
    goals.unlink_task(database(), goal_id, task_id)
    return redirect(url_for(".goal_detail", goal_id=goal_id, _anchor="tareas-vinculadas"), 303)


@pages.post("/objetivos/<goal_id>/metricas")
def create_metric(goal_id):
    key = reminders.form_key(request.form.get("key", ""))
    goals.add_metric(database(), goal_id, key, request.form)
    return redirect(url_for(".goal_detail", goal_id=goal_id, _anchor=key), 303)


@pages.post("/objetivos/<goal_id>/metricas/<metric_id>/mediciones")
def add_measurement(goal_id, metric_id):
    key = reminders.form_key(request.form.get("key", ""))
    today = current_app.config["CLOCK"]().date().isoformat()
    goals.measure(database(), goal_id, metric_id, key, request.form, today)
    return redirect(url_for(".goal_detail", goal_id=goal_id, _anchor=metric_id), 303)



@pages.post("/objetivos/<goal_id>/revision/<action>")
def review_goal(goal_id, action):
    if action not in ("posponer", "conseguir"):
        abort(404)
    goals.record_review(database(), goal_id, action, request.form,
                        current_app.config["CLOCK"]().date().isoformat())
    return redirect(url_for(".focus"), 303)


@pages.get("/eventos")
def event_list():
    return event_form_view(dict(key=uuid4().hex, title="", day="", description=""))


def event_form_view(form, error=None, status=200):
    rows = [] if g.get("storage_unavailable") else database().execute(
        "SELECT * FROM events ORDER BY day, title, id").fetchall()
    return render_template("events.html", events=rows, form=form, error=error), status


@pages.post("/eventos")
def create_event():
    try:
        prepare_attachments(request.form)
        key = reminders.form_key(request.form.get("key", ""))
        title = reminders.required_text(request.form.get("title", ""))
        day = request.form.get("day", "")
        if not tasks.valid_day(day):
            raise UnprocessableEntity("Introduce una fecha de evento válida.")
        db = database()
        with write(db):
            inserted = db.execute("""INSERT INTO events VALUES (?, ?, ?, ?)
                                     ON CONFLICT(id) DO NOTHING""",
                                  (key, title, request.form.get("description", "").strip(), day))
            tags.link_selection(db, "event", key, tags.read_selection(request.form),
                                existing=not inserted.rowcount)
            attachments.claim(db, "event", key, request.form.get("attachment_token"), current_app.config["CLOCK"]())
    except UnprocessableEntity as failure:
        return event_form_view(request.form, failure.description, 422)
    except sqlite3.Error as failure:
        current_app.logger.error("Alta de evento: %s", failure.sqlite_errorname)
        g.storage_unavailable = True
        return event_form_view(request.form, "No se guardó el evento. Puedes volver a intentarlo.", 503)
    return redirect(url_for(".event_detail", event_id=key), 303)


def get_event(db, event_id):
    event = db.execute("SELECT * FROM events WHERE id=?", (event_id,)).fetchone()
    if event is None:
        abort(404)
    return event


@pages.get("/eventos/<event_id>")
def event_detail(event_id):
    db = database()
    db.execute("BEGIN")
    event = get_event(db, event_id)
    linked = db.execute("""SELECT t.* FROM tasks t JOIN event_tasks e ON e.task_id=t.id
                           WHERE e.event_id=? ORDER BY t.due, t.title""", (event_id,)).fetchall()
    available = db.execute("""SELECT id, title, due, is_followup FROM tasks t WHERE finished_day IS NULL AND NOT EXISTS
                              (SELECT 1 FROM event_tasks WHERE event_id=? AND task_id=t.id)
                              ORDER BY due, title""", (event_id,)).fetchall()
    return render_template("event.html", event=event, linked=linked, available=available)


@pages.post("/eventos/<event_id>/tareas")
def attach_event_task(event_id):
    db = database()
    with write(db):
        link_event_tasks(db, [event_id], request.form.getlist("task_id"), request.form.get("kind"))
    return redirect(url_for(".event_detail", event_id=event_id), 303)


def link_event_tasks(db, event_ids, task_ids, kind):
    event_ids = list(dict.fromkeys(event_ids))
    task_ids = list(dict.fromkeys(task_ids))
    if kind not in (None, "task", "followup"):
        abort(422, "Selecciona un tipo de vínculo válido.")
    if not event_ids:
        abort(422, "Selecciona al menos un evento.")
    if not task_ids:
        abort(422, "Selecciona al menos una tarea o un seguimiento.")
    for event_id in event_ids:
        get_event(db, event_id)
    selected = [tasks.get_task(db, task_id) for task_id in task_ids]
    if kind is not None:
        if any(bool(task["is_followup"]) != (kind == "followup") for task in selected):
            abort(409, "La selección no corresponde a este apartado. Revisa las tareas y los seguimientos.")
        if any(task["finished_day"] for task in selected):
            abort(409, "Solo puedes vincular tareas o seguimientos abiertos. Revisa la selección.")
    day = current_app.config["CLOCK"]().date().isoformat()
    db.executemany("""INSERT INTO event_tasks VALUES (?, ?, ?)
                      ON CONFLICT(event_id, task_id) DO NOTHING""",
                   [(event_id, task["id"], day) for event_id in event_ids for task in selected])


@pages.post("/tareas/<task_id>/eventos")
def attach_task_events(task_id):
    db = database()
    with write(db):
        link_event_tasks(db, request.form.getlist("event_id"), [task_id], request.form.get("kind", ""))
    return redirect(url_for(".detail", task_id=task_id, vista="eventos", _anchor="eventos"), 303)


@pages.post("/tareas/<task_id>/eventos/<event_id>/desvincular")
def detach_task_event(task_id, event_id):
    db = database()
    with write(db):
        tasks.get_task(db, task_id)
        get_event(db, event_id)
        db.execute("DELETE FROM event_tasks WHERE event_id=? AND task_id=?", (event_id, task_id))
    return redirect(url_for(".detail", task_id=task_id, vista="eventos", _anchor="eventos"), 303)


@pages.post("/eventos/<event_id>/tareas/<task_id>/desvincular")
def detach_event_task(event_id, task_id):
    db = database()
    with write(db):
        get_event(db, event_id)
        db.execute("DELETE FROM event_tasks WHERE event_id=? AND task_id=?", (event_id, task_id))
    return redirect(url_for(".event_detail", event_id=event_id), 303)


@pages.get("/hitos")
def milestone_list():
    return render_template("milestones.html", milestones=database().execute(
        "SELECT * FROM milestones ORDER BY day, title, id"), key=uuid4().hex)


@pages.post("/hitos")
def create_milestone():
    key = reminders.form_key(request.form.get("key", ""))
    milestones.create(database(), key, request.form)
    return redirect(url_for(".milestone_detail", milestone_id=key), 303)


@pages.get("/hitos/<milestone_id>")
def milestone_detail(milestone_id):
    db = database()
    db.execute("BEGIN")
    milestone = milestones.get(db, milestone_id)
    linked = db.execute("""SELECT t.* FROM tasks t JOIN milestone_tasks m ON m.task_id=t.id
                           WHERE m.milestone_id=? ORDER BY t.due, t.title""", (milestone_id,)).fetchall()
    available = db.execute("""SELECT id, title, due FROM tasks t WHERE finished_day IS NULL AND NOT EXISTS
                              (SELECT 1 FROM milestone_tasks WHERE milestone_id=? AND task_id=t.id)
                              ORDER BY due, title""", (milestone_id,)).fetchall()
    prerequisites = db.execute("""SELECT m.* FROM milestones m WHERE m.id<>? AND NOT EXISTS
                                  (SELECT 1 FROM milestone_dependencies d
                                   WHERE d.milestone_id=? AND d.prerequisite_id=m.id)
                                  ORDER BY m.day, m.title""", (milestone_id, milestone_id)).fetchall()
    return render_template("milestone.html", milestone=milestone, linked=linked, available=available,
                           prerequisites=prerequisites, chain=milestones.chain(db, milestone_id))


@pages.post("/hitos/<milestone_id>/requisitos")
def attach_milestone_requirement(milestone_id):
    milestones.attach_prerequisite(database(), milestone_id, request.form.get("prerequisite_id"))
    return redirect(url_for(".milestone_detail", milestone_id=milestone_id), 303)


@pages.post("/hitos/<milestone_id>/requisitos/<prerequisite_id>/desvincular")
def detach_milestone_requirement(milestone_id, prerequisite_id):
    milestones.detach_prerequisite(database(), milestone_id, prerequisite_id)
    return redirect(url_for(".milestone_detail", milestone_id=milestone_id), 303)


@pages.post("/hitos/<milestone_id>/tareas")
def attach_milestone_task(milestone_id):
    milestones.attach_task(database(), milestone_id, request.form.get("task_id"),
                           current_app.config["CLOCK"]().date().isoformat())
    return redirect(url_for(".milestone_detail", milestone_id=milestone_id), 303)


@pages.post("/hitos/<milestone_id>/tareas/<task_id>/desvincular")
def detach_milestone_task(milestone_id, task_id):
    milestones.detach_task(database(), milestone_id, task_id)
    return redirect(url_for(".milestone_detail", milestone_id=milestone_id), 303)


@pages.app_context_processor
def tag_controls():
    def tag_catalog():
        if "tag_catalog" not in g:
            g.tag_catalog = [] if g.get("storage_unavailable") else tags.catalog(database())
        return g.tag_catalog

    return dict(tag_catalog=tag_catalog, tag_foreground=tags.foreground, tag_palette=tags.PALETTE,
                read_tag_selection=tags.read_selection,
                entity_tags=lambda kind, entity_id: tags.linked(database(), kind, entity_id))


@pages.get("/gestion/etiquetas")
def tag_management():
    return render_template("tags.html")


def tag_color():
    return "" if "without_color" in request.form else request.form.get("color", "")


@pages.post("/gestion/etiquetas")
def create_tag():
    db = database()
    with write(db):
        tags.get_or_create(db, request.form.get("name", ""), tag_color())
    return redirect(url_for(".tag_management"), 303)


@pages.post("/gestion/etiquetas/<tag_id>")
def update_tag(tag_id):
    tags.rename(database(), tag_id, request.form.get("name", ""), tag_color())
    return redirect(url_for(".tag_management"), 303)


@pages.post("/etiquetas/<kind>/<entity_id>")
def attach_tag(kind, entity_id):
    db = database()
    with write(db):
        endpoint, params = tags.destination(db, kind, entity_id)
        if "name" in request.form:
            tag_id = tags.get_or_create(db, request.form.get("name", ""), tag_color())
            db.execute("INSERT INTO tag_links VALUES (?, ?, ?) ON CONFLICT DO NOTHING",
                       (kind, entity_id, tag_id))
        else:
            tags.link_selection(db, kind, entity_id, tags.read_selection(request.form, required=True))
    return redirect(url_for(endpoint if "." in endpoint else "." + endpoint,
                            **params, vista="notas" if endpoint == "detail" and kind in ("note", "reminder") else None,
                            _anchor=f"etiquetas-{kind}-{entity_id}"), 303)


@pages.post("/etiquetas/<kind>/<entity_id>/<tag_id>/quitar")
def detach_tag(kind, entity_id, tag_id):
    db = database()
    with write(db):
        endpoint, params = tags.destination(db, kind, entity_id)
        db.execute("DELETE FROM tag_links WHERE entity_type=? AND entity_id=? AND tag_id=?",
                   (kind, entity_id, tag_id))
    return redirect(url_for(endpoint if "." in endpoint else "." + endpoint,
                            **params, vista="notas" if endpoint == "detail" and kind in ("note", "reminder") else None,
                            _anchor=f"etiquetas-{kind}-{entity_id}"), 303)
