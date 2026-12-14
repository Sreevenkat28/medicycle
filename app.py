import logging
import os

import streamlit as st

from data.database import initialize_database
from data.seed import seed_demo_data
from components.style import inject as inject_css
from services.donation_service import sweep_expired

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

st.set_page_config(page_title="MediCycle", page_icon="♻️", layout="wide", initial_sidebar_state="collapsed")

try:
    initialize_database()
    if os.environ.get("MEDICYCLE_SEED_SAMPLES", "true").lower() != "false":
        seed_demo_data()
    sweep_expired()
except Exception:
    logging.getLogger(__name__).exception("Startup failed")
    st.error("The service is temporarily unavailable. Try again later.")
    st.stop()

inject_css()

pages = [
    st.Page("pages/home.py", title="Home", default=True),
    st.Page("pages/donate.py", title="Donate"),
    st.Page("pages/explore.py", title="Explore"),
    st.Page("pages/workspace.py", title="For Organizations"),
    st.Page("pages/information.py", title="Information"),
]
navigation = st.navigation(pages, position="top")
target = st.session_state.pop("_goto", None)
if target:
    st.switch_page(target)
navigation.run()
