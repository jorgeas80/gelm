CREATE TABLE goals (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    state TEXT NOT NULL CHECK(state IN ('En buen camino','En riesgo','Fuera de trayectoria','Conseguido')),
    evaluation_day TEXT
);
CREATE TABLE goal_tasks (
    task_id TEXT PRIMARY KEY REFERENCES tasks(id),
    goal_id TEXT NOT NULL REFERENCES goals(id)
);
CREATE INDEX goal_tasks_by_goal ON goal_tasks(goal_id);
CREATE TABLE metrics (
    id TEXT PRIMARY KEY,
    goal_id TEXT NOT NULL REFERENCES goals(id),
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    kind TEXT NOT NULL CHECK(kind IN ('number','boolean')),
    unit TEXT NOT NULL,
    comparison TEXT,
    target TEXT,
    CHECK((comparison IS NULL) = (target IS NULL))
);
CREATE INDEX metrics_by_goal ON metrics(goal_id);
CREATE TABLE measurements (
    id TEXT PRIMARY KEY,
    metric_id TEXT NOT NULL REFERENCES metrics(id),
    value TEXT NOT NULL,
    day TEXT NOT NULL,
    note TEXT NOT NULL
);
CREATE INDEX measurements_by_metric ON measurements(metric_id, day);
