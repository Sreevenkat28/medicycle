from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from data import repository
from services import auth_service, ngo_service
from tests.helpers import (ADMIN_EMAIL, ADMIN_PASSWORD, PASSWORD, admin, org_account, stocked, submit, vendor)

ROOT = Path(__file__).resolve().parent.parent
PAGES = {"home": "What's available where you live.", "explore": "See what's out there.",
         "information": "Everything you need to know.", "account": "Hi, Vendor One."}


def open_app(account_id=None, page=None, dark=False):
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30)
    if account_id:
        at.session_state["account_id"] = account_id
    at.session_state["dark_mode"] = dark
    at.run()
    if page:
        at.switch_page(f"pages/{page}.py").run()
    assert not at.exception, at.exception
    return at


def md(at):
    return " ".join(m.value for m in at.markdown)


def text(elements):
    return " ".join(e.value for e in elements)


def enter_code(at, outbox):
    """Finish the emailed-code step with the last code sent."""
    assert "account_id" not in at.session_state  # the password alone signs nobody in
    at.text_input(key="acct_otp").set_value(outbox[-1][1])
    button(at, "acct_otp_btn").click().run()
    assert not at.exception, at.exception


def button(at, key):
    return next(b for b in at.button if b.key == key)


# ---- every page, every kind of account ---------------------------------------------
@pytest.mark.parametrize("dark", [False, True])
@pytest.mark.parametrize("name", PAGES)
def test_pages_render_without_fake_content(name, dark):
    at = open_app(vendor(), page=name, dark=dark)
    assert "MediCycle never handles medicine" in md(at) and PAGES[name] in md(at)
    for word in ("fictional", "sample org", "prototype", "demo"):
        assert word not in md(at).lower(), word


@pytest.mark.parametrize("name", ["home", "explore", "vendor", "organization", "admin", "information"])
def test_everything_is_locked_until_sign_in(name):
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30)
    at.session_state["_goto"] = f"pages/{name}.py"
    at.run()
    assert not at.exception and "Welcome to MediCycle." in md(at)
    assert [t.label for t in at.tabs][:3] == ["Vendor", "Organization", "Admin"]


def test_dark_toggle_in_top_bar():
    at = open_app(dark=True)
    assert at.toggle(key="dark_mode").value is True
    light = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30)
    light.run()
    assert light.toggle(key="dark_mode").value is False and not light.exception


def test_home_has_seven_scene_story():
    at = open_app()
    html = "".join(str(getattr(e, "proto", "")) for e in at.main) + str(at._tree)
    for line in ("It starts in a", "Checked <span", "To people who", "DONATION CARD"):
        assert line in html


def test_role_pages_need_sign_in():
    at = open_app(page="account")
    assert [t.label for t in at.tabs][:3] == ["Vendor", "Organization", "Admin"]
    v = vendor()
    at = open_app(v, page="vendor")
    assert "List an item" in [t.label for t in at.tabs]


def test_sign_up_vendor_through_ui(outbox):
    at = open_app(page="account")
    at.text_input(key="acct_new_vendor_email").set_value("new@example.com")
    at.text_input(key="acct_new_vendor_user").set_value("newvendor")
    at.text_input(key="acct_new_vendor_name").set_value("New Vendor")
    at.text_input(key="acct_new_vendor_pw").set_value(PASSWORD)
    at.text_input(key="acct_new_vendor_pw2").set_value(PASSWORD)
    button(at, "acct_new_vendor_create").click().run()
    assert repository.get_account_auth("newvendor") is None  # nothing saved before the code
    enter_code(at, outbox)
    acct = repository.get_account_auth("newvendor")
    assert acct and acct["is_vendor"] == 1 and acct["is_org"] == 0
    assert at.session_state["account_id"] == acct["id"]


