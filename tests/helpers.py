from data import repository
from services import donation_service
from services.expiry import months_from_now

OK_DECL = {"sealed": True, "room_temp": True, "not_controlled": True, "not_recalled": True}


def org_id(name="Sample Care Foundation"):
    return next(o["id"] for o in repository.list_organizations() if o["name"] == name)


def register(months=12, city="Hyderabad", **kw):
    res = donation_service.register_donation("Paracetamol", "500 mg", "Tablet", 5, city,
                                             months_from_now(months), OK_DECL, **kw)
    assert res["ok"], res
    return res
