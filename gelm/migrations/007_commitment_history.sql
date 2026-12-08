CREATE TABLE commitment_history (
    id INTEGER PRIMARY KEY,
    task_id TEXT NOT NULL REFERENCES tasks(id),
    old_due TEXT NOT NULL,
    new_due TEXT NOT NULL,
    changed_at TEXT NOT NULL,
    changed_day TEXT NOT NULL
);
CREATE INDEX commitment_history_by_task ON commitment_history(task_id);
