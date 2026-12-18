"""Vendor-side operations. Items are free donations: MediCycle never sells or prices medicine.

A vendor submits an item with photos; it waits for an admin check before it goes into stock."""
import logging
import secrets
import sqlite3
from datetime import date, datetime, timezone

from data import repository
from services import photos as photo_rules
from services.common import ServiceError, safe
from services.expiry import is_expired, meets_min_months
from services.validation import validate_donation, validate_item_extras
from services.workflow import ACTIVE_STATUSES

logger = logging.getLogger(__name__)


def _now():
    return datetime.now(timezone.utc).isoformat()


def _vendor(account_id):
    account = repository.get_account(account_id) if account_id else None
    if account is None or not account["is_vendor"]:
        raise ServiceError("Sign in with a vendor account to do this.")
    return account


def _own_item(account_id, donation_id):
    _vendor(account_id)
    item = repository.get_donation(donation_id)
    if item is None or item["vendor_account_id"] != account_id:
        raise ServiceError("That item isn't one of yours.")
    return item


def check_offer(item, organization_id, request_id=None):
    org = repository.get_organization(organization_id)
    if org is None:
        raise ServiceError("That organization is not available.")
    if org["source"] != "member":
        raise ServiceError(f"{org['name']} is a public program that isn't on MediCycle, so it can't receive "
                           "items here. Follow the instructions on its own website instead.")
    if org["verification"] != "verified":
        raise ServiceError(f"{org['name']} hasn't been verified by an admin yet.")
    if not meets_min_months(item["expiry_month"], org["min_months_to_expiry"]):
        raise ServiceError(f"{org['name']} asks for at least {org['min_months_to_expiry']} months before expiry.")
    if request_id is not None:
        req = repository.get_request(request_id)
        if req is None or req["organization_id"] != organization_id or req["status"] != "OPEN":
            raise ServiceError("That request is no longer open for this organization.")
    return org


def _record(medicine_name, strength, dosage_form, quantity, city, expiry_month, batch_number, manufacturer,
            declarations, today):
    errors = validate_donation(medicine_name, strength, dosage_form, quantity, city, expiry_month,
                               declarations, today)
    errors += validate_item_extras(batch_number, manufacturer)
    if errors:
        return None, errors
    return {
        "medicine_name": medicine_name.strip(), "strength": (strength or "").strip(),
        "dosage_form": dosage_form, "quantity": quantity, "city": city,
        "expiry_month": expiry_month.strip(), "batch_number": (batch_number or "").strip(),
        "manufacturer": (manufacturer or "").strip(), "created_at": _now(),
    }, []


@safe
def submit_item(account_id, medicine_name, strength, dosage_form, quantity, city, expiry_month, declarations,
                images, batch_number="", manufacturer="", today=None):
    """Create a SUBMITTED item with 1–3 photos. It goes into stock only after an admin approves it."""
    _vendor(account_id)
    record, errors = _record(medicine_name, strength, dosage_form, quantity, city, expiry_month, batch_number,
                             manufacturer, declarations, today)
    try:
        cleaned = photo_rules.process(images)
    except ServiceError as exc:
        errors.append(str(exc))
    if errors:
        return {"ok": False, "errors": errors}
    record["vendor_account_id"] = account_id
    for _ in range(3):
        record["reference_code"] = "MED-" + secrets.token_hex(4).upper()
        try:
            donation_id = repository.create_donation(record, cleaned)
            break
        except sqlite3.IntegrityError:  # reference-code collision: retry
            continue
    else:
        raise ServiceError("Could not create a reference code. Please try again.")
    logger.info("Item submitted: %s", record["reference_code"])
    return {"ok": True, "donation_id": donation_id, "reference_code": record["reference_code"]}


@safe
def resubmit_item(account_id, donation_id, medicine_name, strength, dosage_form, quantity, city, expiry_month,
                  declarations, images=None, batch_number="", manufacturer="", today=None):
    item = _own_item(account_id, donation_id)
    if item["status"] != "REJECTED":
        raise ServiceError("Only an item that wasn't approved can be fixed and resubmitted.")
    record, errors = _record(medicine_name, strength, dosage_form, quantity, city, expiry_month, batch_number,
                             manufacturer, declarations, today)
    cleaned = None
    if images:
        try:
            cleaned = photo_rules.process(images)
        except ServiceError as exc:
            errors.append(str(exc))
    if errors:
        return {"ok": False, "errors": errors}
    repository.update_donation_details(donation_id, record, cleaned)
    repository.transition_donation(donation_id, "SUBMITTED", "VENDOR", "Fixed and resubmitted", _now(),
                                   review_note="")
    return {"ok": True, "message": "Resubmitted. An admin will check it again."}


@safe
def offer_item(account_id, donation_id, organization_id, request_id=None):
    item = _own_item(account_id, donation_id)
    if item["status"] != "LISTED":
        raise ServiceError("Only an item that is in stock can be offered.")
    if request_id is None:  # answer the organization's open request for this medicine, if there is one
        request_id = next((r["id"] for r in repository.list_requests("OPEN", organization_id)
                           if r["medicine_name"].strip().lower() == item["medicine_name"].strip().lower()), None)
    org = check_offer(item, organization_id, request_id)
    repository.transition_donation(donation_id, "PENDING", "VENDOR", f"Offered to {org['name']}", _now(),
                                   organization_id, request_id)
    return {"ok": True, "message": f"Offered to {org['name']}. They decide whether to accept."}


@safe
def withdraw_item(account_id, donation_id):
    _own_item(account_id, donation_id)
    repository.transition_donation(donation_id, "WITHDRAWN", "VENDOR", "Withdrawn by vendor", _now())
    return {"ok": True, "message": "Item withdrawn."}


@safe
def relist_item(account_id, donation_id):
    item = _own_item(account_id, donation_id)
    if item["status"] != "DECLINED":
        raise ServiceError("Only a declined item can go back into stock.")
    repository.transition_donation(donation_id, "LISTED", "VENDOR", "Back in stock after decline", _now(),
                                   clear_assignment=True)
    return {"ok": True, "message": "Back in stock."}


@safe
def item_details(account_id, donation_id, viewer_role):
    """Full details, photos and history for the vendor who owns it, the organization it's assigned to,
    any verified organization while it's in stock, or an admin."""
    account = repository.get_account(account_id) if account_id else None
    item = repository.get_donation(donation_id)
    if account is None or item is None:
        raise ServiceError("Item not found.")
    allowed = False
    if viewer_role == "admin" and account["is_admin"]:
        allowed = True
    elif viewer_role == "vendor" and account["is_vendor"] and item["vendor_account_id"] == account_id:
        allowed = True
    elif viewer_role == "organization" and account["is_org"]:
        org = repository.get_organization_for_account(account_id)
        allowed = bool(org and org["verification"] == "verified"
                       and (item["status"] == "LISTED" or item["organization_id"] == org["id"]))
    if not allowed:
        raise ServiceError("You can't view this item.")
    return {"ok": True, "item": item, "photos": repository.list_photos(donation_id),
            "events": repository.list_donation_events(donation_id),
            "issues": repository.list_issues(donation_id=donation_id)}


@safe
def sweep_expired(today=None):
    """Mark active items whose expiry month has passed as EXPIRED."""
    count = 0
    for d in repository.list_donations(statuses=ACTIVE_STATUSES):
        if is_expired(d["expiry_month"], today or date.today()):
            repository.transition_donation(d["id"], "EXPIRED", "SYSTEM",
                                           "Expiry month passed; removed automatically", _now())
            count += 1
    return {"ok": True, "expired": count}
