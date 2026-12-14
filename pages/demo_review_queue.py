import streamlit as st
from components.cards import status_badge
from components.common import render_demo_banner, render_footer
from data.repository import get_demo_inquiry, list_demo_inquiries, list_status_events
from services.review_service import change_status
from services.workflow import STATUSES, allowed_next, status_label

ALL = "All statuses"


def show():
    render_demo_banner()
    st.title("Demo Review Queue")
    st.error(
        "DEMO ADMIN SCREEN — This is not protected production administration "
        "and must never be used with real user or medicine records. Nothing here "
        "authorizes any medicine transfer.",
        icon=":material/shield:",
    )

    flash = st.session_state.pop("queue_flash", None)
    if flash:
        (st.success if flash["ok"] else st.error)(flash["message"])

    status_filter = st.selectbox(
        "Filter by demo status", [ALL] + STATUSES, key="queue_filter",
        format_func=lambda s: s if s == ALL else status_label(s),
    )
    records = list_demo_inquiries(None if status_filter == ALL else status_filter)
    if not records:
        st.info("No demo records match this filter.")
        render_footer()
        return

    st.write(f"{len(records)} demo record(s).")
    by_id = {r["id"]: r for r in records}
    selected_id = st.selectbox(
        "Choose a demo record", list(by_id), key="queue_record",
        format_func=lambda i: f'{by_id[i]["reference_code"]} — {by_id[i]["sample_label"]}  [{by_id[i]["status"]}]',
    )
    record = get_demo_inquiry(selected_id)

    with st.container(border=True):
        st.subheader(record["reference_code"])
        status_badge(record["status"])
        st.markdown(
            f"- **Sample label:** {record['sample_label']}\n"
            f"- **Program:** {record['program_name']}\n"
            f"- **Quantity band:** {record['quantity_band']}\n"
            f"- **Fictional expiry month:** {record['expiry_month']} (display only; no conclusion drawn)\n"
            f"- **Packaging:** {record['packaging_note']}\n"
            f"- **Created (UTC):** {record['created_at'][:19].replace('T', ' ')}"
        )
        st.caption("Validation result: passed all demo checks when submitted.")

    options = allowed_next(record["status"])
    if not options:
        st.info("This demo record is CLOSED. The demo workflow is complete; no further changes are allowed.")
    else:
        st.subheader("Change demo status")
        new_status = st.selectbox(
            "New demo status", options, key=f"queue_new_status_{record['id']}",
            format_func=status_label,
        )
        note = st.text_input(
            "Demo status note", value="Demo review action",
            key=f"queue_note_{record['id']}", max_chars=120,
        )
        if st.button("Update demo status", type="primary", key=f"queue_update_{record['id']}"):
            st.session_state["queue_flash"] = change_status(record["id"], new_status, note)
            st.rerun()

    st.subheader("Status history")
    events = list_status_events(record["id"])
    st.dataframe(
        [
            {
                "When (UTC)": e["created_at"][:19].replace("T", " "),
                "From": status_label(e["old_status"]) if e["old_status"] else "—",
                "To": status_label(e["new_status"]),
                "Actor": e["actor_label"],
                "Note": e["note"],
            }
            for e in events
        ],
        width="stretch", hide_index=True,
    )
    render_footer()


show()
