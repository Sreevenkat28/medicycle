"""Small HTML/Streamlit building blocks. Every piece of user data is HTML-escaped."""
from html import escape as _escape


def escape(text):
    return _escape(str(text), quote=False)

import streamlit as st

from components.nav import prepare_donate
from data.directory import DONATE, KIND_LABEL, LAST_CHECKED
from services.expiry import BAND_30, BAND_90, BAND_EXPIRED, band, days_left
from services.geo import distance_text
from services.workflow import STATUS_MEANING, status_label

APP_VERSION = "0.5.0"


def strip():
    """Persistent, low-key notice shown at the top of every page."""
    st.markdown(
        '<div class="mc-strip"><span><b>MediCycle never handles medicine</b> · Always follow the organization\'s '
        "own rules · Don't enter personal information · Listing is not approval</span></div>",
        unsafe_allow_html=True,
    )


def hero(eyebrow, title, subtitle, small=False, orbs=True):
    orb = '<div class="mc-orb a"></div><div class="mc-orb b"></div>' if orbs else ""
    st.markdown(
        f'<div class="mc-hero{" small" if small else ""}">{orb}<div class="eyebrow">{escape(eyebrow)}</div>'
        f"<h1>{escape(title)}</h1><p>{escape(subtitle)}</p></div>",
        unsafe_allow_html=True,
    )


def section(eyebrow, title, subtitle=""):
    sub = f"<p>{escape(subtitle)}</p>" if subtitle else ""
    st.markdown(f'<div class="mc-section"><div class="eyebrow">{escape(eyebrow)}</div>'
                f"<h2>{escape(title)}</h2>{sub}</div>", unsafe_allow_html=True)


def tiles(items):
    """items: list of (number, label, highlighted)."""
    html = "".join(
        f'<div class="mc-tile{" teal" if hi else ""}" style="animation-delay:{i * 0.07:.2f}s">'
        f'<div class="num">{escape(str(n))}</div><div class="label">{escape(label)}</div></div>'
        for i, (n, label, hi) in enumerate(items)
    )
    st.markdown(f'<div class="mc-tiles">{html}</div>', unsafe_allow_html=True)


def steps(items):
    """items: list of (title, text)."""
    html = "".join(
        f'<div class="mc-step" style="animation-delay:{i * 0.08:.2f}s"><div class="n">{i + 1}</div>'
        f"<h4>{escape(t)}</h4><p>{escape(x)}</p></div>"
        for i, (t, x) in enumerate(items)
    )
    st.markdown(f'<div class="mc-steps">{html}</div>', unsafe_allow_html=True)


def dark_band(eyebrow, title, text):
    st.markdown(f'<div class="mc-dark"><div class="eyebrow">{escape(eyebrow)}</div>'
                f"<h2>{escape(title)}</h2><p>{escape(text)}</p></div>", unsafe_allow_html=True)


def chip(text, kind=""):
    return f'<span class="mc-chip {kind}">{escape(str(text))}</span>'


def chips(*parts):
    st.markdown(" ".join(parts), unsafe_allow_html=True)


def expiry_chip(expiry_month):
    b = band(expiry_month)
    d = days_left(expiry_month)
    kind = "danger" if b in (BAND_EXPIRED, BAND_30) else "warn" if b == BAND_90 else "teal"
    text = "Expired" if d < 0 else f"{d} days left"
    return chip(f"{text} · {expiry_month}", kind)


def card_title(title, subtitle=""):
    sub = f'<div class="mc-card-sub">{escape(subtitle)}</div>' if subtitle else ""
    st.markdown(f'<div class="mc-card-title">{escape(title)}</div>{sub}', unsafe_allow_html=True)


def card_body(text):
    st.markdown(f'<div class="mc-card-body">{escape(text)}</div>', unsafe_allow_html=True)


def scroller(cards):
    """cards: list of (title, subtitle, chip_html)."""
    html = "".join(f'<div class="mc-mini"><div class="t">{escape(t)}</div><div class="s">{escape(s)}</div>{c}</div>'
                   for t, s, c in cards)
    st.markdown(f'<div class="mc-scroll">{html}</div>', unsafe_allow_html=True)


