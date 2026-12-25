import sqlite3

import pytest

from data import repository
from data.database import SCHEMA_VERSION, get_connection, initialize_database
from data.directory import PROGRAMS
from services.workflow import DONATION_STATUSES, DONATION_TRANSITIONS
from tests.helpers import org_account, vendor

NOW = "2026-12-14T00:00:00+00:00"


def make(ref="MED-T0000001"):
    return repository.create_donation({
        "reference_code": ref, "vendor_account_id": vendor(), "medicine_name": "X", "strength": "",
        "dosage_form": "Tablet", "quantity": 1, "city": "Hyderabad, India", "expiry_month": "2030-01",
        "batch_number": "", "manufacturer": "", "created_at": NOW,
    }, [b"img"])


def test_directory_synced_real_and_idempotent():
    orgs = repository.list_organizations()
    assert len(orgs) == len(PROGRAMS) and all(o["source"] == "directory" for o in orgs)
    assert all(o["source_url"].startswith("https://") for o in orgs)
    assert all(o["website"] == "" or o["website"].startswith("https://") for o in orgs)
    assert not any("sample" in (o["name"] + o["description"]).lower() for o in orgs)
    initialize_database()
    assert len(repository.list_organizations()) == len(PROGRAMS)


def test_password_hash_never_listed():
    org_account()
    assert all("password_hash" not in a for a in repository.list_accounts())
    assert all("password_hash" not in o for o in repository.list_organizations())


def test_old_demo_schema_is_replaced(temp_db):
    with get_connection() as conn:
        conn.execute("PRAGMA user_version = 2")
        conn.execute("CREATE TABLE IF NOT EXISTS legacy_marker (x)")
    initialize_database()
    with get_connection() as conn:
        assert conn.execute("PRAGMA user_version").fetchone()[0] == SCHEMA_VERSION
    assert len(repository.list_organizations()) == len(PROGRAMS)


def test_v3_upgrade_keeps_accounts(temp_db):
    """Upgrading from v3 only adds columns; existing accounts survive."""
    import sqlite3
    from data.database import get_db_path
    initialize_database()
    with get_connection() as conn:
        conn.execute("DROP TABLE accounts")
        conn.execute("""CREATE TABLE accounts (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT NOT NULL UNIQUE
            COLLATE NOCASE, display_name TEXT NOT NULL, password_hash TEXT NOT NULL, is_vendor INTEGER NOT NULL
            DEFAULT 0, is_org INTEGER NOT NULL DEFAULT 0, is_admin INTEGER NOT NULL DEFAULT 0, failed_logins
            INTEGER NOT NULL DEFAULT 0, locked_until TEXT, created_at TEXT NOT NULL)""")
        conn.execute("INSERT INTO accounts (username, display_name, password_hash, created_at) "
                     "VALUES ('old', 'Old', 'x', '2026-01-01')")
        conn.execute("PRAGMA user_version = 3")
    initialize_database()
    auth = repository.get_account_auth("old")
    assert auth["display_name"] == "Old" and auth["recovery_hash"] is None
    with sqlite3.connect(get_db_path()) as raw:
        assert raw.execute("PRAGMA user_version").fetchone()[0] == SCHEMA_VERSION


def test_create_records_event():
    d = make()
    assert repository.get_donation(d)["status"] == "SUBMITTED"
    ev = repository.list_donation_events(d)
    assert len(ev) == 1 and ev[0]["new_status"] == "SUBMITTED"
    assert repository.list_photos(d) == [b"img"]


def test_unique_reference():
    make("MED-SAME")
    with pytest.raises(sqlite3.IntegrityError):
        make("MED-SAME")