def test_sign_up_vendor_and_organization_in_one_account(outbox):
    at = open_app(page="account")
    p = "acct_new_vendor"
    at.checkbox(key=f"{p}_also").check().run()
    at.text_input(key=f"{p}_email").set_value("both@example.com")
    at.text_input(key=f"{p}_user").set_value("both")
    at.text_input(key=f"{p}_name").set_value("Both Roles")
    at.text_input(key=f"{p}_pw").set_value(PASSWORD)
    at.text_input(key=f"{p}_pw2").set_value(PASSWORD)
    at.text_input(key=f"{p}_org_name").set_value("Riverside Clinic")
    at.text_area(key=f"{p}_org_desc").set_value("Free clinic.")
    at.text_area(key=f"{p}_org_accepts").set_value("Sealed medicines.")
    button(at, f"{p}_create").click().run()
    enter_code(at, outbox)
    acct = repository.get_account_auth("both")
    assert acct["is_vendor"] == 1 and acct["is_org"] == 1
    assert repository.get_organization_for_account(acct["id"])["verification"] == "pending"


def test_sign_in_and_wrong_password(outbox):
    repository.set_account_email(vendor(), "vendor1@example.com")
    at = open_app(page="account")
    at.text_input(key="acct_vendor_user").set_value("vendor1")
    at.text_input(key="acct_vendor_pw").set_value("wrong-password")
    button(at, "acct_vendor_login").click().run()
    assert "don't match" in text(at.error)
    at.text_input(key="acct_vendor_user").set_value("vendor1")
    at.text_input(key="acct_vendor_pw").set_value(PASSWORD)
    button(at, "acct_vendor_login").click().run()
    enter_code(at, outbox)
    assert at.session_state["account_id"] == repository.get_account_auth("vendor1")["id"]


def test_admin_sign_in_through_ui(monkeypatch, outbox):
    admin(monkeypatch)
    at = open_app(page="account")
    at.text_input(key="acct_admin_user").set_value(ADMIN_EMAIL)
    at.text_input(key="acct_admin_pw").set_value(ADMIN_PASSWORD)
    button(at, "acct_admin_login").click().run()
    enter_code(at, outbox)
    assert repository.get_account(at.session_state["account_id"])["is_admin"] == 1


# ---- roles and admin views -------------------------------------------------------------
def nav_can_open(at, page):
    """Whether the page is loaded for this account: other targets fall back to My account."""
    at.session_state["_goto"] = f"pages/{page}.py"
    at.run()
    assert not at.exception, at.exception
    return "Your roles and where to go next." not in md(at)


@pytest.mark.parametrize("role", ["vendor", "organization"])
def test_accounts_open_only_their_own_pages(role):
    acct = vendor() if role == "vendor" else org_account()[0]
    for page in ("vendor", "organization", "admin"):
        assert nav_can_open(open_app(acct), page) == (page == role), page


def as_admin(monkeypatch, view):
    at = open_app(admin(monkeypatch))
    if view != "Admin":
        at.selectbox(key="admin_view_pick").select(view).run()
    assert not at.exception, at.exception
    return at


@pytest.mark.parametrize("view", ["Admin", "Organization", "Vendor"])
def test_admin_sees_one_view_at_a_time(monkeypatch, view):
    menus, original = [], st.navigation
    monkeypatch.setattr(st, "navigation", lambda pages, **kw: menus.append([p.title for p in pages])
                        or original(pages, **kw))
    at = as_admin(monkeypatch, view)
    at.switch_page("pages/explore.py").run()  # the view has to survive a page change
    assert menus[-1] == ["Home", "Explore", view, "Information", "My account"]


@pytest.mark.parametrize("view", ["Admin", "Organization", "Vendor"])
@pytest.mark.parametrize("role", ["vendor", "organization", "admin"])
def test_admin_opens_any_role_from_my_account(monkeypatch, view, role):
    at = as_admin(monkeypatch, view)
    at.switch_page("pages/account.py").run()
    button(at, f"acct_open_{role}").click().run()
    assert not at.exception and "Your roles and where to go next." not in md(at)


@pytest.mark.parametrize("view", ["Admin", "Organization", "Vendor"])
def test_home_main_button_works_in_every_admin_view(monkeypatch, view):
    at = as_admin(monkeypatch, view)
    at.switch_page("pages/home.py").run()
    next(b for b in at.button if (b.key or "").startswith("home_cta_") and b.key != "home_cta_explore").click().run()
    assert not at.exception and "Your roles and where to go next." not in md(at)


