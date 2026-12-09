ALTER TABLE tag_links RENAME TO tag_links_legacy;
ALTER TABLE tags RENAME TO tags_legacy;
CREATE TABLE tags (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    name_key TEXT NOT NULL UNIQUE,
    color TEXT CHECK(color GLOB '#[0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f]')
);
INSERT INTO tags
SELECT id, name, name_key, CASE color
    WHEN 'red' THEN '#f9d9d9'
    WHEN 'orange' THEN '#ffe2cc'
    WHEN 'yellow' THEN '#fff0ba'
    WHEN 'green' THEN '#d9efce'
    WHEN 'teal' THEN '#d0efea'
    WHEN 'blue' THEN '#deebff'
    WHEN 'purple' THEN '#ede1fd'
    WHEN 'pink' THEN '#f8dcee'
END FROM tags_legacy;
CREATE TABLE tag_links (
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    tag_id TEXT NOT NULL REFERENCES tags(id),
    PRIMARY KEY (entity_type, entity_id, tag_id)
);
INSERT INTO tag_links SELECT * FROM tag_links_legacy;
DROP TABLE tag_links_legacy;
DROP TABLE tags_legacy;
CREATE INDEX tag_links_by_tag ON tag_links(tag_id);
