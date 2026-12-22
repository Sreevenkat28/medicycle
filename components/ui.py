"""Small HTML/Streamlit building blocks. Every piece of user data is HTML-escaped."""
from html import escape as _escape


def escape(text):
    return _escape(str(text), quote=False)

import streamlit as st

from components.nav import prepare_donate
from data.directory import DONATE, KIND_LABEL, LAST_CHECKED
from services.expiry import BAND_30, BAND_90, BAND_EXPIRED, band, days_left, parse_month_end
from services.geo import distance_text
from services.workflow import STATUS_MEANING, status_label, status_name

APP_VERSION = "0.10.1"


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


MAIN_PATH = ["SUBMITTED", "LISTED", "ACCEPTED", "COMPLETED"]
SIDE_END = {"DECLINED": "Declined", "REJECTED": "Not approved", "WITHDRAWN": "Withdrawn",
            "RETURNED": "Returned", "EXPIRED": "Expired"}
_REACHED = {"SUBMITTED": 0, "LISTED": 1, "PENDING": 1, "ACCEPTED": 2, "COMPLETED": 3, "DECLINED": 1,
            "REJECTED": 0, "WITHDRAWN": 0, "RETURNED": 1, "EXPIRED": 0}


def status_stepper(status):
    """Visual progress: Checking → In stock → Claimed → Received (or a side ending)."""
    names = {"SUBMITTED": "Admin check", "LISTED": "In stock", "ACCEPTED": "Claimed", "COMPLETED": "Received"}
    reached = _REACHED.get(status, 0)
    on_path = status in MAIN_PATH or status == "PENDING"
    parts = []
    for i, s in enumerate(MAIN_PATH):
        now = " now" if i == reached and on_path else ""
        mark = "✓" if i < reached or (i == reached and status == "COMPLETED") else str(i + 1)
        if i:
            parts.append(f'<div class="bar {"done" if i <= reached else ""}"></div>')
        parts.append(f'<div class="st {"done" if i <= reached else ""}{now}"><div class="dot">{mark}</div>'
                     f"{names[s]}</div>")
    if status in SIDE_END:
        parts.append('<div class="bar"></div>')
        mark = "↩" if status == "RETURNED" else "✕"
        parts.append(f'<div class="st done now"><div class="dot">{mark}</div>{SIDE_END[status]}</div>')
    st.markdown(f'<div class="mc-stepper">{"".join(parts)}</div>', unsafe_allow_html=True)
    st.caption(f"{status_label(status)} — {STATUS_MEANING.get(status, '')}")


def expiry_panel(expiry_month, min_months=None):
    """Plain-language expiry information for one item."""
    d = days_left(expiry_month)
    last_day = parse_month_end(expiry_month)
    left = "Expired" if d < 0 else f"{d} days left"
    share = max(0.0, min(1.0, d / 730)) if d >= 0 else 0.0
    kind = "danger" if d < 31 else "warn" if d < 91 else "ok"
    extra = (f"<div class='mc-exp-note'>This organization needs at least {min_months} months before expiry.</div>"
             if min_months else "")
    st.markdown(
        f"<div class='mc-exp {kind}'><div class='mc-exp-top'><b>{escape(left)}</b>"
        f"<span>Expires end of {escape(last_day.strftime('%B %Y'))}</span></div>"
        f"<div class='mc-exp-bar'><i style='width:{share * 100:.0f}%'></i></div>"
        f"<div class='mc-exp-note'>Usable through {escape(last_day.strftime('%d %b %Y'))} if stored as the pack says. "
        f"Removed from MediCycle automatically after that.</div>{extra}</div>",
        unsafe_allow_html=True,
    )


def product_info(item):
    """Key facts about an item as a compact grid."""
    rows = [("Medicine", f"{item['medicine_name']} {item['strength']}".strip()),
            ("Form & quantity", f"{item['quantity']} × {item['dosage_form']}"),
            ("Batch / lot", item.get("batch_number") or "—"), ("Manufacturer", item.get("manufacturer") or "—"),
            ("City", item["city"]), ("Reference", item["reference_code"]),
            ("Status", status_name(item["status"]))]
    cells = "".join(f"<div><span>{escape(k)}</span><b>{escape(v)}</b></div>" for k, v in rows)
    st.markdown(f"<div class='mc-facts'>{cells}</div>", unsafe_allow_html=True)


