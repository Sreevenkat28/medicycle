"""SQLite connection and schema.

Organizations come from two places:
- source='directory': real public programs from data/directory.py (read-only listings).
- source='member': organizations that joined MediCycle themselves (self-registered, password protected).
"""
import logging
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from data.directory import LAST_CHECKED, PROGRAMS

logger = logging.getLogger(__name__)

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "medicycle.db"
SCHEMA_VERSION = 2


def get_db_path():
    return Path(os.environ.get("MEDICYCLE_DB", DEFAULT_DB_PATH))


@contextmanager
def get_connection():
    """Commit on success, roll back on error, always close."""
    path = get_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


_TABLES = [
    """
    CREATE TABLE IF NOT EXISTS organizations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE COLLATE NOCASE,
        source TEXT NOT NULL CHECK (source IN ('directory', 'member')),
        kind TEXT NOT NULL CHECK (kind IN ('donate', 'dispose')),
        description TEXT NOT NULL,
        country TEXT NOT NULL,
        coverage TEXT NOT NULL CHECK (coverage IN ('national', 'regional', 'local')),
        region TEXT NOT NULL,
        lat REAL NOT NULL,
        lon REAL NOT NULL,
        accepts TEXT NOT NULL,
        how_to TEXT NOT NULL DEFAULT '',
        website TEXT NOT NULL DEFAULT '',
        source_url TEXT NOT NULL DEFAULT '',
        min_months_to_expiry INTEGER NOT NULL DEFAULT 0 CHECK (min_months_to_expiry >= 0),
        last_checked TEXT NOT NULL,
        password_hash TEXT,
        created_at TEXT NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS donation_requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        organization_id INTEGER NOT NULL,
        medicine_name TEXT NOT NULL,
        quantity_needed INTEGER NOT NULL CHECK (quantity_needed > 0),
        urgency TEXT NOT NULL CHECK (urgency IN ('Low', 'Normal', 'High')),
        note TEXT NOT NULL DEFAULT '',
        status TEXT NOT NULL DEFAULT 'OPEN' CHECK (status IN ('OPEN', 'FULFILLED', 'CLOSED')),
        created_at TEXT NOT NULL,
        FOREIGN KEY (organization_id) REFERENCES organizations(id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS donations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        reference_code TEXT NOT NULL UNIQUE,
        manage_hash TEXT NOT NULL,
        medicine_name TEXT NOT NULL,
        strength TEXT NOT NULL DEFAULT '',
        dosage_form TEXT NOT NULL,
        quantity INTEGER NOT NULL CHECK (quantity > 0),
        city TEXT NOT NULL,
        expiry_month TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'LISTED' CHECK (status IN (
            'LISTED', 'PENDING', 'ACCEPTED', 'DECLINED', 'COMPLETED', 'WITHDRAWN', 'EXPIRED'
        )),
        organization_id INTEGER,
        request_id INTEGER,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        FOREIGN KEY (organization_id) REFERENCES organizations(id),
        FOREIGN KEY (request_id) REFERENCES donation_requests(id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS donation_events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        donation_id INTEGER NOT NULL,
        old_status TEXT,
        new_status TEXT NOT NULL,
        actor_label TEXT NOT NULL,
        note TEXT NOT NULL,
        created_at TEXT NOT NULL,
        FOREIGN KEY (donation_id) REFERENCES donations(id)
    )
    """,
]


def _migrate(conn):
    """Version 1 held only fictional demo data, so it is dropped rather than converted."""
    version = conn.execute("PRAGMA user_version").fetchone()[0]
    if version < SCHEMA_VERSION:
        for table in ("donation_events", "donations", "donation_requests", "organizations"):
            conn.execute(f"DROP TABLE IF EXISTS {table}")
        conn.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")


def _sync_directory(conn):
    """Insert or refresh the real directory programs so edits to data/directory.py take effect."""
    now = datetime.now(timezone.utc).isoformat()
    for p in PROGRAMS:
        values = (p["kind"], p["description"], p["country"], p["coverage"], p["region"], p["lat"], p["lon"],
                  p["accepts"], p["how_to"], p["website"], p["source_url"], p["min_months"], LAST_CHECKED)
        cur = conn.execute(
            """
            UPDATE organizations SET kind=?, description=?, country=?, coverage=?, region=?, lat=?, lon=?,
                   accepts=?, how_to=?, website=?, source_url=?, min_months_to_expiry=?, last_checked=?
            WHERE name = ? AND source = 'directory'
            """,
            values + (p["name"],),
        )
        if cur.rowcount == 0:
            conn.execute(
                """
                INSERT INTO organizations (kind, description, country, coverage, region, lat, lon, accepts,
                    how_to, website, source_url, min_months_to_expiry, last_checked, name, source, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'directory', ?)
                """,
                values + (p["name"], now),
            )


def initialize_database():
    with get_connection() as conn:
        _migrate(conn)
        for ddl in _TABLES:
            conn.execute(ddl)
        _sync_directory(conn)
    logger.info("Database initialized")
