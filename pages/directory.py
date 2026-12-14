import streamlit as st
from components.common import render_demo_banner, render_footer
from services.programs import SAMPLE_PROGRAMS, search_programs, service_areas

ALL_AREAS = "All service areas"


def _clear_filters():
    st.session_state["directory_search"] = ""
    st.session_state["directory_area"] = ALL_AREAS


def show():
    render_demo_banner()
    st.title("Program Directory")
    st.caption("All entries below are fictional examples, not real organizations.")

    query = st.text_input("Search sample programs", key="directory_search")
    area = st.selectbox(
        "Service area", [ALL_AREAS] + service_areas(), key="directory_area"
    )
    st.button("Clear filters", on_click=_clear_filters)

    results = search_programs(query, None if area == ALL_AREAS else area, SAMPLE_PROGRAMS)
    if not results:
        st.info("No sample programs match your search. Clear filters or change your search terms.")
    for program in results:
        with st.container(border=True):
            st.subheader(program["name"])
            st.write(program["description"])
            st.caption(f"Service area: {program['area']}")
            st.error(program["review"], icon=":material/block:")
    render_footer()


show()
