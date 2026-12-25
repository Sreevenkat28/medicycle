import io
import sqlite3
from datetime import date

import pytest
from PIL import Image

from data import repository
from services import admin_service as adm, auth_service as auth, donation_service as ds, issue_service as iss
from services import ngo_service as ns, photos
from services.availability import summarize
from services.common import UNAVAILABLE_MESSAGE, UNEXPECTED_MESSAGE, ServiceError
from services.expiry import add_months, months_from_now
from services.geo import CITIES, distance_km, sort_by_distance
from tests.helpers import (ADMIN_EMAIL, ADMIN_PASSWORD, CITY, OK_DECL, PASSWORD, admin, directory_id, org_account,
                           org_details, photo, stocked, submit, vendor)


# ---- accounts ----------------------------------------------------------------
def test_sign_up_roles_and_sign_in():
    v = vendor()
    assert auth.roles_of(repository.get_account(v)) == ["vendor"]
    assert auth.sign_in("vendor1", PASSWORD)["ok"]
    assert not auth.sign_in("vendor1", "wrong-password")["ok"]
    stored = repository.get_account_auth("vendor1")["password_hash"]
    assert PASSWORD not in stored and stored.startswith("pbkdf2_sha256$")


def test_same_account_can_be_vendor_and_organization():
    acct, org = org_account(vendor_too=True)
    assert auth.roles_of(repository.get_account(acct)) == ["vendor", "organization"]
    assert repository.get_organization(org)["owner_account_id"] == acct


def test_only_admin_adds_a_role(monkeypatch):
    a, v = admin(monkeypatch), vendor()
    assert not auth.set_up_org(v, org_details("Late Org"))["ok"]
    assert not adm.give_role(v, v, "organization")["ok"]
    assert adm.give_role(a, v, "organization")["ok"]
    assert not adm.give_role(a, v, "admin")["ok"]
    assert auth.set_up_org(v, org_details("Late Org"))["ok"]
    assert repository.get_organization_for_account(v)["verification"] == "pending"


def test_sign_up_validation_and_unique_usernames():
    bad = auth.sign_up("a", "", "short", "other", False, False)
    assert not bad["ok"] and len(bad["errors"]) >= 4
    vendor()
    dup = auth.sign_up("VENDOR1", "x", PASSWORD, PASSWORD, True, False)
    assert not dup["ok"] and "taken" in dup["errors"][0]
    assert not auth.sign_up("admin", "x", PASSWORD, PASSWORD, True, False)["ok"]  # reserved
    assert not auth.sign_up("me@mail.com", "x", PASSWORD, PASSWORD, True, False)["ok"]


def test_lockout_after_repeated_failures():
    vendor()
    for _ in range(auth.MAX_FAILED):
        assert not auth.sign_in("vendor1", "nope-nope-nope")["ok"]
    locked = auth.sign_in("vendor1", PASSWORD)
    assert not locked["ok"] and "Too many" in locked["errors"][0]


def test_unknown_user_gets_same_message():
    vendor()
    assert auth.sign_in("ghost", PASSWORD)["errors"] == auth.sign_in("vendor1", "bad-password")["errors"]


def test_admin_comes_only_from_secret(monkeypatch):
    monkeypatch.delenv("MEDICYCLE_ADMIN_PASSWORD", raising=False)
    auth._ADMIN_READY.clear()
    assert not auth.ensure_admin()
    a = admin(monkeypatch)
    assert repository.get_account(a)["is_admin"] == 1
    assert auth.sign_in(ADMIN_EMAIL, ADMIN_PASSWORD)["ok"]
    assert not any(acc["is_admin"] for acc in repository.list_accounts() if acc["id"] != a)


# ---- photos ------------------------------------------------------------------
def test_photos_are_cleaned_and_limited():
    out = photos.process([photo(size=(3000, 2000), fmt="PNG")])
    img = Image.open(io.BytesIO(out[0]))
    assert img.format == "JPEG" and max(img.size) <= photos.MAX_SIDE
    for bad in ([], [photo()] * 4, [b"not an image"]):
        with pytest.raises(ServiceError):
            photos.process(bad)


# ---- vendor flow -------------------------------------------------------------
def test_submit_waits_for_admin_and_needs_photo():
    res = submit()
    d = repository.get_donation(res["donation_id"])
    assert d["status"] == "SUBMITTED" and d["batch_number"] == "B123"
    assert len(repository.list_photos(d["id"])) == 1
    nophoto = ds.submit_item(vendor(), "X", "", "Tablet", 1, CITY, months_from_now(12), OK_DECL, [])
    assert not nophoto["ok"] and "photo" in nophoto["errors"][0]


def test_only_vendors_can_submit():
    acct, _ = org_account()
    out = ds.submit_item(acct, "X", "", "Tablet", 1, CITY, months_from_now(12), OK_DECL, [photo()])
    assert not out["ok"] and "vendor" in out["errors"][0]


