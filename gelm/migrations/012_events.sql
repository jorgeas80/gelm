CREATE TABLE events (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    day TEXT NOT NULL
);
CREATE TABLE event_tasks (
    event_id TEXT NOT NULL REFERENCES events(id),
    task_id TEXT NOT NULL REFERENCES tasks(id),
    created_day TEXT NOT NULL,
    PRIMARY KEY (event_id, task_id)
);
