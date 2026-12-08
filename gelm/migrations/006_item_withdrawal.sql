ALTER TABLE items ADD COLUMN withdrawn_at TEXT;
ALTER TABLE items ADD COLUMN withdrawn_day TEXT;
ALTER TABLE items ADD COLUMN withdrawal_reason TEXT;
DROP VIEW reminder_status;
CREATE VIEW reminder_status AS
    SELECT r.*, i.title AS item_title,
           COALESCE(i.finished_day, i.withdrawn_day, t.finished_day) AS target_finished
    FROM reminders r JOIN tasks t ON t.id=r.task_id
    LEFT JOIN items i ON i.id=r.item_id;
