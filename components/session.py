"""Who is signed in, for this browser session only (signing in again is needed after a reload)."""
import streamlit as st

from data import repository

ROLE_PAGES = {"vendor": "pages/vendor.py", "organization": "pages/organization.py", "admin": "pages/admin.py"}


def current_account():
    account_id = st.session_state.get("account_id")
    account = repository.get_account(account_id) if account_id else None
    if account_id and account is None:
        sign_out()
    return account


def has_role(account, role):
    return bool(account) and bool({"vendor": account["is_vendor"], "organization": account["is_org"],
                                   "admin": account["is_admin"]}.get(role))


def sign_in_as(account_id, role=None):
    st.session_state["account_id"] = account_id
    if role:
        st.session_state["_goto"] = ROLE_PAGES[role]


def sign_out():
    for key in [k for k in st.session_state if k.startswith(("account_id", "acct_", "ven_", "org_", "adm_"))]:
        del st.session_state[key]
    st.session_state["_goto"] = "pages/account.py"
