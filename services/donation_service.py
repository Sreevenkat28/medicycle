"""Donor-facing operations. Donors have no accounts: a reference code plus a private
manage code (shown once, stored only as a hash) proves ownership of a donation."""
import hashlib
import hmac
import logging
import secrets
import sqlite3
from datetime import date, datetime, timezone

from data import repository
from services.common import ServiceError, safe
from services.expiry import is_expired, meets_min_months
from services.validation import validate_donation
from services.workflow import ACTIVE_STATUSES

logger = logging.getLogger(__name__)


def _now():
    return datetime.now(timezone.utc).isoformat()


def _normalize_code(code):
    return (code or "").strip().lower().replace("-", "").replace(" ", "")


def hash_code(code):
    return hashlib.sha256(_normalize_code(code).encode()).hexdigest()


def new_manage_code():
    raw = secrets.token_hex(5)
    return f"{raw[:5]}-{raw[5:]}"


def _authenticate(reference_code, manage_code):
    row = repository.get_donation_by_reference((reference_code or "").strip().upper())
    ok = row is not None and hmac.compare_digest(row["manage_hash"], hash_code(manage_code))
    if not ok:  # same message for "no such donation" and "wrong code"
        raise ServiceError("Reference code and manage code do not match a donation.")
    row.pop("manage_hash")
    return row


def _check_offer(donation, organization_id, request_id):
    org = repository.get_organization(organization_id)
    if org is None:
        raise ServiceError("That organization is not available.")
    if org["source"] != "member":
        raise ServiceError(f"{org['name']} is a public program that isn't on MediCycle, so it can't receive "
                           "offers here. Follow the instructions on its own website instead.")
    if not meets_min_months(donation["expiry_month"], org["min_months_to_expiry"]):
        raise ServiceError(
            f"{org['name']} asks for at least {org['min_months_to_expiry']} months "
            "before expiry. Choose another organization."
        )
    if request_id is not None:
        req = repository.get_request(request_id)
        if req is None or req["organization_id"] != organization_id or req["status"] != "OPEN":
            raise ServiceError("That request is no longer open for this organization.")
    return org


@safe
def register_donation(medicine_name, strength, dosage_form, quantity, city, expiry_month,
                      declarations, organization_id=None, request_id=None, today=None):
    errors = validate_donation(medicine_name, strength, dosage_form, quantity, city,
                               expiry_month, declarations, today)
    if errors:
        return {"ok": False, "errors": errors}
    record = {
        "medicine_name": medicine_name.strip(), "strength": (strength or "").strip(),
        "dosage_form": dosage_form, "quantity": quantity, "city": city,
        "expiry_month": expiry_month.strip(), "created_at": _now(),
    }
    if organization_id is not None:  # fail before saving anything
        _check_offer(record, organization_id, request_id)
    manage_code = new_manage_code()
    record["manage_hash"] = hash_code(manage_code)
    donation_id = None
    for _ in range(3):
        record["reference_code"] = "DON-" + secrets.token_hex(4).upper()
        try:
            donation_id = repository.create_donation(record)
            break
        except sqlite3.IntegrityError:  # reference-code collision: retry
            continue
    if donation_id is None:
        raise ServiceError("Could not create a reference code. Please try again.")
    if organization_id is not None:
        repository.transition_donation(donation_id, "PENDING", "DONOR", "Offered on registration",
                                       _now(), organization_id, request_id)
    logger.info("Donation registered: %s", record["reference_code"])
    return {"ok": True, "reference_code": record["reference_code"], "manage_code": manage_code}


@safe
def lookup_donation(reference_code, manage_code):
    donation = _authenticate(reference_code, manage_code)
    org = repository.get_organization(donation["organization_id"]) if donation["organization_id"] else None
    return {"ok": True, "donation": donation, "organization": org,
            "events": repository.list_donation_events(donation["id"])}


@safe
def offer_donation(reference_code, manage_code, organization_id, request_id=None):
    donation = _authenticate(reference_code, manage_code)
    if donation["status"] != "LISTED":
        raise ServiceError("Only a listed donation can be offered to an organization.")
    org = _check_offer(donation, organization_id, request_id)
    repository.transition_donation(donation["id"], "PENDING", "DONOR", f"Offered to {org['name']}",
                                   _now(), organization_id, request_id)
    return {"ok": True, "message": f"Offered to {org['name']}. They decide whether to accept."}


@safe
def withdraw_donation(reference_code, manage_code):
    donation = _authenticate(reference_code, manage_code)
    repository.transition_donation(donation["id"], "WITHDRAWN", "DONOR", "Withdrawn by donor", _now())
    return {"ok": True, "message": "Donation withdrawn."}


@safe
def relist_donation(reference_code, manage_code):
    donation = _authenticate(reference_code, manage_code)
    if donation["status"] != "DECLINED":
        raise ServiceError("Only a declined donation can be listed again.")
    repository.transition_donation(donation["id"], "LISTED", "DONOR", "Listed again after decline",
                                   _now(), clear_assignment=True)
    return {"ok": True, "message": "Donation is listed again and can be offered to another organization."}


@safe
def sweep_expired(today=None):
    """Mark active donations whose expiry month has passed as EXPIRED."""
    count = 0
    for d in repository.list_donations(statuses=ACTIVE_STATUSES):
        if is_expired(d["expiry_month"], today or date.today()):
            repository.transition_donation(d["id"], "EXPIRED", "SYSTEM",
                                           "Expiry month passed; removed automatically", _now())
            count += 1
    return {"ok": True, "expired": count}
