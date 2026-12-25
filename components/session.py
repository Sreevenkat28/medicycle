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


ADMIN_VIEWS = {"Admin": "admin", "Organization": "organization", "Vendor": "vendor"}


def holds_role(account, role):
    """Whether the account really has the role, whatever view the admin has picked."""
    return bool(account) and bool({"vendor": account["is_vendor"], "organization": account["is_org"],
                                   "admin": account["is_admin"]}.get(role))


def admin_view():
    """The role the admin is looking at the site as (admins pick one view at a time)."""
    return ADMIN_VIEWS.get(st.session_state.get("admin_view", "Admin"), "admin")  # plain state, not a widget key


def has_role(account, role):
    """Whether the role is active right now: the admin sees one view at a time, others their own roles."""
    if not holds_role(account, role):
        return False
    return not account["is_admin"] or admin_view() == role


def pick_admin_view():
    # The dropdown's own key is reset when the page changes, so the choice is kept under a plain key.
    st.session_state["admin_view"] = st.session_state.get("admin_view_pick", "Admin")
    st.session_state["_goto"] = ROLE_PAGES[admin_view()]


def follow_admin_view(account, target):
    """A button that opens another role's page switches the admin to that view, so the page is there to open."""
    if account and account["is_admin"]:
        for name, role in ADMIN_VIEWS.items():
            if ROLE_PAGES[role] == target:
                st.session_state["admin_view"] = name


def sign_in_as(account_id, role=None):
    st.session_state["account_id"] = account_id
    if role:
        st.session_state["_goto"] = ROLE_PAGES[role]


def sign_out():
    for key in [k for k in st.session_state if k.startswith(("account_id", "acct_", "ven_", "org_", "adm_",
                                                                 "admin_view"))]:
        del st.session_state[key]
    st.session_state["_goto"] = "pages/account.py"