def test_invalid_submission_saves_nothing():
    res = ds.submit_item(vendor(), "", "", "Tablet", 0, CITY, "2020-01", {}, [photo()])
    assert not res["ok"] and len(res["errors"]) >= 6
    assert repository.list_donations() == []


def test_admin_approve_reject_and_vendor_resubmit(monkeypatch):
    a = admin(monkeypatch)
    v = vendor()
    did = submit(v)["donation_id"]
    assert not adm.reject_item(a, did, "")["ok"]  # note required
    assert adm.reject_item(a, did, "Expiry not visible in photo")["ok"]
    d = repository.get_donation(did)
    assert d["status"] == "REJECTED" and "Expiry" in d["review_note"]
    res = ds.resubmit_item(v, did, "Paracetamol", "500 mg", "Tablet", 5, CITY, months_from_now(12), OK_DECL,
                           [photo("navy")])
    assert res["ok"] and repository.get_donation(did)["status"] == "SUBMITTED"
    assert adm.approve_item(a, did)["ok"]
    assert repository.get_donation(did)["status"] == "LISTED"


def test_non_admin_cannot_approve(monkeypatch):
    admin(monkeypatch)
    did = submit()["donation_id"]
    assert not adm.approve_item(vendor(), did)["ok"]
    acct, _ = org_account()
    assert not adm.approve_item(acct, did)["ok"]
    assert repository.get_donation(did)["status"] == "SUBMITTED"


def test_vendor_cannot_touch_others_items(monkeypatch):
    a = admin(monkeypatch)
    did = stocked(a)
    other = vendor("vendor2")
    assert not ds.withdraw_item(other, did)["ok"]
    assert not ds.item_details(other, did, "vendor")["ok"]


# ---- organizations ------------------------------------------------------------
def test_unverified_org_cannot_claim(monkeypatch):
    a = admin(monkeypatch)
    did = stocked(a)
    acct, org = org_account(verified=False)
    out = ns.claim_item(acct, did)
    assert not out["ok"] and "verify" in out["errors"][0]
    assert adm.set_org_verification(a, org, "verified")["ok"]
    assert ns.claim_item(acct, did)["ok"]
    d = repository.get_donation(did)
    assert d["status"] == "ACCEPTED" and d["organization_id"] == org


def test_claim_respects_min_months(monkeypatch):
    a = admin(monkeypatch)
    did = stocked(a, months=2)
    acct, _ = org_account(min_months=6)
    out = ns.claim_item(acct, did)
    assert not out["ok"] and "6 months" in out["errors"][0]


def test_offer_accept_complete_and_scope(monkeypatch):
    a = admin(monkeypatch)
    v = vendor()
    did = stocked(a, v)
    acct, org = org_account()
    other, _ = org_account("clinic2", "Other Org")
    assert ds.offer_item(v, did, org)["ok"]
    assert not ns.respond_to_donation(other, did, "accept")["ok"]  # not theirs
    assert not ns.respond_to_donation(acct, did, "complete")["ok"]  # must accept first
    assert ns.respond_to_donation(acct, did, "accept")["ok"]
    assert ns.respond_to_donation(acct, did, "complete")["ok"]
    events = repository.list_donation_events(did)
    assert [e["new_status"] for e in events] == ["COMPLETED", "ACCEPTED", "PENDING", "LISTED", "SUBMITTED"]


def test_decline_then_relist(monkeypatch):
    a = admin(monkeypatch)
    v = vendor()
    did = stocked(a, v)
    acct, org = org_account()
    ds.offer_item(v, did, org)
    assert ns.respond_to_donation(acct, did, "decline", "no space")["ok"]
    assert ds.relist_item(v, did)["ok"]
    d = repository.get_donation(did)
    assert d["status"] == "LISTED" and d["organization_id"] is None


def test_offer_to_directory_or_unverified_refused(monkeypatch):
    a = admin(monkeypatch)
    v = vendor()
    did = stocked(a, v)
    out = ds.offer_item(v, did, directory_id())
    assert not out["ok"] and "isn't on MediCycle" in out["errors"][0]
    _, org = org_account(verified=False)
    assert not ds.offer_item(v, did, org)["ok"]


def test_requests_need_verified_org():
    acct, _ = org_account(verified=False)
    assert not ns.create_request(acct, "ORS", 5, "Low")["ok"]
    acct2, _ = org_account("clinic2", "Verified Org")
    assert not ns.create_request(acct2, "", 0, "Urgent")["ok"]
    assert ns.create_request(acct2, "ORS", 5, "Low", "note")["ok"]


def test_org_sees_photos_only_for_stock_or_own(monkeypatch):
    a = admin(monkeypatch)
    pending = submit()["donation_id"]
    listed = stocked(a)
    acct, _ = org_account()
    assert not ds.item_details(acct, pending, "organization")["ok"]
    assert ds.item_details(acct, listed, "organization")["photos"]


