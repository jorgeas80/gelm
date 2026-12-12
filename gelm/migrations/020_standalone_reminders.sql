DROP VIEW reminder_status;
CREATE TABLE reminders_new (
    id TEXT PRIMARY KEY,
    task_id TEXT REFERENCES tasks(id),
    item_id TEXT,
    text TEXT NOT NULL,
    initial_day TEXT NOT NULL,
    day TEXT NOT NULL,
    attended_day TEXT,
    context TEXT NOT NULL DEFAULT '',
    person_id TEXT REFERENCES people(id),
    show_in_talk INTEGER NOT NULL DEFAULT 0 CHECK(show_in_talk IN (0,1)),
    discarded_day TEXT,
    resolution_note TEXT NOT NULL DEFAULT '',
    revision INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY(task_id, item_id) REFERENCES items(task_id, id),
    UNIQUE(task_id, id),
    CHECK(item_id IS NULL OR task_id IS NOT NULL),
    CHECK(show_in_talk=0 OR person_id IS NOT NULL),
    CHECK(attended_day IS NULL OR discarded_day IS NULL)
);
INSERT INTO reminders_new (id,task_id,item_id,text,initial_day,day,attended_day)
SELECT id,task_id,item_id,text,initial_day,day,attended_day FROM reminders;
DROP TABLE reminders;
ALTER TABLE reminders_new RENAME TO reminders;
CREATE INDEX reminders_by_day ON reminders(day) WHERE attended_day IS NULL AND discarded_day IS NULL;
CREATE INDEX reminders_by_person ON reminders(person_id) WHERE show_in_talk=1;
CREATE VIEW reminder_status AS
    SELECT r.*, i.title AS item_title, t.title AS task_title, p.reference AS person_reference,
           COALESCE(i.finished_day, i.withdrawn_day, t.finished_day) AS target_finished,
           COALESCE((SELECT n.text FROM notes n WHERE n.reminder_id=r.id), r.resolution_note) AS record_note
    FROM reminders r LEFT JOIN tasks t ON t.id=r.task_id
    LEFT JOIN items i ON i.id=r.item_id LEFT JOIN people p ON p.id=r.person_id;
