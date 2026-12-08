CREATE TABLE people (
    id TEXT PRIMARY KEY,
    reference TEXT NOT NULL,
    reference_key TEXT NOT NULL UNIQUE
);
CREATE TABLE person_followups (
    id TEXT PRIMARY KEY,
    person_id TEXT NOT NULL REFERENCES people(id),
    task_id TEXT REFERENCES tasks(id),
    text TEXT NOT NULL,
    created_day TEXT NOT NULL,
    resolved_day TEXT
);
CREATE INDEX person_followups_by_person ON person_followups(person_id);
