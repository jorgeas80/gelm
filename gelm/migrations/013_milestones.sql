CREATE TABLE milestones (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    day TEXT NOT NULL
);
CREATE TABLE milestone_dependencies (
    milestone_id TEXT NOT NULL REFERENCES milestones(id),
    prerequisite_id TEXT NOT NULL REFERENCES milestones(id),
    PRIMARY KEY (milestone_id, prerequisite_id),
    CHECK (milestone_id <> prerequisite_id)
);
CREATE TABLE milestone_tasks (
    milestone_id TEXT NOT NULL REFERENCES milestones(id),
    task_id TEXT NOT NULL REFERENCES tasks(id),
    created_day TEXT NOT NULL,
    PRIMARY KEY (milestone_id, task_id)
);
