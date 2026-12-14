import streamlit as st
from components.common import render_demo_banner, render_footer

FAQ = [
    ("What is MediCycle?",
     "A coordination tool that helps people with unused, unopened medicines find organizations that "
     "may be able to use them, and helps organizations say what they need."),
    ("Does registering a donation mean it is accepted?",
     "No. Registering lists the item. Offering asks a specific organization. Only that organization "
     "can accept, and it arranges any handover itself."),
    ("Why are there four confirmations on the form?",
     "They screen out items organizations generally cannot take: opened or damaged packs, items "
     "needing refrigeration, controlled substances and recalled products. They are your declarations, "
     "not a safety check by MediCycle."),
    ("Why was my item rejected for being expired?",
     "Items past the expiry month printed on the pack cannot be listed. Items that expire later are "
     "removed automatically when their month passes."),
    ("Why can't an organization see my details?",
     "MediCycle collects no personal information in this prototype. A real release would need an "
     "approved, privacy-reviewed way to arrange handover (decisions D-03 and D-06)."),
    ("I lost my manage code.",
     "It is stored only as a hash, so it cannot be recovered. In the prototype, list the item again. "
     "A real release would use proper accounts."),
    ("Are the organizations real?",
     "No. Every organization here is a fictional sample and is labelled not verified."),
    ("How do I report a problem?",
     "Open an issue on the project's GitHub repository."),
]


def show():
    render_demo_banner()
    st.title("Help & FAQ")
    st.caption("Product questions only. MediCycle gives no clinical or legal advice.")
    for question, answer in FAQ:
        with st.expander(question):
            st.write(answer)
    st.page_link("pages/safety_disposal.py", label="Safety & Disposal guidance", icon=":material/health_and_safety:")
    render_footer()


show()
