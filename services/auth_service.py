"""Accounts and roles.

One account per person. An account can be a vendor (lists medicine to give away), an organization
(claims medicine), or both. Admin accounts can't be created by signing up: the admin is set up from
the MEDICYCLE_ADMIN_PASSWORD secret (see ensure_admin)."""
import hashlib
import hmac
import logging
import os
import re
import secrets
from datetime import datetime, timedelta, timezone

from data import repository
from services.common import ServiceError, safe
from services.geo import CITIES, country_of
from services.validation import MIN_PASSWORD, looks_personal, validate_organization_details

logger = logging.getLogger(__name__)

_ITERATIONS = 200_000
MAX_FAILED = 5
LOCK_MINUTES = 15
_USERNAME_RE = re.compile(r"[A-Za-z0-9_.-]{3,30}")
ADMIN_USERNAME_DEFAULT = "admin"


def _now():
    return datetime.now(timezone.utc)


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


_DUMMY_HASH = hash_password("timing-equalizer")


def roles_of(account):
    return [r for r, flag in (("vendor", account["is_vendor"]), ("organization", account["is_org"]),
                              ("admin", account["is_admin"])) if flag]


def _validate_signup(username, display_name, password, password_again, as_vendor, as_org):
    errors = []
    username = (username or "").strip()
    if not _USERNAME_RE.fullmatch(username):
        errors.append("Choose a username of 3–30 letters, numbers, dots, dashes or underscores.")
    elif looks_personal(username):
        errors.append("Don't use an email address or phone number as your username.")
    name = (display_name or "").strip()
    if not name or len(name) > 60:
        errors.append("Enter a display name (up to 60 characters).")
    elif looks_personal(name):
        errors.append("Your display name looks like it contains contact details. Remove them.")
    if len(password or "") < MIN_PASSWORD:
        errors.append(f"Choose a password of at least {MIN_PASSWORD} characters.")
    elif password != password_again:
        errors.append("The two passwords don't match.")
    if not (as_vendor or as_org):
        errors.append("Choose at least one role: vendor, organization, or both.")
    return errors


@safe
def sign_up(username, display_name, password, password_again, as_vendor, as_org, org=None):
    """Create an account. If as_org, `org` holds name, city, description, accepts, website, min_months."""
    errors = _validate_signup(username, display_name, password, password_again, as_vendor, as_org)
    if as_org:
        org = org or {}
        errors += validate_organization_details(org.get("name"), org.get("city"), org.get("description"),
                                                org.get("accepts"), org.get("website"), org.get("min_months"))
    if errors:
        return {"ok": False, "errors": errors}
    username = username.strip()
    if repository.username_taken(username) or username.lower() == ADMIN_USERNAME_DEFAULT:
        raise ServiceError("That username is taken. Choose another one.")
    if as_org and repository.organization_name_taken(org["name"].strip()):
        raise ServiceError("An organization with that name is already listed.")
    created = _now().isoformat()
    account_id = repository.create_account({
        "username": username, "display_name": display_name.strip(), "password_hash": hash_password(password),
        "is_vendor": bool(as_vendor), "is_org": bool(as_org), "created_at": created,
    })
    if as_org:
        _create_org(account_id, org, created)
    return {"ok": True, "account_id": account_id}


def _create_org(account_id, org, created):
    lat, lon = CITIES[org["city"]]
    repository.create_member_organization({
        "name": org["name"].strip(), "description": org["description"].strip(), "country": country_of(org["city"]),
        "region": org["city"], "lat": lat, "lon": lon, "accepts": org["accepts"].strip(),
        "website": (org.get("website") or "").strip(), "min_months": org["min_months"],
        "owner_account_id": account_id, "created_at": created,
    })


@safe
def add_role(account_id, role, org=None):
    """Let an existing account also become a vendor or an organization."""
    account = repository.get_account(account_id)
    if account is None:
        raise ServiceError("Sign in first.")
    if role == "vendor":
        repository.set_account_roles(account_id, is_vendor=True)
        return {"ok": True, "message": "You can now list medicines as a vendor."}
    if role == "organization":
        if repository.get_organization_for_account(account_id) is None:
            org = org or {}
            errors = validate_organization_details(org.get("name"), org.get("city"), org.get("description"),
                                                   org.get("accepts"), org.get("website"), org.get("min_months"))
            if errors:
                return {"ok": False, "errors": errors}
            if repository.organization_name_taken(org["name"].strip()):
                raise ServiceError("An organization with that name is already listed.")
            _create_org(account_id, org, _now().isoformat())
        repository.set_account_roles(account_id, is_org=True)
        return {"ok": True, "message": "Organization added. An admin will verify it before you can claim items."}
    raise ServiceError("Unknown role.")


@safe
def sign_in(username, password):
    """Same message for unknown user and wrong password; locks for 15 minutes after 5 failures."""
    generic = "Username and password don't match."
    auth = repository.get_account_auth((username or "").strip())
    if auth is None:
        check_password(password, _DUMMY_HASH)  # keep timing similar
        raise ServiceError(generic)
    now = _now()
    if auth["locked_until"] and datetime.fromisoformat(auth["locked_until"]) > now:
        raise ServiceError("Too many failed attempts. Try again in a few minutes.")
    if not check_password(password, auth["password_hash"]):
        failed = auth["failed_logins"] + 1
        locked = (now + timedelta(minutes=LOCK_MINUTES)).isoformat() if failed >= MAX_FAILED else None
        repository.record_login_result(auth["id"], False, 0 if locked else failed, locked)
        raise ServiceError(generic)
    repository.record_login_result(auth["id"], True)
    return {"ok": True, "account_id": auth["id"]}


def _secret(name):
    value = os.environ.get(name)
    if value:
        return value
    try:  # Streamlit secrets (Streamlit Cloud → App settings → Secrets)
        import streamlit as st
        return st.secrets.get(name)
    except Exception:
        return None


def ensure_admin():
    """Create or update the admin account from MEDICYCLE_ADMIN_PASSWORD. Returns True if an admin exists."""
    password = _secret("MEDICYCLE_ADMIN_PASSWORD")
    if not password:
        return any(a["is_admin"] for a in repository.list_accounts())
    if len(password) < MIN_PASSWORD:
        logger.warning("MEDICYCLE_ADMIN_PASSWORD is too short; admin not configured")
        return False
    username = _secret("MEDICYCLE_ADMIN_USERNAME") or ADMIN_USERNAME_DEFAULT
    key = (str(repository.get_db_path_marker()), username, hashlib.sha256(password.encode()).hexdigest())
    if _ADMIN_READY.get(key):
        return True
    auth = repository.get_account_auth(username)
    if auth and not auth["is_admin"]:
        logger.warning("Admin username is already used by a normal account; admin not configured")
        return False
    if not (auth and check_password(password, auth["password_hash"])):
        repository.upsert_admin(username, "MediCycle admin", hash_password(password), _now().isoformat())
    _ADMIN_READY[key] = True
    return True


_ADMIN_READY = {}
