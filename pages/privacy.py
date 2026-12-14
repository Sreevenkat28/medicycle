import streamlit as st
from components.common import render_demo_banner, render_footer


def show():
    render_demo_banner()
    st.title("Privacy Notice (prototype)")
    st.warning(
        "This is a prototype notice, not a legal privacy policy and not legal approval. "
        "A real release needs a reviewed notice (decisions D-03 and D-06 are still open)."
    )
    st.subheader("What this demo stores")
    st.markdown(
        "- Fictional sample labels, program choices, quantity bands, expiry months and "
        "packaging descriptions you type into the demo form\n"
        "- Timestamps and status-change events for those fictional records"
    )
    st.subheader("What this demo must not receive")
    st.markdown(
        "- Names, addresses, phone numbers or email addresses\n"
        "- Patient, prescription, diagnosis or other health information\n"
        "- Real medicine details, labels, photos or documents"
    )
    st.subheader("Other details")
    st.markdown(
        "- No accounts, no analytics, no cookies set by this app's own code\n"
        "- Demo data lives in a local SQLite file and may be reset at any time\n"
        "- Because the demo may be hosted publicly, anything you type could be seen by others — "
        "use made-up values only"
    )
    render_footer()


show()
