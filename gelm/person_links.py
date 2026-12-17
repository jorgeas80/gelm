from werkzeug.datastructures import MultiDict
from werkzeug.exceptions import UnprocessableEntity


def read_selection(form):
    return sorted(set(MultiDict(form).getlist("person_id")))


def catalog(db):
    return db.execute("SELECT id, reference FROM people ORDER BY reference_key, id").fetchall()


def selected(db, person_ids):
    rows = []
    for person_id in dict.fromkeys(person_ids):
        person = db.execute("SELECT id, reference FROM people WHERE id=?", (person_id,)).fetchone()
        if person is None:
            raise UnprocessableEntity("Una persona seleccionada ya no existe. Revisa las personas de referencia.")
        rows.append(person)
    return sorted(rows, key=lambda row: (row["reference"].casefold(), row["id"]))


def link_selection(db, task_id, person_ids, day):
    if not person_ids:
        return
    people = selected(db, person_ids)
    db.executemany("""INSERT INTO task_people (task_id, person_id, created_day) VALUES (?, ?, ?)
                      ON CONFLICT(task_id, person_id) DO NOTHING""",
                   [(task_id, person["id"], day) for person in people])


def for_task(db, task_id):
    return db.execute("""SELECT p.id, p.reference FROM people p JOIN task_people l ON l.person_id=p.id
                         WHERE l.task_id=? ORDER BY p.reference_key, p.id""", (task_id,)).fetchall()


def for_person(db, person_id):
    return db.execute("""SELECT t.* FROM tasks t JOIN task_people l ON l.task_id=t.id
                         WHERE l.person_id=? ORDER BY t.title, t.id""", (person_id,)).fetchall()
