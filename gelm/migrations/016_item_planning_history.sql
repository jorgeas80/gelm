CREATE TABLE item_planning_history (
    id INTEGER PRIMARY KEY,
    item_id TEXT NOT NULL REFERENCES items(id),
    commitment_id INTEGER NOT NULL REFERENCES commitment_history(id),
    old_planned TEXT NOT NULL,
    new_planned TEXT NOT NULL
);
CREATE INDEX item_planning_history_by_item ON item_planning_history(item_id);
