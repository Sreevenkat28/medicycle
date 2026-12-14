import streamlit as st
from components.common import render_demo_banner, render_footer


def show():
    render_demo_banner()
    st.title("About MediCycle")
    st.write(
        "MediCycle is a proposed information and coordination platform exploring "
        "how people can discover authorized medicine take-back or donation programs."
    )
    st.write(
        "The platform is not a pharmacy, clinic, prescriber, dispensing service, "
        "or authority that determines medicine eligibility."
    )
    st.info(
        "Any real acceptance, custody, transport, storage, dispensing, or "
        "redistribution must be handled by an appropriately authorized entity."
    )
    render_footer()


show()
