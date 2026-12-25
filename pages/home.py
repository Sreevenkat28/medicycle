import streamlit as st

from components import story, ui
from components.nav import goto
from components.session import current_account, has_role
from data.repository import list_donations, list_organizations, list_requests
from services.availability import summarize
from services.expiry import days_left
from services.geo import CITY_NAMES, COUNTRIES, DEFAULT_CITY, country_of, sort_by_distance


def show():
    ui.strip()
    orgs = [o for o in list_organizations() if o["source"] == "directory" or o["verification"] == "verified"]
    directory = [o for o in orgs if o["source"] == "directory"]
    story.render(len(directory), dark=st.session_state.get("dark_mode", False))

    _, a, b, _ = st.columns([0.9, 1, 1, 0.9])
    account = current_account()
    if has_role(account, "vendor"):
        a.button("Give medicine away", type="primary", key="home_cta_donate", width="stretch",
                 on_click=goto, args=("pages/vendor.py",))
    elif has_role(account, "admin"):
        a.button("Review items", type="primary", key="home_cta_review", width="stretch",
                 on_click=goto, args=("pages/admin.py",))
    else:
        a.button("Claim medicine", type="primary", key="home_cta_claim", width="stretch",
                 on_click=goto, args=("pages/organization.py",))
    b.button("Find programs near you", key="home_cta_explore", width="stretch",
             on_click=goto, args=("pages/explore.py",))

    listed = list_donations(["LISTED"])
    stats = summarize(listed, list_requests("OPEN"))
    st.write("")
    ui.tiles([
        (stats["listings"], "admin-checked items in stock", True),
        (len(directory), "real donation and take-back programs", False),
        (len(CITY_NAMES), f"cities in {len(COUNTRIES)} countries", False),
        (sum(o["source"] == "member" for o in orgs), "verified organizations", False),
    ])

    ui.section("How it works", "Four steps. No fuss.",
               "You stay in control from listing to handover, and the organization always makes the call.")
    ui.steps([
        ("List it", "Sign in as a vendor, fill out a donation card and add photos of the sealed pack."),
        ("Admin check", "A MediCycle admin checks the details and photos before it goes into stock."),
        ("Claimed", "Verified organizations claim it, or you offer it to one near you."),
        ("Hand it over", "They arrange the handover. Problems or returns? Report them in the app."),
    ])

    ui.section("Near you", "What's available where you live.",
               "Pick your city. Nationwide programs in your country come first, then the nearest.")
    _, mid, _ = st.columns([1, 1.4, 1])
    st.session_state.setdefault("home_city", DEFAULT_CITY)
    city = mid.selectbox("Your city", CITY_NAMES, key="home_city", label_visibility="collapsed")
    nearest = sort_by_distance(orgs, city)
    local = [o for o in nearest if o["country"] == country_of(city)]
    if not local:
        st.info(f"We haven't listed a program in {country_of(city)} yet. Here are the nearest ones — and if you "
                "run an organization there, you can join MediCycle.", icon=":material/travel_explore:")
    cols = st.columns(3)
    for col, org in zip(cols, (local or nearest)[:3]):
        with col:
            ui.org_card(org, key=f"home_org_{org['id']}", city=city, details=False)

    soon = sorted((d for d in listed if 0 <= days_left(d["expiry_month"]) <= 120),
                  key=lambda d: d["expiry_month"])
    if soon:
        ui.section("Expiring soon", "Help these find a home in time.",
                   "Listed items with the least time left. Organizations can see them too.")
        ui.scroller([(f"{d['medicine_name']} {d['strength']}".strip(),
                      f"{d['quantity']} × {d['dosage_form']} · {d['city']}",
                      ui.expiry_chip(d["expiry_month"])) for d in soon[:10]])

    if has_role(account, "organization"):
        ui.dark_band("For organizations", "Tell donors what you need.",
                     "Claim checked medicine and post requests that vendors can answer.")
        c = st.columns([1, 1.2, 1])[1]
        c.button("Open your organization page", key="home_orgs", type="primary", width="stretch",
                 on_click=goto, args=("pages/organization.py",))
    ui.footer()


show()
