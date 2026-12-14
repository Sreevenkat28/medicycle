import streamlit as st
from components.common import render_demo_banner, render_footer


def show():
    render_demo_banner()
    st.title("Terms / Disclaimer (draft only)")
    st.warning("Draft wording for a prototype. It has not been reviewed by a legal professional.")
    st.markdown(
        "1. MediCycle is an educational software prototype using fictional data.\n"
        "2. MediCycle is not a pharmacy, clinic, prescriber, dispensing service, medicine safety "
        "evaluator, or authority on whether a medicine may be donated or redistributed.\n"
        "3. Nothing on this site is medical, pharmaceutical or legal advice.\n"
        "4. A form submission is never acceptance of a medicine and never permission to transfer, "
        "collect, store, ship or dispense one.\n"
        "5. Directory entries are fictional and are not verified organizations.\n"
        "6. Do not enter real medicine, patient, prescription, contact or personal information."
    )
    st.page_link("pages/privacy.py", label="Privacy notice (prototype)", icon=":material/lock:")
    st.divider()
    st.caption("MediCycle prototype • Fictional data only")


show()
