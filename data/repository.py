"""Parameterized SQL only. Callers must validate input first."""
from data.database import get_connection
from services.workflow import TRANSITIONS

INQUIRY_COLUMNS = (
    "id, reference_code, sample_label, program_name, quantity_band, "
    "expiry_month, packaging_note, status, created_at"
)


def list_programs():
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, name, description, service_area, verification_label, last_reviewed
            FROM demo_programs WHERE is_demo = 1 ORDER BY name
            """
        ).fetchall()
    return [dict(r) for r in rows]


def create_demo_inquiry(record):
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO demo_inquiries (
                reference_code, sample_label, program_name,
                quantity_band, expiry_month, packaging_note,
                status, created_at, is_demo
            ) VALUES (?, ?, ?, ?, ?, ?, 'NEW', ?, 1)
            """,
            (
                record["reference_code"],
                record["sample_label"],
                record["program_name"],
                record["quantity_band"],
                record["expiry_month"],
                record["packaging_note"],
                record["created_at"],
            ),
        )
        inquiry_id = cursor.lastrowid
        conn.execute(
            """
            INSERT INTO demo_status_events (
                inquiry_id, old_status, new_status, actor_label, note, created_at
            ) VALUES (?, NULL, 'NEW', 'DEMO_SYSTEM', 'Demo inquiry created', ?)
            """,
            (inquiry_id, record["created_at"]),
        )
    return inquiry_id


def list_demo_inquiries(status=None):
    query = f"SELECT {INQUIRY_COLUMNS} FROM demo_inquiries WHERE is_demo = 1"
    params = ()
    if status:
        query += " AND status = ?"
        params = (status,)
    query += " ORDER BY id DESC"
    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()
    return [dict(r) for r in rows]


def get_demo_inquiry(inquiry_id):
    with get_connection() as conn:
        row = conn.execute(
            f"SELECT {INQUIRY_COLUMNS} FROM demo_inquiries WHERE id = ? AND is_demo = 1",
            (inquiry_id,),
        ).fetchone()
    return dict(row) if row else None


def count_by_status():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT status, COUNT(*) AS n FROM demo_inquiries WHERE is_demo = 1 GROUP BY status"
        ).fetchall()
    return {r["status"]: r["n"] for r in rows}


def list_status_events(inquiry_id=None):
    query = """
        SELECT e.id, e.inquiry_id, i.reference_code, e.old_status, e.new_status,
               e.actor_label, e.note, e.created_at
        FROM demo_status_events e
        JOIN demo_inquiries i ON i.id = e.inquiry_id
    """
    params = ()
    if inquiry_id is not None:
        query += " WHERE e.inquiry_id = ?"
        params = (inquiry_id,)
    query += " ORDER BY e.id DESC"
    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()
    return [dict(r) for r in rows]


def update_demo_status(inquiry_id, new_status, actor_label, note, created_at):
    if new_status not in TRANSITIONS or new_status == "NEW":
        raise ValueError("Unsupported demo status.")
    with get_connection() as conn:
        row = conn.execute(
            "SELECT status FROM demo_inquiries WHERE id = ? AND is_demo = 1",
            (inquiry_id,),
        ).fetchone()
        if row is None:
            raise ValueError("Demo inquiry not found.")
        old_status = row["status"]
        if new_status not in TRANSITIONS.get(old_status, set()):
            raise ValueError("That status transition is not allowed.")
        conn.execute(
            "UPDATE demo_inquiries SET status = ? WHERE id = ?",
            (new_status, inquiry_id),
        )
        conn.execute(
            """
            INSERT INTO demo_status_events (
                inquiry_id, old_status, new_status, actor_label, note, created_at
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (inquiry_id, old_status, new_status, actor_label, note, created_at),
        )
