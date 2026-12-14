from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from data import repository
from services import ngo_service
from services.expiry import months_from_now
from tests.helpers import PASSWORD, member, org_id, register

ROOT = Path(__file__).resolve().parent.parent
PAGES = {"home": "What's available where you live.", "donate": "Fill out a donation card.",
         "explore": "See what's out there.", "workspace": "Your organization workspace.",
         "information": "Everything you need to know."}


def open_page(name):
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
    at.switch_page(f"pages/{name}.py").run()
    assert not at.exception, at.exception
    return at


def md(at):
    return " ".join(m.value for m in at.markdown)


def text(elements):
    return " ".join(e.value for e in elements)


@pytest.mark.parametrize("name", PAGES)
def test_pages_render_with_strip_and_no_fake_content(name):
    at = open_page(name)
    assert "MediCycle never handles medicine" in md(at)
    assert PAGES[name] in md(at)
    lowered = md(at).lower()
    for word in ("fictional", "sample org", "prototype", "demo"):
        assert word not in lowered, word


@pytest.mark.parametrize("name", PAGES)
def test_pages_render_with_data(name):
    oid = member()
    register(organization_id=oid)
    register(months=2)
    ngo_service.create_request(oid, "ORS", 5, "High")
    open_page(name)


def test_home_has_story_and_real_numbers():
    at = open_page("home")
    assert "real donation and take-back programs" in md(at)
    html = "".join(str(getattr(e, "proto", "")) for e in at.main)
    assert "It starts in a" in html and "DONATION CARD" in html


def test_no_documentation_link_in_footer():
    at = open_page("home")
    assert "documentation" not in md(at).lower()


def test_information_has_all_tabs():
    at = open_page("information")
    assert [t.label for t in at.tabs] == ["About", "How it works", "Safety & disposal", "Sources", "FAQ",
                                          "Privacy", "Terms"]


def test_html_is_escaped_in_cards():
    register()
    with __import__("data.database", fromlist=["x"]).get_connection() as conn:
        conn.execute("UPDATE donations SET medicine_name = '<script>x</script>'")
    at = open_page("home")
    assert "<script>x</script>" not in md(at)


def fill_donation(at, name="Paracetamol", expiry=None, decl=True):
    at.text_input(key="donate_medicine").set_value(name)
    at.text_input(key="donate_expiry").set_value(expiry or months_from_now(12))
    at.number_input(key="donate_quantity").set_value(3)
    for k in ("sealed", "room_temp", "not_controlled", "not_recalled"):
        at.toggle(key=f"donate_decl_{k}").set_value(decl)
    at.run()
    at.button(key="donate_submit").click().run()


def test_live_preview_updates():
    at = open_page("donate")
    at.text_input(key="donate_medicine").set_value("Cetirizine").run()
    assert "Cetirizine" in md(at)
    at.text_input(key="donate_expiry").set_value("2020-01").run()
    assert "Already expired" in md(at)


def test_donate_success_shows_codes_and_saves():
    at = open_page("donate")
    fill_donation(at)
    assert "Registered. Reference DON-" in text(at.success)
    assert "Where you can take it." in md(at)
    assert "Manage code" in at.code[0].value
    rows = repository.list_donations()
    assert len(rows) == 1 and rows[0]["quantity"] == 3 and rows[0]["status"] == "LISTED"
    # the Track tab is pre-filled with the new codes
    assert at.text_input(key="track_ref").value == rows[0]["reference_code"]


def test_donate_without_checks_rejected():
    at = open_page("donate")
    fill_donation(at, decl=False)
    assert "Please confirm" in text(at.error)
    assert repository.list_donations() == []


def test_donate_expired_rejected():
    at = open_page("donate")
    fill_donation(at, expiry="2020-01")
    assert "past its expiry" in text(at.error)


def test_donate_with_offer_to_org():
    oid = org_id()
    at = open_page("donate")
    at.selectbox(key="donate_org").select(oid).run()
    fill_donation(at)
    assert repository.list_donations()[0]["status"] == "PENDING"


def test_track_lookup_offer_and_withdraw():
    member()
    res = register()
    at = open_page("donate")
    at.text_input(key="track_ref").set_value(res["reference_code"])
    at.text_input(key="track_code").set_value(res["manage_code"])
    at.button(key="track_find").click().run()
    assert not at.exception
    assert "Listed" in md(at)
    at.button(key="mydon_offer").click().run()
    assert "Offered to" in text(at.success)
    assert repository.get_donation_by_reference(res["reference_code"])["status"] == "PENDING"
    at.button(key="mydon_withdraw").click().run()
    assert repository.get_donation_by_reference(res["reference_code"])["status"] == "WITHDRAWN"


