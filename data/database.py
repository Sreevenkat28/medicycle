"""SQLite connection and schema. Sample organizations are fictional and unverified."""
import logging
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

logger = logging.getLogger(__name__)

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "medicycle.db"
VERIFICATION_LABEL = "FICTIONAL SAMPLE — NOT VERIFIED"

# name, description, city, area, accepts, min_months_to_expiry, lat, lon, last_reviewed
SEED_ORGANIZATIONS = [
    ("Sample Care Foundation", "Fictional community health charity used to demonstrate the directory.",
     "Hyderabad", "Sample Area North", "Sealed, room-temperature, non-controlled items (sample rule).", 3, 17.4400, 78.4980, "2026-11-01"),
    ("Sample Hope Trust", "Fictional trust that runs sample health camps.",
     "Hyderabad", "Sample Area East", "Sealed over-the-counter items only (sample rule).", 6, 17.3900, 78.5500, "2026-10-12"),
    ("Sample Health Aid Society", "Fictional society supporting sample clinics.",
     "Bengaluru", "Sample Area Central", "Sealed, room-temperature items (sample rule).", 2, 12.9800, 77.6000, "2026-09-30"),
    ("Sample Seva Collective", "Fictional volunteer collective for demonstration.",
     "Chennai", "Sample Area South", "Sealed items with long dating (sample rule).", 4, 13.0400, 80.2500, "2026-11-20"),
    ("Sample Neighbourhood Aid", "Fictional neighbourhood aid group.",
     "Mumbai", "Sample Area West", "Sealed, room-temperature items (sample rule).", 3, 19.0500, 72.8500, "2026-08-18"),
    ("Sample Community Care Network", "Fictional network of volunteer groups.",
     "Delhi", "Sample Area Central", "Sealed over-the-counter items only (sample rule).", 6, 28.6300, 77.2200, "2026-10-02"),
    ("Sample Relief Circle", "Fictional relief group used for the demo.",
     "Visakhapatnam", "Sample Area Coastal", "Sealed, room-temperature items (sample rule).", 3, 17.7200, 83.3000, "2026-07-25"),
    ("Sample Wellbeing Trust", "Fictional wellbeing trust used for the demo.",
     "Pune", "Sample Area North", "Sealed items with long dating (sample rule).", 4, 18.5600, 73.8000, "2026-09-09"),
]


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


def initialize_database():
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS organizations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT NOT NULL,
                city TEXT NOT NULL,
                area TEXT NOT NULL,
                accepts TEXT NOT NULL,
                min_months_to_expiry INTEGER NOT NULL DEFAULT 0 CHECK (min_months_to_expiry >= 0),
                lat REAL NOT NULL,
                lon REAL NOT NULL,
                verification_label TEXT NOT NULL,
                last_reviewed TEXT NOT NULL,
                is_demo INTEGER NOT NULL DEFAULT 1 CHECK (is_demo = 1)
            )
            """
        )
        conn.execute(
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
            """
        )
        conn.execute(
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
                is_demo INTEGER NOT NULL DEFAULT 1 CHECK (is_demo = 1),
                FOREIGN KEY (organization_id) REFERENCES organizations(id),
                FOREIGN KEY (request_id) REFERENCES donation_requests(id)
            )
            """
        )
        conn.execute(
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
            """
        )
        if conn.execute("SELECT COUNT(*) FROM organizations").fetchone()[0] == 0:
            conn.executemany(
                """
                INSERT INTO organizations (name, description, city, area, accepts, min_months_to_expiry,
                                           lat, lon, verification_label, last_reviewed, is_demo)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
                """,
                [(n, d, c, a, ac, m, la, lo, VERIFICATION_LABEL, r)
                 for n, d, c, a, ac, m, la, lo, r in SEED_ORGANIZATIONS],
            )
    logger.info("Database initialized")
