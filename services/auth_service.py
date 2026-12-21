"""Accounts and roles.

One account per person. An account can be a vendor (lists medicine to give away), an organization
(claims medicine), or both. Admin accounts can't be created by signing up: the admin is set up from
the MEDICYCLE_ADMIN_PASSWORD secret (see ensure_admin)."""
import hashlib
import hmac
import logging
import re
import secrets
from datetime import datetime, timedelta, timezone

from data import repository
from services import verification
from services.common import ServiceError, read_secret as _secret, safe
from services.geo import CITIES, country_of
from services.validation import MIN_PASSWORD, looks_personal, validate_organization_details

logger = logging.getLogger(__name__)

_ITERATIONS = 200_000
MAX_FAILED = 5
LOCK_MINUTES = 15
_USERNAME_RE = re.compile(r"[A-Za-z0-9_.-]{3,30}")
ADMIN_USERNAME_DEFAULT = "admin"  # reserved: nobody can sign up with it
# The owner's email, the only admin sign-in. Stored as a SHA-256 hash because this repo is public.
OWNER_EMAIL_SHA256 = "974c86b22cb91cc2ec8ce4728925095e3c23c3f4c2893af5d4904d44058d1545"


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

# Recovery and reset codes: 16 characters without look-alikes (0/O, 1/I/L), shown as XXXX-XXXX-XXXX-XXXX.
_CODE_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
RESET_HOURS = 24


def new_code():
    raw = "".join(secrets.choice(_CODE_ALPHABET) for _ in range(16))
    return "-".join(raw[i:i + 4] for i in range(0, 16, 4))


def _normal_code(code):
    return re.sub(r"[^A-Z0-9]", "", (code or "").upper())


def _hash_code(code):
    return hash_password(_normal_code(code))


def _check_code(code, stored):
    return bool(stored) and check_password(_normal_code(code), stored)


def _check_new_password(new_password, new_again):
    if len(new_password or "") < MIN_PASSWORD:
        raise ServiceError(f"Choose a password of at least {MIN_PASSWORD} characters.")
    if new_password != new_again:
        raise ServiceError("The two passwords don't match.")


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


def _check_sign_up(username, display_name, password, password_again, as_vendor, as_org, org):
    errors = _validate_signup(username, display_name, password, password_again, as_vendor, as_org)
    if as_org:
        org = org or {}
        errors += validate_organization_details(org.get("name"), org.get("city"), org.get("description"),
                                                org.get("accepts"), org.get("website"), org.get("min_months"))
    return errors


def _check_available(username, org, email):
    if repository.username_taken(username) or username.lower() in {ADMIN_USERNAME_DEFAULT, (admin_username() or "").lower()}:
        raise ServiceError("That username is taken. Choose another one.")
    if org and repository.organization_name_taken(org["name"].strip()):
        raise ServiceError("An organization with that name is already listed.")
    if email and (is_owner_email(email) or email == (admin_username() or "").lower()
                  or repository.get_account_auth_by_email(email)):
        raise ServiceError("That email can't be used for a new account. If it's yours, sign in instead.")


def _create(record):
    _check_available(record["username"], record["org"], record.get("email"))
    created = _now().isoformat()
    recovery_code = new_code()
    account_id = repository.create_account({
        "username": record["username"], "display_name": record["display_name"],
        "password_hash": record["password_hash"], "is_vendor": record["is_vendor"], "is_org": bool(record["org"]),
        "recovery_hash": _hash_code(recovery_code), "email": record.get("email"), "created_at": created,
    })
    if record["org"]:
        _create_org(account_id, record["org"], created)
    return {"ok": True, "account_id": account_id, "recovery_code": recovery_code}


def _record(username, display_name, password, as_vendor, as_org, org):
    return {"username": username.strip(), "display_name": display_name.strip(),
            "password_hash": hash_password(password), "is_vendor": bool(as_vendor), "org": org if as_org else None}


