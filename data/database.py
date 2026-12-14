"""SQLite connection and schema (DEMO ONLY, fictional data)."""
import logging
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

logger = logging.getLogger(__name__)

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "medicycle_demo.db"

SEED_PROGRAMS = [
    (
        "Sample Community Program A",
        "Fictional example entry used to demonstrate directory layout.",
        "Sample Service Area North",
        "2030-01-15",
    ),
    (
        "Sample Community Program B",
        "Fictional example entry used to demonstrate search and filtering.",
        "Sample Service Area Central",
        "2030-02-20",
    ),
    (
        "Sample Neighbourhood Take-Back Concept C",
        "Fictional example of a take-back information program, for layout only.",
        "Sample Service Area South",
        "2030-03-05",
    ),
    (
        "Sample Charity Referral Concept D",
        "Fictional example of a referral-style program, for layout only.",
        "Sample Service Area North",
        "2030-04-10",
    ),
]

VERIFICATION_LABEL = "FICTIONAL SAMPLE — NOT VERIFIED"


def get_db_path():
    return Path(os.environ.get("MEDICYCLE_DB", DEFAULT_DB_PATH))


@contextmanager
def get_connection():
    """Yield a connection that commits on success, rolls back on error, always closes."""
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
            CREATE TABLE IF NOT EXISTS demo_inquiries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reference_code TEXT NOT NULL UNIQUE,
                sample_label TEXT NOT NULL,
                program_name TEXT NOT NULL,
                quantity_band TEXT NOT NULL,
                expiry_month TEXT NOT NULL,
                packaging_note TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'NEW',
                created_at TEXT NOT NULL,
                is_demo INTEGER NOT NULL DEFAULT 1 CHECK (is_demo = 1),
                CHECK (status IN (
                    'NEW', 'UNDER_REVIEW', 'REFERRED', 'DECLINED', 'CLOSED'
                ))
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS demo_status_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                inquiry_id INTEGER NOT NULL,
                old_status TEXT,
                new_status TEXT NOT NULL,
                actor_label TEXT NOT NULL,
                note TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (inquiry_id) REFERENCES demo_inquiries(id)
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS demo_programs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT NOT NULL,
                service_area TEXT NOT NULL,
                verification_label TEXT NOT NULL,
                last_reviewed TEXT NOT NULL,
                is_demo INTEGER NOT NULL DEFAULT 1 CHECK (is_demo = 1)
            )
            """
        )
        count = conn.execute("SELECT COUNT(*) FROM demo_programs").fetchone()[0]
        if count == 0:
            conn.executemany(
                """
                INSERT INTO demo_programs
                    (name, description, service_area, verification_label, last_reviewed, is_demo)
                VALUES (?, ?, ?, ?, ?, 1)
                """,
                [(n, d, a, VERIFICATION_LABEL, r) for n, d, a, r in SEED_PROGRAMS],
            )
    logger.info("Database initialized")
