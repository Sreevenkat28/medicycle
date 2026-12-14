import sqlite3
from datetime import date

from data import repository
from services import donation_service as ds, ngo_service as ns
from services.availability import summarize
from services.common import UNAVAILABLE_MESSAGE, UNEXPECTED_MESSAGE
from services.expiry import months_from_now
from services.geo import distance_km, sort_by_distance, CITIES
from tests.helpers import CITY, OK_DECL, PASSWORD, directory_id, member, org_id, register


def test_register_lists_and_returns_codes():
    res = register()
    assert res["reference_code"].startswith("DON-") and len(res["manage_code"]) == 11
    d = repository.get_donation_by_reference(res["reference_code"])
    assert d["status"] == "LISTED"
    assert res["manage_code"] not in d["manage_hash"]  # only the hash is stored


def test_invalid_registration_saves_nothing():
    res = ds.register_donation("", "", "Tablet", 0, CITY, "2020-01", {})
    assert not res["ok"] and len(res["errors"]) >= 6
    assert repository.list_donations() == []


def test_register_with_offer_goes_pending():
    res = register(organization_id=org_id())
    d = repository.get_donation_by_reference(res["reference_code"])
    assert d["status"] == "PENDING" and d["organization_id"] == org_id()


def test_org_min_months_rule_blocks_offer_and_saves_nothing():
    strict = member("Strict Clinic", min_months=6)
    res = ds.register_donation("X", "", "Tablet", 1, CITY, months_from_now(2), OK_DECL,
                               organization_id=strict)
    assert not res["ok"] and "6 months" in res["errors"][0]
    assert repository.list_donations() == []


def test_lookup_requires_matching_code():
    res = register()
    assert ds.lookup_donation(res["reference_code"], res["manage_code"])["ok"]
    assert ds.lookup_donation(res["reference_code"].lower(), res["manage_code"].upper())["ok"]
    bad = ds.lookup_donation(res["reference_code"], "wrong-code")
    missing = ds.lookup_donation("DON-NOPE", res["manage_code"])
    assert not bad["ok"] and bad["errors"] == missing["errors"]  # no hint which part was wrong
    assert "manage_hash" not in ds.lookup_donation(res["reference_code"], res["manage_code"])["donation"]


def test_donor_offer_withdraw_flow():
    res = register()
    ref, code = res["reference_code"], res["manage_code"]
    assert ds.offer_donation(ref, code, org_id())["ok"]
    assert not ds.offer_donation(ref, code, org_id())["ok"]  # already pending
    assert ds.withdraw_donation(ref, code)["ok"]
    assert repository.get_donation_by_reference(ref)["status"] == "WITHDRAWN"
    assert not ds.withdraw_donation(ref, code)["ok"]


def test_wrong_code_cannot_act():
    res = register()
    assert not ds.withdraw_donation(res["reference_code"], "nope")["ok"]
    assert repository.get_donation_by_reference(res["reference_code"])["status"] == "LISTED"


def test_ngo_decline_then_donor_relist_and_reoffer():
    res = register()
    ref, code = res["reference_code"], res["manage_code"]
    ds.offer_donation(ref, code, org_id())
    d = repository.get_donation_by_reference(ref)
    assert ns.respond_to_donation(org_id(), d["id"], "decline", "no space")["ok"]
    assert ds.relist_donation(ref, code)["ok"]
    assert repository.get_donation(d["id"])["organization_id"] is None
    assert ds.offer_donation(ref, code, member("Second Org"))["ok"]


def test_ngo_accept_complete_and_scope():
    res = register(organization_id=org_id())
    d = repository.get_donation_by_reference(res["reference_code"])
    other = member("Other Org")
    assert not ns.respond_to_donation(other, d["id"], "accept")["ok"]  # not theirs
    assert not ns.respond_to_donation(org_id(), d["id"], "complete")["ok"]  # must accept first
    assert ns.respond_to_donation(org_id(), d["id"], "accept")["ok"]
    assert ns.respond_to_donation(org_id(), d["id"], "complete")["ok"]
    events = repository.list_donation_events(d["id"])
    assert [e["new_status"] for e in events] == ["COMPLETED", "ACCEPTED", "PENDING", "LISTED"]
    assert events[0]["actor_label"] == "NGO:Test Care Foundation"


