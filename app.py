import logging
import os

import streamlit as st

from data.database import initialize_database
from data.seed import seed_demo_data
from services.donation_service import sweep_expired

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

st.set_page_config(page_title="MediCycle", page_icon="♻️", layout="wide", initial_sidebar_state="expanded")

try:
    initialize_database()
    if os.environ.get("MEDICYCLE_SEED_SAMPLES", "true").lower() != "false":
        seed_demo_data()
    sweep_expired()
except Exception:
    logging.getLogger(__name__).exception("Startup failed")
    st.error("The service is temporarily unavailable. Try again later.")
    st.stop()

with st.sidebar:
    st.markdown("### ♻️ MediCycle")
    st.caption("Unused medicines → organizations that can use them. PROTOTYPE.")

pages = {
    "Start": [
        st.Page("pages/home.py", title="Home", icon=":material/home:", default=True),
        st.Page("pages/how_it_works.py", title="How It Works", icon=":material/route:"),
    ],
    "Donate": [
        st.Page("pages/donate.py", title="Register a Donation", icon=":material/volunteer_activism:"),
        st.Page("pages/my_donation.py", title="My Donation", icon=":material/search:"),
    ],
    "Find": [
        st.Page("pages/ngo_directory.py", title="Nearby Organizations", icon=":material/apartment:"),
        st.Page("pages/requests_board.py", title="Organization Requests", icon=":material/list_alt:"),
        st.Page("pages/availability.py", title="Medicine Availability", icon=":material/dashboard:"),
        st.Page("pages/expiry_tracker.py", title="Expiry Tracker", icon=":material/event:"),
    ],
    "Organizations": [
        st.Page("pages/ngo_workspace.py", title="Organization Workspace", icon=":material/inbox:"),
    ],
    "Learn & Support": [
        st.Page("pages/about.py", title="About", icon=":material/info:"),
        st.Page("pages/safety_disposal.py", title="Safety & Disposal", icon=":material/health_and_safety:"),
        st.Page("pages/help_faq.py", title="Help & FAQ", icon=":material/help:"),
        st.Page("pages/privacy.py", title="Privacy Notice", icon=":material/lock:"),
        st.Page("pages/terms.py", title="Terms / Disclaimer", icon=":material/gavel:"),
    ],
}
st.navigation(pages).run()
