"""One-time email codes: 6 digits, valid 10 minutes, one use, 5 tries. Only a hash is stored."""
import hashlib
import hmac
import logging
import re
import secrets
from datetime import datetime, timedelta, timezone

from data import repository
from services import mailer
from services.common import ServiceError

logger = logging.getLogger(__name__)

CODE_MINUTES = 10
MAX_TRIES = 5
RESEND_SECONDS = 60
MAX_PER_HOUR = 10    # per email address (a page reload means signing in again)
MAX_PER_DAY = 300    # whole app, so it can't be used to flood inboxes
_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")


def clean_email(email):
    email = (email or "").strip().lower()
    if len(email) > 254 or not _EMAIL_RE.fullmatch(email):
        raise ServiceError("Enter a valid email address.")
    return email


def mask(email):
    name, _, domain = email.partition("@")
    return f"{name[:2]}•••@{domain}"


def _hash(code, salt):
    return hashlib.pbkdf2_hmac("sha256", code.encode(), bytes.fromhex(salt), 200_000).hex()


def send_code(email, purpose, account_id=None):
    """Email a new code and return its challenge id. Earlier codes for the same purpose stop working."""
    if not mailer.configured():
        raise ServiceError("Email codes aren't set up yet, so nobody can sign in or sign up. The owner needs to add "
                           "MEDICYCLE_SMTP_USER and MEDICYCLE_SMTP_PASSWORD in the app's secrets.")
    now = datetime.now(timezone.utc)
    code, salt = f"{secrets.randbelow(1_000_000):06d}", secrets.token_hex(16)
    challenge_id = repository.create_email_code(
        {"email": email, "purpose": purpose, "account_id": account_id, "salt": salt, "code_hash": _hash(code, salt),
         "expires_at": (now + timedelta(minutes=CODE_MINUTES)).isoformat(), "created_at": now.isoformat()},
        cooldown_since=(now - timedelta(seconds=RESEND_SECONDS)).isoformat(),
        hour_since=(now - timedelta(hours=1)).isoformat(), day_since=(now - timedelta(days=1)).isoformat(),
        max_hour=MAX_PER_HOUR, max_day=MAX_PER_DAY)
    if challenge_id is None:
        raise ServiceError("A code was sent recently or too many were requested. Wait a minute and try again; "
                           "if that doesn't help, try again in an hour.")
    try:
        mailer.send(email, "Your MediCycle code",
                    f"Your MediCycle verification code is {code}\n\n"
                    f"It works once and expires in {CODE_MINUTES} minutes. Never share it; MediCycle won't ask for it.\n"
                    "If you didn't request this, you can ignore this email.\n")
    except Exception as exc:
        repository.delete_email_code(challenge_id)
        logger.error("Verification email failed: %s", type(exc).__name__)  # no address or server reply in logs
        raise ServiceError("We couldn't send the email. Check the address and try again later.")
    return challenge_id


def check_code(challenge_id, code, purpose):
    """Return the challenge (email, account_id) if the code is right; otherwise raise."""
    code = re.sub(r"\s", "", code or "")
    if not re.fullmatch(r"[0-9]{6}", code):
        raise ServiceError("Enter the 6-digit code from the email.")
    row = repository.try_email_code(challenge_id, purpose, datetime.now(timezone.utc).isoformat(), MAX_TRIES)
    if row is None:
        raise ServiceError("That code has expired or was tried too many times. Ask for a new one.")
    if not hmac.compare_digest(_hash(code, row["salt"]), row["code_hash"]):
        raise ServiceError("That code isn't right. Check the email and try again.")
    if not repository.use_email_code(challenge_id):
        raise ServiceError("That code was already used. Ask for a new one.")
    return {"email": row["email"], "account_id": row["account_id"]}
