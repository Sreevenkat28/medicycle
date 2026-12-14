"""Parameterized SQL only. Business rules live in services/."""
from data.database import get_connection
from services.workflow import DONATION_TRANSITIONS, REQUEST_STATUSES

DONATION_COLUMNS = (
    "id, reference_code, medicine_name, strength, dosage_form, quantity, city, expiry_month, "
    "status, organization_id, request_id, created_at, updated_at"
)


# ---- organizations -------------------------------------------------------
PUBLIC_ORG_COLUMNS = (
    "id, name, source, kind, description, country, coverage, region, lat, lon, accepts, how_to, "
    "website, source_url, min_months_to_expiry, last_checked, created_at"
)


def list_organizations(source=None, kind=None):
    query = f"SELECT {PUBLIC_ORG_COLUMNS} FROM organizations WHERE 1 = 1"
    params = []
    if source:
        query += " AND source = ?"
        params.append(source)
    if kind:
        query += " AND kind = ?"
        params.append(kind)
    with get_connection() as conn:
        rows = conn.execute(query + " ORDER BY name", params).fetchall()
    return [dict(r) for r in rows]


def get_organization(org_id):
    with get_connection() as conn:
        row = conn.execute(f"SELECT {PUBLIC_ORG_COLUMNS} FROM organizations WHERE id = ?", (org_id,)).fetchone()
    return dict(row) if row else None


def organization_name_taken(name):
    with get_connection() as conn:
        return conn.execute("SELECT 1 FROM organizations WHERE name = ?", (name,)).fetchone() is not None


def create_member_organization(record):
    """Insert a self-registered organization. Returns the new id."""
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO organizations (name, source, kind, description, country, coverage, region, lat, lon,
                accepts, how_to, website, source_url, min_months_to_expiry, last_checked, password_hash, created_at)
            VALUES (?, 'member', 'donate', ?, ?, 'local', ?, ?, ?, ?, '', ?, '', ?, ?, ?, ?)
            """,
            (record["name"], record["description"], record["country"], record["region"], record["lat"],
             record["lon"], record["accepts"], record["website"], record["min_months"], record["created_at"][:10],
             record["password_hash"], record["created_at"]),
        )
        return cur.lastrowid


def get_member_password_hash(org_id):
    """For the sign-in check only; never show it."""
    with get_connection() as conn:
        row = conn.execute("SELECT password_hash FROM organizations WHERE id = ? AND source = 'member'",
                           (org_id,)).fetchone()
    return row["password_hash"] if row else None


# ---- requests --------------------------------------------------------------
def create_request(org_id, medicine_name, quantity_needed, urgency, note, created_at):
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO donation_requests
                (organization_id, medicine_name, quantity_needed, urgency, note, status, created_at)
            VALUES (?, ?, ?, ?, ?, 'OPEN', ?)
            """,
            (org_id, medicine_name, quantity_needed, urgency, note, created_at),
        )
        return cur.lastrowid


def list_requests(status=None, org_id=None):
    query = """
        SELECT r.*, o.name AS organization_name, o.region AS organization_city
        FROM donation_requests r JOIN organizations o ON o.id = r.organization_id
        WHERE 1 = 1
    """
    params = []
    if status:
        query += " AND r.status = ?"
        params.append(status)
    if org_id is not None:
        query += " AND r.organization_id = ?"
        params.append(org_id)
    query += " ORDER BY CASE r.urgency WHEN 'High' THEN 0 WHEN 'Normal' THEN 1 ELSE 2 END, r.id DESC"
    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()
    return [dict(r) for r in rows]


