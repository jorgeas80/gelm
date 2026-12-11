INSERT INTO settings (key, value) VALUES ('memory_enabled', '0');
CREATE TABLE memory_entries (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    body TEXT NOT NULL,
    links TEXT NOT NULL,
    review_day TEXT,
    revision INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX memory_entries_by_review ON memory_entries(review_day);
CREATE TABLE memory_notes (
    id TEXT PRIMARY KEY,
    entry_id TEXT NOT NULL REFERENCES memory_entries(id),
    text TEXT NOT NULL,
    created_at TEXT NOT NULL,
    created_day TEXT NOT NULL
);
CREATE INDEX memory_notes_by_entry ON memory_notes(entry_id);
CREATE TABLE memory_task_links (
    entry_id TEXT NOT NULL REFERENCES memory_entries(id),
    task_id TEXT NOT NULL REFERENCES tasks(id),
    created_day TEXT NOT NULL,
    PRIMARY KEY (entry_id, task_id)
);
CREATE INDEX memory_links_by_task ON memory_task_links(task_id);
CREATE TABLE memory_reviews (
    id INTEGER PRIMARY KEY,
    entry_id TEXT NOT NULL REFERENCES memory_entries(id),
    scheduled_day TEXT NOT NULL,
    reviewed_at TEXT NOT NULL,
    reviewed_day TEXT NOT NULL,
    next_day TEXT,
    action TEXT NOT NULL CHECK(action IN ('revisar', 'posponer')),
    note TEXT NOT NULL
);
CREATE INDEX memory_reviews_by_entry ON memory_reviews(entry_id);
