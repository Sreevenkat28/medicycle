"""Parameterized SQL only. Business rules live in services/."""
from data.database import get_connection, get_db_path
from services.workflow import DONATION_TRANSITIONS, ISSUE_STATUSES, REQUEST_STATUSES

DONATION_COLUMNS = (
    "d.id, d.reference_code, d.vendor_account_id, d.medicine_name, d.strength, d.dosage_form, d.quantity, "
    "d.city, d.expiry_month, d.batch_number, d.manufacturer, d.status, d.review_note, d.organization_id, "
    "d.request_id, d.created_at, d.updated_at"
)
PUBLIC_ORG_COLUMNS = (
    "id, name, source, kind, description, country, coverage, region, lat, lon, accepts, how_to, "
    "website, source_url, min_months_to_expiry, last_checked, verification, verification_note, "
    "owner_account_id, created_at"
)
ACCOUNT_COLUMNS = "id, username, display_name, is_vendor, is_org, is_admin, created_at"


def get_db_path_marker():
    return get_db_path()


# ---- accounts --------------------------------------------------------------
def create_account(record):
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO accounts (username, display_name, password_hash, is_vendor, is_org, is_admin, recovery_hash,
                                  email, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (record["username"], record["display_name"], record["password_hash"], int(record["is_vendor"]),
             int(record["is_org"]), int(record.get("is_admin", False)), record.get("recovery_hash"),
             record.get("email"), record["created_at"]),
        )
        return cur.lastrowid


def get_account(account_id):
    with get_connection() as conn:
        row = conn.execute(f"SELECT {ACCOUNT_COLUMNS} FROM accounts WHERE id = ?", (account_id,)).fetchone()
    return dict(row) if row else None


def get_account_auth(username):
    """For the sign-in check only: includes the password hash and lockout fields."""
    with get_connection() as conn:
        row = conn.execute(
            f"SELECT {ACCOUNT_COLUMNS}, password_hash, failed_logins, locked_until, recovery_hash, reset_hash, "
            "reset_expires, email FROM accounts WHERE username = ?",
            (username,),
        ).fetchone()
    return dict(row) if row else None


def get_account_auth_by_id(account_id):
    with get_connection() as conn:
        row = conn.execute("SELECT username FROM accounts WHERE id = ?", (account_id,)).fetchone()
    return get_account_auth(row["username"]) if row else None


def set_password(account_id, password_hash, recovery_hash=None):
    """New password; clears lockout and any admin reset code. Replaces the recovery code when one is given."""
    with get_connection() as conn:
        conn.execute("UPDATE accounts SET password_hash = ?, failed_logins = 0, locked_until = NULL, "
                     "reset_hash = NULL, reset_expires = NULL WHERE id = ?", (password_hash, account_id))
        if recovery_hash:
            conn.execute("UPDATE accounts SET recovery_hash = ? WHERE id = ?", (recovery_hash, account_id))


def set_recovery_hash(account_id, recovery_hash):
    with get_connection() as conn:
        conn.execute("UPDATE accounts SET recovery_hash = ? WHERE id = ?", (recovery_hash, account_id))


def set_reset_code(account_id, reset_hash, reset_expires):
    with get_connection() as conn:
        conn.execute("UPDATE accounts SET reset_hash = ?, reset_expires = ? WHERE id = ?",
                     (reset_hash, reset_expires, account_id))


def get_account_auth_by_email(email):
    with get_connection() as conn:
        row = conn.execute("SELECT username FROM accounts WHERE email = ?", ((email or "").lower(),)).fetchone()
    return get_account_auth(row["username"]) if row else None


def set_account_email(account_id, email):
    with get_connection() as conn:
        conn.execute("UPDATE accounts SET email = ? WHERE id = ?", (email, account_id))


