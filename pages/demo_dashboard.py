import streamlit as st
from components.common import render_demo_banner, render_footer
from data.repository import count_by_status, list_demo_inquiries
from services.workflow import STATUSES, status_label


def show():
    render_demo_banner()
    st.title("Demo Dashboard")
    st.caption("DEMO DATA — every figure below counts fictional records only.")

    counts = count_by_status()
    total = sum(counts.values())
    pending = counts.get("NEW", 0) + counts.get("UNDER_REVIEW", 0)

    cols = st.columns(5)
    cols[0].metric("Total demo inquiries", total, help="DEMO DATA")
    cols[1].metric("Pending demo review", pending, help="DEMO DATA: NEW + UNDER REVIEW")
    cols[2].metric("Referred demo records", counts.get("REFERRED", 0), help="DEMO DATA")
    cols[3].metric("Declined demo records", counts.get("DECLINED", 0), help="DEMO DATA")
    cols[4].metric("Closed demo records", counts.get("CLOSED", 0), help="DEMO DATA")

    st.subheader("Records by demo status")
    if total:
        st.bar_chart(
            {status_label(s): counts.get(s, 0) for s in STATUSES},
            horizontal=True,
        )
    else:
        st.info("No demo inquiries have been submitted yet.")

    st.subheader("Recent fictional records")
    records = list_demo_inquiries()
    if records:
        table = [
            {
                "Reference": r["reference_code"],
                "Label": r["sample_label"],
                "Program": r["program_name"],
                "Status": status_label(r["status"]),
                "Created (UTC)": r["created_at"][:16].replace("T", " "),
            }
            for r in records[:20]
        ]
        st.dataframe(table, width="stretch", hide_index=True)
    else:
        st.page_link("pages/demo_inquiry.py", label="Submit the first demo inquiry", icon=":material/edit_note:")
    render_footer()


show()
