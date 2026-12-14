import logging
import os

import streamlit as st

from data.database import initialize_database
from data.seed import seed_sample_inquiries

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

st.set_page_config(
    page_title="MediCycle",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="expanded",
)

try:
    initialize_database()
    if os.environ.get("MEDICYCLE_SEED_SAMPLES", "true").lower() != "false":
        seed_sample_inquiries()
except Exception:
    logging.getLogger(__name__).exception("Database initialization failed")
    st.error("The demo service is temporarily unavailable. Try again later.")
    st.stop()

with st.sidebar:
    st.markdown("### ♻️ MediCycle")
    st.caption("Medicine program information & coordination — DEMO ONLY")

pages = {
    "Explore": [
        st.Page("pages/home.py", title="Home", icon=":material/home:", default=True),
        st.Page("pages/about.py", title="About", icon=":material/info:"),
        st.Page("pages/how_it_works.py", title="How It Works", icon=":material/route:"),
        st.Page("pages/directory.py", title="Program Directory", icon=":material/apartment:"),
        st.Page("pages/safety_disposal.py", title="Safety & Disposal", icon=":material/health_and_safety:"),
    ],
    "Demo Workspace": [
        st.Page("pages/demo_inquiry.py", title="Demo Inquiry", icon=":material/edit_note:"),
        st.Page("pages/demo_dashboard.py", title="Demo Dashboard", icon=":material/dashboard:"),
        st.Page("pages/demo_review_queue.py", title="Demo Review Queue", icon=":material/rule:"),
        st.Page("pages/demo_status_history.py", title="Status History", icon=":material/history:"),
    ],
    "Support": [
        st.Page("pages/help_faq.py", title="Help & FAQ", icon=":material/help:"),
        st.Page("pages/privacy.py", title="Privacy Notice", icon=":material/lock:"),
        st.Page("pages/terms.py", title="Terms / Disclaimer", icon=":material/gavel:"),
    ],
}
st.navigation(pages).run()
