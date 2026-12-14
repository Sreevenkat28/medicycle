import streamlit as st
from components.cards import feature_card
from components.common import render_demo_banner, render_footer, render_not_acceptance_notice


def show():
    render_demo_banner()
    st.title("MediCycle")
    st.subheader("Making authorized medicine program information easier to find.")
    st.write(
        "MediCycle is a proposed coordination platform exploring how people "
        "can discover verified programs and understand their own procedures."
    )
    render_not_acceptance_notice()

    left, right = st.columns(2)
    with left:
        st.page_link("pages/how_it_works.py", label="How It Works", icon=":material/route:")
    with right:
        st.page_link("pages/directory.py", label="Explore Sample Directory", icon=":material/apartment:")

    st.subheader("What the prototype demonstrates")
    a, b, c = st.columns(3)
    with a:
        feature_card(
            "travel_explore", "Program Discovery",
            "Search a directory of fictional program entries and see how review status would be shown.",
        )
    with b:
        feature_card(
            "visibility", "Transparent Review",
            "Follow a fictional inquiry through demo statuses, with every change recorded.",
        )
    with c:
        feature_card(
            "menu_book", "Responsible Information",
            "Plain-language guidance on the limits of donation and where to find official disposal information.",
        )

    st.subheader("Try it")
    x, y, z = st.columns(3)
    with x:
        st.page_link("pages/demo_inquiry.py", label="Submit a demo inquiry", icon=":material/edit_note:")
    with y:
        st.page_link("pages/demo_review_queue.py", label="Open the demo review queue", icon=":material/rule:")
    with z:
        st.page_link("pages/demo_dashboard.py", label="View the demo dashboard", icon=":material/dashboard:")
    render_footer()


show()