# ---- issues & returns --------------------------------------------------------
def test_vendor_return_request_approved_by_admin(monkeypatch):
    a = admin(monkeypatch)
    v = vendor()
    did = stocked(a, v)
    res = iss.report(v, did, "vendor", "return", "Recall notice", "Batch B123 was recalled.")
    assert res["ok"]
    assert not iss.report(v, did, "vendor", "return", "Other", "Again")["ok"]  # one open at a time
    assert not adm.resolve_issue(a, res["issue_id"], True, "")["ok"]  # note required
    assert adm.resolve_issue(a, res["issue_id"], True, "Recall confirmed")["ok"]
    assert repository.get_donation(did)["status"] == "RETURNED"
    assert repository.get_issue(res["issue_id"])["status"] == "RESOLVED"


def test_org_problem_report_and_rejection(monkeypatch):
    a = admin(monkeypatch)
    did = stocked(a)
    acct, _ = org_account()
    ns.claim_item(acct, did)
    res = iss.report(acct, did, "organization", "problem", "Damaged packaging", "Box was crushed.")
    assert res["ok"]
    assert adm.resolve_issue(a, res["issue_id"], False, "Photos show it intact")["ok"]
    assert repository.get_donation(did)["status"] == "ACCEPTED"


def test_confirmed_problem_takes_item_out_of_stock(monkeypatch):
    a = admin(monkeypatch)
    v = vendor()
    did = stocked(a, v)
    res = iss.report(v, did, "vendor", "problem", "Wrong details", "Strength is 250 mg, not 500 mg.")
    assert adm.resolve_issue(a, res["issue_id"], True, "Please fix and resubmit")["ok"]
    assert repository.get_donation(did)["status"] == "REJECTED"


def test_issue_permissions():
    did = submit()["donation_id"]
    stranger = vendor("vendor2")
    assert not iss.report(stranger, did, "vendor", "problem", "Other", "x")["ok"]
    acct, _ = org_account()
    assert not iss.report(acct, did, "organization", "problem", "Other", "x")["ok"]
    assert not iss.report(vendor(), did, "vendor", "return", "Other", "x")["ok"]  # SUBMITTED: not returnable
    assert not iss.report(vendor(), did, "vendor", "nonsense", "Other", "x")["ok"]


# ---- expiry, dashboards, errors -------------------------------------------------
def test_sweep_expires_active_items_only():
    a = submit(months=1)
    b = submit(months=24)
    result = ds.sweep_expired(today=add_months(date.today().replace(day=1), 3))
    assert result == {"ok": True, "expired": 1}
    assert repository.get_donation(a["donation_id"])["status"] == "EXPIRED"
    assert repository.get_donation(b["donation_id"])["status"] == "SUBMITTED"


def test_database_errors_are_safe(monkeypatch):
    v = vendor()

    def boom(*a, **k):
        raise sqlite3.OperationalError("disk I/O error at /secret/path")
    monkeypatch.setattr(repository, "create_donation", boom)
    out = ds.submit_item(v, "X", "", "Tablet", 1, CITY, months_from_now(12), OK_DECL, [photo()])
    assert out == {"ok": False, "errors": [UNAVAILABLE_MESSAGE]}
    monkeypatch.setattr(repository, "create_donation", lambda r, p: 1 / 0)
    out = ds.submit_item(v, "X", "", "Tablet", 1, CITY, months_from_now(12), OK_DECL, [photo()])
    assert out == {"ok": False, "errors": [UNEXPECTED_MESSAGE]}


def test_medicine_names_not_logged(caplog):
    caplog.set_level("DEBUG")
    submit(name="Zzuniquemed")
    assert "Zzuniquemed" not in caplog.text


def test_availability_summary(monkeypatch):
    a = admin(monkeypatch)
    stocked(a, months=2, city="Chennai, India")
    stocked(a, months=20)
    s = summarize(repository.list_donations(["LISTED"]), [])
    assert s["listings"] == 2 and s["units"] == 10 and s["expiring_90"] == 5
    assert s["by_city"] == {"Chennai, India": 5, CITY: 5}


def test_geo_worldwide_and_country_first():
    assert len(CITIES) >= 100 and len({c.split(", ")[-1] for c in CITIES}) >= 50
    assert 480 < distance_km(CITIES[CITY], CITIES["Bengaluru, India"]) < 520
    paris = sort_by_distance(repository.list_organizations(), "Lyon, France")
    assert paris[0]["name"] == "Cyclamed" and paris[0]["serves_you"]
    us = sort_by_distance(repository.list_organizations(), "Chicago, United States")
    assert {o["country"] for o in us[:4]} == {"United States"} and us[0]["serves_you"]
