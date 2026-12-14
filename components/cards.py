import streamlit as st

from services.workflow import STATUS_MEANING, status_label


def program_card(program):
    """Render one fictional directory entry."""
    with st.container(border=True):
        st.subheader(program["name"])
        st.write(program["description"])
        st.caption(f"Service area: {program['service_area']}")
        st.error(program["verification_label"], icon=":material/block:")
        with st.expander(f"Details for {program['name']}"):
            st.markdown(
                f"- **Verification state:** {program['verification_label']}\n"
                f"- **Last reviewed:** {program['last_reviewed']} (fictional date)\n"
                "- **Contact method:** placeholder only — no real contact details exist\n"
                "- **Source note:** fictional seed data created for this demonstration"
            )


def status_badge(status):
    """Text label plus a shape, with its demo meaning. Never colour alone."""
    st.markdown(f"**{status_label(status)}** — {STATUS_MEANING.get(status, '')}")


def feature_card(icon, title, text):
    with st.container(border=True):
        st.markdown(f"#### :material/{icon}: {title}")
        st.write(text)
