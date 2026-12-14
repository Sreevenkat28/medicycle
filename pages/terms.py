import streamlit as st
from components.common import render_demo_banner, render_footer


def show():
    render_demo_banner()
    st.title("Terms / Disclaimer (draft only)")
    st.warning("Draft wording for a prototype. It has not been reviewed by a legal professional.")
    st.markdown(
        "1. MediCycle is a prototype coordination tool. Organizations shown are fictional samples.\n"
        "2. MediCycle is not a pharmacy, clinic, prescriber, dispensing service, or authority on whether "
        "a medicine may be donated or redistributed.\n"
        "3. Nothing here is medical, pharmaceutical or legal advice.\n"
        "4. Registering or offering a medicine is never acceptance, and never permission to hand over, "
        "collect, store, ship or dispense it. Only the receiving organization decides.\n"
        "5. MediCycle never takes custody of medicine. Any handover happens outside MediCycle.\n"
        "6. You must follow all laws that apply to you and to the organization.\n"
        "7. Do not enter personal information."
    )
    st.page_link("pages/privacy.py", label="Privacy notice (prototype)", icon=":material/lock:")
    render_footer()


show()
