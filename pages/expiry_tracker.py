import streamlit as st
from components.cards import donation_rows
from components.common import render_demo_banner, render_footer
from data.repository import list_donations
from services.expiry import BANDS, band
from services.workflow import ACTIVE_STATUSES, status_label

ALL = "All"


def show():
    render_demo_banner()
    st.title("Expiry Tracker")
    st.write(
        "Every active donation, soonest-to-expire first. Items past their expiry month are removed "
        "automatically and marked EXPIRED. Dates are information only — MediCycle makes no judgement "
        "about whether an item is suitable."
    )
    donations = list_donations(ACTIVE_STATUSES)
    if not donations:
        st.info("No active donations to track.")
        render_footer()
        return

    counts = {b: 0 for b in BANDS}
    for d in donations:
        counts[band(d["expiry_month"])] += 1
    cols = st.columns(len(BANDS))
    for col, b in zip(cols, BANDS):
        col.metric(b, counts[b])

    exp_band = st.selectbox("Show", [ALL] + BANDS, key="exp_band")
    status = st.multiselect("Status", ACTIVE_STATUSES, default=ACTIVE_STATUSES, key="exp_status",
                            format_func=status_label)
    rows = [d for d in donations if d["status"] in status and (exp_band == ALL or band(d["expiry_month"]) == exp_band)]
    st.write(f"{len(rows)} donation(s).")
    if rows:
        st.dataframe(donation_rows(rows, include_org=True), width="stretch", hide_index=True)
    else:
        st.info("Nothing matches those filters.")
    render_footer()


show()
