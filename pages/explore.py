import streamlit as st

from components import ui
from components.nav import prepare_donate
from data.repository import list_donations, list_organizations, list_requests
from services.availability import summarize
from services.expiry import BANDS, band
from services.geo import CITIES, CITY_NAMES, distance_km, sort_by_distance
from services.workflow import ACTIVE_STATUSES, URGENCIES, status_label

ALL = "All"
URGENCY_CHIP = {"High": "danger", "Normal": "warn", "Low": ""}


def _plural(n, word):
    return f"{n} {word}" + ("" if n == 1 else "s")


def _table(donations, include_org=False):
    rows = []
    for d in donations:
        row = {"Medicine": f"{d['medicine_name']} {d['strength']}".strip(), "Form": d["dosage_form"],
               "Qty": d["quantity"], "City": d["city"], "Expiry": d["expiry_month"],
               "Time left": band(d["expiry_month"]), "Status": status_label(d["status"])}
        if include_org:
            row["Organization"] = d.get("organization_name") or "—"
        rows.append(row)
    st.dataframe(rows, width="stretch", hide_index=True)


def organizations_tab(open_counts):
    a, b, c = st.columns([1, 1.4, 1.2])
    city = a.selectbox("Your city", CITY_NAMES, key="org_city")
    query = b.text_input("Search", key="org_search", placeholder="Name or area")
    max_km = c.slider("Within (km)", 5, 2000, 2000, key="org_km")
    orgs = [o for o in sort_by_distance(list_organizations(), city)
            if o["distance_km"] <= max_km
            and (not query.strip() or query.strip().lower() in f"{o['name']} {o['area']} {o['city']}".lower())]
    st.caption(f"{len(orgs)} organization(s), nearest first. All are fictional samples.")
    if not orgs:
        st.info("No organizations match. Clear the search or widen the distance.")
    for row_start in range(0, len(orgs), 3):
        cols = st.columns(3)
        for col, o in zip(cols, orgs[row_start:row_start + 3]):
            with col.container(border=True):
                ui.card_title(o["name"], f"{o['area']}, {o['city']}")
                ui.chips(ui.chip(f"{o['distance_km']:g} km", "teal"),
                         ui.chip(_plural(open_counts.get(o["id"], 0), "open request"), "dark"),
                         ui.chip("Sample · not verified", "warn"))
                ui.card_body(o["description"])
                with st.expander("What they accept"):
                    st.write(o["accepts"])
                    st.caption(f"Needs at least {o['min_months_to_expiry']} months before expiry (sample rule). "
                               f"Last reviewed {o['last_reviewed']} (fictional). No real contact details.")
                st.button("Donate to them", key=f"org_donate_{o['id']}", width="stretch",
                          on_click=prepare_donate, kwargs={"org_id": o["id"], "city": city})


def needs_tab():
    a, b, c = st.columns([1, 1.4, 1.2])
    city = a.selectbox("Your city", CITY_NAMES, key="req_city")
    query = b.text_input("Search", key="req_search", placeholder="Medicine or organization")
    urgency = c.multiselect("Urgency", URGENCIES, default=URGENCIES, key="req_urgency")
    orgs = {o["id"]: o for o in list_organizations()}
    rows = []
    for r in list_requests("OPEN"):
        if r["urgency"] not in urgency:
            continue
        if query.strip() and query.strip().lower() not in f"{r['medicine_name']} {r['organization_name']}".lower():
            continue
        o = orgs[r["organization_id"]]
        r["km"] = round(distance_km(CITIES[city], (o["lat"], o["lon"])), 1)
        rows.append(r)
    rows.sort(key=lambda r: (URGENCIES[::-1].index(r["urgency"]), r["km"]))
    st.caption(f"{len(rows)} open request(s), most urgent and nearest first.")
    if not rows:
        st.info("No open requests match your filters.")
    for row_start in range(0, len(rows), 3):
        cols = st.columns(3)
        for col, r in zip(cols, rows[row_start:row_start + 3]):
            with col.container(border=True):
                ui.card_title(r["medicine_name"], f"{r['organization_name']} · {r['organization_city']}")
                ui.chips(ui.chip(f"{r['quantity_needed']} needed", "dark"),
                         ui.chip(f"{r['urgency']} urgency", URGENCY_CHIP[r["urgency"]]),
                         ui.chip(f"{r['km']:g} km", "teal"))
                if r["note"]:
                    ui.card_body(r["note"])
                st.button("I have this", key=f"req_offer_{r['id']}", type="primary", width="stretch",
                          on_click=prepare_donate, kwargs={"request": r, "city": city})


def availability_tab():
    available = list_donations(["LISTED"])
    stats = summarize(available, list_requests("OPEN"))
    ui.tiles([(stats["listings"], "listings", True), (stats["units"], "packs available", False),
              (stats["medicines"], "different medicines", False),
              (stats["expiring_90"], "packs expiring ≤ 90 days", False)])
    if not available:
        st.info("Nothing is listed right now.")
        return
    st.write("")
    left, right = st.columns(2, gap="large")
    with left:
        st.markdown("##### Packs by medicine")
        st.bar_chart(dict(list(stats["by_medicine"].items())[:10]), horizontal=True, color="#216477")
    with right:
        st.markdown("##### Packs by city")
        st.bar_chart(stats["by_city"], horizontal=True, color="#36A88E")
    st.markdown("##### Browse listings")
    a, b, c = st.columns(3)
    query = a.text_input("Search medicine", key="avail_search").strip().lower()
    city = b.selectbox("City", [ALL] + CITY_NAMES, key="avail_city")
    exp_band = c.selectbox("Time left", [ALL] + BANDS, key="avail_band")
    rows = [d for d in available if (not query or query in d["medicine_name"].lower())
            and (city == ALL or d["city"] == city) and (exp_band == ALL or band(d["expiry_month"]) == exp_band)]
    st.caption(f"{len(rows)} listing(s). Listed doesn't mean approved — organizations decide.")
    if rows:
        _table(rows)
    else:
        st.info("No listings match your filters.")


def expiry_tab():
    donations = list_donations(ACTIVE_STATUSES)
    st.caption("Every active donation, soonest first. Items are removed automatically when their expiry month "
               "passes. Dates are information only — MediCycle doesn't judge suitability.")
    counts = {b: 0 for b in BANDS}
    for d in donations:
        counts[band(d["expiry_month"])] += 1
    ui.tiles([(counts[b], b, i == 1) for i, b in enumerate(BANDS)])
    if not donations:
        st.info("No active donations to track.")
        return
    choice = st.radio("Show", [ALL] + BANDS, key="exp_band", horizontal=True)
    rows = [d for d in donations if choice == ALL or band(d["expiry_month"]) == choice]
    if rows:
        _table(rows, include_org=True)
    else:
        st.info("Nothing in that range.")


def show():
    ui.strip()
    ui.hero("Explore", "See what's out there.",
            "Organizations near you, what they need, and every medicine waiting for a home.", small=True)
    open_counts = {}
    for r in list_requests("OPEN"):
        open_counts[r["organization_id"]] = open_counts.get(r["organization_id"], 0) + 1
    t1, t2, t3, t4 = st.tabs(["Organizations", "Needs", "Availability", "Expiry tracker"])
    with t1:
        organizations_tab(open_counts)
    with t2:
        needs_tab()
    with t3:
        availability_tab()
    with t4:
        expiry_tab()
    ui.footer()


show()
