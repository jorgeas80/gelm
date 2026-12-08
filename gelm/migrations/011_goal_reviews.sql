CREATE TABLE goal_reviews (
    id INTEGER PRIMARY KEY,
    goal_id TEXT NOT NULL REFERENCES goals(id),
    reviewed_day TEXT NOT NULL,
    evaluation_day TEXT NOT NULL,
    next_day TEXT,
    state TEXT NOT NULL,
    note TEXT NOT NULL,
    snapshot TEXT NOT NULL
);
CREATE INDEX goal_reviews_by_goal ON goal_reviews(goal_id);
