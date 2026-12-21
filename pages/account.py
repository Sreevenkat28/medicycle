"""Sign in / create account. Three doors — Vendor, Organization, Admin — onto one account system:
the same person can be a vendor and an organization with one login."""
import streamlit as st

from components import ui
from components.session import ROLE_PAGES, current_account, has_role, sign_in_as
from services import auth_service
from services.verification import CODE_MINUTES, mask
from services.geo import CITY_NAMES, DEFAULT_CITY

ROLE_TEXT = {
    "vendor": ("Vendor", "Give away sealed, in-date medicine you no longer need. Free — nothing is sold."),
    "organization": ("Organization", "Clinics, charities and NGOs: claim verified medicine and post what you need."),
    "admin": ("Admin", "MediCycle staff: check items and photos, verify organizations, handle returns."),
}


def _org_fields(prefix):
    st.text_input("Organization name", key=f"{prefix}_org_name", max_chars=80)
    st.session_state.setdefault(f"{prefix}_org_city", DEFAULT_CITY)
    st.selectbox("City", CITY_NAMES, key=f"{prefix}_org_city")
    st.text_area("What you do (one or two sentences)", key=f"{prefix}_org_desc", max_chars=300, height=80)
    st.text_area("What medicines you can accept", key=f"{prefix}_org_accepts", max_chars=300, height=80)
    a, b = st.columns(2)
    a.text_input("Website (optional)", key=f"{prefix}_org_site", placeholder="https://")
    b.number_input("Min. months before expiry", 0, 36, 3, key=f"{prefix}_org_months")


def _org_from_state(prefix):
    g = st.session_state.get
    return {"name": g(f"{prefix}_org_name", ""), "city": g(f"{prefix}_org_city"), "description": g(f"{prefix}_org_desc", ""),
            "accepts": g(f"{prefix}_org_accepts", ""), "website": g(f"{prefix}_org_site", ""),
            "min_months": int(g(f"{prefix}_org_months", 0))}


def _do_sign_in(role):
    """Step 1: the password. The person isn't signed in until the emailed code is checked."""
    g = st.session_state.get
    res = auth_service.begin_sign_in(g(f"acct_{role}_user", ""), g(f"acct_{role}_pw", ""))
    st.session_state[f"acct_{role}_pw"] = ""
    if res["ok"]:
        st.session_state["acct_pending"] = {**res, "kind": "signin", "role": role}
    else:
        st.session_state["acct_flash"] = res


def _do_sign_up(role):
    g = st.session_state.get
    p = f"acct_new_{role}"
    as_vendor = role == "vendor" or bool(g(f"{p}_also"))
    as_org = role == "organization" or bool(g(f"{p}_also"))
    org = _org_from_state(p) if as_org else None
    res = auth_service.begin_sign_up(g(f"{p}_email", ""), g(f"{p}_user", ""), g(f"{p}_name", ""), g(f"{p}_pw", ""),
                                     g(f"{p}_pw2", ""), as_vendor, as_org, org)
    st.session_state[f"{p}_pw"] = st.session_state[f"{p}_pw2"] = ""
    if res["ok"]:
        st.session_state["acct_pending"] = {**res, "kind": "signup", "role": role}
    else:
        st.session_state["acct_flash"] = res


def _do_verify():
    """Step 2: the emailed code. Only this signs anyone in."""
    pending = st.session_state.get("acct_pending")
    if not pending:
        return
    code = st.session_state.get("acct_otp", "")
    st.session_state["acct_otp"] = ""
    if pending["kind"] == "signup":
        res = auth_service.finish_sign_up(pending["challenge_id"], code, pending["record"])
    else:
        res = auth_service.finish_sign_in(pending["challenge_id"], code)
    if not res["ok"]:
        st.session_state["acct_flash"] = res
        return
    st.session_state.pop("acct_pending")
    st.session_state["account_id"] = res["account_id"]
    if pending["kind"] == "signup":
        # stay on My account so the recovery code is seen before going anywhere else
        st.session_state["acct_recovery_code"] = res["recovery_code"]
        st.session_state["acct_flash"] = {"ok": True, "message": "Email verified and account created. Welcome!"}
    elif has_role(current_account(), pending["role"]):
        sign_in_as(res["account_id"], pending["role"])
    else:
        st.session_state["acct_flash"] = {
            "ok": True, "message": f"Signed in. This account isn't set up as {ROLE_TEXT[pending['role']][0].lower()} — "
                                   "see your roles below."}