# ---- one-time email codes --------------------------------------------------
def create_email_code(record, cooldown_since, hour_since, day_since, max_hour, max_day):
    """Store a code unless a sending limit is reached (then None). Older codes for the purpose are cancelled."""
    with get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE")
        conn.execute("DELETE FROM email_codes WHERE created_at < ?", (day_since,))
        recent, hourly = conn.execute(
            "SELECT COALESCE(SUM(created_at > ?), 0), COALESCE(SUM(created_at > ?), 0) FROM email_codes "
            "WHERE email = ?", (cooldown_since, hour_since, record["email"])).fetchone()
        total = conn.execute("SELECT COUNT(*) FROM email_codes").fetchone()[0]
        if recent or hourly >= max_hour or total >= max_day:
            return None
        conn.execute("UPDATE email_codes SET used = 1 WHERE email = ? AND purpose = ?",
                     (record["email"], record["purpose"]))
        return conn.execute(
            "INSERT INTO email_codes (email, purpose, account_id, salt, code_hash, expires_at, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (record["email"], record["purpose"], record["account_id"], record["salt"], record["code_hash"],
             record["expires_at"], record["created_at"])).lastrowid


def delete_email_code(challenge_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM email_codes WHERE id = ?", (challenge_id,))


def try_email_code(challenge_id, purpose, now, max_tries):
    """Count one try and return the code row, or None if it's expired, used or out of tries."""
    with get_connection() as conn:
        cur = conn.execute("UPDATE email_codes SET tries = tries + 1 WHERE id = ? AND purpose = ? AND used = 0 "
                           "AND expires_at > ? AND tries < ?", (challenge_id, purpose, now, max_tries))
        if cur.rowcount == 0:
            return None
        return dict(conn.execute("SELECT * FROM email_codes WHERE id = ?", (challenge_id,)).fetchone())


def use_email_code(challenge_id):
    with get_connection() as conn:
        return conn.execute("UPDATE email_codes SET used = 1 WHERE id = ? AND used = 0",
                            (challenge_id,)).rowcount == 1


def username_taken(username):
    with get_connection() as conn:
        return conn.execute("SELECT 1 FROM accounts WHERE username = ?", (username,)).fetchone() is not None


def record_login_result(account_id, success, failed_logins=0, locked_until=None):
    with get_connection() as conn:
        if success:
            conn.execute("UPDATE accounts SET failed_logins = 0, locked_until = NULL WHERE id = ?", (account_id,))
        else:
            conn.execute("UPDATE accounts SET failed_logins = ?, locked_until = ? WHERE id = ?",
                         (failed_logins, locked_until, account_id))


def set_account_roles(account_id, is_vendor=None, is_org=None):
    sets, params = [], []
    if is_vendor is not None:
        sets.append("is_vendor = ?")
        params.append(int(is_vendor))
    if is_org is not None:
        sets.append("is_org = ?")
        params.append(int(is_org))
    if not sets:
        return
    with get_connection() as conn:
        conn.execute(f"UPDATE accounts SET {', '.join(sets)} WHERE id = ?", params + [account_id])


def upsert_admin(username, display_name, password_hash, created_at):
    with get_connection() as conn:
        row = conn.execute("SELECT id FROM accounts WHERE username = ?", (username,)).fetchone()
        if row:
            conn.execute("UPDATE accounts SET password_hash = ?, is_admin = 1 WHERE id = ?",
                         (password_hash, row["id"]))
            return row["id"]
        cur = conn.execute(
            """
            INSERT INTO accounts (username, display_name, password_hash, is_vendor, is_org, is_admin, created_at)
            VALUES (?, ?, ?, 0, 0, 1, ?)
            """,
            (username, display_name, password_hash, created_at),
        )
        return cur.lastrowid


def retire_other_admins(keep_id):
    """Only one admin, who can also use the vendor and organization pages. Any other admin account loses the
    role and can no longer sign in."""
    with get_connection() as conn:
        conn.execute("UPDATE accounts SET is_vendor = 1, is_org = 1 WHERE id = ? AND is_admin = 1", (keep_id,))
        conn.execute("UPDATE accounts SET is_admin = 0, is_vendor = 0, is_org = 0, password_hash = 'disabled', reset_hash = NULL, "
                     "recovery_hash = NULL WHERE is_admin = 1 AND id != ?", (keep_id,))


def list_accounts():
    with get_connection() as conn:
        rows = conn.execute(f"SELECT {ACCOUNT_COLUMNS} FROM accounts ORDER BY id").fetchall()
    return [dict(r) for r in rows]


# ---- organizations -------------------------------------------------------
def list_organizations(source=None, kind=None, verification=None):
    query = f"SELECT {PUBLIC_ORG_COLUMNS} FROM organizations WHERE 1 = 1"
    params = []
    for column, value in (("source", source), ("kind", kind), ("verification", verification)):
        if value:
            query += f" AND {column} = ?"
            params.append(value)
    with get_connection() as conn:
        rows = conn.execute(query + " ORDER BY name", params).fetchall()
    return [dict(r) for r in rows]


def get_organization(org_id):
    with get_connection() as conn:
        row = conn.execute(f"SELECT {PUBLIC_ORG_COLUMNS} FROM organizations WHERE id = ?", (org_id,)).fetchone()
    return dict(row) if row else None


def get_organization_for_account(account_id):
    with get_connection() as conn:
        row = conn.execute(f"SELECT {PUBLIC_ORG_COLUMNS} FROM organizations WHERE owner_account_id = ?",
                           (account_id,)).fetchone()
    return dict(row) if row else None


def organization_name_taken(name):
    with get_connection() as conn:
        return conn.execute("SELECT 1 FROM organizations WHERE name = ?", (name,)).fetchone() is not None


def create_member_organization(record):
    """Insert an organization owned by an account; it starts pending admin verification."""
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO organizations (name, source, kind, description, country, coverage, region, lat, lon,
                accepts, how_to, website, source_url, min_months_to_expiry, last_checked, verification,
                owner_account_id, created_at)
            VALUES (?, 'member', 'donate', ?, ?, 'local', ?, ?, ?, ?, '', ?, '', ?, ?, 'pending', ?, ?)
            """,
            (record["name"], record["description"], record["country"], record["region"], record["lat"],
             record["lon"], record["accepts"], record["website"], record["min_months"], record["created_at"][:10],
             record["owner_account_id"], record["created_at"]),
        )
        return cur.lastrowid


def set_organization_verification(org_id, verification, note):
    with get_connection() as conn:
        cur = conn.execute(
            "UPDATE organizations SET verification = ?, verification_note = ? WHERE id = ? AND source = 'member'",
            (verification, note, org_id),
        )
        if cur.rowcount == 0:
            raise ValueError("Organization not found.")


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
def create_donation(record, photos):
    """Insert a SUBMITTED donation, its photos and its first event in one transaction. Returns the id."""
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO donations (reference_code, vendor_account_id, medicine_name, strength, dosage_form,
                quantity, city, expiry_month, batch_number, manufacturer, status, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'SUBMITTED', ?, ?)
            """,
            (record["reference_code"], record["vendor_account_id"], record["medicine_name"], record["strength"],
             record["dosage_form"], record["quantity"], record["city"], record["expiry_month"],
             record["batch_number"], record["manufacturer"], record["created_at"], record["created_at"]),
        )
        donation_id = cur.lastrowid
        conn.executemany("INSERT INTO donation_photos (donation_id, image, created_at) VALUES (?, ?, ?)",
                         [(donation_id, img, record["created_at"]) for img in photos])
        conn.execute(
            """
            INSERT INTO donation_events (donation_id, old_status, new_status, actor_label, note, created_at)
            VALUES (?, NULL, 'SUBMITTED', 'VENDOR', 'Submitted for admin check', ?)
            """,
            (donation_id, record["created_at"]),
        )
    return donation_id


