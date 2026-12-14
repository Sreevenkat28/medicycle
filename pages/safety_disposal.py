import streamlit as st
from components.common import render_demo_banner, render_footer


def show():
    render_demo_banner()
    st.title("Safety & Responsible Disposal")
    st.write(
        "Medicine take-back, donation and disposal rules differ by medicine type and by location. "
        "Follow current instructions from an official local government program, the dispensing "
        "pharmacy, or another authorized source."
    )
    st.warning(
        "MediCycle does not decide whether a medicine can be donated. If a medicine is opened, damaged, "
        "recalled, expired, needs refrigeration, or is a controlled substance, do not list it here — "
        "ask your pharmacy or local authority about take-back or disposal instead."
    )
    st.subheader("Where to look")
    st.markdown(
        "- Your local government's official medicine take-back or disposal information\n"
        "- The pharmacy that dispensed the medicine\n"
        "- An organization's own published instructions"
    )
    st.write(
        "This prototype gives no medicine-specific advice. Jurisdiction-specific wording is **TBD** and "
        "must be researched and reviewed before any real launch."
    )
    render_footer()


show()