def _send_code():
    """Send another code, or the first one for an older account that is adding its email."""
    pending = st.session_state.get("acct_pending")
    if not pending:
        return
    if pending["kind"] == "signup":
        res = auth_service.resend_sign_up_code(pending["email"])
    else:
        new_email = pending.get("email") or st.session_state.get("acct_add_email", "")
        res = auth_service.send_sign_in_code(pending["account_id"], new_email)
    if res["ok"]:
        st.session_state["acct_pending"] = {**pending, **res, "need_email": False}
        res = {"ok": True, "message": "Code sent."}
    st.session_state["acct_flash"] = res


def _cancel():
    st.session_state.pop("acct_pending", None)


def _code_step(pending):
    with st.container(border=True):
        if pending.get("need_email"):
            ui.card_title("Add your email", "Your account doesn't have one yet")
            st.text_input("Email", key="acct_add_email")
            st.button("Send code", key="acct_add_email_btn", type="primary", width="stretch", on_click=_send_code)
        else:
            ui.card_title("Check your email", f"We sent a 6-digit code to {mask(pending['email'])}")
            st.text_input("Verification code", key="acct_otp", max_chars=7, placeholder="123456")
            st.button("Verify", key="acct_otp_btn", type="primary", width="stretch", on_click=_do_verify)
            st.caption(f"The code works once and lasts {CODE_MINUTES} minutes. Not there? Check your spam folder.")
            st.button("Send a new code", key="acct_otp_resend", width="stretch", on_click=_send_code)
        st.button("Start again", key="acct_otp_cancel", type="tertiary", on_click=_cancel)


def _do_reset(role):
    g = st.session_state.get
    p = f"acct_{role}_forgot"
    res = auth_service.reset_password(g(f"{p}_user", ""), g(f"{p}_code", ""), g(f"{p}_pw", ""), g(f"{p}_pw2", ""))
    for k in ("code", "pw", "pw2"):
        st.session_state[f"{p}_{k}"] = ""
    if res["ok"]:  # they still sign in with the new password and an email code
        st.session_state["acct_recovery_code"] = res["recovery_code"]
    st.session_state["acct_flash"] = res


def _forgot(role):
    p = f"acct_{role}_forgot"
    with st.expander("Forgot password?"):
        st.caption("Enter your email or username and the recovery code you saved when you signed up. Lost it too? Ask a "
                   "MediCycle admin for a one-time reset code.")
        st.text_input("Email or username", key=f"{p}_user")
        st.text_input("Recovery or reset code", key=f"{p}_code", placeholder="XXXX-XXXX-XXXX-XXXX")
        a, b = st.columns(2)
        a.text_input("New password", type="password", key=f"{p}_pw")
        b.text_input("Repeat new password", type="password", key=f"{p}_pw2")
        st.button("Reset password", key=f"{p}_btn", width="stretch", on_click=_do_reset, args=(role,))


def _create(role):
    title = ROLE_TEXT[role][0].lower()
    p = f"acct_new_{role}"
    with st.expander(f"New here? Create a {title} account" if role == "vendor"
                     else f"New here? Create an {title} account"):
        st.text_input("Email", key=f"{p}_email", help="We send a code here now and each time you sign in.")
        st.text_input("Username", key=f"{p}_user", help="3–30 letters or numbers. Not your email.")
        st.text_input("Display name", key=f"{p}_name", max_chars=60)
        a, b = st.columns(2)
        a.text_input("Password (10+ characters)", type="password", key=f"{p}_pw")
        b.text_input("Repeat password", type="password", key=f"{p}_pw2")
        other = "an organization" if role == "vendor" else "a vendor (I also want to give away medicine)"
        also = st.checkbox(f"This account is also {other}", key=f"{p}_also")
        if role == "organization" or also:
            st.markdown("**Organization details** — an admin verifies these before you can claim items.")
            _org_fields(p)
        st.caption("Your email stays private and is only used for codes. After signing up you'll get a recovery code — "
                   "save it so you can reset your password.")
        st.button("Create account", type="primary", key=f"{p}_create", width="stretch",
                  on_click=_do_sign_up, args=(role,))


def _door(role):
    title, text = ROLE_TEXT[role]
    st.caption(text)
    with st.container(border=True):
        st.text_input("Admin email" if role == "admin" else "Email or username", key=f"acct_{role}_user")
        st.text_input("Password", type="password", key=f"acct_{role}_pw")
        st.button("Sign in", type="primary", key=f"acct_{role}_login", width="stretch",
                  on_click=_do_sign_in, args=(role,))
    if role == "admin":
        st.caption("There's one admin account, tied to the owner's email. Nobody can sign up as an admin.")
        if not auth_service.admin_configured():
            st.info("Admin sign-in isn't set up yet. The owner needs to add MEDICYCLE_ADMIN_PASSWORD "
                    "(10+ characters) in the app's secrets.", icon=":material/key:")
    else:
        _forgot(role)
        _create(role)


