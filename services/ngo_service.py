"""Organization-side operations. Every action needs an organization account whose organization an admin
has verified."""
from datetime import datetime, timezone

from data import repository
from services.common import ServiceError, safe
from services.donation_service import check_offer
from services.validation import validate_request

ACTIONS = {"accept": ("PENDING", "ACCEPTED"), "decline": ("PENDING", "DECLINED"),
           "complete": ("ACCEPTED", "COMPLETED")}


def _now():
    return datetime.now(timezone.utc).isoformat()


def org_for(account_id, require_verified=True):
    account = repository.get_account(account_id) if account_id else None
    if account is None or not account["is_org"]:
        raise ServiceError("Sign in with an organization account to do this.")
    org = repository.get_organization_for_account(account_id)
    if org is None:
        raise ServiceError("Add your organization's details first.")
    if require_verified and org["verification"] != "verified":
        raise ServiceError("An admin needs to verify your organization before you can do this.")
    return org


@safe
def claim_item(account_id, donation_id, note=""):
    """Claim an in-stock item. The organization decides, so a claim is an acceptance."""
    org = org_for(account_id)
    item = repository.get_donation(donation_id)
    if item is None or item["status"] != "LISTED":
        raise ServiceError("That item is no longer in stock.")
    check_offer(item, org["id"])
    note = (note or "").strip()[:160] or "Claimed from stock"
    repository.transition_donation(donation_id, "ACCEPTED", f"ORG:{org['name']}", note, _now(), org["id"])
    return {"ok": True, "message": f"Claimed. Arrange the handover with the vendor ({item['reference_code']})."}


@safe
def respond_to_donation(account_id, donation_id, action, note=""):
    if action not in ACTIONS:
        raise ServiceError("Unsupported action.")
    org = org_for(account_id)
    item = repository.get_donation(donation_id)
    if item is None or item["organization_id"] != org["id"]:
        raise ServiceError("That item is not assigned to your organization.")
    required, new_status = ACTIONS[action]
    if item["status"] != required:
        raise ServiceError(f"This item must be {required.lower()} to {action} it.")
    note = (note or "").strip()[:160] or f"{action.capitalize()}d by organization"
    repository.transition_donation(donation_id, new_status, f"ORG:{org['name']}", note, _now())
    return {"ok": True, "message": f"Item marked {new_status.lower()}."}


@safe
def create_request(account_id, medicine_name, quantity_needed, urgency, note=""):
    errors = validate_request(medicine_name, quantity_needed, urgency, note)
    if errors:
        return {"ok": False, "errors": errors}
    org = org_for(account_id)
    request_id = repository.create_request(org["id"], medicine_name.strip(), quantity_needed, urgency,
                                           (note or "").strip(), _now())
    return {"ok": True, "request_id": request_id, "message": "Request posted."}


@safe
def set_request_status(account_id, request_id, status):
    org = org_for(account_id)
    repository.set_request_status(request_id, org["id"], status)
    return {"ok": True, "message": f"Request marked {status.lower()}."}
