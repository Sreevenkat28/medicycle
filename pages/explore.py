import streamlit as st

from components import ui
from components.nav import prepare_donate
from data.repository import list_donations, list_organizations, list_requests
from services.availability import summarize
from services.expiry import BANDS, band
from components.nav import goto
from services.geo import CITIES, CITY_NAMES, DEFAULT_CITY, distance_km, sort_by_distance
from services.workflow import URGENCIES, status_label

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


KINDS = {"Everything": None, "Accepts donations": "donate", "Safe disposal": "dispose", "On MediCycle": "member"}


def organizations_tab(open_counts):
    a, b, c = st.columns([1.2, 1.4, 1.4])
    st.session_state.setdefault("org_city", DEFAULT_CITY)
    city = a.selectbox("Your city", CITY_NAMES, key="org_city", help="Type to search.")
    query = b.text_input("Search", key="org_search", placeholder="Name, country or what they accept")
    kind = c.radio("Show", list(KINDS), key="org_kind", horizontal=True)
    want = KINDS[kind]
    public = [o for o in list_organizations() if o["source"] == "directory" or o["verification"] == "verified"]
    orgs = [o for o in sort_by_distance(public, city)
            if (want is None or (o["source"] == "member" if want == "member" else o["kind"] == want))
            and (not query.strip() or query.strip().lower()
                 in f"{o['name']} {o['region']} {o['country']} {o['accepts']}".lower())]
    st.caption(f"{len(orgs)} result(s). Programs that serve your whole country come first, then the nearest. "
               "Public programs are listed from their own published information — MediCycle isn't affiliated.")
    if not orgs:
        st.info("Nothing matches. Clear the search or choose Everything.")
    for row_start in range(0, len(orgs), 3):
        cols = st.columns(3)
        for col, o in zip(cols, orgs[row_start:row_start + 3]):
            with col:
                ui.org_card(o, key=f"org_donate_{o['id']}", city=city, open_requests=open_counts.get(o["id"], 0))


def needs_tab():
    a, b, c = st.columns([1, 1.4, 1.2])
    st.session_state.setdefault("req_city", DEFAULT_CITY)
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
        st.info("No open requests right now. Requests come from organizations that have joined MediCycle.")
        st.button("Run an organization? Join MediCycle", key="req_join", on_click=goto,
                  args=("pages/account.py",))
    for row_start in range(0, len(rows), 3):
        cols = st.columns(3)
        for col, r in zip(cols, rows[row_start:row_start + 3]):
            with col.container(border=True):
                ui.card_title(r["medicine_name"], f"{r['organization_name']} · {r['organization_city']}")
                ui.chips(ui.chip(f"{r['quantity_needed']} needed", "dark"),
                         ui.chip(f"{r['urgency']} urgency", URGENCY_CHIP[r["urgency"]]),
                         ui.chip(f"{r['km']:,.0f} km", "teal"))
                if r["note"]:
                    ui.card_body(r["note"])
                st.button("I have this", key=f"req_offer_{r['id']}", type="primary", width="stretch",
                          on_click=prepare_donate, kwargs={"request": r, "city": city})


def availability_tab():
    available = list_donations(["LISTED"])
    stats = summarize(available, list_requests("OPEN"))
    ui.tiles([(stats["listings"], "items in stock", True), (stats["units"], "packs available", False),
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
    st.caption(f"{len(rows)} item(s) in stock. Each was checked by an admin; organizations decide what they claim.")
    if rows:
        _table(rows)
    else:
        st.info("No listings match your filters.")


def expiry_tab():
    donations = list_donations(["LISTED", "PENDING", "ACCEPTED"])  # admin-checked items only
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
            "Real donation and take-back programs around the world, what organizations need, "
            "and every medicine waiting for a home.", small=True)
    open_counts = {}
    for r in list_requests("OPEN"):
        open_counts[r["organization_id"]] = open_counts.get(r["organization_id"], 0) + 1
    t1, t2, t3, t4 = st.tabs(["Programs & organizations", "Needs", "Availability", "Expiry tracker"])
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
