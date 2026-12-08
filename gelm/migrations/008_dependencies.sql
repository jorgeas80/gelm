CREATE TABLE task_dependencies (
    id TEXT PRIMARY KEY,
    prerequisite TEXT NOT NULL REFERENCES tasks(id),
    dependent TEXT NOT NULL REFERENCES tasks(id),
    created_day TEXT NOT NULL,
    prerequisite_day TEXT NOT NULL,
    dependent_day TEXT NOT NULL,
    withdrawn_day TEXT,
    reason TEXT
);
CREATE UNIQUE INDEX task_dependencies_live ON task_dependencies(prerequisite, dependent) WHERE withdrawn_day IS NULL;
CREATE TABLE item_dependencies (
    id TEXT PRIMARY KEY,
    prerequisite TEXT NOT NULL REFERENCES items(id),
    dependent TEXT NOT NULL REFERENCES items(id),
    created_day TEXT NOT NULL,
    prerequisite_day TEXT NOT NULL,
    dependent_day TEXT NOT NULL,
    withdrawn_day TEXT,
    reason TEXT
);
CREATE UNIQUE INDEX item_dependencies_live ON item_dependencies(prerequisite, dependent) WHERE withdrawn_day IS NULL;
