import streamlit as st

from components import ui
from data.repository import list_donations, list_organizations, list_requests
from services import ngo_service
from services.geo import CITY_NAMES, DEFAULT_CITY
from services.workflow import URGENCIES, status_label


def _do(fn, *args, note_key=None):
    """Button callback: apply the change before the page re-renders."""
    if note_key:
        args = args + (st.session_state.get(note_key, ""),)
    st.session_state["ngo_flash"] = fn(*args)


def _post_request(org_id):
    res = ngo_service.create_request(org_id, st.session_state.get("ngo_req_med", ""),
                                     int(st.session_state.get("ngo_req_qty", 1)),
                                     st.session_state.get("ngo_req_urg", "Normal"),
                                     st.session_state.get("ngo_req_note", ""))
    if res["ok"]:
        res["message"] = "Request posted."
    st.session_state["ngo_flash"] = res


MAX_ATTEMPTS = 5


def _sign_in():
    tries = st.session_state.get("ngo_tries", 0)
    if tries >= MAX_ATTEMPTS:
        st.session_state["ngo_login_pw"] = ""
        st.session_state["ngo_flash"] = {"ok": False, "errors": ["Too many attempts. Reload the page later."]}
        return
    st.session_state["ngo_tries"] = tries + 1
    res = ngo_service.sign_in(st.session_state.get("ngo_login_org"), st.session_state.get("ngo_login_pw", ""))
    st.session_state["ngo_login_pw"] = ""
    if res["ok"]:
        st.session_state["ngo_session"] = res["organization_id"]
    else:
        st.session_state["ngo_flash"] = res


def _join():
    g = st.session_state.get
    res = ngo_service.join(g("ngo_join_name", ""), g("ngo_join_city"), g("ngo_join_desc", ""),
                           g("ngo_join_accepts", ""), g("ngo_join_site", ""), int(g("ngo_join_months", 0)),
                           g("ngo_join_pw", ""), g("ngo_join_pw2", ""))
    st.session_state["ngo_join_pw"] = st.session_state["ngo_join_pw2"] = ""
    if res["ok"]:
        st.session_state["ngo_session"] = res["organization_id"]
        res["message"] = "Welcome to MediCycle! Your organization is listed and signed in."
    st.session_state["ngo_flash"] = res


def _sign_out():
    st.session_state.pop("ngo_session", None)


def _gate():
    """Sign in or join. Returns nothing; sets ngo_session through callbacks."""
    members = {o["id"]: o for o in list_organizations(source="member")}
    left, right = st.columns(2, gap="large")
    with left, st.container(border=True):
        ui.card_title("Sign in", "For organizations that have already joined.")
        if members:
            st.selectbox("Organization", list(members), key="ngo_login_org",
                         format_func=lambda i: f"{members[i]['name']} · {members[i]['region']}")
            st.text_input("Password", type="password", key="ngo_login_pw")
            st.button("Sign in", type="primary", key="ngo_login", width="stretch", on_click=_sign_in)
        else:
            st.info("No organization has joined yet. Be the first →")
    with right, st.container(border=True):
        ui.card_title("Join MediCycle", "Free. Takes a minute. Listed as self-registered.")
        st.text_input("Organization name", key="ngo_join_name", max_chars=80)
        st.session_state.setdefault("ngo_join_city", DEFAULT_CITY)
        st.selectbox("City", CITY_NAMES, key="ngo_join_city")
        st.text_area("What you do (one or two sentences)", key="ngo_join_desc", max_chars=300, height=80)
        st.text_area("What medicines you can accept", key="ngo_join_accepts", max_chars=300, height=80)
        a, b = st.columns(2)
        a.text_input("Website (optional)", key="ngo_join_site", placeholder="https://")
        b.number_input("Min. months before expiry", 0, 36, 3, key="ngo_join_months")
        a, b = st.columns(2)
        a.text_input("Password (10+ characters)", type="password", key="ngo_join_pw")
        b.text_input("Repeat password", type="password", key="ngo_join_pw2")
        st.caption("Don't enter personal contact details. Your listing says it's self-registered and not "
                   "verified by MediCycle. Keep your password safe — it can't be recovered.")
        st.button("Join MediCycle", type="primary", key="ngo_join", width="stretch", on_click=_join)


def _donation_head(d):
    ui.card_title(f"{d['medicine_name']} {d['strength']}".strip(),
                  f"{d['quantity']} × {d['dosage_form']} · {d['city']} · {d['reference_code']}")
    ui.chips(ui.expiry_chip(d["expiry_month"]))


