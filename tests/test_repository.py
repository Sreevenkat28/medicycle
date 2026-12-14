import sqlite3

import pytest

from data import repository
from data.database import get_connection
from services.workflow import STATUSES, TRANSITIONS, allowed_next

NOW = "2030-01-01T00:00:00+00:00"


def make(code="DEMO-TEST0001"):
    return repository.create_demo_inquiry({
        "reference_code": code, "sample_label": "Fictional", "program_name": "Sample Community Program A",
        "quantity_band": "1–5 (demo)", "expiry_month": "2030-06",
        "packaging_note": "Fictional unopened example", "created_at": NOW,
    })


def test_programs_are_seeded_and_fictional():
    programs = repository.list_programs()
    assert len(programs) >= 2
    assert all("FICTIONAL SAMPLE" in p["verification_label"] for p in programs)


def test_initialize_is_idempotent():
    from data.database import initialize_database
    n = len(repository.list_programs())
    initialize_database()
    assert len(repository.list_programs()) == n


def test_create_inserts_inquiry_and_creation_event():
    inquiry_id = make()
    rows = repository.list_demo_inquiries()
    assert len(rows) == 1 and rows[0]["status"] == "NEW"
    events = repository.list_status_events(inquiry_id)
    assert len(events) == 1 and events[0]["new_status"] == "NEW" and events[0]["old_status"] is None


def test_reference_codes_must_be_unique():
    make("DEMO-DUPLICATE")
    with pytest.raises(sqlite3.IntegrityError):
        make("DEMO-DUPLICATE")
    assert len(repository.list_demo_inquiries()) == 1


def test_is_demo_must_be_one():
    with pytest.raises(sqlite3.IntegrityError):
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO demo_inquiries (reference_code, sample_label, program_name, quantity_band,"
                " expiry_month, packaging_note, status, created_at, is_demo)"
                " VALUES ('X','x','x','x','x','x','NEW','x',0)"
            )


def test_status_check_constraint():
    with pytest.raises(sqlite3.IntegrityError):
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO demo_inquiries (reference_code, sample_label, program_name, quantity_band,"
                " expiry_month, packaging_note, status, created_at)"
                " VALUES ('X','x','x','x','x','x','APPROVED','x')"
            )


def test_event_requires_existing_inquiry():
    with pytest.raises(sqlite3.IntegrityError):
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO demo_status_events (inquiry_id, new_status, actor_label, note, created_at)"
                " VALUES (999, 'NEW', 'a', 'b', 'c')"
            )


def _set_status(inquiry_id, path):
    for s in path:
        repository.update_demo_status(inquiry_id, s, "DEMO_ADMIN", "n", NOW)


PATHS = {  # shortest route from NEW to each status
    "NEW": [], "UNDER_REVIEW": ["UNDER_REVIEW"], "REFERRED": ["UNDER_REVIEW", "REFERRED"],
    "DECLINED": ["DECLINED"], "CLOSED": ["CLOSED"],
}


@pytest.mark.parametrize("old", STATUSES)
@pytest.mark.parametrize("new", [s for s in STATUSES if s != "NEW"])
def test_every_transition_allowed_or_rejected(old, new):
    inquiry_id = make()
    _set_status(inquiry_id, PATHS[old])
    events_before = len(repository.list_status_events(inquiry_id))
    if new in TRANSITIONS[old]:
        repository.update_demo_status(inquiry_id, new, "DEMO_ADMIN", "n", NOW)
        assert repository.get_demo_inquiry(inquiry_id)["status"] == new
        assert len(repository.list_status_events(inquiry_id)) == events_before + 1
    else:
        with pytest.raises(ValueError, match="not allowed"):
            repository.update_demo_status(inquiry_id, new, "DEMO_ADMIN", "n", NOW)
        assert repository.get_demo_inquiry(inquiry_id)["status"] == old
        assert len(repository.list_status_events(inquiry_id)) == events_before


def test_closed_cannot_move_to_referred():  # T-010
    inquiry_id = make()
    _set_status(inquiry_id, ["CLOSED"])
    with pytest.raises(ValueError):
        repository.update_demo_status(inquiry_id, "REFERRED", "DEMO_ADMIN", "n", NOW)


def test_unsupported_status_and_missing_inquiry():
    inquiry_id = make()
    with pytest.raises(ValueError, match="Unsupported"):
        repository.update_demo_status(inquiry_id, "APPROVED", "DEMO_ADMIN", "n", NOW)
    with pytest.raises(ValueError, match="not found"):
        repository.update_demo_status(12345, "CLOSED", "DEMO_ADMIN", "n", NOW)


def test_filter_and_counts():
    a, b = make("DEMO-A"), make("DEMO-B")
    _set_status(b, ["UNDER_REVIEW"])
    assert [r["id"] for r in repository.list_demo_inquiries("UNDER_REVIEW")] == [b]
    assert repository.count_by_status() == {"NEW": 1, "UNDER_REVIEW": 1}


def test_sql_injection_text_is_stored_literally():
    code = "DEMO-X'); DROP TABLE demo_inquiries;--"
    make(code)
    assert repository.list_demo_inquiries()[0]["reference_code"] == code


def test_allowed_next_matches_spec():
    assert allowed_next("NEW") == ["UNDER_REVIEW", "DECLINED", "CLOSED"]
    assert allowed_next("CLOSED") == []
