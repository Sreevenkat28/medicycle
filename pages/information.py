import streamlit as st

from components import ui

FAQ = [
    ("Does registering a donation mean it's accepted?",
     "No. Registering lists the item. Offering asks one organization. Only that organization can accept, "
     "and it arranges any handover itself."),
    ("Why are there four checks on the form?",
     "They screen out items organizations generally can't take: opened or damaged packs, items needing "
     "refrigeration, controlled substances and recalled products. They're your declarations, not a safety "
     "check by MediCycle."),
    ("Why was my item rejected as expired?",
     "Items past the expiry month printed on the pack can't be listed. Listed items are removed "
     "automatically when their month passes."),
    ("I lost my manage code.",
     "It's stored only as a scrambled hash, so it can't be recovered. In this prototype, register the item again."),
    ("Are the organizations real?",
     "No. Every organization is a fictional sample and is labelled not verified."),
    ("Why can't the organization see my contact details?",
     "This prototype collects no personal information. A real launch needs an approved, privacy-reviewed "
     "way to arrange handover."),
    ("How do I report a problem?", "Open an issue on the project's GitHub repository."),
]


def show():
    ui.strip()
    ui.hero("Information", "Everything you need to know.",
            "What MediCycle is, how it works, how to stay safe, and the fine print.", small=True)
    tabs = st.tabs(["About", "How it works", "Safety & disposal", "FAQ", "Privacy", "Terms"])

    with tabs[0]:
        ui.section("Our mission", "Less waste. More care.",
                   "Unused medicines pile up in homes and many expire. Charitable organizations struggle to say "
                   "what they need. MediCycle connects the two.")
        a, b = st.columns(2, gap="large")
        with a.container(border=True):
            ui.card_title("What MediCycle does")
            st.markdown("- Donation registration with expiry tracking\n- Nearby organization directory\n"
                        "- Requests posted by organizations\n- Live availability dashboard\n"
                        "- Offer and decision workflow with full history")
        with b.container(border=True):
            ui.card_title("What it never does")
            st.markdown("- Handle, collect, store or ship medicine\n- Judge whether a medicine is safe or suitable\n"
                        "- Give medical, pharmaceutical or legal advice\n- Act as a pharmacy, clinic or prescriber")
        st.info("This is a prototype with fictional sample organizations. A real launch needs legal, pharmacy, "
                "privacy and partner review first.")

    with tabs[1]:
        ui.section("For donors", "From your shelf to someone who needs it.")
        ui.steps([("Register", "Name, form, quantity, expiry month, plus four quick checks."),
                  ("Save your code", "Your manage code is shown once. It lets you manage the donation."),
                  ("Offer", "Choose a nearby organization, or answer one of their requests."),
                  ("Follow along", "They accept or decline. If accepted, they arrange the handover.")])
        ui.section("For organizations", "Ask, decide, receive.")
        ui.steps([("Post requests", "Tell donors what you need and how urgently."),
                  ("Review offers", "Accept or decline each offer — your rules, your call."),
                  ("Record receipt", "Mark items as received once they arrive.")])
        st.warning("Registering or offering a medicine does not mean it is eligible, accepted, safe or approved. "
                   "Rules differ between organizations.")

    with tabs[2]:
        ui.section("Safety first", "When in doubt, don't list it.")
        a, b = st.columns(2, gap="large")
        with a.container(border=True):
            ui.card_title("Don't list it if it's…")
            st.markdown("- Opened, damaged or missing its packaging\n- Past its expiry month\n"
                        "- Something that needs refrigeration\n- A controlled substance or narcotic\n- Recalled")
        with b.container(border=True):
            ui.card_title("Where to take it instead")
            st.markdown("- Your local government's official medicine take-back or disposal service\n"
                        "- The pharmacy that dispensed it\n- An organization's own published instructions")
        st.caption("Rules differ by medicine and location. Jurisdiction-specific guidance is TBD and must be "
                   "reviewed before any real launch. MediCycle gives no medicine-specific advice.")

    with tabs[3]:
        ui.section("FAQ", "Questions, answered.")
        _, mid, _ = st.columns([1, 3, 1])
        with mid:
            for q, a in FAQ:
                with st.expander(q):
                    st.write(a)

    with tabs[4]:
        ui.section("Privacy", "Prototype privacy notice.",
                   "Not a legal privacy policy. A real launch needs a reviewed notice.")
        a, b, c = st.columns(3, gap="medium")
        with a.container(border=True):
            ui.card_title("What we store")
            st.markdown("- Medicine details you register\n- Reference code and a *hash* of your manage code\n"
                        "- Status changes with timestamps")
        with b.container(border=True):
            ui.card_title("What you must not enter")
            st.markdown("- Names, addresses, phone numbers, emails\n- Patient, prescription or diagnosis details\n"
                        "- Photos or documents")
        with c.container(border=True):
            ui.card_title("Good to know")
            st.markdown("- No accounts, analytics or ads\n- Data may be reset at any time\n"
                        "- Listings are visible to everyone")

    with tabs[5]:
        ui.section("Terms", "The fine print (draft).", "Not yet reviewed by a legal professional.")
        _, mid, _ = st.columns([1, 3, 1])
        with mid:
            st.markdown(
                "1. MediCycle is a prototype coordination tool. Organizations shown are fictional samples.\n"
                "2. MediCycle is not a pharmacy, clinic, prescriber, dispensing service, or authority on whether "
                "a medicine may be donated or redistributed.\n"
                "3. Nothing here is medical, pharmaceutical or legal advice.\n"
                "4. Registering or offering a medicine is never acceptance, and never permission to hand over, "
                "collect, store, ship or dispense it. Only the receiving organization decides.\n"
                "5. MediCycle never takes custody of medicine. Any handover happens outside MediCycle.\n"
                "6. You must follow all laws that apply to you and to the organization.\n"
                "7. Do not enter personal information.")
    ui.footer()


show()
