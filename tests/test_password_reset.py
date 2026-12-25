"""Forgot password (recovery code / admin reset code), change password, new recovery code."""
from datetime import datetime, timedelta, timezone

from data import repository
from services import auth_service
from tests.helpers import ADMIN_EMAIL, PASSWORD, admin, vendor

NEW = "brand-new-password-42"


def signup(username="resetme"):
    res = auth_service.sign_up(username, "Reset Me", PASSWORD, PASSWORD, True, False)
    assert res["ok"]
    return res


def test_sign_up_gives_recovery_code_stored_hashed():
    res = signup()
    code = res["recovery_code"]
    assert len(code) == 19 and code.count("-") == 3
    stored = repository.get_account_auth("resetme")["recovery_hash"]
    assert stored.startswith("pbkdf2_sha256$") and code.replace("-", "") not in stored


def test_reset_with_recovery_code():
    code = signup()["recovery_code"]
    res = auth_service.reset_password("resetme", code.lower().replace("-", " "), NEW, NEW)
    assert res["ok"] and res["recovery_code"] != code
    assert auth_service.sign_in("resetme", NEW)["ok"]
    assert not auth_service.sign_in("resetme", PASSWORD)["ok"]
    # the old recovery code is used up; the new one works
    assert not auth_service.reset_password("resetme", code, NEW + "x", NEW + "x")["ok"]
    assert auth_service.reset_password("resetme", res["recovery_code"], NEW + "x", NEW + "x")["ok"]


def test_reset_errors_are_generic_and_validated():
    code = signup()["recovery_code"]
    assert auth_service.reset_password("nobody", code, NEW, NEW)["errors"] == ["That username and code don't match."]
    assert auth_service.reset_password("resetme", "AAAA-AAAA-AAAA-AAAA", NEW, NEW)["errors"] == \
        ["That username and code don't match."]
    assert "at least" in auth_service.reset_password("resetme", code, "short", "short")["errors"][0]
    assert "match" in auth_service.reset_password("resetme", code, NEW, NEW + "!")["errors"][0]


def test_wrong_codes_lock_the_account():
    code = signup()["recovery_code"]
    for _ in range(auth_service.MAX_FAILED):
        auth_service.reset_password("resetme", "WRONG-CODE-0000-0000", NEW, NEW)
    res = auth_service.reset_password("resetme", code, NEW, NEW)
    assert not res["ok"] and "Too many" in res["errors"][0]


def test_reset_clears_lockout():
    code = signup()["recovery_code"]
    for _ in range(auth_service.MAX_FAILED - 1):
        auth_service.sign_in("resetme", "wrong-password")
    assert auth_service.reset_password("resetme", code, NEW, NEW)["ok"]
    assert repository.get_account_auth("resetme")["failed_logins"] == 0


def test_admin_reset_code(monkeypatch):
    a = admin(monkeypatch)
    uid = signup()["account_id"]
    res = auth_service.issue_reset_code(a, uid)
    assert res["ok"] and res["username"] == "resetme"
    assert auth_service.reset_password("resetme", res["code"], NEW, NEW)["ok"]
    assert not auth_service.reset_password("resetme", res["code"], NEW + "x", NEW + "x")["ok"]  # one use


def test_admin_reset_code_expires(monkeypatch):
    a = admin(monkeypatch)
    uid = signup()["account_id"]
    code = auth_service.issue_reset_code(a, uid)["code"]
    past = (datetime.now(timezone.utc) - timedelta(minutes=1)).isoformat()
    repository.set_reset_code(uid, repository.get_account_auth("resetme")["reset_hash"], past)
    assert not auth_service.reset_password("resetme", code, NEW, NEW)["ok"]


def test_only_admins_issue_codes_and_not_for_admins(monkeypatch):
    a = admin(monkeypatch)
    v = vendor()
    assert auth_service.issue_reset_code(v, a)["errors"] == ["Only admins can do that."]
    assert "secret" in auth_service.issue_reset_code(a, a)["errors"][0]


def test_admin_cannot_use_forgot_password(monkeypatch):
    admin(monkeypatch)
    res = auth_service.reset_password(ADMIN_EMAIL, "AAAA-AAAA-AAAA-AAAA", NEW, NEW)
    assert "secret" in res["errors"][0]


def test_change_password():
    uid = signup()["account_id"]
    assert "current password" in auth_service.change_password(uid, "nope", NEW, NEW)["errors"][0]
    assert "haven't just used" in auth_service.change_password(uid, PASSWORD, PASSWORD, PASSWORD)["errors"][0]
    assert auth_service.change_password(uid, PASSWORD, NEW, NEW)["ok"]
    assert auth_service.sign_in("resetme", NEW)["ok"]


def test_regenerate_recovery_code():
    res = signup()
    uid, old = res["account_id"], res["recovery_code"]
    assert not auth_service.regenerate_recovery_code(uid, "nope")["ok"]
    new = auth_service.regenerate_recovery_code(uid, PASSWORD)["recovery_code"]
    assert not auth_service.reset_password("resetme", old, NEW, NEW)["ok"]
    assert auth_service.reset_password("resetme", new, NEW, NEW)["ok"]
