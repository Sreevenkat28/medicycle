import streamlit as st

st.set_page_config(
    page_title="MediCycle",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="expanded",
)

home = st.Page("pages/home.py", title="Home", icon=":material/home:", default=True)
about = st.Page("pages/about.py", title="About", icon=":material/info:")
how = st.Page("pages/how_it_works.py", title="How It Works", icon=":material/route:")
directory = st.Page("pages/directory.py", title="Program Directory", icon=":material/apartment:")
safety = st.Page("pages/safety_disposal.py", title="Safety & Disposal", icon=":material/health_and_safety:")

navigation = st.navigation({"Explore": [home, about, how, directory, safety]})
navigation.run()