def update_donation_details(donation_id, record, photos=None):
    """Replace a donation's editable details (and photos if given) — used when resubmitting."""
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE donations SET medicine_name=?, strength=?, dosage_form=?, quantity=?, city=?, expiry_month=?,
                   batch_number=?, manufacturer=? WHERE id = ?
            """,
            (record["medicine_name"], record["strength"], record["dosage_form"], record["quantity"],
             record["city"], record["expiry_month"], record["batch_number"], record["manufacturer"], donation_id),
        )
        if photos:
            conn.execute("DELETE FROM donation_photos WHERE donation_id = ?", (donation_id,))
            conn.executemany("INSERT INTO donation_photos (donation_id, image, created_at) VALUES (?, ?, ?)",
                             [(donation_id, img, record["created_at"]) for img in photos])


def get_donation(donation_id):
    with get_connection() as conn:
        row = conn.execute(
            f"""SELECT {DONATION_COLUMNS}, o.name AS organization_name, a.display_name AS vendor_name
                FROM donations d LEFT JOIN organizations o ON o.id = d.organization_id
                JOIN accounts a ON a.id = d.vendor_account_id WHERE d.id = ?""",
            (donation_id,),
        ).fetchone()
    return dict(row) if row else None


def list_donations(statuses=None, city=None, org_id=None, vendor_id=None):
    query = f"""
        SELECT {DONATION_COLUMNS}, o.name AS organization_name, a.display_name AS vendor_name,
               (SELECT COUNT(*) FROM donation_photos p WHERE p.donation_id = d.id) AS photo_count
        FROM donations d LEFT JOIN organizations o ON o.id = d.organization_id
        JOIN accounts a ON a.id = d.vendor_account_id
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
    if vendor_id is not None:
        query += " AND d.vendor_account_id = ?"
        params.append(vendor_id)
    query += " ORDER BY d.expiry_month ASC, d.id DESC"
    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()
    return [dict(r) for r in rows]


