CREATE TABLE tags (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    name_key TEXT NOT NULL UNIQUE,
    color TEXT CHECK(color IN ('red','orange','yellow','green','teal','blue','purple','pink'))
);
CREATE TABLE tag_links (
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    tag_id TEXT NOT NULL REFERENCES tags(id),
    PRIMARY KEY (entity_type, entity_id, tag_id)
);
CREATE INDEX tag_links_by_tag ON tag_links(tag_id);