def get_request(request_id):
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT r.*, o.name AS organization_name FROM donation_requests r
            JOIN organizations o ON o.id = r.organization_id WHERE r.id = ?
            """,
            (request_id,),
        ).fetchone()
    return dict(row) if row else None


def set_request_status(request_id, org_id, status):
    if status not in REQUEST_STATUSES:
        raise ValueError("Unsupported request status.")
    with get_connection() as conn:
        cur = conn.execute(
            "UPDATE donation_requests SET status = ? WHERE id = ? AND organization_id = ?",
            (status, request_id, org_id),
        )
        if cur.rowcount == 0:
            raise ValueError("Request not found for this organization.")


# ---- donations --------------------------------------------------------------
def create_donation(record):
    """Insert a LISTED donation plus its first event. Returns the new id."""
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO donations (reference_code, manage_hash, medicine_name, strength, dosage_form,
                                   quantity, city, expiry_month, status, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'LISTED', ?, ?)
            """,
            (record["reference_code"], record["manage_hash"], record["medicine_name"],
             record["strength"], record["dosage_form"], record["quantity"], record["city"],
             record["expiry_month"], record["created_at"], record["created_at"]),
        )
        donation_id = cur.lastrowid
        conn.execute(
            """
            INSERT INTO donation_events (donation_id, old_status, new_status, actor_label, note, created_at)
            VALUES (?, NULL, 'LISTED', 'DONOR', 'Donation registered', ?)
            """,
            (donation_id, record["created_at"]),
        )
    return donation_id


def get_donation(donation_id):
    with get_connection() as conn:
        row = conn.execute(f"SELECT {DONATION_COLUMNS} FROM donations WHERE id = ?", (donation_id,)).fetchone()
    return dict(row) if row else None


def get_donation_by_reference(reference_code):
    """Includes manage_hash — for the service layer's code check only; never show it."""
    with get_connection() as conn:
        row = conn.execute(
            f"SELECT {DONATION_COLUMNS}, manage_hash FROM donations WHERE reference_code = ?",
            (reference_code,),
        ).fetchone()
    return dict(row) if row else None


def list_donations(statuses=None, city=None, org_id=None):
    query = f"""
        SELECT d.id, d.reference_code, d.medicine_name, d.strength, d.dosage_form, d.quantity,
               d.city, d.expiry_month, d.status, d.organization_id, d.request_id,
               d.created_at, d.updated_at, o.name AS organization_name
        FROM donations d LEFT JOIN organizations o ON o.id = d.organization_id
        WHERE 1 = 1
    """
    params = []
    if statuses:
        query += " AND d.status IN (%s)" % ",".join("?" * len(statuses))
        params.extend(statuses)
    if city:
        query += " AND d.city = ?"
        params.append(city)
    if org_id is not None:
        query += " AND d.organization_id = ?"
        params.append(org_id)
    query += " ORDER BY d.expiry_month ASC, d.id DESC"
    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()
    return [dict(r) for r in rows]


def transition_donation(donation_id, new_status, actor_label, note, when,
                        organization_id=None, request_id=None, clear_assignment=False):
    """Atomically move a donation to `new_status` if the workflow allows it."""
    with get_connection() as conn:
        row = conn.execute("SELECT status FROM donations WHERE id = ?", (donation_id,)).fetchone()
        if row is None:
            raise ValueError("Donation not found.")
        old = row["status"]
        if new_status not in DONATION_TRANSITIONS.get(old, set()):
            raise ValueError(f"That change is not allowed from {old.replace('_', ' ')}.")
        sets, params = ["status = ?", "updated_at = ?"], [new_status, when]
        if clear_assignment:
            sets += ["organization_id = NULL", "request_id = NULL"]
        if organization_id is not None:
            sets += ["organization_id = ?", "request_id = ?"]
            params += [organization_id, request_id]
        params.append(donation_id)
        conn.execute(f"UPDATE donations SET {', '.join(sets)} WHERE id = ?", params)
        conn.execute(
            """
            INSERT INTO donation_events (donation_id, old_status, new_status, actor_label, note, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (donation_id, old, new_status, actor_label, note, when),
        )


def list_donation_events(donation_id):
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT old_status, new_status, actor_label, note, created_at
            FROM donation_events WHERE donation_id = ? ORDER BY id DESC
            """,
            (donation_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def count_by_status():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT status, COUNT(*) AS n FROM donations GROUP BY status"
        ).fetchall()
    return {r["status"]: r["n"] for r in rows}
