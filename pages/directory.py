import streamlit as st
from components.cards import program_card
from components.common import render_demo_banner, render_footer
from data.repository import list_programs
from services.programs import search_programs, service_areas

ALL_AREAS = "All service areas"


def _clear_filters():
    st.session_state["directory_search"] = ""
    st.session_state["directory_area"] = ALL_AREAS


def show():
    render_demo_banner()
    st.title("Program Directory")
    st.caption("All entries below are fictional examples, not real organizations.")

    programs = list_programs()
    query = st.text_input("Search sample programs", key="directory_search")
    area = st.selectbox("Service area", [ALL_AREAS] + service_areas(programs), key="directory_area")
    st.button("Clear filters", on_click=_clear_filters)

    results = search_programs(programs, query, None if area == ALL_AREAS else area)
    st.write(f"Showing {len(results)} of {len(programs)} sample programs.")
    if not results:
        st.info("No sample programs match your search. Clear filters or change your search terms.")
    for program in results:
        program_card(program)
    render_footer()


show()
