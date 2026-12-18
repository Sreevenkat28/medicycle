"""Problem reports and return requests, from the item's vendor or the organization it's assigned to."""
from datetime import datetime, timezone

from data import repository
from services.common import ServiceError, safe
from services.validation import validate_issue
from services.workflow import ISSUE_CATEGORIES, ISSUE_KINDS, RETURNABLE


@safe
def report(account_id, donation_id, role, kind, category, description):
    errors = validate_issue(kind, category, description, ISSUE_KINDS, ISSUE_CATEGORIES)
    if errors:
        return {"ok": False, "errors": errors}
    account = repository.get_account(account_id) if account_id else None
    item = repository.get_donation(donation_id)
    if account is None or item is None:
        raise ServiceError("Item not found.")
    if role == "vendor":
        if not account["is_vendor"] or item["vendor_account_id"] != account_id:
            raise ServiceError("You can only report issues on your own items.")
    elif role == "organization":
        org = repository.get_organization_for_account(account_id) if account["is_org"] else None
        if org is None or item["organization_id"] != org["id"]:
            raise ServiceError("You can only report issues on items assigned to your organization.")
    else:
        raise ServiceError("Unknown role.")
    if kind == "return" and item["status"] not in RETURNABLE:
        raise ServiceError("A return can only be requested for an item that's in stock, offered, claimed or "
                           "received.")
    if any(i["status"] == "OPEN" and i["kind"] == kind for i in repository.list_issues(donation_id=donation_id)):
        raise ServiceError("There's already an open report of this kind for this item.")
    issue_id = repository.create_issue({
        "donation_id": donation_id, "reporter_account_id": account_id, "reporter_role": role, "kind": kind,
        "category": category, "description": description.strip(),
        "created_at": datetime.now(timezone.utc).isoformat(),
    })
    return {"ok": True, "issue_id": issue_id, "message": "Sent to the admin team. You'll see the outcome here."}
