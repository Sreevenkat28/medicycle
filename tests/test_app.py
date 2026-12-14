from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from data import repository
from services import ngo_service
from services.expiry import months_from_now
from tests.helpers import org_id, register

ROOT = Path(__file__).resolve().parent.parent
PAGES = ["home", "how_it_works", "donate", "my_donation", "ngo_directory", "requests_board",
         "availability", "expiry_tracker", "ngo_workspace", "about", "safety_disposal",
         "help_faq", "privacy", "terms"]


def open_page(name, seed=False, monkeypatch=None):
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
    at.switch_page(f"pages/{name}.py").run()
    assert not at.exception, at.exception
    return at


def text(elements):
    return " ".join(e.value for e in elements)


@pytest.mark.parametrize("name", PAGES)
def test_pages_render_empty(name):
    at = open_page(name)
    assert "PROTOTYPE" in text(at.warning) and len(at.title) == 1


@pytest.mark.parametrize("name", PAGES)
def test_pages_render_with_sample_data(name, monkeypatch):
    monkeypatch.setenv("MEDICYCLE_SEED_SAMPLES", "true")
    at = open_page(name)
    assert len(at.title) == 1


def fill_donation(at, name="Paracetamol", expiry=None, decl=True):
    at.text_input(key="donate_medicine").set_value(name)
    at.text_input(key="donate_expiry").set_value(expiry or months_from_now(12))
    at.number_input(key="donate_quantity").set_value(3)
    for k in ("sealed", "room_temp", "not_controlled", "not_recalled"):
        at.checkbox(key=f"donate_decl_{k}").set_value(decl)
    at.button(key="FormSubmitter:donate_form-Register donation").click().run()


def test_donate_success_shows_codes_and_saves():
    at = open_page("donate")
    fill_donation(at)
    assert "Donation registered" in text(at.success)
    assert "Manage code" in at.code[0].value
    rows = repository.list_donations()
    assert len(rows) == 1 and rows[0]["quantity"] == 3 and rows[0]["status"] == "LISTED"


def test_donate_without_declarations_rejected():
    at = open_page("donate")
    fill_donation(at, decl=False)
    assert "Please confirm" in text(at.error)
    assert repository.list_donations() == []


def test_donate_expired_rejected():
    at = open_page("donate")
    fill_donation(at, expiry="2020-01")
    assert "past its expiry" in text(at.error)


def test_donate_with_offer_to_org():
    at = open_page("donate")
    at.selectbox(key="donate_org").select(org_id())
    fill_donation(at)
    assert repository.list_donations()[0]["status"] == "PENDING"


def test_my_donation_lookup_offer_and_withdraw():
    res = register()
    at = open_page("my_donation")
    at.text_input(key="mydon_ref_input").set_value(res["reference_code"])
    at.text_input(key="mydon_code_input").set_value(res["manage_code"])
    at.button(key="FormSubmitter:lookup_form-Find my donation").click().run()
    assert not at.exception
    assert "LISTED" in " ".join(m.value for m in at.markdown)
    at.button(key="mydon_offer").click().run()
    assert "Offered to" in text(at.success)
    assert repository.get_donation_by_reference(res["reference_code"])["status"] == "PENDING"
    at.button(key="mydon_withdraw").click().run()
    assert repository.get_donation_by_reference(res["reference_code"])["status"] == "WITHDRAWN"


def test_my_donation_wrong_code():
    res = register()
    at = open_page("my_donation")
    at.text_input(key="mydon_ref_input").set_value(res["reference_code"])
    at.text_input(key="mydon_code_input").set_value("bad")
    at.button(key="FormSubmitter:lookup_form-Find my donation").click().run()
    assert "do not match" in text(at.error)


def test_workspace_accept_and_complete():
    res = register(organization_id=org_id())
    d = repository.get_donation_by_reference(res["reference_code"])
    at = open_page("ngo_workspace")
    at.selectbox(key="ngo_org").select(org_id()).run()
    at.button(key=f"ngo_accept_{d['id']}").click().run()
    assert "ACCEPTED" in text(at.success)
    at.button(key=f"ngo_complete_{d['id']}").click().run()
    assert repository.get_donation(d["id"])["status"] == "COMPLETED"


def test_workspace_post_request():
    at = open_page("ngo_workspace")
    at.selectbox(key="ngo_org").select(org_id()).run()
    at.text_input(key="ngo_req_med").set_value("Oral rehydration salts")
    at.button(key="FormSubmitter:ngo_request_form-Post request").click().run()
    assert "Request posted." in text(at.success)
    assert repository.list_requests("OPEN", org_id())[0]["medicine_name"] == "Oral rehydration salts"


def test_requests_board_offer_prefills_donate_form():
    rid = ngo_service.create_request(org_id(), "Cetirizine", 10, "High")["request_id"]
    at = open_page("requests_board")
    at.button(key=f"req_offer_{rid}").click().run()
    assert not at.exception
    assert at.title[0].value == "Register a Donation"
    # AppTest does not keep a script-driven switch_page across reruns; a browser does.
    at.switch_page("pages/donate.py").run()
    assert at.text_input(key="donate_medicine").value == "Cetirizine"
    assert "Cetirizine" in text(at.info)
    fill_donation(at, name="Cetirizine")
    d = repository.list_donations()[0]
    assert d["status"] == "PENDING" and d["request_id"] == rid


def test_directory_nearest_first_and_empty_state():
    at = open_page("ngo_directory")
    at.selectbox(key="dir_city").select("Chennai").run()
    assert at.subheader[0].value == "Sample Seva Collective"
    at.text_input(key="dir_search").set_value("zzz").run()
    assert "No organizations match" in text(at.info)


def test_availability_filters():
    register(city="Chennai")
    register(city="Hyderabad")
    at = open_page("availability")
    assert {m.label: m.value for m in at.metric}["Listings"] == "2"
    at.selectbox(key="avail_city").select("Chennai").run()
    assert "1 listing(s)." in " ".join(m.value for m in at.markdown)
