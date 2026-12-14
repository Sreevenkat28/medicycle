import streamlit as st

APP_VERSION = "0.2.0"
REPO_URL = "https://github.com/Sreevenkat28/medicycle"
DOCS_URL = REPO_URL + "/tree/main/docs"


def render_demo_banner():
    st.warning(
        "DEMO ONLY — Use fictional sample values. Do not enter real medicine, "
        "patient, prescription, contact, or personal information. "
        "This prototype does not accept or approve donations.",
        icon="⚠️",
    )


def render_not_acceptance_notice():
    st.info(
        "An online inquiry is not a donation, acceptance, eligibility decision, "
        "or permission to transfer medicine."
    )


def render_footer():
    st.divider()
    st.caption(
        f"MediCycle v{APP_VERSION} • Prototype demonstration • Fictional data only • "
        "No medicine transfer or approval is performed."
    )
    left, right, _ = st.columns([1, 1, 2])
    with left:
        st.page_link("pages/terms.py", label="Terms / disclaimer (draft)", icon=":material/gavel:")
    with right:
        st.markdown(f"[Project documentation]({DOCS_URL})")