@pytest.mark.parametrize("sql", [
    "INSERT INTO donations (reference_code, vendor_account_id, medicine_name, dosage_form, quantity, city,"
    " expiry_month, status, created_at, updated_at) VALUES ('A',1,'x','t',1,'c','2030-01','SOLD','n','n')",
    "INSERT INTO donations (reference_code, vendor_account_id, medicine_name, dosage_form, quantity, city,"
    " expiry_month, created_at, updated_at) VALUES ('B',1,'x','t',0,'c','2030-01','n','n')",
    "INSERT INTO donations (reference_code, vendor_account_id, medicine_name, dosage_form, quantity, city,"
    " expiry_month, created_at, updated_at) VALUES ('C',999,'x','t',1,'c','2030-01','n','n')",
    "INSERT INTO accounts (username, display_name, password_hash, is_admin, created_at) VALUES ('u','d','h',2,'n')",
    "INSERT INTO organizations (name, source, kind, description, country, coverage, region, lat, lon, accepts,"
    " last_checked, created_at) VALUES ('Z','fake','donate','d','c','local','r',0,0,'a','n','n')",
    "INSERT INTO donation_events (donation_id, new_status, actor_label, note, created_at) VALUES (999,'LISTED','a','b','c')",
])
def test_constraints(sql):
    with pytest.raises(sqlite3.IntegrityError):
        with get_connection() as conn:
            conn.execute(sql)


PATH = {"SUBMITTED": [], "LISTED": ["LISTED"], "PENDING": ["LISTED", "PENDING"],
        "ACCEPTED": ["LISTED", "ACCEPTED"], "DECLINED": ["LISTED", "PENDING", "DECLINED"],
        "COMPLETED": ["LISTED", "ACCEPTED", "COMPLETED"], "REJECTED": ["REJECTED"],
        "WITHDRAWN": ["WITHDRAWN"], "RETURNED": ["LISTED", "RETURNED"], "EXPIRED": ["EXPIRED"]}


@pytest.mark.parametrize("old", DONATION_STATUSES)
@pytest.mark.parametrize("new", DONATION_STATUSES)
def test_every_transition(old, new):
    d = make()
    org = repository.list_organizations()[0]["id"]
    for s in PATH[old]:
        repository.transition_donation(d, s, "T", "n", NOW,
                                       organization_id=org if s in ("PENDING", "ACCEPTED") else None)
    n_events = len(repository.list_donation_events(d))
    if new in DONATION_TRANSITIONS[old]:
        repository.transition_donation(d, new, "T", "n", NOW)
        assert repository.get_donation(d)["status"] == new
        assert len(repository.list_donation_events(d)) == n_events + 1
    else:
        with pytest.raises(ValueError):
            repository.transition_donation(d, new, "T", "n", NOW)
        assert repository.get_donation(d)["status"] == old
        assert len(repository.list_donation_events(d)) == n_events


def test_clear_assignment_on_relist():
    d = make()
    org = repository.list_organizations()[0]["id"]
    repository.transition_donation(d, "LISTED", "T", "n", NOW)
    repository.transition_donation(d, "PENDING", "T", "n", NOW, organization_id=org)
    repository.transition_donation(d, "DECLINED", "T", "n", NOW)
    repository.transition_donation(d, "LISTED", "T", "n", NOW, clear_assignment=True)
    assert repository.get_donation(d)["organization_id"] is None


def test_requests_crud_and_org_scope():
    o1, o2 = org_account("one", "Org One")[1], org_account("two", "Org Two")[1]
    rid = repository.create_request(o1, "ORS", 5, "High", "", NOW)
    assert repository.list_requests("OPEN")[0]["id"] == rid
    with pytest.raises(ValueError):
        repository.set_request_status(rid, o2, "CLOSED")  # other org cannot close it
    repository.set_request_status(rid, o1, "FULFILLED")
    assert repository.list_requests("OPEN") == []


def test_list_filters():
    a, b = make("MED-A"), make("MED-B")
    org = repository.list_organizations()[0]["id"]
    repository.transition_donation(b, "LISTED", "T", "n", NOW)
    repository.transition_donation(b, "PENDING", "T", "n", NOW, organization_id=org)
    assert [d["id"] for d in repository.list_donations(["SUBMITTED"])] == [a]
    assert [d["id"] for d in repository.list_donations(org_id=org)] == [b]
    assert repository.count_by_status() == {"SUBMITTED": 1, "PENDING": 1}
