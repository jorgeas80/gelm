DROP VIEW reminder_status;
CREATE TABLE reminders_new (
    id TEXT PRIMARY KEY,
    task_id TEXT REFERENCES tasks(id),
    item_id TEXT,
    text TEXT NOT NULL,
    initial_day TEXT,
    day TEXT,
    attended_day TEXT,
    context TEXT NOT NULL DEFAULT '',
    person_id TEXT REFERENCES people(id),
    discarded_day TEXT,
    resolution_note TEXT NOT NULL DEFAULT '',
    revision INTEGER NOT NULL DEFAULT 0,
    inactive_day TEXT,
    context_task_id TEXT REFERENCES tasks(id),
    created_day TEXT,
    legacy_topic_id TEXT UNIQUE,
    FOREIGN KEY(task_id, item_id) REFERENCES items(task_id, id),
    UNIQUE(task_id, id),
    CHECK(item_id IS NULL OR task_id IS NOT NULL),
    CHECK(task_id IS NULL OR (context_task_id IS NULL AND day IS NOT NULL)),
    CHECK(day IS NOT NULL OR person_id IS NOT NULL OR attended_day IS NOT NULL OR discarded_day IS NOT NULL),
    CHECK(attended_day IS NULL OR discarded_day IS NULL)
);
INSERT INTO reminders_new
    (id,task_id,item_id,text,initial_day,day,attended_day,context,person_id,discarded_day,resolution_note,revision,inactive_day)
SELECT id,task_id,item_id,text,initial_day,day,attended_day,context,person_id,discarded_day,resolution_note,revision,inactive_day
FROM reminders;
INSERT INTO reminders_new (id,text,person_id,context_task_id,created_day,attended_day,legacy_topic_id)
SELECT lower(hex(randomblob(16))),text,person_id,task_id,created_day,resolved_day,id FROM person_followups;
UPDATE tag_links SET entity_type='reminder', entity_id=(
    SELECT id FROM reminders_new WHERE legacy_topic_id=tag_links.entity_id
) WHERE entity_type='topic';
DROP TABLE reminders;
ALTER TABLE reminders_new RENAME TO reminders;
CREATE INDEX reminders_by_day ON reminders(day) WHERE attended_day IS NULL AND discarded_day IS NULL;
CREATE INDEX reminders_by_person ON reminders(person_id);
CREATE INDEX reminders_by_context_task ON reminders(context_task_id);
CREATE TABLE postponements_new (
    id INTEGER PRIMARY KEY,
    reminder_id TEXT NOT NULL REFERENCES reminders(id),
    changed_day TEXT NOT NULL,
    old_day TEXT,
    new_day TEXT
);
INSERT INTO postponements_new SELECT * FROM postponements;
DROP TABLE postponements;
ALTER TABLE postponements_new RENAME TO postponements;
CREATE INDEX postponements_by_reminder ON postponements(reminder_id);
DROP TABLE person_followups;
CREATE VIEW reminder_status AS
    SELECT r.*, i.title AS item_title, t.title AS task_title, p.reference AS person_reference,
           c.title AS context_task_title,
           COALESCE(r.inactive_day, i.finished_day, i.withdrawn_day, t.finished_day) AS target_finished,
           COALESCE((SELECT n.text FROM notes n WHERE n.reminder_id=r.id), r.resolution_note) AS record_note
    FROM reminders r LEFT JOIN tasks t ON t.id=r.task_id
    LEFT JOIN items i ON i.id=r.item_id LEFT JOIN people p ON p.id=r.person_id
    LEFT JOIN tasks c ON c.id=r.context_task_id;