def test_sign_out_locks_the_app_again():
    at = open_app(vendor())
    button(at, "acct_signout").click().run()
    assert not at.exception and "account_id" not in at.session_state and "Welcome to MediCycle." in md(at)


# ---- vendor -----------------------------------------------------------------------
def test_vendor_form_requires_photo():
    at = open_app(vendor(), page="vendor")
    at.text_input(key="ven_medicine").set_value("Cetirizine")
    at.text_input(key="ven_expiry").set_value("2030-01").run()
    assert "Cetirizine" in md(at)
    for k in ("sealed", "room_temp", "not_controlled", "not_recalled"):
        at.toggle(key=f"ven_decl_{k}").set_value(True)
    button(at, "ven_submit").click().run()
    assert "photo" in text(at.error)
    assert repository.list_donations() == []


def test_vendor_sees_items_status_and_admin_note(monkeypatch):
    a = admin(monkeypatch)
    v = vendor()
    did = submit(v)["donation_id"]
    from services import admin_service
    admin_service.reject_item(a, did, "Expiry not readable")
    at = open_app(v, page="vendor")
    assert "Expiry not readable" in text(at.warning)
    assert "Not approved" in md(at)


def test_vendor_report_return_through_ui(monkeypatch):
    a = admin(monkeypatch)
    v = vendor()
    did = stocked(a, v)
    at = open_app(v, page="vendor")
    p = f"ven_rep_{did}"
    at.radio(key=f"{p}_kind").set_value("return")
    at.text_area(key=f"{p}_desc").set_value("Recalled batch")
    button(at, f"{p}_send").click().run()
    issues = repository.list_issues(donation_id=did)
    assert len(issues) == 1 and issues[0]["kind"] == "return"


# ---- organization ----------------------------------------------------------------
def test_unverified_org_sees_banner():
    acct, _ = org_account(verified=False)
    at = open_app(acct, page="organization")
    assert "verifying your organization" in text(at.warning)


def test_org_claims_from_stock(monkeypatch):
    a = admin(monkeypatch)
    did = stocked(a)
    acct, org = org_account()
    at = open_app(acct, page="organization")
    button(at, f"org_claim_{did}").click().run()
    assert "Claimed" in text(at.success)
    d = repository.get_donation(did)
    assert d["status"] == "ACCEPTED" and d["organization_id"] == org


def test_org_post_request():
    acct, org = org_account()
    at = open_app(acct, page="organization")
    at.text_input(key="org_req_med").set_value("Oral rehydration salts")
    at.button(key="FormSubmitter:org_request_form-Post request").click().run()
    assert "Request posted." in text(at.success)
    assert repository.list_requests("OPEN", org)[0]["medicine_name"] == "Oral rehydration salts"


# ---- admin -------------------------------------------------------------------------
def test_admin_approves_after_checklist(monkeypatch):
    a = admin(monkeypatch)
    did = submit()["donation_id"]
    at = open_app(a, page="admin")
    assert button(at, f"adm_approve_{did}").disabled
    for i in range(5):
        at.checkbox(key=f"adm_chk_{did}_{i}").check()
    at.run()
    button(at, f"adm_approve_{did}").click().run()
    assert repository.get_donation(did)["status"] == "LISTED"


def test_admin_verifies_org_and_resolves_return(monkeypatch):
    a = admin(monkeypatch)
    _, org = org_account(verified=False)
    v = vendor()
    did = stocked(a, v)
    from services import issue_service
    iid = issue_service.report(v, did, "vendor", "return", "Other", "Changed my mind")["issue_id"]
    at = open_app(a, page="admin")
    button(at, f"adm_org_ok_{org}").click().run()
    assert repository.get_organization(org)["verification"] == "verified"
    at.text_input(key=f"adm_issue_note_{iid}").set_value("OK")
    button(at, f"adm_issue_ok_{iid}").click().run()
    assert repository.get_donation(did)["status"] == "RETURNED"


