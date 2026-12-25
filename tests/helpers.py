import io

from PIL import Image

from data import repository
from services import admin_service, auth_service, donation_service
from services.expiry import months_from_now

OK_DECL = {"sealed": True, "room_temp": True, "not_controlled": True, "not_recalled": True}
PASSWORD = "correct-horse-battery"
ADMIN_PASSWORD = "admin-secret-password"
ADMIN_EMAIL = "owner@example.com"
CITY = "Hyderabad, India"


def photo(color="teal", size=(400, 300), fmt="JPEG"):
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, fmt)
    return buf.getvalue()


def org_details(name="Test Care Foundation", city=CITY, min_months=3):
    return {"name": name, "city": city, "description": "Community health charity.",
            "accepts": "Sealed, in-date medicines.", "website": "", "min_months": min_months}


def vendor(username="vendor1"):
    auth = repository.get_account_auth(username)
    if auth:
        return auth["id"]
    res = auth_service.sign_up(username, "Vendor One", PASSWORD, PASSWORD, True, False)
    assert res["ok"], res
    return res["account_id"]


def admin(monkeypatch):
    monkeypatch.setenv("MEDICYCLE_ADMIN_USERNAME", ADMIN_EMAIL)
    monkeypatch.setenv("MEDICYCLE_ADMIN_PASSWORD", ADMIN_PASSWORD)
    auth_service._ADMIN_READY.clear()
    assert auth_service.ensure_admin()
    return repository.get_account_auth(ADMIN_EMAIL)["id"]


def org_account(username="clinic1", name="Test Care Foundation", city=CITY, min_months=3, verified=True,
                admin_id=None, vendor_too=False):
    """Create an organization account; verify its organization unless verified=False. Returns (account, org)."""
    auth = repository.get_account_auth(username)
    if auth is None:
        res = auth_service.sign_up(username, name, PASSWORD, PASSWORD, vendor_too, True,
                                   org_details(name, city, min_months))
        assert res["ok"], res
        account_id = res["account_id"]
    else:
        account_id = auth["id"]
    org = repository.get_organization_for_account(account_id)
    if verified and org["verification"] != "verified":
        repository.set_organization_verification(org["id"], "verified", "")
    return account_id, repository.get_organization_for_account(account_id)["id"]


def directory_id(name="Cyclamed"):
    return next(o["id"] for o in repository.list_organizations(source="directory") if o["name"] == name)


def submit(account_id=None, months=12, city=CITY, name="Paracetamol", approve_with=None, **kw):
    account_id = account_id or vendor()
    res = donation_service.submit_item(account_id, name, "500 mg", "Tablet", 5, city, months_from_now(months),
                                       OK_DECL, [photo()], batch_number="B123", **kw)
    assert res["ok"], res
    if approve_with:
        assert admin_service.approve_item(approve_with, res["donation_id"])["ok"]
    return res


def stocked(admin_id, account_id=None, **kw):
    """A vendor item approved into stock. Returns its donation id."""
    return submit(account_id, approve_with=admin_id, **kw)["donation_id"]
