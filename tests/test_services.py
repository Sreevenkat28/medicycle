import sqlite3

from data import repository
from data.seed import seed_sample_inquiries
from services import inquiry_service, review_service
from services.programs import search_programs, service_areas

GOOD = ("Fictional sample X", "Sample Community Program A", "1–5 (demo)",
        "2030-06", "Fictional unopened example", True)


def test_valid_submission_creates_one_row_and_reference():  # T-007
    result = inquiry_service.submit_demo_inquiry(*GOOD)
    assert result["ok"] and result["reference_code"].startswith("DEMO-")
    rows = repository.list_demo_inquiries()
    assert len(rows) == 1 and rows[0]["reference_code"] == result["reference_code"]


def test_empty_submission_creates_no_row():  # T-005
    result = inquiry_service.submit_demo_inquiry("", "", "", "", "", False)
    assert not result["ok"] and len(result["errors"]) >= 5
    assert repository.list_demo_inquiries() == []


def test_missing_acknowledgement_rejected():  # T-006
    args = GOOD[:-1] + (False,)
    assert not inquiry_service.submit_demo_inquiry(*args)["ok"]
    assert repository.list_demo_inquiries() == []


def test_invalid_expiry_creates_no_row():  # T-008
    args = (GOOD[0], GOOD[1], GOOD[2], "2030-99", GOOD[4], True)
    assert not inquiry_service.submit_demo_inquiry(*args)["ok"]
    assert repository.list_demo_inquiries() == []


def test_unknown_program_rejected():
    args = (GOOD[0], "Not A Real Program", *GOOD[2:])
    assert not inquiry_service.submit_demo_inquiry(*args)["ok"]


def test_reference_codes_are_unique():
    codes = {inquiry_service.submit_demo_inquiry(*GOOD)["reference_code"] for _ in range(5)}
    assert len(codes) == 5


def test_database_unavailable_gives_safe_message(monkeypatch):  # T-011
    def boom(_record):
        raise sqlite3.OperationalError("unable to open database file /secret/path")
    monkeypatch.setattr(inquiry_service, "create_demo_inquiry", boom)
    result = inquiry_service.submit_demo_inquiry(*GOOD)
    assert not result["ok"]
    assert result["errors"] == [inquiry_service.UNAVAILABLE_MESSAGE]
    assert "secret" not in str(result)


def test_unexpected_error_gives_safe_message(monkeypatch):
    monkeypatch.setattr(inquiry_service, "create_demo_inquiry", lambda r: 1 / 0)
    result = inquiry_service.submit_demo_inquiry(*GOOD)
    assert result["errors"] == [inquiry_service.UNEXPECTED_MESSAGE]


def test_form_contents_are_not_logged(caplog):
    caplog.set_level("DEBUG")
    inquiry_service.submit_demo_inquiry("Fictional unique-label-zzz", *GOOD[1:])
    assert "unique-label-zzz" not in caplog.text


def test_change_status_records_event():  # T-009
    inquiry_service.submit_demo_inquiry(*GOOD)
    inquiry_id = repository.list_demo_inquiries()[0]["id"]
    out = review_service.change_status(inquiry_id, "UNDER_REVIEW", "looking")
    assert out["ok"]
    events = repository.list_status_events(inquiry_id)
    assert events[0]["new_status"] == "UNDER_REVIEW" and events[0]["actor_label"] == "DEMO_ADMIN"
    assert events[0]["note"] == "looking"


def test_change_status_rejects_bad_transition_with_message():
    inquiry_service.submit_demo_inquiry(*GOOD)
    inquiry_id = repository.list_demo_inquiries()[0]["id"]
    out = review_service.change_status(inquiry_id, "REFERRED", "")
    assert not out["ok"] and "not allowed" in out["message"]


def test_blank_note_gets_default_and_long_note_rejected():
    inquiry_service.submit_demo_inquiry(*GOOD)
    inquiry_id = repository.list_demo_inquiries()[0]["id"]
    assert not review_service.change_status(inquiry_id, "UNDER_REVIEW", "x" * 500)["ok"]
    assert review_service.change_status(inquiry_id, "UNDER_REVIEW", "  ")["ok"]
    assert repository.list_status_events(inquiry_id)[0]["note"] == "Demo review action"


def test_seed_inserts_once_with_varied_statuses():
    seed_sample_inquiries()
    seed_sample_inquiries()
    rows = repository.list_demo_inquiries()
    assert len(rows) == 3
    assert {r["status"] for r in rows} == {"NEW", "UNDER_REVIEW", "REFERRED"}


def test_directory_search_and_filter():
    programs = repository.list_programs()
    assert [p["name"] for p in search_programs(programs, "program a")] == ["Sample Community Program A"]
    assert search_programs(programs, "zzz-no-match") == []
    area = service_areas(programs)[0]
    assert all(p["service_area"] == area for p in search_programs(programs, "", area))
    assert len(search_programs(programs, "  ")) == len(programs)
