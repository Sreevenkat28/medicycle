import streamlit as st
from components.common import render_demo_banner, render_footer


def show():
    render_demo_banner()
    st.title("How MediCycle Works")
    st.write("The concept has four information steps:")
    st.markdown(
        "1. **Learn:** Read the information and limitations.\n"
        "2. **Find:** Review a program's own published instructions and rules.\n"
        "3. **Ask:** Contact the authorized program directly. The prototype "
        "inquiry form is fictional and non-binding.\n"
        "4. **Follow the program's decision:** Only the authorized organization "
        "can determine what it may accept and what steps are lawful."
    )
    st.warning(
        "Submitting an inquiry does not mean a medicine is eligible, accepted, "
        "safe, or approved for transfer. Rules differ between programs."
    )
    st.page_link("pages/demo_inquiry.py", label="Try the fictional demo inquiry", icon=":material/edit_note:")
    render_footer()


show()
