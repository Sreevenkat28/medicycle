import streamlit as st
from components.common import render_demo_banner, render_footer


def show():
    render_demo_banner()
    st.title("Privacy Notice (prototype)")
    st.warning(
        "This is a prototype notice, not a legal privacy policy and not legal approval. "
        "A real release needs a reviewed notice (decisions D-03 and D-06 are open)."
    )
    st.subheader("What the prototype stores")
    st.markdown(
        "- The medicine details you register (name, strength, form, quantity, expiry month, city)\n"
        "- A reference code, and a **hash** of your manage code (the code itself is not stored)\n"
        "- Timestamps and status-change events\n"
        "- Sample organizations and requests (fictional)"
    )
    st.subheader("What it must not receive")
    st.markdown(
        "- Names, addresses, phone numbers or email addresses\n"
        "- Patient, prescription or diagnosis information\n"
        "- Photos, labels or documents"
    )
    st.subheader("Other details")
    st.markdown(
        "- No accounts, analytics or advertising\n"
        "- Data is in a local SQLite file that may be reset at any time\n"
        "- Listings are visible to everyone who uses the app, so keep entries generic"
    )
    render_footer()


show()
