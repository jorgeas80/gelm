import hashlib
import re
import unicodedata
from datetime import UTC, timedelta
from uuid import uuid4

from flask import current_app, session
from itsdangerous import BadSignature, URLSafeSerializer
from werkzeug.exceptions import Conflict, NotFound, UnprocessableEntity

from .db import write

MAX_FILE_BYTES = 20 * 1024 * 1024
KINDS = {
    "task": ("tasks", "id"), "goal": ("goals", "id"), "event": ("events", "id"),
    "person": ("people", "id"), "memory": ("memory_entries", "id"),
    "note": ("notes", "id"), "memory_note": ("memory_notes", "id"),
    "followup_note": ("task_workflow_history", "id"),
}
METADATA = "a.id,a.filename,a.size,a.sha256"


def _serializer():
    return URLSafeSerializer(current_app.secret_key, salt="gelm-attachment-draft")


def _owner():
    if "attachment_owner" not in session:
        session["attachment_owner"] = uuid4().hex
    return session["attachment_owner"]


def _decode(token):
    try:
        value = _serializer().loads(token)
        if (not isinstance(value, dict) or set(value) != {"id", "owner", "revision"}
                or not re.fullmatch(r"[0-9a-f]{32}", value["id"])
                or value["owner"] != _owner()
                or value["revision"] != session.get("database_revision", "")):
            raise ValueError
        return value["id"]
    except (BadSignature, ValueError, TypeError) as error:
        raise UnprocessableEntity("El borrador de adjuntos no es válido. Vuelve a abrir el formulario.") from error


def new_token():
    return _serializer().dumps(dict(id=uuid4().hex, owner=_owner(),
                                   revision=session.get("database_revision", "")))


def token_for(form):
    return form.get("attachment_token", "") or new_token()


def expired(db, token, now):
    row = db.execute("SELECT * FROM attachment_batches WHERE id=?", (_decode(token),)).fetchone()
    return bool(row and row["entity_id"] is None and (
        row["expired"] or row["created_at"] < (now.astimezone(UTC) - timedelta(days=1)).isoformat()))


def require_entity(db, kind, key):
    if kind not in KINDS:
        raise NotFound()
    if kind in ("memory", "memory_note"):
        from .memory import require_enabled

        require_enabled(db)
    table, field = KINDS[kind]
    row = db.execute(f"SELECT * FROM {table} WHERE {field}=?", (key,)).fetchone()
    if row is None or (kind == "followup_note" and not row["note"]):
        raise NotFound()
    return row


def _batch(db, token, now):
    key = _decode(token)
    db.execute("""INSERT INTO attachment_batches (id,owner,created_at) VALUES (?,?,?)
                  ON CONFLICT(id) DO NOTHING""", (key, _owner(), now.astimezone(UTC).isoformat()))
    row = db.execute("SELECT * FROM attachment_batches WHERE id=?", (key,)).fetchone()
    if row["owner"] != _owner():
        raise UnprocessableEntity("El borrador de adjuntos no pertenece a esta sesión.")
    if expired(db, token, now):
        raise UnprocessableEntity("Los adjuntos del borrador han caducado. Abre un formulario nuevo y selecciónalos otra vez.")
    return row


def stage(db, token, files, now, *, remove=()):
    files = [file for file in files if file.filename]
    if not files and not remove:
        return
    with write(db):
        cutoff = (now.astimezone(UTC) - timedelta(days=1)).isoformat()
        db.execute("""DELETE FROM attachments WHERE batch_id IN
                      (SELECT id FROM attachment_batches WHERE entity_id IS NULL AND created_at<?)""", (cutoff,))
        db.execute("UPDATE attachment_batches SET expired=1 WHERE entity_id IS NULL AND expired=0 AND created_at<?", (cutoff,))
        batch = _batch(db, token, now)
        if batch["entity_id"] is not None:
            raise Conflict("Ese formulario ya se guardó. Añade los archivos desde la ficha.")
        db.executemany("DELETE FROM attachments WHERE batch_id=? AND id=?",
                       [(batch["id"], attachment_id) for attachment_id in remove])
        for file in files:
            name = re.split(r"[/\\]", file.filename)[-1]
            name = "".join(char for char in name if not unicodedata.category(char).startswith("C")).strip()
            if not name or name in (".", "..") or len(name) > 200:
                raise UnprocessableEntity("El nombre de archivo no es válido (máximo 200 caracteres).")
            content = file.stream.read(MAX_FILE_BYTES + 1)
            if len(content) > MAX_FILE_BYTES:
                raise UnprocessableEntity(f"«{name}» supera los 20 MB. No se añadió ningún archivo de esta selección.")
            db.execute("INSERT INTO attachments VALUES (?,?,?,?,?,?)",
                       (uuid4().hex, batch["id"], name, len(content), hashlib.sha256(content).hexdigest(), content))


def discard(db, token, attachment_id):
    key = _decode(token)
    with write(db):
        db.execute("""DELETE FROM attachments WHERE id=? AND batch_id IN
                      (SELECT id FROM attachment_batches WHERE id=? AND owner=? AND entity_id IS NULL)""",
                   (attachment_id, key, _owner()))


def claim(db, kind, key, token, now):
    if not token:
        return
    require_entity(db, kind, key)
    batch = _batch(db, token, now)
    if batch["entity_id"] is not None and (batch["entity_type"], batch["entity_id"]) != (kind, str(key)):
        raise Conflict("Los adjuntos ya pertenecen a otro elemento.")
    db.execute("UPDATE attachment_batches SET entity_type=?,entity_id=? WHERE id=?",
               (kind, str(key), batch["id"]))


def pending(db, token):
    key = _decode(token)
    return db.execute(f"""SELECT {METADATA} FROM attachments a JOIN attachment_batches b ON b.id=a.batch_id
                         WHERE b.id=? AND b.owner=? ORDER BY a.rowid""", (key, _owner())).fetchall()


def for_entity(db, kind, key):
    require_entity(db, kind, key)
    return db.execute(f"""SELECT {METADATA} FROM attachments a JOIN attachment_batches b ON b.id=a.batch_id
                         WHERE b.entity_type=? AND b.entity_id=? ORDER BY a.rowid""", (kind, str(key))).fetchall()


def get(db, kind, key, attachment_id, *, content=False):
    require_entity(db, kind, key)
    row = db.execute(f"""SELECT {METADATA}{',a.content' if content else ''}
                        FROM attachments a JOIN attachment_batches b ON b.id=a.batch_id
                        WHERE b.entity_type=? AND b.entity_id=? AND a.id=?""",
                     (kind, str(key), attachment_id)).fetchone()
    if row is None:
        raise NotFound()
    return row


def archive(db, kind, key, snapshot):
    rows = db.execute(f"""SELECT {METADATA} FROM attachments a JOIN attachment_batches b ON b.id=a.batch_id
                         WHERE b.entity_type=? AND b.entity_id=?""", (kind, str(key))).fetchall()
    snapshot["attachments"].extend(dict(row) for row in rows)
    db.execute("DELETE FROM attachment_batches WHERE entity_type=? AND entity_id=?", (kind, str(key)))
