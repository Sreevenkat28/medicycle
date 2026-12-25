"""One-time email codes for sign-up and sign-in, and the owner's admin account."""
import hashlib
from datetime import datetime, timedelta, timezone

from data import repository
from data.database import get_connection
from services import auth_service as auth, mailer, verification
from tests.helpers import ADMIN_EMAIL, ADMIN_PASSWORD, PASSWORD, admin, vendor

EMAIL = "someone@example.com"


def with_email():
    v = vendor()
    repository.set_account_email(v, EMAIL)
    return v


def wrong(code):
    return f"{(int(code) + 1) % 1_000_000:06d}"


def age_codes(minutes):
    """Make every code look older, as if time had passed."""
    past = (datetime.now(timezone.utc) - timedelta(minutes=minutes)).isoformat()
    with get_connection() as conn:
        conn.execute("UPDATE email_codes SET created_at = ?", (past,))


def begin_sign_up(email=EMAIL, username="fresh"):
    return auth.begin_sign_up(email, username, "Fresh", PASSWORD, PASSWORD, True, False)


def test_sign_up_saves_nothing_until_the_code(outbox):
    res = begin_sign_up()
    assert res["ok"] and outbox[-1][0] == EMAIL and repository.get_account_auth("fresh") is None
    code = outbox[-1][1]
    assert not auth.finish_sign_up(res["challenge_id"], wrong(code), res["record"])["ok"]
    assert auth.finish_sign_up(res["challenge_id"], code, res["record"])["ok"]
    assert repository.get_account_auth("fresh")["email"] == EMAIL


def test_sign_in_by_username_or_email_and_code_works_once(outbox):
    v = with_email()
    res = auth.begin_sign_in(EMAIL.upper(), PASSWORD)
    assert res["ok"]
    assert auth.finish_sign_in(res["challenge_id"], outbox[-1][1])["account_id"] == v
    assert not auth.finish_sign_in(res["challenge_id"], outbox[-1][1])["ok"]
    age_codes(2)
    assert auth.begin_sign_in("vendor1", PASSWORD)["ok"]


def test_wrong_password_sends_no_code(outbox):
    with_email()
    assert not auth.begin_sign_in(EMAIL, "wrong-password")["ok"] and outbox == []


def test_five_wrong_codes_kill_the_code(outbox):
    with_email()
    cid = auth.begin_sign_in(EMAIL, PASSWORD)["challenge_id"]
    for _ in range(verification.MAX_TRIES):
        assert not auth.finish_sign_in(cid, wrong(outbox[-1][1]))["ok"]
    assert "too many" in auth.finish_sign_in(cid, outbox[-1][1])["errors"][0]


def test_expired_code_refused(outbox):
    with_email()
    cid = auth.begin_sign_in(EMAIL, PASSWORD)["challenge_id"]
    with get_connection() as conn:
        conn.execute("UPDATE email_codes SET expires_at = '2020-01-01T00:00:00+00:00'")
    assert "expired" in auth.finish_sign_in(cid, outbox[-1][1])["errors"][0]


def test_sign_up_code_cannot_sign_in(outbox):
    res = begin_sign_up()
    assert not auth.finish_sign_in(res["challenge_id"], outbox[-1][1])["ok"]


def test_resend_waits_a_minute_and_replaces_the_old_code(outbox):
    v = with_email()
    first = auth.begin_sign_in(EMAIL, PASSWORD)["challenge_id"]
    assert not auth.send_sign_in_code(v)["ok"] and len(outbox) == 1
    age_codes(2)
    second = auth.send_sign_in_code(v)
    assert second["ok"]
    assert not auth.finish_sign_in(first, outbox[0][1])["ok"]
    assert auth.finish_sign_in(second["challenge_id"], outbox[1][1])["ok"]


def test_hourly_limit(outbox):
    v = with_email()
    for _ in range(verification.MAX_PER_HOUR):
        assert auth.send_sign_in_code(v)["ok"]
        age_codes(2)
    assert not auth.send_sign_in_code(v)["ok"]


def test_codes_are_stored_hashed(outbox):
    begin_sign_up()
    with get_connection() as conn:
        row = dict(conn.execute("SELECT * FROM email_codes").fetchone())
    assert outbox[-1][1] not in [str(value) for value in row.values()]


def test_account_without_email_adds_one(outbox):
    v = vendor()
    assert auth.begin_sign_in("vendor1", PASSWORD)["need_email"]
    assert not auth.send_sign_in_code(v, "not-an-email")["ok"]
    res = auth.send_sign_in_code(v, EMAIL)
    assert auth.finish_sign_in(res["challenge_id"], outbox[-1][1])["ok"]
    assert repository.get_account_auth("vendor1")["email"] == EMAIL


def test_used_and_admin_emails_cannot_sign_up(monkeypatch):
    admin(monkeypatch)
    with_email()
    assert not begin_sign_up(EMAIL)["ok"] and not begin_sign_up(ADMIN_EMAIL)["ok"]


def test_failed_email_signs_nobody_in_and_can_be_retried(monkeypatch, outbox):
    with_email()

    def broken(*args):
        raise OSError("smtp down")
    with monkeypatch.context() as m:
        m.setattr(mailer, "send_code", broken)
        res = auth.begin_sign_in(EMAIL, PASSWORD)
    assert not res["ok"] and "smtp" not in res["errors"][0]
    assert auth.begin_sign_in(EMAIL, PASSWORD)["ok"]


def test_admin_needs_a_code_too(monkeypatch, outbox):
    a = admin(monkeypatch)
    res = auth.begin_sign_in(ADMIN_EMAIL, ADMIN_PASSWORD)
    assert outbox[-1][0] == ADMIN_EMAIL
    assert auth.finish_sign_in(res["challenge_id"], outbox[-1][1])["account_id"] == a


def test_owner_email_creates_the_only_admin(monkeypatch):
    old = admin(monkeypatch)
    owner = "real-owner@example.com"
    monkeypatch.delenv("MEDICYCLE_ADMIN_USERNAME")
    monkeypatch.setattr(auth, "OWNER_EMAIL_SHA256", hashlib.sha256(owner.encode()).hexdigest())
    assert not auth.sign_in(owner, "a-guessed-password")["ok"]
    assert auth.sign_in(owner, ADMIN_PASSWORD)["ok"]
    assert [a["username"] for a in repository.list_accounts() if a["is_admin"]] == [owner]
    assert not repository.get_account(old)["is_admin"]
