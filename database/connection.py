import sqlite3
from collections import defaultdict
from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import asdict, fields
from enum import Enum
from pathlib import Path
from typing import Any

from lib.search import *
from models.models import *

# https://www.sqlite.org/docs.html
# https://docs.python.org/3/library/sqlite3.html

@contextmanager
def get_db() -> Generator[sqlite3.Connection]:
    """
    Using a context manager to reliably commit on success or rollback on error, and close connection.
    For use with `with` block like `with get_db() as db`.
    """
    db = sqlite3.connect('database.db')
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
    sql_script = Path("schema.sql").read_text(encoding="utf-8")
    with get_db() as db:
        db.executescript(sql_script)


def add_refs(refs: list[Ref]) -> list[int | None]:
    index = defaultdict(dict)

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


class Vop(Enum):
    """Variable/token operators supported in SQLite (and Postgresql)"""
    eq = "="; lt = "<"; lte = "<="; gt = ">"; gte = ">="; like = "LIKE"

class Lop(Enum):
    """Logical/clause operators supported in SQLite (and Postgresql)"""
    a = "AND"; o = "OR"; n = "NOT"


def get_refs(
    filters: list[tuple[str, Vop, Any] | Lop] | None = None,
    limit: int | None = None
) -> list[dict]:
    """
    Optionally apply filters like `[("published_date", Vop.gt, "2020"), Lop.a, ("url", Vop.like, "https://medium.com%")]` or apply a limit like `5` matching results.
    Returns a list of matching row dicts for direct access by name like `row["id"]`
    """

    query = "SELECT * FROM refs"
    params: list[Any] = []

    if filters:
        clauses: list[str] = []

        for it in filters:
            if isinstance(it, Lop):
                clauses.append(it.value)
            elif isinstance(it, tuple):
                col, op, val = it
                clauses.append(f"{col} {op.value} ?")
                params.append(val)

        query += " WHERE " + " ".join(clauses)

    if limit:
        query += f" LIMIT {limit}"

    with get_db() as db:
        cur = db.execute(query, params)
        return [dict(row) for row in cur.fetchall()]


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
                db.executemany("DELETE FROM tags WHERE ref_id = ?", ref.id)
            else:
                # bulk-insert new ref,tag pairs (ignoring duplicates)
                db.executemany(
                    "INSERT OR IGNORE INTO tags (ref_id, name) VALUES (?, ?)",
                    [(ref.id, tag.name) for tag in ref.tags],
                )

        return cur.rowcount > 0

def drop_ref(id: int) -> bool:
    with get_db() as db:
        cur = db.execute("DELETE FROM refs WHERE id = ?", id)
        return cur.rowcount > 0