def test_non_admin_cannot_use_admin_page():
    v = vendor()
    at = AppTest.from_file(str(ROOT / "pages" / "admin.py"), default_timeout=30)
    at.session_state["account_id"] = v
    at.run()
    assert "Only admins" in text(at.error)


# ---- explore -----------------------------------------------------------------------
def test_directory_is_real_and_country_first():
    at = open_app(vendor(), page="explore")
    at.selectbox(key="org_city").select("Paris, France").run()
    titles = [m.value for m in at.markdown if "mc-card-title" in m.value]
    assert "Cyclamed" in titles[0]
    at.radio(key="org_kind").set_value("Accepts donations").run()
    assert "Cyclamed" not in md(at) and "SIRUM" in md(at)


def test_unverified_orgs_hidden_from_public():
    org_account("hidden", "Hidden Clinic", verified=False)
    org_account("shown", "Shown Clinic")
    at = open_app(vendor(), page="explore")
    at.radio(key="org_kind").set_value("On MediCycle").run()
    assert "Shown Clinic" in md(at) and "Hidden Clinic" not in md(at)


def test_public_stock_shows_only_checked_items(monkeypatch):
    a = admin(monkeypatch)
    stocked(a, city="Chennai, India")
    submit(name="Uncheckedmed")
    at = open_app(vendor(), page="explore")
    assert "1 item(s) in stock." in text(at.caption)
    assert "Uncheckedmed" not in md(at)


def test_needs_link_to_vendor_page():
    acct, org = org_account()
    rid = ngo_service.create_request(acct, "Cetirizine", 10, "High")["request_id"]
    v = vendor()
    at = open_app(v, page="explore")
    button(at, f"req_offer_{rid}").click().run()
    at.switch_page("pages/vendor.py").run()
    assert at.text_input(key="ven_medicine").value == "Cetirizine"


# ---- password reset ------------------------------------------------------------
def test_sign_up_shows_recovery_code_once(outbox):
    at = open_app(page="account")
    p = "acct_new_vendor"
    for k, v in (("email", "code@example.com"), ("user", "codeuser"), ("name", "Code User"), ("pw", PASSWORD), ("pw2", PASSWORD)):
        at.text_input(key=f"{p}_{k}").set_value(v)
    button(at, f"{p}_create").click().run()
    enter_code(at, outbox)
    assert "Save your recovery code" in md(at)
    code = at.code[0].value
    assert len(code) == 19
    button(at, "acct_code_done").click().run()
    assert "Save your recovery code" not in md(at)


def test_forgot_password_through_ui():
    code = auth_service.sign_up("forgetful", "Forgetful", PASSWORD, PASSWORD, True, False)["recovery_code"]
    at = open_app(page="account")
    p = "acct_vendor_forgot"
    at.text_input(key=f"{p}_user").set_value("forgetful")
    at.text_input(key=f"{p}_code").set_value(code)
    at.text_input(key=f"{p}_pw").set_value("a-new-password-1")
    at.text_input(key=f"{p}_pw2").set_value("a-new-password-1")
    button(at, f"{p}_btn").click().run()
    assert "Password changed" in text(at.success)
    assert at.code[0].value != code  # a fresh recovery code is shown
    assert auth_service.sign_in("forgetful", "a-new-password-1")["ok"]


def test_change_password_through_ui():
    v = vendor()
    at = open_app(v, page="account")
    at.text_input(key="acct_cp_old").set_value(PASSWORD)
    at.text_input(key="acct_cp_new").set_value("another-password-9")
    at.text_input(key="acct_cp_new2").set_value("another-password-9")
    button(at, "acct_cp_btn").click().run()
    assert "Password changed." in text(at.success)


def test_admin_makes_reset_code_through_ui(monkeypatch):
    a = admin(monkeypatch)
    v = vendor()
    at = open_app(a, page="admin")
    at.selectbox(key="adm_reset_target").select(v)
    button(at, "adm_reset_btn").click().run()
    code = at.code[0].value
    assert auth_service.reset_password("vendor1", code, "fresh-password-77", "fresh-password-77")["ok"]
