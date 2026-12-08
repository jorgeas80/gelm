CREATE UNIQUE INDEX items_task_identity ON items(task_id, id);
CREATE TABLE reminders (
    id TEXT PRIMARY KEY,
    task_id TEXT NOT NULL REFERENCES tasks(id),
    item_id TEXT,
    text TEXT NOT NULL,
    initial_day TEXT NOT NULL,
    day TEXT NOT NULL,
    attended_day TEXT,
    FOREIGN KEY(task_id, item_id) REFERENCES items(task_id, id),
    UNIQUE(task_id, id)
);
CREATE INDEX reminders_by_day ON reminders(day) WHERE attended_day IS NULL;
CREATE TABLE postponements (
    id INTEGER PRIMARY KEY,
    reminder_id TEXT NOT NULL REFERENCES reminders(id),
    changed_day TEXT NOT NULL,
    old_day TEXT NOT NULL,
    new_day TEXT NOT NULL
);
CREATE INDEX postponements_by_reminder ON postponements(reminder_id);
CREATE TABLE notes (
    id TEXT PRIMARY KEY,
    task_id TEXT NOT NULL REFERENCES tasks(id),
    reminder_id TEXT UNIQUE,
    text TEXT NOT NULL,
    created_day TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY(task_id, reminder_id) REFERENCES reminders(task_id, id)
);
CREATE INDEX notes_by_task ON notes(task_id, created_at);
CREATE VIEW reminder_status AS
    SELECT r.*, i.title AS item_title,
           COALESCE(i.finished_day, t.finished_day) AS target_finished
    FROM reminders r JOIN tasks t ON t.id=r.task_id
    LEFT JOIN items i ON i.id=r.item_id;
