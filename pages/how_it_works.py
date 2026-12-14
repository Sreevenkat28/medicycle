import streamlit as st
from components.common import render_demo_banner, render_footer


def show():
    render_demo_banner()
    st.title("How MediCycle Works")
    st.markdown(
        "**If you have a medicine to donate**\n"
        "1. **Register** it: name, form, quantity, expiry month, and four confirmations "
        "(sealed, no refrigeration, not controlled, not recalled). Expired items are rejected.\n"
        "2. **Save your manage code.** It is shown once and lets you manage the donation.\n"
        "3. **Offer** it to a nearby organization (or against one of their requests).\n"
        "4. **Wait for their decision.** They accept or decline. If accepted, *they* arrange any handover.\n\n"
        "**If you represent an organization**\n"
        "1. **Post requests** for what you need.\n"
        "2. **Review offers** and accept or decline each one.\n"
        "3. **Record receipt** once an item has arrived.\n\n"
        "**Automatically**\n"
        "- Items whose expiry month has passed are marked EXPIRED and leave the availability list."
    )
    st.warning(
        "Registering or offering a medicine does not mean it is eligible, accepted, safe, or approved "
        "for handover. Rules differ between organizations."
    )
    c1, c2 = st.columns(2)
    with c1:
        st.page_link("pages/donate.py", label="Register a donation", icon=":material/add_circle:")
    with c2:
        st.page_link("pages/ngo_workspace.py", label="Try the organization workspace", icon=":material/inbox:")
    render_footer()


show()
