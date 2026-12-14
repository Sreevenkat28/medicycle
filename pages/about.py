import streamlit as st
from components.common import render_demo_banner, render_footer


def show():
    render_demo_banner()
    st.title("About MediCycle")
    st.subheader("The problem")
    st.write(
        "Unused medicines pile up in homes after treatment changes, over-buying or incomplete use, "
        "and many expire. People often do not know which organizations might be able to use "
        "unopened medicines, and organizations struggle to say what they need."
    )
    st.subheader("What MediCycle does")
    st.markdown(
        "- **Donation registration** with expiry tracking\n"
        "- **Nearby organization directory**\n"
        "- **Donation requests** posted by organizations\n"
        "- **Availability dashboard** of what is listed\n"
        "- **Offer and decision workflow** with a full status history"
    )
    st.subheader("What it does not do")
    st.write(
        "MediCycle is a coordination tool. It is not a pharmacy, clinic, prescriber or dispensing "
        "service, and it never collects, stores, ships or hands over medicine. It does not judge "
        "whether a medicine is safe or suitable. Each organization decides what it accepts and "
        "arranges any handover itself."
    )
    st.info(
        "This is a prototype with fictional sample organizations. A real launch needs legal, pharmacy, "
        "privacy and partner review first (see the project documentation)."
    )
    render_footer()


show()
