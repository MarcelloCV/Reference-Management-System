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




------------ Inverted Index tables --------------


CREATE TABLE terms (
    term_id INTEGER PRIMARY KEY AUTOINCREMENT,
    term TEXT UNIQUE NOT NULL,
    doc_freq INTEGER DEFAULT 0
);

CREATE TABLE postings (
    term_id INTEGER NOT NULL,
    reference_id INTEGER NOT NULL,
    field TEXT NOT NULL,
    term_frequency INTEGER NOT NULL,

    PRIMARY KEY (term_id, reference_id, field),

    FOREIGN KEY (term_id)
        REFERENCES terms(term_id),

    FOREIGN KEY (reference_id)
        REFERENCES refs(id) ON DELETE CASCADE
);

CREATE TABLE field_lengths (
    reference_id INTEGER NOT NULL,
    field TEXT NOT NULL,
    token_count INTEGER NOT NULL,

    PRIMARY KEY (reference_id, field),

    FOREIGN KEY (reference_id)
        REFERENCES refs(id) ON DELETE CASCADE
);
