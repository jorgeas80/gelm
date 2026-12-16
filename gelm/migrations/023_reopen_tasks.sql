CREATE TABLE task_completion_history (
    id INTEGER PRIMARY KEY,
    task_id TEXT NOT NULL REFERENCES tasks(id),
    action TEXT NOT NULL CHECK(action IN ('completed','reopened')),
    at TEXT,
    day TEXT NOT NULL,
    is_followup INTEGER NOT NULL CHECK(is_followup IN (0,1)),
    state TEXT NOT NULL,
    due TEXT,
    priority TEXT,
    review_day TEXT
);
CREATE INDEX task_completion_by_task ON task_completion_history(task_id, id);
INSERT INTO task_completion_history
    (task_id, action, at, day, is_followup, state, due, priority, review_day)
SELECT id, 'completed', finished_at, finished_day, is_followup, state, due, priority, review_day
FROM tasks WHERE finished_day IS NOT NULL;

ALTER TABLE reminders ADD COLUMN inactive_day TEXT;
DROP VIEW reminder_status;
CREATE VIEW reminder_status AS
    SELECT r.*, i.title AS item_title, t.title AS task_title, p.reference AS person_reference,
           COALESCE(r.inactive_day, i.finished_day, i.withdrawn_day, t.finished_day) AS target_finished,
           COALESCE((SELECT n.text FROM notes n WHERE n.reminder_id=r.id), r.resolution_note) AS record_note
    FROM reminders r LEFT JOIN tasks t ON t.id=r.task_id
    LEFT JOIN items i ON i.id=r.item_id LEFT JOIN people p ON p.id=r.person_id;