@safe
def sign_up(username, display_name, password, password_again, as_vendor, as_org, org=None):
    """Create an account without an email check. The app uses begin_sign_up / finish_sign_up instead.
    If as_org, `org` holds name, city, description, accepts, website, min_months."""
    errors = _check_sign_up(username, display_name, password, password_again, as_vendor, as_org, org)
    if errors:
        return {"ok": False, "errors": errors}
    return _create(_record(username, display_name, password, as_vendor, as_org, org))


@safe
def begin_sign_up(email, username, display_name, password, password_again, as_vendor, as_org, org=None):
    """Check the form and email a code. Nothing is saved until finish_sign_up; `record` is kept by the session."""
    errors = _check_sign_up(username, display_name, password, password_again, as_vendor, as_org, org)
    if errors:
        return {"ok": False, "errors": errors}
    email = verification.clean_email(email)
    _check_available(username.strip(), org if as_org else None, email)
    record = _record(username, display_name, password, as_vendor, as_org, org)
    return {"ok": True, "challenge_id": verification.send_code(email, "signup"), "email": email, "record": record}


@safe
def finish_sign_up(challenge_id, code, record):
    checked = verification.check_code(challenge_id, code, "signup")
    return _create({**record, "email": checked["email"]})


def _find_auth(identifier):
    """Accounts can sign in with their username or their verified email."""
    identifier = (identifier or "").strip()
    return repository.get_account_auth(identifier) or repository.get_account_auth_by_email(identifier)


def _login_email(auth):
    """Where this account's codes go. The admin's sign-in name is itself an email."""
    if auth["is_admin"] and "@" in auth["username"]:
        return auth["username"].lower()
    return auth["email"]


@safe
def begin_sign_in(identifier, password):
    """Step 1: password. Step 2: a code emailed to the account. Accounts made before emails existed get
    need_email, and the caller asks for one with send_sign_in_code."""
    res = sign_in(identifier, password)
    if not res["ok"]:
        return res
    email = _login_email(repository.get_account_auth_by_id(res["account_id"]))
    if not email:
        return {"ok": True, "account_id": res["account_id"], "need_email": True}
    return send_sign_in_code(res["account_id"])


@safe
def send_sign_in_code(account_id, new_email=None):
    """Call only after the password was checked. new_email is used only if the account has none yet."""
    auth = repository.get_account_auth_by_id(account_id)
    if auth is None:
        raise ServiceError("Start again from the sign-in form.")
    email = _login_email(auth)
    if not email:
        email = verification.clean_email(new_email)
        if is_owner_email(email) or repository.get_account_auth_by_email(email):
            raise ServiceError("That email can't be used for this account.")
    return {"ok": True, "account_id": account_id, "email": email,
            "challenge_id": verification.send_code(email, "signin", account_id)}


@safe
def finish_sign_in(challenge_id, code):
    checked = verification.check_code(challenge_id, code, "signin")
    auth = repository.get_account_auth_by_id(checked["account_id"])
    if auth is None:
        raise ServiceError("Start again from the sign-in form.")
    if not _login_email(auth):
        if repository.get_account_auth_by_email(checked["email"]):
            raise ServiceError("That email can't be used for this account.")
        repository.set_account_email(auth["id"], checked["email"])
    return {"ok": True, "account_id": auth["id"]}


@safe
def resend_sign_up_code(email):
    return {"ok": True, "email": email, "challenge_id": verification.send_code(email, "signup")}


def _create_org(account_id, org, created):
    lat, lon = CITIES[org["city"]]
    repository.create_member_organization({
        "name": org["name"].strip(), "description": org["description"].strip(), "country": country_of(org["city"]),
        "region": org["city"], "lat": lat, "lon": lon, "accepts": org["accepts"].strip(),
        "website": (org.get("website") or "").strip(), "min_months": org["min_months"],
        "owner_account_id": account_id, "created_at": created,
    })


