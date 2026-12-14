import streamlit as st
from components.cards import org_card
from components.common import render_demo_banner, render_footer
from data.repository import list_organizations, list_requests
from services.geo import CITY_NAMES, sort_by_distance


def show():
    render_demo_banner()
    st.title("Nearby Organizations")
    st.caption("All organizations below are fictional samples, not real or verified charities.")

    city = st.selectbox("Your city", CITY_NAMES, key="dir_city")
    query = st.text_input("Search by name or area", key="dir_search")
    max_km = st.slider("Show organizations within (km)", 5, 2000, 2000, key="dir_km",
                       help="Distance is measured from the centre of the city you chose.")
    if st.button("Clear filters", key="dir_clear"):
        for k in ("dir_search", "dir_km"):
            st.session_state.pop(k, None)
        st.rerun()

    orgs = sort_by_distance(list_organizations(), city)
    q = query.strip().lower()
    orgs = [o for o in orgs if o["distance_km"] <= max_km
            and (not q or q in (o["name"] + " " + o["area"] + " " + o["city"]).lower())]
    open_counts = {}
    for r in list_requests("OPEN"):
        open_counts[r["organization_id"]] = open_counts.get(r["organization_id"], 0) + 1

    st.write(f"{len(orgs)} organization(s), nearest first.")
    if not orgs:
        st.info("No organizations match. Clear filters or widen the distance.")
    for o in orgs:
        org_card(o, open_counts.get(o["id"], 0))
    st.page_link("pages/donate.py", label="Register a donation", icon=":material/add_circle:")
    render_footer()


show()