def test_offer_against_request_checks_org_and_open():
    rid = ns.create_request(org_id(), "Paracetamol", 10, "High")["request_id"]
    res = register(organization_id=org_id(), request_id=rid)
    assert repository.get_donation_by_reference(res["reference_code"])["request_id"] == rid
    bad = ds.register_donation("X", "", "Tablet", 1, CITY, months_from_now(12), OK_DECL,
                               organization_id=member("Second Org"), request_id=rid)
    assert not bad["ok"]
    ns.set_request_status(org_id(), rid, "CLOSED")
    closed = ds.register_donation("X", "", "Tablet", 1, CITY, months_from_now(12), OK_DECL,
                                  organization_id=org_id(), request_id=rid)
    assert not closed["ok"]


def test_create_request_validation():
    assert not ns.create_request(org_id(), "", 0, "Urgent")["ok"]
    assert ns.create_request(org_id(), "ORS", 5, "Low", "note")["ok"]


def test_sweep_expires_active_items_only():
    a = register(months=1)
    b = register(months=24)
    future = date.today().replace(day=1)
    from services.expiry import add_months
    result = ds.sweep_expired(today=add_months(future, 3))
    assert result == {"ok": True, "expired": 1}
    assert repository.get_donation_by_reference(a["reference_code"])["status"] == "EXPIRED"
    assert repository.get_donation_by_reference(b["reference_code"])["status"] == "LISTED"


def test_database_errors_are_safe(monkeypatch):
    def boom(*a, **k):
        raise sqlite3.OperationalError("disk I/O error at /secret/path")
    monkeypatch.setattr(repository, "create_donation", boom)
    out = ds.register_donation("X", "", "Tablet", 1, CITY, months_from_now(12), OK_DECL)
    assert out == {"ok": False, "errors": [UNAVAILABLE_MESSAGE]}
    monkeypatch.setattr(repository, "create_donation", lambda r: 1 / 0)
    out = ds.register_donation("X", "", "Tablet", 1, CITY, months_from_now(12), OK_DECL)
    assert out == {"ok": False, "errors": [UNEXPECTED_MESSAGE]}


def test_medicine_names_not_logged(caplog):
    caplog.set_level("DEBUG")
    ds.register_donation("Zzuniquemed", "", "Tablet", 1, CITY, months_from_now(12), OK_DECL)
    assert "Zzuniquemed" not in caplog.text


def test_availability_summary():
    register(months=2, city="Chennai, India")
    register(months=20)
    s = summarize(repository.list_donations(["LISTED"]), [])
    assert s["listings"] == 2 and s["units"] == 10 and s["expiring_90"] == 5
    assert s["by_city"] == {"Chennai, India": 5, CITY: 5}
    assert s["by_medicine"] == {"Paracetamol": 10}


def test_geo_worldwide_and_country_first():
    assert len(CITIES) >= 100 and len({c.split(", ")[-1] for c in CITIES}) >= 50
    assert distance_km(CITIES[CITY], CITIES[CITY]) == 0
    assert 480 < distance_km(CITIES[CITY], CITIES["Bengaluru, India"]) < 520
    paris = sort_by_distance(repository.list_organizations(), "Lyon, France")
    assert paris[0]["name"] == "Cyclamed" and paris[0]["serves_you"]
    us = sort_by_distance(repository.list_organizations(), "Chicago, United States")
    assert {o["country"] for o in us[:4]} == {"United States"}
    assert us[0]["serves_you"]  # nationwide programs first


def test_offer_to_directory_program_is_refused():
    res = register()
    out = ds.offer_donation(res["reference_code"], res["manage_code"], directory_id())
    assert not out["ok"] and "isn't on MediCycle" in out["errors"][0]
    assert not ns.create_request(directory_id(), "ORS", 5, "Low")["ok"]


def test_join_and_sign_in():
    oid = member("Hope Clinic")
    assert ns.sign_in(oid, PASSWORD)["ok"]
    assert not ns.sign_in(oid, "wrong-password")["ok"]
    assert not ns.sign_in(directory_id(), "")["ok"]  # directory programs can't sign in
    stored = repository.get_member_password_hash(oid)
    assert PASSWORD not in stored and stored.startswith("pbkdf2_sha256$")
    org = repository.get_organization(oid)
    assert org["source"] == "member" and org["country"] == "India" and org["region"] == CITY


def test_join_validation_and_unique_names():
    bad = ns.join("", "Atlantis", "", "", "not a url", 99, "short", "other")
    assert not bad["ok"] and len(bad["errors"]) >= 6
    member("Hope Clinic")
    dup = ns.join("hope clinic", CITY, "d", "a", "", 0, PASSWORD, PASSWORD)
    assert not dup["ok"] and "already listed" in dup["errors"][0]
    clash = ns.join("Cyclamed", CITY, "d", "a", "", 0, PASSWORD, PASSWORD)
    assert not clash["ok"]
