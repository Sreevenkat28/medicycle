from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from data import repository

ROOT = Path(__file__).resolve().parent.parent

PAGES = [
    "pages/home.py", "pages/about.py", "pages/how_it_works.py", "pages/directory.py",
    "pages/safety_disposal.py", "pages/demo_inquiry.py", "pages/demo_dashboard.py",
    "pages/demo_review_queue.py", "pages/demo_status_history.py", "pages/help_faq.py",
    "pages/privacy.py", "pages/terms.py",
]


def app():
    return AppTest.from_file(str(ROOT / "app.py"), default_timeout=20).run()


def open_page(path):
    at = app()
    at.switch_page(path).run()
    assert not at.exception, at.exception
    return at


def texts(elements):
    return " ".join(e.value for e in elements)


@pytest.mark.parametrize("path", PAGES)
def test_every_page_renders_with_demo_banner(path):  # T-001, FR-001/002
    at = open_page(path)
    assert "DEMO ONLY" in texts(at.warning)
    assert len(at.title) == 1


def test_directory_shows_only_fictional_entries():  # T-002
    at = open_page("pages/directory.py")
    assert "FICTIONAL SAMPLE" in texts(at.error)
    assert len(at.error) == len(repository.list_programs())


def test_directory_search_match_and_empty_state():  # T-003/T-004
    at = open_page("pages/directory.py")
    at.text_input(key="directory_search").set_value("program a").run()
    assert len(at.error) == 1
    at.text_input(key="directory_search").set_value("zzz-no-match").run()
    assert "No sample programs match" in texts(at.info)


def test_directory_area_filter_and_clear():
    at = open_page("pages/directory.py")
    programs = repository.list_programs()
    area = at.selectbox(key="directory_area").options[1]
    expected = sum(p["service_area"] == area for p in programs)
    at.selectbox(key="directory_area").select(area).run()
    assert len(at.error) == expected < len(programs)
    at.button[0].click().run()
    assert len(at.error) == len(programs)


def fill_form(at, label="Fictional sample X", expiry="2030-06", ack=True):
    at.text_input(key="inquiry_sample_label").set_value(label)
    at.text_input(key="inquiry_expiry").set_value(expiry)
    at.checkbox(key="inquiry_ack").set_value(ack)
    at.button[0].click().run()


def test_empty_inquiry_shows_errors_and_creates_nothing():  # T-005
    at = open_page("pages/demo_inquiry.py")
    at.button[0].click().run()
    assert len(at.error) >= 3
    assert repository.list_demo_inquiries() == []


def test_inquiry_without_ack_rejected():  # T-006
    at = open_page("pages/demo_inquiry.py")
    fill_form(at, ack=False)
    assert "Confirm that all entered information is fictional." in texts(at.error)
    assert repository.list_demo_inquiries() == []


def test_valid_inquiry_shows_reference_and_not_accepted_notice():  # T-007
    at = open_page("pages/demo_inquiry.py")
    fill_form(at)
    assert not at.exception
    assert "Reference: DEMO-" in texts(at.success)
    assert "No medicine has been accepted" in texts(at.warning)
    assert len(repository.list_demo_inquiries()) == 1


def test_invalid_expiry_in_form():  # T-008
    at = open_page("pages/demo_inquiry.py")
    fill_form(at, expiry="2030-99")
    assert "YYYY-MM" in texts(at.error)
    assert repository.list_demo_inquiries() == []


def test_dashboard_counts_follow_data():
    at = open_page("pages/demo_dashboard.py")
    assert "No demo inquiries" in texts(at.info)
    from services.inquiry_service import submit_demo_inquiry
    submit_demo_inquiry("Fictional s", "Sample Community Program A", "1–5 (demo)",
                        "2030-06", "Fictional unopened example", True)
    at = open_page("pages/demo_dashboard.py")
    values = {m.label: m.value for m in at.metric}
    assert values["Total demo inquiries"] == "1" and values["Pending demo review"] == "1"
    assert values["Declined demo records"] == "0"


def test_review_queue_empty_state():
    at = open_page("pages/demo_review_queue.py")
    assert "No demo records" in texts(at.info)


def test_review_queue_status_change_updates_history():  # T-009
    from services.inquiry_service import submit_demo_inquiry
    submit_demo_inquiry("Fictional s", "Sample Community Program A", "1–5 (demo)",
                        "2030-06", "Fictional unopened example", True)
    at = open_page("pages/demo_review_queue.py")
    assert "DEMO ADMIN SCREEN" in texts(at.error)
    inquiry_id = repository.list_demo_inquiries()[0]["id"]
    at.selectbox(key=f"queue_new_status_{inquiry_id}").select("UNDER_REVIEW")
    at.button(key=f"queue_update_{inquiry_id}").click().run()
    assert not at.exception
    assert "Demo status updated to UNDER REVIEW" in texts(at.success)
    assert repository.get_demo_inquiry(inquiry_id)["status"] == "UNDER_REVIEW"
    assert len(repository.list_status_events(inquiry_id)) == 2


def test_closed_record_has_no_status_controls():
    from services.inquiry_service import submit_demo_inquiry
    from services.review_service import change_status
    submit_demo_inquiry("Fictional s", "Sample Community Program A", "1–5 (demo)",
                        "2030-06", "Fictional unopened example", True)
    inquiry_id = repository.list_demo_inquiries()[0]["id"]
    change_status(inquiry_id, "CLOSED", "x")
    at = open_page("pages/demo_review_queue.py")
    assert "CLOSED" in texts(at.info)
    assert len(at.button) == 0


def test_entry_point_seeds_samples_when_enabled(monkeypatch):
    monkeypatch.setenv("MEDICYCLE_SEED_SAMPLES", "true")
    at = open_page("pages/demo_dashboard.py")
    assert {m.label: m.value for m in at.metric}["Total demo inquiries"] == "3"
