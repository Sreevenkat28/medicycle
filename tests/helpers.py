from data import repository
from services import donation_service, ngo_service
from services.expiry import months_from_now

OK_DECL = {"sealed": True, "room_temp": True, "not_controlled": True, "not_recalled": True}
PASSWORD = "correct-horse-battery"
CITY = "Hyderabad, India"


def member(name="Test Care Foundation", city=CITY, min_months=3):
    """Create (once) a member organization that joined MediCycle; returns its id."""
    for o in repository.list_organizations(source="member"):
        if o["name"] == name:
            return o["id"]
    res = ngo_service.join(name, city, "Community health charity.", "Sealed, in-date medicines.", "",
                           min_months, PASSWORD, PASSWORD)
    assert res["ok"], res
    return res["organization_id"]


org_id = member


def directory_id(name="Cyclamed"):
    return next(o["id"] for o in repository.list_organizations(source="directory") if o["name"] == name)


def register(months=12, city=CITY, **kw):
    res = donation_service.register_donation("Paracetamol", "500 mg", "Tablet", 5, city,
                                             months_from_now(months), OK_DECL, **kw)
    assert res["ok"], res
    return res