@safe
def set_up_org(account_id, org):
    """Add organization details for an account that already has the organization role but no details yet."""
    account = repository.get_account(account_id)
    if account is None or not account["is_org"]:
        raise ServiceError("This account isn't an organization account.")
    if repository.get_organization_for_account(account_id):
        raise ServiceError("Your organization is already set up.")
    errors = validate_organization_details(org.get("name"), org.get("city"), org.get("description"),
                                           org.get("accepts"), org.get("website"), org.get("min_months"))
    if errors:
        return {"ok": False, "errors": errors}
    if repository.organization_name_taken(org["name"].strip()):
        raise ServiceError("An organization with that name is already listed.")
    _create_org(account_id, org, _now().isoformat())
    if account["is_admin"]:  # the admin is who verifies organizations
        repository.set_organization_verification(repository.get_organization_for_account(account_id)["id"],
                                                 "verified", "Set up by the admin")
        return {"ok": True, "message": "Organization added and verified."}
    return {"ok": True, "message": "Organization added. An admin will verify it before you can claim items."}


@safe
def sign_in(username, password):
    """The password step only; the app follows it with an email code (begin_sign_in).
    Same message for unknown user and wrong password; locks for 15 minutes after 5 failures."""
    generic = "Username and password don't match."
    username = (username or "").strip()
    auth = _find_auth(username)
    if auth is None:
        _create_owner_admin(username)
        auth = repository.get_account_auth(username)
    if auth is None:
        check_password(password, _DUMMY_HASH)  # keep timing similar
        raise ServiceError(generic)
    now = _now()
    if auth["locked_until"] and datetime.fromisoformat(auth["locked_until"]) > now:
        raise ServiceError("Too many failed attempts. Try again in a few minutes.")
    if not check_password(password, auth["password_hash"]):
        _record_failure(auth, now)
        raise ServiceError(generic)
    repository.record_login_result(auth["id"], True)
    return {"ok": True, "account_id": auth["id"]}


def _record_failure(auth, now):
    failed = auth["failed_logins"] + 1
    locked = (now + timedelta(minutes=LOCK_MINUTES)).isoformat() if failed >= MAX_FAILED else None
    repository.record_login_result(auth["id"], False, 0 if locked else failed, locked)


@safe
def reset_password(username, code, new_password, new_again):
    """Forgot password: username + recovery code (or a reset code from an admin) → new password.
    Wrong codes count towards the same lockout as sign-in. Returns a fresh recovery code."""
    generic = "That username and code don't match."
    _check_new_password(new_password, new_again)
    auth = _find_auth(username)
    if auth is None:
        check_password("x", _DUMMY_HASH)
        raise ServiceError(generic)
    if auth["is_admin"]:
        raise ServiceError("Admin passwords are changed through the MEDICYCLE_ADMIN_PASSWORD secret.")
    now = _now()
    if auth["locked_until"] and datetime.fromisoformat(auth["locked_until"]) > now:
        raise ServiceError("Too many failed attempts. Try again in a few minutes.")
    by_recovery = _check_code(code, auth["recovery_hash"])
    by_reset = (not by_recovery and auth["reset_expires"] and datetime.fromisoformat(auth["reset_expires"]) > now
                and _check_code(code, auth["reset_hash"]))
    if not (by_recovery or by_reset):
        _record_failure(auth, now)
        raise ServiceError(generic)
    recovery_code = new_code()
    repository.set_password(auth["id"], hash_password(new_password), _hash_code(recovery_code))
    logger.info("Password reset for account %s (%s)", auth["id"], "recovery code" if by_recovery else "admin code")
    return {"ok": True, "account_id": auth["id"], "recovery_code": recovery_code,
            "message": "Password changed. Save your new recovery code, then sign in."}


@safe
def change_password(account_id, current, new_password, new_again):
    auth = repository.get_account_auth_by_id(account_id)
    if auth is None:
        raise ServiceError("Sign in first.")
    if auth["is_admin"]:
        raise ServiceError("Admin passwords are changed through the MEDICYCLE_ADMIN_PASSWORD secret.")
    if not check_password(current, auth["password_hash"]):
        raise ServiceError("Your current password isn't right.")
    _check_new_password(new_password, new_again)
    if new_password == current:
        raise ServiceError("Choose a password you haven't just used.")
    repository.set_password(account_id, hash_password(new_password))
    return {"ok": True, "message": "Password changed."}


