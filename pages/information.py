import streamlit as st

from components import ui
from data.directory import KIND_LABEL, LAST_CHECKED, PROGRAMS

FAQ = [
    ("Does registering a donation card mean it's accepted?",
     "No. Registering lists the item. Offering asks one organization on MediCycle. Only that organization can "
     "accept, and it arranges any handover itself."),
    ("Are the programs in the directory real?",
     f"Yes. Each one is a real, publicly documented program, listed from its own website or an official or "
     f"press source (see the Sources tab). We last checked them on {LAST_CHECKED}. MediCycle isn't affiliated "
     "with any of them and can't accept donations on their behalf, so always follow their own instructions."),
    ("Why can't I offer my medicine to a program in the directory?",
     "Those programs haven't joined MediCycle, so they wouldn't see your offer. Use the link on their card. "
     "Organizations that join MediCycle can receive offers and post requests here."),
    ("Who are the organizations marked “On MediCycle”?",
     "Organizations that registered themselves. MediCycle doesn't verify them yet, and the label says so. "
     "Check who they are before handing anything over."),
    ("Why are there four checks on the form?",
     "They screen out items organizations generally can't take: opened or damaged packs, items needing "
     "refrigeration, controlled substances and recalled products. They're your declarations, not a safety "
     "check by MediCycle."),
    ("Why was my item rejected as expired?",
     "Items past the expiry month printed on the pack can't be listed. Listed items are removed automatically "
     "when their month passes."),
    ("Donating isn't allowed where I live. What now?",
     "Many countries don't allow medicines to be passed on. Use a safe take-back program instead. Most "
     "pharmacies will take medicines back. Never flush them or put them in household rubbish."),
    ("I lost my manage code.",
     "It's stored only as a scrambled hash, so it can't be recovered. Register the item again."),
    ("How do I suggest a program or report a problem?",
     "Open an issue on the project's GitHub repository with a link to the program's official page."),
]


def show():
    ui.strip()
    ui.hero("Information", "Everything you need to know.",
            "What MediCycle is, how it works, how to stay safe, our sources, and the fine print.", small=True)
    tabs = st.tabs(["About", "How it works", "Safety & disposal", "Sources", "FAQ", "Privacy", "Terms"])

    with tabs[0]:
        ui.section("Our mission", "Less waste. More care.",
                   "Unused medicines pile up in homes and many expire. People who need them can't always "
                   "afford them. MediCycle helps good medicine reach people, and helps everything else get "
                   "disposed of safely.")
        a, b = st.columns(2, gap="large")
        with a.container(border=True):
            ui.card_title("What MediCycle does")
            st.markdown("- Donation cards with expiry tracking\n"
                        "- A directory of real donation and take-back programs, sorted by where you are\n"
                        "- Organizations can join, post requests and accept offers\n"
                        "- A live availability dashboard\n- An offer and decision workflow with full history")
        with b.container(border=True):
            ui.card_title("What it never does")
            st.markdown("- Handle, collect, store or ship medicine\n- Judge whether a medicine is safe or suitable\n"
                        "- Give medical, pharmaceutical or legal advice\n- Act as a pharmacy, clinic or prescriber\n"
                        "- Speak for the programs in its directory")

    with tabs[1]:
        ui.section("For donors", "From your shelf to someone who needs it.")
        ui.steps([("Fill out a card", "Name, form, quantity, expiry month, plus four quick checks."),
                  ("Save your code", "Your manage code is shown once. It lets you manage the donation."),
                  ("Find the right place", "Offer it to an organization on MediCycle, or use a real program "
                                           "near you."),
                  ("Follow along", "They accept or decline. If accepted, they arrange the handover.")])
        ui.section("For organizations", "Join, ask, decide, receive.")
        ui.steps([("Join", "Create your listing with a password. It's free."),
                  ("Post requests", "Tell donors what you need and how urgently."),
                  ("Review offers", "Accept or decline each offer. Your rules, your call."),
                  ("Record receipt", "Mark items as received once they arrive.")])
        st.warning("Registering or offering a medicine does not mean it is eligible, accepted, safe or approved. "
                   "Rules differ between organizations and countries.")

    with tabs[2]:
        ui.section("Safety first", "When in doubt, don't donate it.")
        a, b = st.columns(2, gap="large")
        with a.container(border=True):
            ui.card_title("Don't donate it if it's…")
            st.markdown("- Opened, damaged or missing its packaging\n- Past its expiry month\n"
                        "- Something that needs refrigeration\n- A controlled substance or narcotic\n- Recalled")
        with b.container(border=True):
            ui.card_title("Dispose of it safely instead")
            st.markdown("- Use an official take-back program (see Explore → Safe disposal)\n"
                        "- Ask your local pharmacy: many take medicines back\n"
                        "- Never flush medicines or put them in household rubbish")
        st.caption("Rules differ by medicine and country. MediCycle gives no medicine-specific advice.")

    with tabs[3]:
        ui.section("Sources", "Where our directory comes from.",
                   f"Every program comes from its own website or an official or press source. Last checked "
                   f"{LAST_CHECKED}. Rules change, so always check the program's site.")
        st.dataframe(
            [{"Program": p["name"], "Type": KIND_LABEL[p["kind"]], "Where": p["region"],
              "Website": p["website"] or None, "Source": p["source_url"]} for p in PROGRAMS],
            width="stretch", hide_index=True,
            column_config={"Website": st.column_config.LinkColumn(display_text="Open ↗"),
                           "Source": st.column_config.LinkColumn(display_text="Source ↗")},
        )

    with tabs[4]:
        ui.section("FAQ", "Questions, answered.")
        _, mid, _ = st.columns([1, 3, 1])
        with mid:
            for q, a in FAQ:
                with st.expander(q):
                    st.write(a)

    with tabs[5]:
        ui.section("Privacy", "What we keep, and what we don't.")
        a, b, c = st.columns(3, gap="medium")
        with a.container(border=True):
            ui.card_title("What we store")
            st.markdown("- Medicine details on your donation card\n"
                        "- Your reference code and a *hash* of your manage code\n"
                        "- Organizations' public listing and a *hash* of their password\n"
                        "- Status changes with timestamps")
        with b.container(border=True):
            ui.card_title("What you must not enter")
            st.markdown("- Names, addresses, phone numbers, emails\n- Patient, prescription or diagnosis details\n"
                        "- Photos or documents")
        with c.container(border=True):
            ui.card_title("Good to know")
            st.markdown("- No donor accounts, analytics or ads\n- Listings are visible to everyone\n"
                        "- The hosted database can be reset when the app restarts")

    with tabs[6]:
        ui.section("Terms", "The fine print.")
        _, mid, _ = st.columns([1, 3, 1])
        with mid:
            st.markdown(
                "1. MediCycle is a free coordination tool. It is not a pharmacy, clinic, prescriber, dispensing "
                "service, or authority on whether a medicine may be donated or redistributed.\n"
                "2. Nothing here is medical, pharmaceutical or legal advice.\n"
                "3. Programs in the directory are independent. MediCycle is not affiliated with them and does "
                "not act for them. Their own rules always apply.\n"
                "4. Organizations marked “On MediCycle” registered themselves and are not verified by MediCycle.\n"
                "5. Registering or offering a medicine is never acceptance, and never permission to hand over, "
                "collect, store, ship or dispense it. Only the receiving organization decides.\n"
                "6. MediCycle never takes custody of medicine. Any handover happens outside MediCycle.\n"
                "7. You must follow all laws that apply to you and to the organization.\n"
                "8. Do not enter personal information.")
    ui.footer()


show()
