CREATE TABLE attachment_batches (
    id TEXT PRIMARY KEY,
    owner TEXT NOT NULL,
    created_at TEXT NOT NULL,
    entity_type TEXT,
    entity_id TEXT,
    expired INTEGER NOT NULL DEFAULT 0 CHECK (expired IN (0, 1)),
    CHECK ((entity_type IS NULL) = (entity_id IS NULL))
);
CREATE INDEX attachment_batches_by_entity ON attachment_batches(entity_type, entity_id);
CREATE TABLE attachments (
    id TEXT PRIMARY KEY,
    batch_id TEXT NOT NULL REFERENCES attachment_batches(id) ON DELETE CASCADE,
    filename TEXT NOT NULL,
    size INTEGER NOT NULL CHECK (size BETWEEN 0 AND 20971520),
    sha256 TEXT NOT NULL,
    content BLOB NOT NULL,
    CHECK (length(content) = size)
);
CREATE INDEX attachments_by_batch ON attachments(batch_id);
