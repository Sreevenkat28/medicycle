import streamlit as st

from components import ui
from components.nav import goto, prepare_donate
from data.repository import list_donations, list_organizations, list_requests
from services.availability import summarize
from services.expiry import days_left
from services.geo import CITY_NAMES, sort_by_distance


def show():
    ui.strip()
    ui.hero("MediCycle", "Give unused medicine a second life.",
            "Connect sealed, unopened medicines with charitable organizations that can put them to use — "
            "in a few taps.")
    _, a, b, _ = st.columns([1.4, 1, 1, 1.4])
    a.button("Donate a medicine", type="primary", key="home_cta_donate", width="stretch",
             on_click=goto, args=("pages/donate.py",))
    b.button("See what's needed", key="home_cta_explore", width="stretch",
             on_click=goto, args=("pages/explore.py",))

    listed = list_donations(["LISTED"])
    stats = summarize(listed, list_requests("OPEN"))
    st.write("")
    ui.tiles([
        (stats["listings"], "medicines available now", True),
        (stats["units"], "packs ready to find a home", False),
        (len(list_organizations()), "organizations in the network", False),
        (stats["open_requests"], "open requests from organizations", False),
    ])

    ui.section("How it works", "Four steps. No fuss.",
               "You stay in control from listing to handover — and the organization always makes the call.")
    ui.steps([
        ("List it", "Tell us the medicine, quantity and expiry month. Takes under a minute."),
        ("Pick a place", "See organizations near you and what they're asking for."),
        ("They decide", "The organization accepts or declines. You can track it any time."),
        ("Hand it over", "If accepted, the organization arranges the handover with you."),
    ])

    ui.section("Near you", "Find organizations close by.",
               "Choose your city to see the nearest organizations in the network.")
    st.markdown('<div class="mc-center-radio"></div>', unsafe_allow_html=True)
    city = st.radio("Your city", CITY_NAMES, key="home_city", horizontal=True, label_visibility="collapsed")
    nearest = sort_by_distance(list_organizations(), city)[:3]
    cols = st.columns(3)
    for col, org in zip(cols, nearest):
        with col.container(border=True):
            ui.card_title(org["name"], f"{org['area']}, {org['city']}")
            ui.chips(ui.chip(f"{org['distance_km']:g} km away", "teal"), ui.chip("Sample · not verified", "warn"))
            ui.card_body(org["description"])
            st.button("Donate to them", key=f"home_org_{org['id']}", width="stretch",
                      on_click=prepare_donate, kwargs={"org_id": org["id"], "city": city})

    soon = sorted((d for d in listed if 0 <= days_left(d["expiry_month"]) <= 120),
                  key=lambda d: d["expiry_month"])
    if soon:
        ui.section("Expiring soon", "Help these find a home in time.",
                   "Listed items with the least time left. Organizations can see them too.")
        ui.scroller([(f"{d['medicine_name']} {d['strength']}".strip(),
                      f"{d['quantity']} × {d['dosage_form']} · {d['city']}",
                      ui.expiry_chip(d["expiry_month"])) for d in soon[:10]])
        c = st.columns([1.3, 1, 1.3])[1]
        c.button("Browse everything available", key="home_browse", width="stretch",
                 on_click=goto, args=("pages/explore.py",))

    ui.dark_band("For organizations", "Tell donors what you need.",
                 "Post requests, review offers, and record what you've received — all in one place.")
    c = st.columns([1, 1.2, 1])[1]
    c.button("Open the organization workspace", key="home_orgs", type="primary", width="stretch",
             on_click=goto, args=("pages/workspace.py",))
    ui.footer()


show()
