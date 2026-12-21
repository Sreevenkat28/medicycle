"""The only information shown before signing in: what MediCycle is, plus privacy and terms in short.
Everything else (home, directory, stock, full information) needs an account."""
import streamlit as st

from components import ui
from components.nav import goto


def show():
    ui.hero("About", "Good medicine, second life.",
            "MediCycle helps people give away sealed, in-date medicine to verified organizations. Always free.",
            small=True)
    ui.steps([
        ("List it", "Add your medicine with photos and its expiry date."),
        ("Admin check", "An admin reviews every item before it goes into stock."),
        ("Claimed", "A verified organization claims it and arranges the handover."),
    ])
    st.write("")
    _, mid, _ = st.columns([1, 2, 1])
    with mid:
        with st.expander("Privacy in short"):
            st.markdown("- We store your email, username, display name and a scrambled (hashed) password. Your email is "
                        "only used to send sign-in codes.\n"
                        "- We store the items, photos, organization details and reports you add.\n"
                        "- Item photos are seen only by you, admins and verified organizations.\n"
                        "- No analytics or ads.")
        with st.expander("Terms in short"):
            st.markdown("- Free donations only. Selling, buying or pricing medicine is not allowed.\n"
                        "- MediCycle never handles medicine and gives no medical or legal advice.\n"
                        "- Listing an item is not approval. The receiving organization decides.\n"
                        "- Follow the laws where you live, and don't enter personal information.\n"
                        "- The full terms are on the Information page after you sign in.")
        st.button("Sign in or create an account", key="about_signin", type="primary", width="stretch",
                  on_click=goto, args=("pages/account.py",))


show()
