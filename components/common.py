import streamlit as st


def render_demo_banner():
    st.warning(
        "DEMO ONLY — Use fictional sample values. Do not enter real medicine, "
        "patient, prescription, contact, or personal information. "
        "This prototype does not accept or approve donations.",
        icon="⚠️",
    )


def render_footer():
    st.divider()
    st.caption(
        "MediCycle v0.1 • Pre-development demonstration • Fictional data only • "
        "No medicine transfer or approval is performed."
    )
