import streamlit as st
from components.common import render_demo_banner, render_footer


def show():
    render_demo_banner()
    st.title("MediCycle")
    st.subheader("Making authorized medicine program information easier to find.")
    st.write(
        "MediCycle is a proposed coordination platform exploring how people "
        "can discover verified programs and understand their own procedures."
    )
    st.info(
        "An online inquiry is not a donation, acceptance, eligibility decision, "
        "or permission to transfer medicine."
    )
    left, right = st.columns(2)
    with left:
        st.page_link("pages/how_it_works.py", label="How It Works", icon=":material/route:")
    with right:
        st.page_link("pages/directory.py", label="Explore Sample Directory", icon=":material/apartment:")
    st.subheader("What the prototype demonstrates")
    a, b, c = st.columns(3)
    a.metric("Program discovery", "Demo")
    b.metric("Inquiry workflow", "Demo")
    c.metric("Status history", "Demo")
    render_footer()


show()
