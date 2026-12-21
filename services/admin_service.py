"""Admin operations: check items before they go into stock, verify organizations, and handle problem
reports and return requests. Every function re-checks that the caller is an admin."""
from datetime import datetime, timezone

from data import repository
from services.common import ServiceError, safe
from services.workflow import RETURNABLE

MAX_NOTE = 300


def _now():
    return datetime.now(timezone.utc).isoformat()


def _admin(account_id):
    account = repository.get_account(account_id) if account_id else None
    if account is None or not account["is_admin"]:
        raise ServiceError("Only an admin can do this.")
    return account


def _note(note, required, what):
    note = (note or "").strip()[:MAX_NOTE]
    if required and not note:
        raise ServiceError(f"Add a short note explaining why you {what}.")
    return note


@safe
def approve_item(account_id, donation_id, note=""):
    _admin(account_id)
    item = repository.get_donation(donation_id)
    if item is None or item["status"] != "SUBMITTED":
        raise ServiceError("That item isn't waiting for a check.")
    if not repository.list_photos(donation_id):
        raise ServiceError("An item needs at least one photo before it can be approved.")
    note = _note(note, False, "") or "Details and photos checked"
    repository.transition_donation(donation_id, "LISTED", "ADMIN", note, _now(), review_note=note)
    return {"ok": True, "message": f"{item['reference_code']} approved and now in stock."}


@safe
def reject_item(account_id, donation_id, note):
    _admin(account_id)
    note = _note(note, True, "rejected it")
    item = repository.get_donation(donation_id)
    if item is None or item["status"] not in ("SUBMITTED", "LISTED"):
        raise ServiceError("Only an item awaiting a check or in stock can be rejected.")
    repository.transition_donation(donation_id, "REJECTED", "ADMIN", note, _now(), review_note=note)
    return {"ok": True, "message": f"{item['reference_code']} not approved. The vendor sees your note."}


@safe
def set_org_verification(account_id, org_id, verification, note=""):
    _admin(account_id)
    if verification not in ("verified", "rejected", "pending"):
        raise ServiceError("Unsupported verification status.")
    note = _note(note, verification == "rejected", "rejected it")
    repository.set_organization_verification(org_id, verification, note)
    return {"ok": True, "message": f"Organization marked {verification}."}


@safe
def resolve_issue(account_id, issue_id, approve, note):
    """Close an issue. Approving a return request moves the item to RETURNED; approving a problem report on
    an item in stock (or awaiting a check) takes it out of stock."""
    _admin(account_id)
    note = _note(note, True, "decided this")
    issue = repository.get_issue(issue_id)
    if issue is None or issue["status"] != "OPEN":
        raise ServiceError("That issue is already closed.")
    item = repository.get_donation(issue["donation_id"])
    outcome = ""
    if approve and issue["kind"] == "return":
        if item["status"] not in RETURNABLE:
            raise ServiceError(f"An item that is {item['status'].lower()} can't be returned.")
        repository.transition_donation(item["id"], "RETURNED", "ADMIN", f"Return approved: {note}", _now())
        outcome = " The item is marked returned."
    elif approve and item["status"] in ("SUBMITTED", "LISTED"):
        repository.transition_donation(item["id"], "REJECTED", "ADMIN", f"Problem confirmed: {note}", _now(),
                                       review_note=note)
        outcome = " The item was taken out of stock."
    repository.close_issue(issue_id, "RESOLVED" if approve else "REJECTED", note, _now())
    return {"ok": True, "message": ("Resolved." if approve else "Closed without action.") + outcome}


@safe
def give_role(account_id, target_id, role):
    """Only the admin can add a role to an existing account; people can't change their own."""
    _admin(account_id)
    target = repository.get_account(target_id) if target_id else None
    if target is None or target["is_admin"] or role not in ("vendor", "organization"):
        raise ServiceError("Choose an account and a role.")
    if target["is_vendor" if role == "vendor" else "is_org"]:
        raise ServiceError(f"{target['username']} already has the {role} role.")
    repository.set_account_roles(target_id, **{"is_vendor" if role == "vendor" else "is_org": True})
    return {"ok": True, "message": f"{target['username']} now has the {role} role too."}
