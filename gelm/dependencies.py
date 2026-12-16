from collections import defaultdict
from uuid import uuid4

from werkzeug.exceptions import Conflict, NotFound, UnprocessableEntity

from .db import write


def reachable(edges, start):
    visited = set()
    queue = [start]
    while queue:
        node = queue.pop()
        if node not in visited:
            visited.add(node)
            queue.extend(edges.get(node, ()))
    return visited


def active_edges(db, kind):
    if kind == "task":
        query = """SELECT d.*, p.title AS prerequisite_title, q.title AS dependent_title
                   FROM task_dependencies d JOIN tasks p ON p.id=d.prerequisite
                   JOIN tasks q ON q.id=d.dependent
                   WHERE d.withdrawn_day IS NULL AND p.finished_day IS NULL AND q.finished_day IS NULL"""
    else:
        query = """SELECT d.*, p.title AS prerequisite_title, q.title AS dependent_title
                   FROM item_dependencies d JOIN items p ON p.id=d.prerequisite
                   JOIN items q ON q.id=d.dependent
                   WHERE d.withdrawn_day IS NULL AND p.finished_day IS NULL
                     AND p.withdrawn_day IS NULL AND q.withdrawn_day IS NULL AND q.finished_day IS NULL"""
    return db.execute(query).fetchall()


def register(db, task_id, kind, prerequisite, dependent, day):
    if kind == "task":
        table, entity, date_field = "task_dependencies", "tasks", "due"
        dependent = task_id
    else:
        table, entity, date_field = "item_dependencies", "items", "planned"
    with write(db):
        owner = db.execute("SELECT finished_day FROM tasks WHERE id=?", (task_id,)).fetchone()
        if owner is None:
            raise NotFound()
        if owner["finished_day"]:
            raise Conflict("La tarea ya está finalizada.")
        before = db.execute(f"SELECT * FROM {entity} WHERE id=?", (prerequisite,)).fetchone()
        after = db.execute(f"SELECT * FROM {entity} WHERE id=?", (dependent,)).fetchone()
        if before is None or after is None:
            raise NotFound()
        if kind == "item" and any(row["task_id"] != task_id or row["withdrawn_day"] for row in (before, after)):
            raise UnprocessableEntity("Selecciona dos elementos vigentes de esta lista.")
        if after["finished_day"] and not before["finished_day"]:
            raise Conflict("Desmarca el elemento dependiente antes de registrar este bloqueo.")
        graph = defaultdict(list)
        for edge in db.execute(f"SELECT * FROM {table} WHERE withdrawn_day IS NULL"):
            if (edge["prerequisite"], edge["dependent"]) == (prerequisite, dependent):
                return
            graph[edge["prerequisite"]].append(edge["dependent"])
        if prerequisite in reachable(graph, dependent):
            raise Conflict("El vínculo crearía un ciclo.")
        insert(db, table, prerequisite, dependent, day, before[date_field], after[date_field])


def insert(db, table, prerequisite, dependent, day, prerequisite_day, dependent_day):
    db.execute(f"""INSERT INTO {table}
                (id, prerequisite, dependent, created_day, prerequisite_day, dependent_day)
                VALUES (?, ?, ?, ?, ?, ?)""",
               (uuid4().hex, prerequisite, dependent, day, prerequisite_day, dependent_day))


def withdraw(db, task_id, kind, link_id, reason, day):
    if not reason.strip():
        raise UnprocessableEntity("Indica por qué retiras el vínculo.")
    table = "task_dependencies" if kind == "task" else "item_dependencies"
    with write(db):
        link = db.execute(f"SELECT * FROM {table} WHERE id=?", (link_id,)).fetchone()
        if link is None:
            raise NotFound()
        endpoints = (link["prerequisite"], link["dependent"])
        if kind == "item":
            owner = db.execute("SELECT task_id FROM items WHERE id=?", (link["dependent"],)).fetchone()
            endpoints = (owner["task_id"],)
        if task_id not in endpoints:
            raise NotFound()
        db.execute(f"UPDATE {table} SET withdrawn_day=?, reason=? WHERE id=? AND withdrawn_day IS NULL",
                   (day, reason.strip(), link_id))


def requirements(db, kind, dependent):
    return [edge["prerequisite_title"] for edge in active_edges(db, kind) if edge["dependent"] == dependent]


def completed_dependents(db, item_id):
    return db.execute("""SELECT i.title FROM item_dependencies d JOIN items i ON i.id=d.dependent
                         WHERE d.prerequisite=? AND d.withdrawn_day IS NULL
                           AND i.finished_day IS NOT NULL AND i.withdrawn_day IS NULL""", (item_id,)).fetchall()


def completed_task_dependents(db, task_id):
    return db.execute("""SELECT t.id, t.title FROM task_dependencies d JOIN tasks t ON t.id=d.dependent
                         WHERE d.prerequisite=? AND d.withdrawn_day IS NULL
                           AND t.finished_day IS NOT NULL ORDER BY t.title, t.id""", (task_id,)).fetchall()


def detail_links(db, task_id):
    return db.execute("""
        SELECT 'task' AS kind, d.*, p.title AS prerequisite_title, q.title AS dependent_title
        FROM task_dependencies d JOIN tasks p ON p.id=d.prerequisite JOIN tasks q ON q.id=d.dependent
        WHERE ? IN (d.prerequisite,d.dependent)
        UNION ALL
        SELECT 'item', d.*, p.title, q.title
        FROM item_dependencies d JOIN items p ON p.id=d.prerequisite JOIN items q ON q.id=d.dependent
        WHERE q.task_id=? ORDER BY created_day, id
    """, (task_id, task_id)).fetchall()


def actionable_items(db, task_ids):
    edges = active_edges(db, "item")
    blocked = {edge["dependent"] for edge in edges}
    sources = {edge["prerequisite"] for edge in edges}
    result = defaultdict(list)
    for task_id in task_ids:
        for item in db.execute("SELECT id, title FROM items WHERE task_id=? ORDER BY planned, position",
                               (task_id,)):
            if item["id"] in sources and item["id"] not in blocked:
                result[task_id].append(item["title"])
    return result


def chains(db, task_id):
    edges = active_edges(db, "task")
    upstream = defaultdict(list)
    for edge in edges:
        upstream[edge["dependent"]].append(edge["prerequisite"])
    nodes = reachable(upstream, task_id)
    return [edge for edge in edges if edge["dependent"] in nodes]
