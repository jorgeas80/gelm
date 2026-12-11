DROP VIEW reminder_status;
CREATE TABLE tasks_new (
    id TEXT PRIMARY KEY,
    confirmation_key TEXT NOT NULL UNIQUE,
    fingerprint TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    priority TEXT CHECK(priority IN ('Urgente','Importante','Media','Baja')),
    due TEXT,
    created_at TEXT NOT NULL,
    created_day TEXT NOT NULL,
    finished_at TEXT,
    finished_day TEXT,
    state TEXT NOT NULL DEFAULT 'Pendiente' CHECK(state IN ('Pendiente','En proceso','En espera')),
    is_followup INTEGER NOT NULL DEFAULT 0 CHECK(is_followup IN (0,1)),
    review_day TEXT,
    workflow_revision INTEGER NOT NULL DEFAULT 0,
    CHECK((is_followup=1 AND due IS NULL AND priority IS NULL)
       OR (is_followup=0 AND due IS NOT NULL AND priority IS NOT NULL AND review_day IS NULL))
);
INSERT INTO tasks_new
    (id, confirmation_key, fingerprint, title, description, priority, due,
     created_at, created_day, finished_at, finished_day, state)
SELECT id, confirmation_key, fingerprint, title, description, priority, due,
       created_at, created_day, finished_at, finished_day, state FROM tasks;
DROP TABLE tasks;
ALTER TABLE tasks_new RENAME TO tasks;
CREATE INDEX tasks_by_review ON tasks(review_day) WHERE is_followup=1 AND finished_day IS NULL;
CREATE VIEW reminder_status AS
    SELECT r.*, i.title AS item_title,
           COALESCE(i.finished_day, i.withdrawn_day, t.finished_day) AS target_finished
    FROM reminders r JOIN tasks t ON t.id=r.task_id
    LEFT JOIN items i ON i.id=r.item_id;
CREATE TABLE task_settings_changes_new (
    id INTEGER PRIMARY KEY,
    task_id TEXT NOT NULL REFERENCES tasks(id),
    day TEXT NOT NULL,
    old_state TEXT NOT NULL,
    new_state TEXT NOT NULL,
    old_priority TEXT,
    new_priority TEXT
);
INSERT INTO task_settings_changes_new SELECT * FROM task_settings_changes;
DROP TABLE task_settings_changes;
ALTER TABLE task_settings_changes_new RENAME TO task_settings_changes;
CREATE INDEX task_settings_by_task ON task_settings_changes(task_id);
CREATE TABLE task_dependencies_new (
    id TEXT PRIMARY KEY,
    prerequisite TEXT NOT NULL REFERENCES tasks(id),
    dependent TEXT NOT NULL REFERENCES tasks(id),
    created_day TEXT NOT NULL,
    prerequisite_day TEXT,
    dependent_day TEXT,
    withdrawn_day TEXT,
    reason TEXT
);
INSERT INTO task_dependencies_new SELECT * FROM task_dependencies;
DROP TABLE task_dependencies;
ALTER TABLE task_dependencies_new RENAME TO task_dependencies;
CREATE UNIQUE INDEX task_dependencies_live ON task_dependencies(prerequisite, dependent) WHERE withdrawn_day IS NULL;
CREATE TABLE task_workflow_history (
    id INTEGER PRIMARY KEY,
    task_id TEXT NOT NULL REFERENCES tasks(id),
    action TEXT NOT NULL CHECK(action IN ('followup','activate','schedule','review','postpone')),
    old_due TEXT,
    new_due TEXT,
    old_priority TEXT,
    new_priority TEXT,
    old_review_day TEXT,
    new_review_day TEXT,
    note TEXT NOT NULL,
    changed_at TEXT NOT NULL,
    changed_day TEXT NOT NULL
);
CREATE INDEX task_workflow_by_task ON task_workflow_history(task_id, id);
