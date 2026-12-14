import streamlit as st
from components.cards import donation_rows
from components.common import render_demo_banner, render_footer
from data.repository import list_donations, list_organizations, list_requests
from services import ngo_service
from services.expiry import band, describe
from services.workflow import URGENCIES


def _flash(result):
    st.session_state["ngo_flash"] = result
    st.rerun()


def show():
    render_demo_banner()
    st.title("Organization Workspace")
    st.error(
        "DEMO WORKSPACE — anyone can pick any sample organization here. This is not real sign-in. "
        "A real release needs verified accounts (decision D-04).",
        icon=":material/shield:",
    )
    flash = st.session_state.pop("ngo_flash", None)
    if flash:
        if flash["ok"]:
            st.success(flash.get("message", "Done."))
        else:
            for e in flash["errors"]:
                st.error(e)

    orgs = {o["id"]: o for o in list_organizations()}
    org_id = st.selectbox("Acting as (sample organization)", list(orgs), key="ngo_org",
                          format_func=lambda i: f"{orgs[i]['name']} — {orgs[i]['city']}")
    org = orgs[org_id]
    st.caption(f"{org['accepts']} Needs at least {org['min_months_to_expiry']} months before expiry (sample rule).")

    incoming = list_donations(["PENDING"], org_id=org_id)
    accepted = list_donations(["ACCEPTED"], org_id=org_id)
    t1, t2, t3, t4 = st.tabs([f"Incoming offers ({len(incoming)})", f"Accepted ({len(accepted)})",
                              "Our requests", "All our donations"])

    with t1:
        if not incoming:
            st.info("No offers waiting for a decision.")
        for d in incoming:
            with st.container(border=True):
                st.markdown(f"**{d['medicine_name']} {d['strength']}**".strip() +
                            f" — {d['quantity']} × {d['dosage_form']} • {d['city']}")
                st.caption(f"Expiry: {describe(d['expiry_month'])} • {band(d['expiry_month'])} • Ref {d['reference_code']}")
                st.caption("The donor's declarations: sealed, no refrigeration, not controlled, not recalled. "
                           "You make the final decision.")
                note = st.text_input("Note (optional)", key=f"ngo_note_{d['id']}", max_chars=160)
                c1, c2 = st.columns(2)
                if c1.button("Accept offer", key=f"ngo_accept_{d['id']}", type="primary"):
                    _flash(ngo_service.respond_to_donation(org_id, d["id"], "accept", note))
                if c2.button("Decline offer", key=f"ngo_decline_{d['id']}"):
                    _flash(ngo_service.respond_to_donation(org_id, d["id"], "decline", note))
    with t2:
        if not accepted:
            st.info("Nothing accepted and awaiting handover.")
        for d in accepted:
            with st.container(border=True):
                st.markdown(f"**{d['medicine_name']} {d['strength']}**".strip() +
                            f" — {d['quantity']} × {d['dosage_form']} • {d['city']}")
                st.caption(f"Expiry: {describe(d['expiry_month'])} • Ref {d['reference_code']}")
                if st.button("Record as received", key=f"ngo_complete_{d['id']}", type="primary"):
                    _flash(ngo_service.respond_to_donation(org_id, d["id"], "complete", "Receipt recorded"))
    with t3:
        with st.form("ngo_request_form"):
            st.markdown("**Post a new request**")
            med = st.text_input("Medicine needed", key="ngo_req_med", max_chars=80)
            qty = st.number_input("Quantity needed", min_value=1, max_value=10000, value=10, key="ngo_req_qty")
            urg = st.selectbox("Urgency", URGENCIES, index=1, key="ngo_req_urg")
            note = st.text_input("Note (optional)", key="ngo_req_note", max_chars=160)
            if st.form_submit_button("Post request", type="primary"):
                res = ngo_service.create_request(org_id, med, int(qty), urg, note)
                if res["ok"]:
                    res["message"] = "Request posted."
                _flash(res)
        mine = list_requests(org_id=org_id)
        if not mine:
            st.info("You have not posted any requests.")
        for r in mine:
            with st.container(border=True):
                st.markdown(f"**{r['medicine_name']}** — {r['quantity_needed']} needed • {r['urgency']} • **{r['status']}**")
                if r["note"]:
                    st.caption(r["note"])
                if r["status"] == "OPEN":
                    c1, c2 = st.columns(2)
                    if c1.button("Mark fulfilled", key=f"ngo_req_ful_{r['id']}"):
                        _flash(ngo_service.set_request_status(org_id, r["id"], "FULFILLED"))
                    if c2.button("Close request", key=f"ngo_req_close_{r['id']}"):
                        _flash(ngo_service.set_request_status(org_id, r["id"], "CLOSED"))
    with t4:
        allmine = list_donations(org_id=org_id)
        if allmine:
            st.dataframe(donation_rows(allmine), width="stretch", hide_index=True)
        else:
            st.info("No donations have been offered to this organization yet.")
    render_footer()


show()
