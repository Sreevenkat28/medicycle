import streamlit as st
from components.common import render_demo_banner, render_footer
from data.repository import get_organization, list_requests
from services.geo import CITIES, CITY_NAMES, distance_km
from services.workflow import URGENCIES

SYMBOL = {"High": "▲ High", "Normal": "◆ Normal", "Low": "○ Low"}


def show():
    render_demo_banner()
    st.title("What Organizations Need")
    st.caption("Sample requests from fictional organizations. Offering is not acceptance.")

    city = st.selectbox("Your city", CITY_NAMES, key="req_city")
    urgency = st.multiselect("Urgency", URGENCIES, default=URGENCIES, key="req_urgency")
    query = st.text_input("Search medicine or organization", key="req_search").strip().lower()

    rows = []
    for r in list_requests("OPEN"):
        if r["urgency"] not in urgency:
            continue
        if query and query not in (r["medicine_name"] + " " + r["organization_name"]).lower():
            continue
        org = get_organization(r["organization_id"])
        r["km"] = round(distance_km(CITIES[city], (org["lat"], org["lon"])), 1)
        rows.append(r)
    rows.sort(key=lambda r: (URGENCIES[::-1].index(r["urgency"]), r["km"]))

    st.write(f"{len(rows)} open request(s).")
    if not rows:
        st.info("No open requests match your filters.")
    for r in rows:
        with st.container(border=True):
            st.subheader(f"{r['medicine_name']} — {r['quantity_needed']} needed")
            st.caption(f"{r['organization_name']}, {r['organization_city']} • about {r['km']} km • "
                       f"Urgency: {SYMBOL[r['urgency']]}")
            if r["note"]:
                st.write(r["note"])
            if st.button("I have this — offer a donation", key=f"req_offer_{r['id']}"):
                st.session_state["donate_request_id"] = r["id"]
                st.session_state["donate_medicine"] = r["medicine_name"]
                st.switch_page("pages/donate.py")
    render_footer()


show()
