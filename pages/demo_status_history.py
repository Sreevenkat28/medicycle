import streamlit as st
from components.common import render_demo_banner, render_footer
from data.repository import list_status_events
from services.workflow import STATUS_MEANING, STATUSES, status_label


def show():
    render_demo_banner()
    st.title("Demo Status History")
    st.caption("DEMO DATA — audit trail of every fictional status change.")
    st.info(
        "Status names describe only the demonstration workflow. REFERRED does not mean "
        "a medicine was accepted, assessed, transferred, or authorized."
    )
    events = list_status_events()
    if not events:
        st.info("No status events yet. Submit a demo inquiry to create one.")
    else:
        st.dataframe(
            [
                {
                    "When (UTC)": e["created_at"][:19].replace("T", " "),
                    "Reference": e["reference_code"],
                    "From": status_label(e["old_status"]) if e["old_status"] else "—",
                    "To": status_label(e["new_status"]),
                    "Actor": e["actor_label"],
                    "Note": e["note"],
                }
                for e in events
            ],
            width="stretch", hide_index=True,
        )
    with st.expander("What each demo status means"):
        for s in STATUSES:
            st.markdown(f"- **{status_label(s)}** — {STATUS_MEANING[s]}")
    render_footer()


show()
