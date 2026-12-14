import streamlit as st
from components.common import render_demo_banner, render_footer


def show():
    render_demo_banner()
    st.title("About MediCycle")
    st.subheader("The problem being explored")
    st.write(
        "Unused medicines can arise for many reasons, including treatment changes, "
        "over-purchasing, incomplete use and expiry. People may not know which disposal or "
        "take-back options are legitimate, and charitable programs may find it hard to make "
        "their authorized program information visible."
    )
    st.subheader("Mission")
    st.write(
        "MediCycle is a proposed information and coordination platform exploring "
        "how people can discover authorized medicine take-back or donation programs, "
        "without bypassing legal or safety controls."
    )
    st.subheader("Platform boundary")
    st.write(
        "MediCycle is a coordination concept. It is not a pharmacy, clinic, prescriber, "
        "dispensing service, medicine handler, or authority that determines medicine eligibility."
    )
    st.info(
        "Any real acceptance, custody, transport, storage, dispensing, or "
        "redistribution must be handled by an appropriately authorized entity."
    )
    render_footer()


show()
