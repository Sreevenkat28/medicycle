"""Organization-side operations (demo workspace; not real authentication)."""
from datetime import datetime, timezone

from data import repository
from services.common import ServiceError, safe
from services.validation import validate_request

ACTIONS = {"accept": ("PENDING", "ACCEPTED"), "decline": ("PENDING", "DECLINED"),
           "complete": ("ACCEPTED", "COMPLETED")}


def _now():
    return datetime.now(timezone.utc).isoformat()


@safe
def respond_to_donation(org_id, donation_id, action, note=""):
    if action not in ACTIONS:
        raise ServiceError("Unsupported action.")
    org = repository.get_organization(org_id)
    donation = repository.get_donation(donation_id)
    if org is None or donation is None or donation["organization_id"] != org_id:
        raise ServiceError("That donation is not assigned to this organization.")
    required, new_status = ACTIONS[action]
    if donation["status"] != required:
        raise ServiceError(f"This donation is {donation['status'].replace('_', ' ')}; "
                           f"it must be {required} to {action}.")
    note = (note or "").strip()[:160] or f"{action.capitalize()}d by organization"
    repository.transition_donation(donation_id, new_status, f"NGO:{org['name']}", note, _now())
    return {"ok": True, "message": f"Donation marked {new_status}."}


@safe
def create_request(org_id, medicine_name, quantity_needed, urgency, note=""):
    errors = validate_request(medicine_name, quantity_needed, urgency, note)
    if errors:
        return {"ok": False, "errors": errors}
    if repository.get_organization(org_id) is None:
        raise ServiceError("Organization not found.")
    request_id = repository.create_request(org_id, medicine_name.strip(), quantity_needed, urgency,
                                           (note or "").strip(), _now())
    return {"ok": True, "request_id": request_id}


@safe
def set_request_status(org_id, request_id, status):
    repository.set_request_status(request_id, org_id, status)
    return {"ok": True, "message": f"Request marked {status}."}
