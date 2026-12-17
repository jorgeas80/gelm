CREATE TABLE task_people (
    task_id TEXT NOT NULL REFERENCES tasks(id),
    person_id TEXT NOT NULL REFERENCES people(id),
    created_day TEXT NOT NULL,
    PRIMARY KEY (task_id, person_id)
);
CREATE INDEX task_people_by_person ON task_people(person_id);
