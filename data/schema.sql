-- https://www.sqlite.org/docs.html

CREATE TABLE IF NOT EXISTS refs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    content TEXT,
    type TEXT,
    author TEXT,
    publisher TEXT,
    url TEXT,
    published_date TEXT,
    saved_date TEXT DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE IF NOT EXISTS tags (
    -- id INTEGER PRIMARY KEY AUTOINCREMENT,
    -- foreign key rule to auto-delete matching rows when the referenced row in the parent is deleted
    ref_id INTEGER NOT NULL REFERENCES refs(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    UNIQUE(ref_id, name) -- Prevents duplicate tags on the SAME ref, allows across different refs
);
