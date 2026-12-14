import streamlit as st
from components.cards import donation_rows
from components.common import render_demo_banner, render_footer
from data.repository import list_donations, list_requests
from services.availability import summarize
from services.expiry import BANDS, band
from services.geo import CITY_NAMES

ALL = "All"


def show():
    render_demo_banner()
    st.title("Medicine Availability")
    st.caption("Medicines currently listed as available. Listed does not mean approved — organizations decide.")

    available = list_donations(["LISTED"])
    requests = list_requests("OPEN")
    stats = summarize(available, requests)

    a, b, c, d, e = st.columns(5)
    a.metric("Listings", stats["listings"])
    b.metric("Units available", stats["units"])
    c.metric("Different medicines", stats["medicines"])
    d.metric("Units expiring ≤ 90 days", stats["expiring_90"])
    e.metric("Open org requests", stats["open_requests"])

    if not available:
        st.info("Nothing is listed right now.")
        st.page_link("pages/donate.py", label="Register a donation", icon=":material/add_circle:")
        render_footer()
        return

    left, right = st.columns(2)
    with left:
        st.subheader("Units by medicine")
        st.bar_chart(dict(list(stats["by_medicine"].items())[:10]), horizontal=True)
    with right:
        st.subheader("Units by time to expiry")
        st.bar_chart(stats["by_band"], horizontal=True)
    st.subheader("Units by city")
    st.bar_chart(stats["by_city"])

    st.subheader("All available listings")
    f1, f2, f3 = st.columns(3)
    query = f1.text_input("Search medicine", key="avail_search").strip().lower()
    city = f2.selectbox("City", [ALL] + CITY_NAMES, key="avail_city")
    exp_band = f3.selectbox("Expiry band", [ALL] + BANDS, key="avail_band")
    rows = [d for d in available
            if (not query or query in d["medicine_name"].lower())
            and (city == ALL or d["city"] == city)
            and (exp_band == ALL or band(d["expiry_month"]) == exp_band)]
    st.write(f"{len(rows)} listing(s).")
    if rows:
        st.dataframe(donation_rows(rows), width="stretch", hide_index=True)
    else:
        st.info("No listings match your filters.")
    render_footer()


show()
