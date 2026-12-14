import streamlit as st
from components.common import render_demo_banner, render_footer


def show():
    render_demo_banner()
    st.title("Safety & Responsible Disposal")
    st.write(
        "Medicine take-back and disposal instructions can differ by medicine "
        "type and location. Follow current instructions from an official local "
        "government program, the dispensing pharmacy, or another authorized source."
    )
    st.warning(
        "MediCycle does not decide whether a medicine can be donated. Do not "
        "transfer medicine based on a website listing or form submission."
    )
    st.subheader("Where to look")
    st.markdown(
        "- Your local government's official medicine take-back or disposal information\n"
        "- The pharmacy that dispensed the medicine\n"
        "- A program's own published instructions"
    )
    st.write(
        "This prototype does not provide medicine-specific disposal instructions. "
        "Jurisdiction-specific content is **TBD** and must be researched and reviewed "
        "before publication."
    )
    render_footer()


show()
