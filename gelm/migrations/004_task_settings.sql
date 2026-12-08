ALTER TABLE tasks ADD COLUMN state TEXT NOT NULL DEFAULT 'Pendiente'
    CHECK(state IN ('Pendiente', 'En proceso', 'En espera'));
CREATE TABLE task_settings_changes (
    id INTEGER PRIMARY KEY,
    task_id TEXT NOT NULL REFERENCES tasks(id),
    day TEXT NOT NULL,
    old_state TEXT NOT NULL,
    new_state TEXT NOT NULL,
    old_priority TEXT NOT NULL,
    new_priority TEXT NOT NULL
);
CREATE INDEX task_settings_by_task ON task_settings_changes(task_id);
