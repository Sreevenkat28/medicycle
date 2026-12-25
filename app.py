import logging

import streamlit as st

from components import ui
from components.session import current_account, follow_admin_view, has_role
from components.style import inject as inject_css
from data.database import initialize_database
from services.auth_service import ensure_admin
from services.donation_service import sweep_expired

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

st.set_page_config(page_title="MediCycle", page_icon="♻️", layout="wide", initial_sidebar_state="collapsed")

try:
    initialize_database()
    ensure_admin()
    sweep_expired()
except Exception:
    logging.getLogger(__name__).exception("Startup failed")
    st.error("The service is temporarily unavailable. Try again later.")
    st.stop()

st.session_state.setdefault("dark_mode", False)
inject_css(dark=st.session_state["dark_mode"])
account = current_account()
follow_admin_view(account, st.session_state.get("_goto"))

if account:
    paths = [("pages/home.py", "Home"), ("pages/explore.py", "Explore")]
    for role, path, title in (("vendor", "pages/vendor.py", "Vendor"),
                              ("organization", "pages/organization.py", "Organization"),
                              ("admin", "pages/admin.py", "Admin")):
        if has_role(account, role):
            paths.append((path, title))
    paths += [("pages/information.py", "Information"), ("pages/account.py", "My account")]
else:  # locked: nothing but sign-in and a short About page exists until someone signs in
    paths = [("pages/account.py", "Sign in"), ("pages/about.py", "About")]
pages = [st.Page(path, title=title, default=(i == 0)) for i, (path, title) in enumerate(paths)]

navigation = st.navigation(pages, position="top")
ui.top_bar(account)
target = st.session_state.pop("_goto", None)
if target:
    if target not in dict(paths):  # a role page this account can't open yet: sign in first
        st.session_state["acct_wanted"] = target
        target = "pages/account.py"
    st.switch_page(target)
navigation.run()
