CREATE TABLE deletions (
    id INTEGER PRIMARY KEY,
    kind TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    label TEXT NOT NULL,
    title TEXT NOT NULL,
    task_id TEXT,
    deleted_at TEXT NOT NULL,
    reason TEXT NOT NULL,
    snapshot TEXT NOT NULL
);
CREATE INDEX deletions_by_task ON deletions(task_id, id);