def photo_strip(images, caption="Photos"):
    if not images:
        st.caption("No photos.")
        return
    cols = st.columns(min(3, len(images)))
    for col, img in zip(cols, images):
        col.image(img, width="stretch")
    st.caption(f"{caption}: check the packaging is sealed, the expiry date is readable, and no personal "
               "details (like a patient name) are visible.")


def flash(key):
    """Show a one-time result set by a button callback under `key`."""
    res = st.session_state.pop(key, None)
    if not res:
        return
    if res.get("ok"):
        st.success(res.get("message", "Done."), icon=":material/check_circle:")
    else:
        for e in res.get("errors", []):
            st.error(e, icon=":material/error:")


def top_bar(account):
    """Dark-mode switch and who's signed in, right-aligned above the page."""
    from components.session import ADMIN_VIEWS, pick_admin_view, sign_out  # avoid an import cycle
    is_admin = bool(account and account["is_admin"])
    if is_admin:
        who, view, out, right = st.columns([4.6, 1.6, 1.1, 1.1], vertical_alignment="center")
    else:
        who, out, right = st.columns([6, 1.1, 1.1], vertical_alignment="center")
    if account:
        roles = [r for r, f in (("Vendor", account["is_vendor"]), ("Organization", account["is_org"]),
                                ("Admin", account["is_admin"])) if f]
        if is_admin:
            roles = ["Admin"]
            names = list(ADMIN_VIEWS)
            current = st.session_state.get("admin_view", "Admin")
            st.session_state["admin_view_pick"] = current  # keep the dropdown showing the real view
            view.selectbox("View", names, key="admin_view_pick", on_change=pick_admin_view,
                           label_visibility="collapsed", help="Pick which side of MediCycle to see.")
        who.markdown(f"<div class='mc-who'>Signed in as <b>{escape(account['display_name'])}</b> · "
                     f"{escape(' + '.join(roles))}</div>", unsafe_allow_html=True)
        out.button("Sign out", key="acct_signout", on_click=sign_out, type="tertiary")
    right.toggle("Dark", key="dark_mode")


def not_approval_notice():
    st.info(
        "Registering or offering a medicine is not a donation, acceptance or approval. Only the receiving "
        "organization decides, and it arranges any handover itself — MediCycle never handles medicine.",
        icon=":material/info:",
    )


def footer():
    st.markdown(
        f'<div class="mc-footer">MediCycle {APP_VERSION} · Free donations only — nothing is sold · Directory last '
        f"checked {LAST_CHECKED} · Not affiliated with any listed program · No medical advice · "
        "MediCycle never handles, stores or ships medicine</div>",
        unsafe_allow_html=True,
    )
    c = st.columns([1.3, 1, 1.3])[1]
    with c:
        st.page_link("pages/information.py", label="Terms, privacy & safety", icon=":material/info:")


def org_chips(org, open_requests=None):
    parts = [ui_kind_chip(org), chip(distance_text(org), "teal") if "distance_km" in org else ""]
    if org["source"] == "member":
        verified = org.get("verification") == "verified"
        parts.append(chip("On MediCycle · verified by admin" if verified else "On MediCycle · awaiting verification",
                          "dark" if verified else "warn"))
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
                elif org.get("verification") == "verified":
                    st.caption(f"Joined MediCycle on {org['last_checked']}. Verified by a MediCycle admin.")
                else:
                    st.caption(f"Joined MediCycle on {org['last_checked']}. Not verified yet.")
        if org["source"] == "member" and org.get("verification") == "verified":
            from components.session import current_account, has_role  # avoid an import cycle at module load
            if has_role(current_account(), "vendor"):
                st.button("Give medicine to them", key=key, width="stretch", on_click=prepare_donate,
                          kwargs={"org_id": org["id"], "city": city})
        elif org["website"]:
            st.link_button("Visit their website ↗", org["website"], width="stretch")
        elif org["source_url"]:
            st.link_button("Read about it ↗", org["source_url"], width="stretch",
                           help="This program has no website of its own. This is a news report about it.")