def show():
    ui.strip()
    ui.hero("For organizations", "Your organization workspace.",
            "Review offers, record what arrives, and tell donors what you need.", small=True)
    flash = st.session_state.pop("ngo_flash", None)
    if flash:
        if flash["ok"]:
            st.success(flash.get("message", "Done."), icon=":material/check_circle:")
        else:
            for e in flash["errors"]:
                st.error(e)

    org_id = st.session_state.get("ngo_session")
    org = next((o for o in list_organizations(source="member") if o["id"] == org_id), None)
    if org is None:
        st.session_state.pop("ngo_session", None)
        _gate()
        ui.footer()
        return
    a, b = st.columns([4, 1], vertical_alignment="center")
    a.markdown(f"Signed in as **{ui.escape(org['name'])}** · {ui.escape(org['region'])}")
    b.button("Sign out", key="ngo_logout", width="stretch", on_click=_sign_out)
    incoming = list_donations(["PENDING"], org_id=org_id)
    accepted = list_donations(["ACCEPTED"], org_id=org_id)
    mine = list_requests(org_id=org_id)
    ui.tiles([(len(incoming), "offers waiting", bool(incoming)), (len(accepted), "awaiting handover", False),
              (sum(r["status"] == "OPEN" for r in mine), "open requests", False),
              (f"{org['min_months_to_expiry']}+ mo", "minimum shelf life you accept", False)])
    st.write("")

    t1, t2, t3, t4 = st.tabs([f"Offers ({len(incoming)})", f"Accepted ({len(accepted)})", "Requests", "History"])
    with t1:
        if not incoming:
            st.info("No offers waiting for a decision.")
        for d in incoming:
            with st.container(border=True):
                _donation_head(d)
                st.caption("Donor declared: sealed · no refrigeration · not controlled · not recalled. "
                           "Your organization makes the final decision.")
                st.text_input("Note (optional)", key=f"ngo_note_{d['id']}", max_chars=160)
                a, b = st.columns(2)
                a.button("Accept", key=f"ngo_accept_{d['id']}", type="primary", width="stretch", on_click=_do,
                         args=(ngo_service.respond_to_donation, org_id, d["id"], "accept"),
                         kwargs={"note_key": f"ngo_note_{d['id']}"})
                b.button("Decline", key=f"ngo_decline_{d['id']}", width="stretch", on_click=_do,
                         args=(ngo_service.respond_to_donation, org_id, d["id"], "decline"),
                         kwargs={"note_key": f"ngo_note_{d['id']}"})
    with t2:
        if not accepted:
            st.info("Nothing accepted and awaiting handover.")
        for d in accepted:
            with st.container(border=True):
                _donation_head(d)
                st.button("Record as received", key=f"ngo_complete_{d['id']}", type="primary", on_click=_do,
                          args=(ngo_service.respond_to_donation, org_id, d["id"], "complete", "Receipt recorded"))
    with t3:
        left, right = st.columns([1, 1.3], gap="large")
        with left:
            with st.form("ngo_request_form"):
                st.markdown("##### Post a new request")
                st.text_input("Medicine needed", key="ngo_req_med", max_chars=80)
                st.number_input("Quantity needed", 1, 10000, 10, key="ngo_req_qty")
                st.select_slider("Urgency", URGENCIES, value="Normal", key="ngo_req_urg")
                st.text_input("Note (optional)", key="ngo_req_note", max_chars=160)
                st.form_submit_button("Post request", type="primary", width="stretch",
                                      on_click=_post_request, args=(org_id,))
        with right:
            if not mine:
                st.info("You have not posted any requests.")
            for r in mine:
                with st.container(border=True):
                    ui.card_title(r["medicine_name"], f"{r['quantity_needed']} needed · {r['urgency']} urgency")
                    ui.chips(ui.chip(r["status"], "teal" if r["status"] == "OPEN" else ""))
                    if r["status"] == "OPEN":
                        a, b = st.columns(2)
                        a.button("Mark fulfilled", key=f"ngo_req_ful_{r['id']}", width="stretch", on_click=_do,
                                 args=(ngo_service.set_request_status, org_id, r["id"], "FULFILLED"))
                        b.button("Close", key=f"ngo_req_close_{r['id']}", width="stretch", on_click=_do,
                                 args=(ngo_service.set_request_status, org_id, r["id"], "CLOSED"))
    with t4:
        allmine = list_donations(org_id=org_id)
        if allmine:
            st.dataframe([{"Medicine": f"{d['medicine_name']} {d['strength']}".strip(), "Qty": d["quantity"],
                           "City": d["city"], "Expiry": d["expiry_month"], "Status": status_label(d["status"])}
                          for d in allmine], width="stretch", hide_index=True)
        else:
            st.info("No donations have been offered to this organization yet.")
    ui.footer()


show()
