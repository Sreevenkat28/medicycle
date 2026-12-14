import sqlite3

import pytest

from data import repository
from data.database import get_connection, initialize_database
from services.workflow import DONATION_STATUSES, DONATION_TRANSITIONS

NOW = "2026-12-14T00:00:00+00:00"


def make(ref="DON-T0000001"):
    return repository.create_donation({
        "reference_code": ref, "manage_hash": "h", "medicine_name": "X", "strength": "",
        "dosage_form": "Tablet", "quantity": 1, "city": "Hyderabad", "expiry_month": "2030-01",
        "created_at": NOW,
    })


def test_orgs_seeded_fictional_and_idempotent():
    orgs = repository.list_organizations()
    assert len(orgs) == 8 and all("FICTIONAL" in o["verification_label"] for o in orgs)
    initialize_database()
    assert len(repository.list_organizations()) == 8


def test_create_records_event():
    d = make()
    assert repository.get_donation(d)["status"] == "LISTED"
    ev = repository.list_donation_events(d)
    assert len(ev) == 1 and ev[0]["new_status"] == "LISTED"


def test_unique_reference():
    make("DON-SAME")
    with pytest.raises(sqlite3.IntegrityError):
        make("DON-SAME")


@pytest.mark.parametrize("sql", [
    "INSERT INTO donations (reference_code, manage_hash, medicine_name, dosage_form, quantity, city,"
    " expiry_month, status, created_at, updated_at) VALUES ('A','h','x','t',1,'c','2030-01','APPROVED','n','n')",
    "INSERT INTO donations (reference_code, manage_hash, medicine_name, dosage_form, quantity, city,"
    " expiry_month, created_at, updated_at) VALUES ('B','h','x','t',0,'c','2030-01','n','n')",
    "INSERT INTO donations (reference_code, manage_hash, medicine_name, dosage_form, quantity, city,"
    " expiry_month, created_at, updated_at, is_demo) VALUES ('C','h','x','t',1,'c','2030-01','n','n',0)",
    "INSERT INTO donation_events (donation_id, new_status, actor_label, note, created_at) VALUES (999,'LISTED','a','b','c')",
])
def test_constraints(sql):
    with pytest.raises(sqlite3.IntegrityError):
        with get_connection() as conn:
            conn.execute(sql)


PATH = {"LISTED": [], "PENDING": ["PENDING"], "ACCEPTED": ["PENDING", "ACCEPTED"],
        "DECLINED": ["PENDING", "DECLINED"], "COMPLETED": ["PENDING", "ACCEPTED", "COMPLETED"],
        "WITHDRAWN": ["WITHDRAWN"], "EXPIRED": ["EXPIRED"]}


@pytest.mark.parametrize("old", DONATION_STATUSES)
@pytest.mark.parametrize("new", DONATION_STATUSES)
def test_every_transition(old, new):
    d = make()
    org = repository.list_organizations()[0]["id"]
    for s in PATH[old]:
        repository.transition_donation(d, s, "T", "n", NOW, organization_id=org if s == "PENDING" else None)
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
    repository.transition_donation(d, "PENDING", "T", "n", NOW, organization_id=org)
    repository.transition_donation(d, "DECLINED", "T", "n", NOW)
    repository.transition_donation(d, "LISTED", "T", "n", NOW, clear_assignment=True)
    assert repository.get_donation(d)["organization_id"] is None


def test_requests_crud_and_org_scope():
    o1, o2 = [o["id"] for o in repository.list_organizations()[:2]]
    rid = repository.create_request(o1, "ORS", 5, "High", "", NOW)
    assert repository.list_requests("OPEN")[0]["id"] == rid
    with pytest.raises(ValueError):
        repository.set_request_status(rid, o2, "CLOSED")  # other org cannot close it
    repository.set_request_status(rid, o1, "FULFILLED")
    assert repository.list_requests("OPEN") == []


def test_list_filters():
    a, b = make("DON-A"), make("DON-B")
    org = repository.list_organizations()[0]["id"]
    repository.transition_donation(b, "PENDING", "T", "n", NOW, organization_id=org)
    assert [d["id"] for d in repository.list_donations(["LISTED"])] == [a]
    assert [d["id"] for d in repository.list_donations(org_id=org)] == [b]
    assert repository.count_by_status() == {"LISTED": 1, "PENDING": 1}
