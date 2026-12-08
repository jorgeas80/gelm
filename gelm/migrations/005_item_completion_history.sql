CREATE TABLE item_completion_history (
    id INTEGER PRIMARY KEY,
    item_id TEXT NOT NULL REFERENCES items(id),
    action TEXT NOT NULL CHECK(action IN ('completed','reopened')),
    at TEXT NOT NULL,
    day TEXT NOT NULL
);
CREATE INDEX item_completion_history_by_item ON item_completion_history(item_id);
INSERT INTO item_completion_history (item_id, action, at, day)
    SELECT id, 'completed', finished_at, finished_day FROM items WHERE finished_day IS NOT NULL;
