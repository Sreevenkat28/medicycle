import streamlit as st
from components.common import render_demo_banner, render_footer

FAQ = [
    ("What is MediCycle?",
     "A proposed information and coordination concept for finding authorized medicine "
     "take-back or donation programs. This prototype uses fictional data only."),
    ("What does submitting an inquiry mean?",
     "In this prototype, nothing beyond creating a fictional demo record. An inquiry is "
     "never a donation, acceptance, eligibility decision, or permission to transfer medicine."),
    ("Why might a program not accept some medicines?",
     "Programs set their own rules, which can depend on the medicine, its condition, and "
     "local law. MediCycle does not decide this and does not imply one universal rule."),
    ("Why do organizations have different rules?",
     "Each authorized organization operates under its own legal, safety and operational "
     "requirements. Always follow the program's own published instructions."),
    ("How do I find official disposal information?",
     "Use your local government's official take-back or disposal guidance, or ask the "
     "pharmacy that dispensed the medicine. See the Safety & Disposal page."),
    ("How do I report incorrect directory information?",
     "In this prototype every entry is fictional. For a real release, a reporting route "
     "would be defined with the operational owner (decision D-08, still TBD). For now, "
     "open an issue on the project's GitHub repository."),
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