def list_photos(donation_id):
    with get_connection() as conn:
        rows = conn.execute("SELECT image FROM donation_photos WHERE donation_id = ? ORDER BY id",
                            (donation_id,)).fetchall()
    return [r["image"] for r in rows]


def transition_donation(donation_id, new_status, actor_label, note, when,
                        organization_id=None, request_id=None, clear_assignment=False, review_note=None):
    """Atomically move a donation to `new_status` if the workflow allows it."""
    with get_connection() as conn:
        row = conn.execute("SELECT status FROM donations WHERE id = ?", (donation_id,)).fetchone()
        if row is None:
            raise ValueError("Item not found.")
        old = row["status"]
        if new_status not in DONATION_TRANSITIONS.get(old, set()):
            raise ValueError(f"That change is not allowed while the item is {old.replace('_', ' ').lower()}.")
        sets, params = ["status = ?", "updated_at = ?"], [new_status, when]
        if clear_assignment:
            sets += ["organization_id = NULL", "request_id = NULL"]
        if organization_id is not None:
            sets += ["organization_id = ?", "request_id = ?"]
            params += [organization_id, request_id]
        if review_note is not None:
            sets.append("review_note = ?")
            params.append(review_note)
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
        rows = conn.execute("SELECT status, COUNT(*) AS n FROM donations GROUP BY status").fetchall()
    return {r["status"]: r["n"] for r in rows}


# ---- issues & returns ------------------------------------------------------
def create_issue(record):
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO issues (donation_id, reporter_account_id, reporter_role, kind, category, description,
                                status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, 'OPEN', ?)
            """,
            (record["donation_id"], record["reporter_account_id"], record["reporter_role"], record["kind"],
             record["category"], record["description"], record["created_at"]),
        )
        return cur.lastrowid


def list_issues(status=None, donation_id=None, reporter_id=None):
    query = """
        SELECT i.*, d.reference_code, d.medicine_name, d.status AS donation_status, a.display_name AS reporter_name
        FROM issues i JOIN donations d ON d.id = i.donation_id JOIN accounts a ON a.id = i.reporter_account_id
        WHERE 1 = 1
    """
    params = []
    for column, value in (("i.status", status), ("i.donation_id", donation_id),
                          ("i.reporter_account_id", reporter_id)):
        if value is not None:
            query += f" AND {column} = ?"
            params.append(value)
    with get_connection() as conn:
        rows = conn.execute(query + " ORDER BY i.id DESC", params).fetchall()
    return [dict(r) for r in rows]


def get_issue(issue_id):
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM issues WHERE id = ?", (issue_id,)).fetchone()
    return dict(row) if row else None


def close_issue(issue_id, status, admin_note, when):
    if status not in ISSUE_STATUSES or status == "OPEN":
        raise ValueError("Unsupported issue status.")
    with get_connection() as conn:
        cur = conn.execute(
            "UPDATE issues SET status = ?, admin_note = ?, resolved_at = ? WHERE id = ? AND status = 'OPEN'",
            (status, admin_note, when, issue_id),
        )
        if cur.rowcount == 0:
            raise ValueError("That issue is already closed.")
