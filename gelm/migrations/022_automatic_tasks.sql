CREATE TABLE task_schedules (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    priority TEXT NOT NULL CHECK(priority IN ('Urgente','Importante','Media','Baja')),
    frequency TEXT NOT NULL CHECK(frequency IN ('weekly','monthly')),
    month_interval INTEGER NOT NULL CHECK(month_interval BETWEEN 1 AND 120),
    weekdays INTEGER NOT NULL CHECK(weekdays BETWEEN 0 AND 127),
    anchor_day TEXT NOT NULL,
    next_slot TEXT,
    override_day TEXT,
    paused INTEGER NOT NULL DEFAULT 0 CHECK(paused IN (0,1)),
    revision INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    CHECK(frequency<>'weekly' OR weekdays>0),
    CHECK(override_day IS NULL OR next_slot IS NOT NULL)
);
CREATE INDEX schedules_by_next ON task_schedules(COALESCE(override_day,next_slot)) WHERE paused=0;
CREATE TABLE task_occurrences (
    schedule_id TEXT NOT NULL REFERENCES task_schedules(id),
    slot_day TEXT NOT NULL,
    planned_day TEXT NOT NULL,
    task_id TEXT UNIQUE REFERENCES tasks(id) ON DELETE SET NULL,
    created_at TEXT NOT NULL,
    created_day TEXT NOT NULL,
    PRIMARY KEY(schedule_id,slot_day)
);
