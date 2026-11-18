CREATE TABLE tasks (
    id TEXT PRIMARY KEY,
    confirmation_key TEXT NOT NULL UNIQUE,
    fingerprint TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    priority TEXT NOT NULL CHECK(priority IN ('Urgente','Importante','Media','Baja')),
    due TEXT NOT NULL,
    created_at TEXT NOT NULL,
    created_day TEXT NOT NULL,
    finished_at TEXT,
    finished_day TEXT
);
CREATE TABLE items (
    id TEXT PRIMARY KEY,
    task_id TEXT NOT NULL REFERENCES tasks(id),
    position INTEGER NOT NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    planned TEXT NOT NULL,
    added_day TEXT NOT NULL,
    finished_at TEXT,
    finished_day TEXT,
    UNIQUE(task_id, position)
);