@safe
def regenerate_recovery_code(account_id, current):
    auth = repository.get_account_auth_by_id(account_id)
    if auth is None:
        raise ServiceError("Sign in first.")
    if not check_password(current, auth["password_hash"]):
        raise ServiceError("Your current password isn't right.")
    code = new_code()
    repository.set_recovery_hash(account_id, _hash_code(code))
    return {"ok": True, "recovery_code": code, "message": "New recovery code made. The old one no longer works."}


@safe
def issue_reset_code(admin_id, account_id):
    """Admin only: a one-time code, valid for 24 hours, to hand to someone who lost their recovery code."""
    admin = repository.get_account(admin_id)
    if not (admin and admin["is_admin"]):
        raise ServiceError("Only admins can do that.")
    target = repository.get_account(account_id)
    if target is None:
        raise ServiceError("That account doesn't exist.")
    if target["is_admin"]:
        raise ServiceError("Admin passwords are changed through the MEDICYCLE_ADMIN_PASSWORD secret.")
    code = new_code()
    expires = (_now() + timedelta(hours=RESET_HOURS)).isoformat()
    repository.set_reset_code(account_id, _hash_code(code), expires)
    logger.info("Admin %s issued a reset code for account %s", admin_id, account_id)
    return {"ok": True, "code": code, "username": target["username"], "expires": expires,
            "message": f"Reset code for {target['username']} made. It works once, for {RESET_HOURS} hours."}


def is_owner_email(username):
    digest = hashlib.sha256((username or "").strip().lower().encode()).hexdigest()
    return hmac.compare_digest(digest, OWNER_EMAIL_SHA256)


def _admin_password():
    password = _secret("MEDICYCLE_ADMIN_PASSWORD")
    if password and len(password) < MIN_PASSWORD:
        logger.warning("MEDICYCLE_ADMIN_PASSWORD is too short; admin not configured")
        return None
    return password


def admin_configured():
    return bool(_admin_password())


def admin_username():
    """The one admin sign-in: MEDICYCLE_ADMIN_USERNAME if set, else the owner's account once it exists."""
    configured = (_secret("MEDICYCLE_ADMIN_USERNAME") or "").strip().lower()
    if configured:
        return configured
    return next((a["username"] for a in repository.list_accounts()
                 if a["is_admin"] and is_owner_email(a["username"])), None)


def _create_owner_admin(username):
    """The first sign-in attempt with the owner's email creates the admin account. Its password is always the
    secret, never what was typed, so knowing the email isn't enough and the normal lockout applies."""
    password = _admin_password()
    if password and not _secret("MEDICYCLE_ADMIN_USERNAME") and is_owner_email(username):
        repository.upsert_admin(username.lower(), "MediCycle admin", hash_password(password), _now().isoformat())
        ensure_admin()


def ensure_admin():
    """Keep the single admin account in step with the secrets and retire any other admin.
    Returns True if the admin account exists."""
    password = _admin_password()
    if not password:
        return False
    username = admin_username()
    if username is None:  # the owner hasn't signed in yet
        if any(a["is_admin"] for a in repository.list_accounts()):
            repository.retire_other_admins(0)
        return False
    key = (str(repository.get_db_path_marker()), username, hashlib.sha256(password.encode()).hexdigest())
    if _ADMIN_READY.get(key):
        return True
    auth = repository.get_account_auth(username)
    if auth and not auth["is_admin"]:
        logger.warning("Admin username is already used by a normal account; admin not configured")
        return False
    if not (auth and check_password(password, auth["password_hash"])):
        repository.upsert_admin(username, "MediCycle admin", hash_password(password), _now().isoformat())
    repository.retire_other_admins(repository.get_account_auth(username)["id"])
    _ADMIN_READY[key] = True
    return True


_ADMIN_READY = {}
