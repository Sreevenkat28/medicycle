import streamlit as st

from components import ui
from data.repository import list_donations, list_organizations, list_requests
from services import ngo_service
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


def _donation_head(d):
    ui.card_title(f"{d['medicine_name']} {d['strength']}".strip(),
                  f"{d['quantity']} × {d['dosage_form']} · {d['city']} · {d['reference_code']}")
    ui.chips(ui.expiry_chip(d["expiry_month"]))


def show():
    ui.strip()
    ui.hero("For organizations", "Your organization workspace.",
            "Review offers, record what arrives, and tell donors what you need.", small=True)
    st.warning("Demo workspace: anyone can act as any sample organization. Real sign-in is not built yet.",
               icon=":material/shield:")
    flash = st.session_state.pop("ngo_flash", None)
    if flash:
        if flash["ok"]:
            st.success(flash.get("message", "Done."), icon=":material/check_circle:")
        else:
            for e in flash["errors"]:
                st.error(e)

    orgs = {o["id"]: o for o in list_organizations()}
    _, mid, _ = st.columns([1, 2, 1])
    org_id = mid.selectbox("Acting as", list(orgs), key="ngo_org",
                           format_func=lambda i: f"{orgs[i]['name']} · {orgs[i]['city']}")
    org = orgs[org_id]
    incoming = list_donations(["PENDING"], org_id=org_id)
    accepted = list_donations(["ACCEPTED"], org_id=org_id)
    mine = list_requests(org_id=org_id)
    ui.tiles([(len(incoming), "offers waiting", bool(incoming)), (len(accepted), "awaiting handover", False),
              (sum(r["status"] == "OPEN" for r in mine), "open requests", False),
              (f"{org['min_months_to_expiry']}+ mo", "minimum shelf life (sample rule)", False)])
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