MAIN_PATH = ["LISTED", "PENDING", "ACCEPTED", "COMPLETED"]
SIDE_END = {"DECLINED": "Declined", "WITHDRAWN": "Withdrawn", "EXPIRED": "Expired"}


def status_stepper(status):
    """Visual progress: Listed → Offered → Accepted → Received (or a side ending)."""
    names = {"LISTED": "Listed", "PENDING": "Offered", "ACCEPTED": "Accepted", "COMPLETED": "Received"}
    reached = MAIN_PATH.index(status) if status in MAIN_PATH else (1 if status == "DECLINED" else 0)
    parts = []
    for i, s in enumerate(MAIN_PATH):
        cls = "done" if i <= reached else ""
        now = " now" if i == reached and status in MAIN_PATH else ""
        mark = "✓" if i < reached or (i == reached and status == "COMPLETED") else str(i + 1)
        if i:
            parts.append(f'<div class="bar {"done" if i <= reached else ""}"></div>')
        parts.append(f'<div class="st {cls}{now}"><div class="dot">{mark}</div>{names[s]}</div>')
    if status in SIDE_END:
        parts.append('<div class="bar"></div>')
        parts.append(f'<div class="st done now"><div class="dot">✕</div>{SIDE_END[status]}</div>')
    st.markdown(f'<div class="mc-stepper">{"".join(parts)}</div>', unsafe_allow_html=True)
    st.caption(f"{status_label(status)} — {STATUS_MEANING.get(status, '')}")


def not_approval_notice():
    st.info(
        "Registering or offering a medicine is not a donation, acceptance or approval. Only the receiving "
        "organization decides, and it arranges any handover itself — MediCycle never handles medicine.",
        icon=":material/info:",
    )


def footer():
    st.markdown(
        f'<div class="mc-footer">MediCycle {APP_VERSION} · Directory last checked {LAST_CHECKED} · '
        "Not affiliated with any listed program · No medical advice · "
        "MediCycle never handles, stores or ships medicine</div>",
        unsafe_allow_html=True,
    )
    c = st.columns([1.3, 1, 1.3])[1]
    with c:
        st.page_link("pages/information.py", label="Terms, privacy & safety", icon=":material/info:")


def org_chips(org, open_requests=None):
    parts = [ui_kind_chip(org), chip(distance_text(org), "teal") if "distance_km" in org else ""]
    if org["source"] == "member":
        parts.append(chip("On MediCycle · self-registered", "dark"))
        if open_requests:
            parts.append(chip(f"{open_requests} open request{'s' if open_requests != 1 else ''}", "dark"))
    chips(*[p for p in parts if p])


def ui_kind_chip(org):
    return chip(KIND_LABEL[org["kind"]], "teal" if org["kind"] == DONATE else "warn")


def org_card(org, key, city=None, open_requests=None, details=True):
    """A bordered organization card. Members get a donate button; public programs link out."""
    with st.container(border=True):
        card_title(org["name"], org["region"])
        org_chips(org, open_requests)
        card_body(org["description"])
        if details:
            with st.expander("What they accept & how"):
                st.write(org["accepts"])
                if org["how_to"]:
                    st.write(org["how_to"])
                if org["min_months_to_expiry"]:
                    st.caption(f"Needs at least {org['min_months_to_expiry']} months before expiry.")
                if org["source"] == "directory":
                    st.caption(f"Public program · not affiliated with MediCycle · checked {org['last_checked']} · "
                               f"[source]({org['source_url']})")
                else:
                    st.caption(f"Joined MediCycle on {org['last_checked']}. Self-registered — MediCycle has not "
                               "verified this organization.")
        if org["source"] == "member":
            st.button("Donate to them", key=key, width="stretch", on_click=prepare_donate,
                      kwargs={"org_id": org["id"], "city": city})
        elif org["website"]:
            st.link_button("Visit their website ↗", org["website"], width="stretch")
        elif org["source_url"]:
            st.link_button("Read about it ↗", org["source_url"], width="stretch",
                           help="This program has no website of its own. This is a news report about it.")
