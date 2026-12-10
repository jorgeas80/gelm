CREATE TABLE task_content_history (
    id INTEGER PRIMARY KEY,
    task_id TEXT NOT NULL REFERENCES tasks(id),
    old_title TEXT NOT NULL,
    new_title TEXT NOT NULL,
    old_description TEXT NOT NULL,
    new_description TEXT NOT NULL,
    changed_at TEXT NOT NULL,
    changed_day TEXT NOT NULL
);
CREATE INDEX task_content_history_by_task ON task_content_history(task_id, id);
