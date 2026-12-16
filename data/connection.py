import sqlite3
from collections import defaultdict
from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import asdict, fields
from enum import Enum
from pathlib import Path
from typing import Any

from models.models import *

# https://www.sqlite.org/docs.html
# https://docs.python.org/3/library/sqlite3.html

__all__ = [
    "init_db", "add_refs", "get_refs", "edit_ref", "drop_refs", "UNSET"
]

@contextmanager
def get_db() -> Generator[sqlite3.Connection]:
    """
    Using a context manager to reliably commit on success or rollback on error, and close connection.
    For use with `with` block like `with get_db() as db`.
    """
    db_rel_path = Path(__file__).resolve().parent / "database.db"
    db = sqlite3.connect(db_rel_path)
    db.row_factory = sqlite3.Row # Allows accessing columns by name (e.g., row["email"])
    db.execute("PRAGMA foreign_keys = ON;") # enables foreign key enforcement, must be set per conn
    try:
        # pauses execution and pass the db connection for the caller to run SQL query
        yield db
        db.commit()
    except Exception:
        db.rollback() # rollback changes on error
        raise # shows the error handled
    # cleanup: always close db connection
    finally:
        db.close()

def init_db():
    schema_rel_path = Path(__file__).resolve().parent / "schema.sql"
    sql_script = Path(schema_rel_path).read_text(encoding="utf-8")
    with get_db() as db:
        db.executescript(sql_script)


def add_refs(refs: list[Ref]) -> list[int | None]:

    new_ids = []

    for ref in refs:
        # convert dataclass to dict, excluding `id` to let SQL generate it (`AUTOINCREMENT`)
        # `vars(ref).items()` also works but not really readable to me
        # exclude `tags` as its stored in its own SQL table
        data = {k: v for k, v in asdict(ref).items() if k not in ['id', 'tags']}

        with get_db() as db:
            # build dynamic columns, placeholders, and values
            columns = [*data.keys()]
            placeholders = ", ".join(["?"] * len(columns))
            col_names =", ".join(columns)
            values = [*data.values()]

            cur = db.execute(
                f"INSERT INTO refs ({col_names}) VALUES ({placeholders})",
                values
            )
            new_ids.append(cur.lastrowid)


            if ref.tags:
                # bulk-insert new ref,tag pairs (ignoring duplicates)
                db.executemany(
                    "INSERT OR IGNORE INTO tags (ref_id, name) VALUES (?, ?)",
                    [(ref.id, tag.name) for tag in ref.tags],
                )

    return new_ids



def get_refs(
    filters: list[tuple[str, str, object]] | None = None,
    limit: int | None = None
) -> list[dict[str, Any]]:
    """
    Optionally apply filters like `[("url", "like", "https://medium.com%")]` or apply a limit like `5` matching results.
    Returns a list of matching row dicts for direct access by name like `row["id"]`
    """

    query = """
    SELECT r.id, r.title, r.description, t.name AS tag_name, r.type, r.author, r.publisher, r.url, r.published_date, r.saved_date
    FROM refs r
    LEFT JOIN tags t ON r.id = t.ref_id
    """
    params: list[Any] = []


    if filters:
        clauses = []
        params = []
        for col, op, val in filters:
            if op in {"IN", "NOT IN"}:
                if isinstance(val, list):
                    placeholders = ", ".join("?" * len(val))
                    clauses.append(f"{col} {op} ({placeholders})")
                    params.extend(val)
            else:
                clauses.append(f"{col} {op} ?")
                params.append(val)
        query += " WHERE " + " AND ".join(clauses)

    if limit:
        query += f" LIMIT {limit}"

    with get_db() as db:
        refs_by_id = {}
        cur = db.execute(query, params)
        for row in cur.fetchall():
            ref = refs_by_id.setdefault(
                row["id"],
                {
                    "id":row["id"],
                    "title":row["title"],
                    "description":row["description"],
                    "tags":[],
                    "type":row["type"],
                    "author":row["author"],
                    "publisher":row["publisher"],
                    "url":row["url"],
                    "published_date":row["published_date"],
                    "saved_date":row["saved_date"]
                }
            )
            # if a row contains a tag, then add it to the ref's tags list
            if row["tag_name"] is not None:
                ref["tags"].append({"name":row["tag_name"]})

        return list(refs_by_id.values())


# leave column as default or previous value
UNSET: Any = object()

def edit_ref(ref: Ref) -> bool:
    """
    A generic function that detects the columns to update.
    To skip/leave a field, set to `UNSET`.
    To empty/nullify a field, set to `None`.
    Returns `true` if success to update the row.
    """
    updates: dict = {}
    do_update_tags: bool = False

    for f in fields(ref):
        # skip fields passed as `UNSET`
        if (val := getattr(ref, f.name)) is UNSET:
            continue
        # skip `id`, `tags`
        if f.name not in ["id", "tags"]:
            updates[f.name] = val
        elif f.name == "tags":
            do_update_tags = True

    if not updates: return False

    set_clause =", ".join(f"{col} = ?" for col in updates)
    params = [*updates.values(), ref.id]

    with get_db() as db:
        cur = db.execute(f"UPDATE refs SET {set_clause} WHERE ID = ?", params)

        if do_update_tags:
            if not ref.tags:
                db.execute("DELETE FROM tags WHERE ref_id = ?", [ref.id])
            else:
                # bulk-insert new ref,tag pairs (ignoring duplicates)
                db.executemany(
                    "INSERT OR IGNORE INTO tags (ref_id, name) VALUES (?, ?)",
                    [(ref.id, tag.name) for tag in ref.tags],
                )

        return cur.rowcount > 0

def drop_refs(ids: list[int]) -> bool:
    with get_db() as db:
        placeholders = ",".join("?" for _ in ids)
        cur = db.execute(f"DELETE FROM refs WHERE id IN ({placeholders})", ids)
        return cur.rowcount > 0