def test_track_wrong_code():
    res = register()
    at = open_page("donate")
    at.text_input(key="track_ref").set_value(res["reference_code"])
    at.text_input(key="track_code").set_value("bad")
    at.button(key="track_find").click().run()
    assert "do not match" in text(at.error)


def sign_in(at, oid, password=PASSWORD):
    at.selectbox(key="ngo_login_org").select(oid)
    at.text_input(key="ngo_login_pw").set_value(password)
    at.button(key="ngo_login").click().run()


def test_workspace_requires_sign_in():
    oid = member()
    at = open_page("workspace")
    assert "Join MediCycle" in md(at) and not [b for b in at.button if b.key == "ngo_logout"]
    sign_in(at, oid, "wrong-password")
    assert "don't match" in text(at.error)
    sign_in(at, oid)
    assert "Signed in as" in md(at)
    at.button(key="ngo_logout").click().run()
    assert "Signed in as" not in md(at)


def test_workspace_join_creates_member_and_signs_in():
    at = open_page("workspace")
    at.text_input(key="ngo_join_name").set_value("Riverside Free Clinic")
    at.text_area(key="ngo_join_desc").set_value("Free clinic for families.")
    at.text_area(key="ngo_join_accepts").set_value("Sealed over-the-counter medicines.")
    at.text_input(key="ngo_join_pw").set_value(PASSWORD)
    at.text_input(key="ngo_join_pw2").set_value(PASSWORD)
    at.button(key="ngo_join").click().run()
    assert "Welcome to MediCycle" in text(at.success)
    org = next(o for o in repository.list_organizations(source="member"))
    assert org["name"] == "Riverside Free Clinic" and "Signed in as" in md(at)


def test_workspace_accept_and_complete():
    res = register(organization_id=org_id())
    d = repository.get_donation_by_reference(res["reference_code"])
    at = open_page("workspace")
    sign_in(at, org_id())
    at.button(key=f"ngo_accept_{d['id']}").click().run()
    assert "ACCEPTED" in text(at.success)
    at.button(key=f"ngo_complete_{d['id']}").click().run()
    assert repository.get_donation(d["id"])["status"] == "COMPLETED"


def test_workspace_post_request():
    oid = org_id()
    at = open_page("workspace")
    sign_in(at, oid)
    at.text_input(key="ngo_req_med").set_value("Oral rehydration salts")
    at.button(key="FormSubmitter:ngo_request_form-Post request").click().run()
    assert "Request posted." in text(at.success)
    assert repository.list_requests("OPEN", org_id())[0]["medicine_name"] == "Oral rehydration salts"


def test_needs_offer_prefills_donate_form():
    rid = ngo_service.create_request(org_id(), "Cetirizine", 10, "High")["request_id"]
    at = open_page("explore")
    at.button(key=f"req_offer_{rid}").click().run()
    assert not at.exception
    # AppTest does not keep a script-driven switch_page across reruns; a browser does.
    at.switch_page("pages/donate.py").run()
    assert at.text_input(key="donate_medicine").value == "Cetirizine"
    assert "Cetirizine" in text(at.info)
    fill_donation(at, name="Cetirizine")
    d = repository.list_donations()[0]
    assert d["status"] == "PENDING" and d["request_id"] == rid


def test_org_card_donate_preselects_member_org():
    oid = member("Chennai Care", city="Chennai, India")
    at = open_page("explore")
    at.button(key=f"org_donate_{oid}").click().run()
    at.switch_page("pages/donate.py").run()
    assert at.selectbox(key="donate_org").value == oid


def test_directory_is_real_and_country_first():
    at = open_page("explore")
    at.selectbox(key="org_city").select("Paris, France").run()
    titles = [m.value for m in at.markdown if "mc-card-title" in m.value]
    assert "Cyclamed" in titles[0]
    assert "Visit their website" in " ".join(b.label for b in at.get("link_button"))
    at.radio(key="org_kind").set_value("Accepts donations").run()
    assert "Cyclamed" not in md(at) and "SIRUM" in md(at)
    at.text_input(key="org_search").set_value("zzz").run()
    assert "Nothing matches" in text(at.info)


def test_availability_filters():
    register(city="Chennai, India")
    register()
    at = open_page("explore")
    assert "2" in md(at)
    at.selectbox(key="avail_city").select("Chennai, India").run()
    assert "1 listing(s)." in text(at.caption)


def test_program_without_website_links_to_report():
    at = open_page("explore")
    at.selectbox(key="org_city").select("Kochi, India").run()
    labels = [b.label for b in at.get("link_button")]
    assert labels[0] == "Read about it ↗"