def _add_role(role):
    account = current_account()
    org = _org_from_state("acct_add") if role == "organization" else None
    st.session_state["acct_flash"] = auth_service.add_role(account["id"], role, org)


def _recovery_notice():
    code = st.session_state.get("acct_recovery_code")
    if not code:
        return
    with st.container(border=True, key="acct_code_box"):
        ui.card_title("Save your recovery code", "You'll only see it once")
        st.write("If you forget your password, this code lets you set a new one. Write it down or keep it in a "
                 "password manager. MediCycle can't show it again.")
        st.code(code, language=None)
        st.button("I've saved it", key="acct_code_done", type="primary",
                  on_click=lambda: st.session_state.pop("acct_recovery_code", None))


def _change_password(account):
    g = st.session_state.get
    res = auth_service.change_password(account["id"], g("acct_cp_old", ""), g("acct_cp_new", ""), g("acct_cp_new2", ""))
    for k in ("acct_cp_old", "acct_cp_new", "acct_cp_new2"):
        st.session_state[k] = ""
    st.session_state["acct_flash"] = res


def _new_code(account):
    res = auth_service.regenerate_recovery_code(account["id"], st.session_state.get("acct_rc_pw", ""))
    st.session_state["acct_rc_pw"] = ""
    if res["ok"]:
        st.session_state["acct_recovery_code"] = res["recovery_code"]
    st.session_state["acct_flash"] = res


def security(account):
    ui.section("Security", "Password and recovery code.")
    if account["is_admin"]:
        st.info("The admin password comes from the MEDICYCLE_ADMIN_PASSWORD secret. Change it there and restart "
                "the app.", icon=":material/key:")
        return
    left, right = st.columns(2, gap="large")
    with left.expander("Change password"):
        st.text_input("Current password", type="password", key="acct_cp_old")
        st.text_input("New password (10+ characters)", type="password", key="acct_cp_new")
        st.text_input("Repeat new password", type="password", key="acct_cp_new2")
        st.button("Change password", key="acct_cp_btn", width="stretch", on_click=_change_password, args=(account,))
    with right.expander("Get a new recovery code"):
        st.caption("Lost your recovery code? Make a new one. The old one stops working.")
        st.text_input("Current password", type="password", key="acct_rc_pw")
        st.button("Make new recovery code", key="acct_rc_btn", width="stretch", on_click=_new_code, args=(account,))


def my_account(account):
    ui.hero("Account", f"Hi, {account['display_name']}.", "Your roles and where to go next.", small=True)
    ui.flash("acct_flash")
    _recovery_notice()
    cols = st.columns(3)
    for col, role in zip(cols, ("vendor", "organization", "admin")):
        title, text = ROLE_TEXT[role]
        with col.container(border=True):
            ui.card_title(title, "Active" if has_role(account, role) else "Not active")
            ui.card_body(text)
            if has_role(account, role):
                st.button(f"Open {title.lower()} page", key=f"acct_open_{role}", width="stretch", type="primary",
                          on_click=lambda r=role: st.session_state.update(_goto=ROLE_PAGES[r]))
            elif role == "vendor":
                st.button("Become a vendor too", key="acct_add_vendor", width="stretch",
                          on_click=_add_role, args=("vendor",))
            elif role == "organization":
                with st.expander("Add an organization"):
                    _org_fields("acct_add")
                    st.button("Add organization", key="acct_add_org", width="stretch",
                              on_click=_add_role, args=("organization",))
            else:
                st.caption("Set up by the MediCycle team only.")
    security(account)


def show():
    account = current_account()
    if account:
        ui.strip()
        my_account(account)
        ui.footer()
        return
    ui.hero("Sign in", "Welcome to MediCycle.", "Sign in to continue.", small=True)
    _, mid, _ = st.columns([1, 1.3, 1])
    with mid:
        st.session_state.pop("acct_wanted", None)
        ui.flash("acct_flash")
        _recovery_notice()
        if st.session_state.get("acct_pending"):
            _code_step(st.session_state["acct_pending"])
            return
        tabs = st.tabs(["Vendor", "Organization", "Admin"])
        for tab, role in zip(tabs, ("vendor", "organization", "admin")):
            with tab:
                _door(role)


show()
