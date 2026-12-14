import streamlit as st
from components.common import render_demo_banner, render_footer, render_not_approval_notice
from data.repository import list_donations, list_requests
from services.availability import summarize
from services.workflow import ACTIVE_STATUSES


def show():
    render_demo_banner()
    st.title("MediCycle")
    st.subheader("Connect unused, unopened medicines with charitable organizations that may be able to use them.")
    st.write(
        "Register a medicine you no longer need, see which organizations are nearby, offer it to the "
        "one you choose, and follow its status. Organizations can post what they need and decide on "
        "each offer. Nothing is accepted until the organization says so."
    )
    render_not_approval_notice()

    stats = summarize(list_donations(["LISTED"]), list_requests("OPEN"))
    a, b, c, d = st.columns(4)
    a.metric("Medicines available", stats["listings"])
    b.metric("Units available", stats["units"])
    c.metric("Expiring within 90 days", stats["expiring_90"])
    d.metric("Open organization requests", stats["open_requests"])

    st.subheader("What would you like to do?")
    x, y, z = st.columns(3)
    with x:
        with st.container(border=True):
            st.markdown("#### :material/volunteer_activism: I have a medicine to donate")
            st.page_link("pages/donate.py", label="Register a donation", icon=":material/add_circle:")
            st.page_link("pages/my_donation.py", label="Check on my donation", icon=":material/search:")
    with y:
        with st.container(border=True):
            st.markdown("#### :material/travel_explore: I want to look around")
            st.page_link("pages/ngo_directory.py", label="Nearby organizations", icon=":material/apartment:")
            st.page_link("pages/requests_board.py", label="What organizations need", icon=":material/list_alt:")
            st.page_link("pages/availability.py", label="Medicine availability", icon=":material/dashboard:")
    with z:
        with st.container(border=True):
            st.markdown("#### :material/domain: I represent an organization")
            st.page_link("pages/ngo_workspace.py", label="Organization workspace (demo)", icon=":material/inbox:")
            st.page_link("pages/expiry_tracker.py", label="Expiry tracker", icon=":material/event:")
    render_footer()


show()
