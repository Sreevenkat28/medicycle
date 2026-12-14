"""Organization-side operations. Organizations join with a password (PBKDF2-hashed) and sign in."""
import hashlib
import hmac
import secrets
from datetime import datetime, timezone

from data import repository
from services.common import ServiceError, safe
from services.geo import CITIES, country_of
from services.validation import validate_organization, validate_request

_ITERATIONS = 200_000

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
    org = repository.get_organization(org_id)
    if org is None or org["source"] != "member":
        raise ServiceError("Only organizations that have joined MediCycle can post requests.")
    request_id = repository.create_request(org_id, medicine_name.strip(), quantity_needed, urgency,
                                           (note or "").strip(), _now())
    return {"ok": True, "request_id": request_id}


@safe
def set_request_status(org_id, request_id, status):
    repository.set_request_status(request_id, org_id, status)
    return {"ok": True, "message": f"Request marked {status}."}


def hash_password(password, salt=None, iterations=_ITERATIONS):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), iterations).hex()
    return f"pbkdf2_sha256${iterations}${salt}${digest}"


def check_password(password, stored):
    try:
        _, iterations, salt, _digest = stored.split("$")
        return hmac.compare_digest(hash_password(password or "", salt, int(iterations)), stored)
    except (AttributeError, ValueError):
        return False


@safe
def join(name, city, description, accepts, website, min_months, password, password_again):
    errors = validate_organization(name, city, description, accepts, website, min_months, password,
                                   password_again)
    if errors:
        return {"ok": False, "errors": errors}
    name = name.strip()
    if repository.organization_name_taken(name):
        raise ServiceError("An organization with that name is already listed. Sign in instead, or use your "
                           "full registered name.")
    lat, lon = CITIES[city]
    org_id = repository.create_member_organization({
        "name": name, "description": description.strip(), "country": country_of(city), "region": city,
        "lat": lat, "lon": lon, "accepts": accepts.strip(), "website": (website or "").strip(),
        "min_months": min_months, "password_hash": hash_password(password), "created_at": _now(),
    })
    return {"ok": True, "organization_id": org_id}


@safe
def sign_in(org_id, password):
    stored = repository.get_member_password_hash(org_id)
    if not stored or not check_password(password, stored):
        raise ServiceError("That organization and password don't match.")
    return {"ok": True, "organization_id": org_id}
