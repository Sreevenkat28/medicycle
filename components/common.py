import streamlit as st

APP_VERSION = "0.3.0"
REPO_URL = "https://github.com/Sreevenkat28/medicycle"
DOCS_URL = REPO_URL + "/tree/main/docs"


def render_demo_banner():
    st.warning(
        "PROTOTYPE — The organizations shown are fictional samples and are not verified. "
        "Do not enter personal information (names, phone numbers, addresses, prescriptions). "
        "Listing or offering a medicine is not approval: only the receiving organization decides.",
        icon="⚠️",
    )


def render_not_approval_notice():
    st.info(
        "Registering or offering a medicine here is not a donation, acceptance, eligibility "
        "decision, or permission to hand over medicine. Only the receiving organization decides, "
        "and it arranges any handover itself, outside MediCycle."
    )


def render_footer():
    st.divider()
    st.caption(
        f"MediCycle v{APP_VERSION} • Prototype • Sample organizations are fictional • "
        "No medical advice. MediCycle never handles, stores or ships medicine."
    )
    left, right, _ = st.columns([1, 1, 2])
    with left:
        st.page_link("pages/terms.py", label="Terms / disclaimer (draft)", icon=":material/gavel:")
    with right:
        st.markdown(f"[Project documentation]({DOCS_URL})")
