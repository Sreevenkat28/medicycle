"""Optional fictional sample donations/requests so the demo is not empty."""
import logging

from data import repository
from services import donation_service, ngo_service
from services.expiry import months_from_now

logger = logging.getLogger(__name__)

DEMO_REFERENCE = "DON-DEMO0001"
DEMO_MANAGE_CODE = "demo1-code1"

_OK = {"sealed": True, "room_temp": True, "not_controlled": True, "not_recalled": True}

# medicine, strength, form, qty, city, months_to_expiry
_LISTED = [
    ("Paracetamol", "500 mg", "Tablet", 20, "Hyderabad", 10),
    ("Cetirizine", "10 mg", "Tablet", 10, "Bengaluru", 4),
    ("Ibuprofen", "400 mg", "Tablet", 15, "Chennai", 7),
    ("Antiseptic cream", "", "Cream / ointment", 3, "Mumbai", 14),
    ("Vitamin C", "500 mg", "Tablet", 30, "Delhi", 2),
    ("Oral rehydration salts", "", "Sachet / powder", 12, "Hyderabad", 18),
    ("Cough lozenges", "", "Other", 8, "Pune", 1),
]


def seed_demo_data():
    """Insert fictional sample data once, only if there are no donations yet."""
    if repository.list_donations():
        return
    orgs = {o["name"]: o["id"] for o in repository.list_organizations()}
    care, aid, wellbeing = (orgs["Sample Care Foundation"], orgs["Sample Health Aid Society"],
                            orgs["Sample Wellbeing Trust"])
    for org, med, qty, urg, note in [
        (care, "Paracetamol", 100, "Normal", "Sample request for demonstration."),
        (care, "Oral rehydration salts", 50, "High", "Sample request for demonstration."),
        (aid, "Cetirizine", 40, "Normal", "Sample request for demonstration."),
        (orgs["Sample Seva Collective"], "Antiseptic cream", 20, "Low", "Sample request for demonstration."),
        (orgs["Sample Relief Circle"], "Ibuprofen", 60, "Normal", "Sample request for demonstration."),
    ]:
        ngo_service.create_request(org, med, qty, urg, note)

    for med, strength, form, qty, city, months in _LISTED:
        donation_service.register_donation(med, strength, form, qty, city, months_from_now(months), _OK)

    # One offered item with known credentials so visitors can try the donor flow.
    res = donation_service.register_donation("Paracetamol syrup", "120 mg/5 ml", "Syrup / liquid", 2,
                                             "Hyderabad", months_from_now(9), _OK, organization_id=care)
    with_hash = repository.get_donation_by_reference(res["reference_code"])
    from data.database import get_connection
    with get_connection() as conn:  # fixed demo credentials for the guided demo item only
        conn.execute("UPDATE donations SET reference_code = ?, manage_hash = ? WHERE id = ?",
                     (DEMO_REFERENCE, donation_service.hash_code(DEMO_MANAGE_CODE), with_hash["id"]))

    # One accepted item (organization workflow) and one completed.
    res = donation_service.register_donation("Loratadine", "10 mg", "Tablet", 6, "Pune",
                                             months_from_now(8), _OK, organization_id=wellbeing)
    d = repository.get_donation_by_reference(res["reference_code"])
    ngo_service.respond_to_donation(wellbeing, d["id"], "accept", "Sample acceptance")
    res = donation_service.register_donation("Saline nasal drops", "", "Drops", 4, "Bengaluru",
                                             months_from_now(11), _OK, organization_id=aid)
    d = repository.get_donation_by_reference(res["reference_code"])
    ngo_service.respond_to_donation(aid, d["id"], "accept", "Sample acceptance")
    ngo_service.respond_to_donation(aid, d["id"], "complete", "Sample receipt recorded")
    logger.info("Seeded fictional demo data")
