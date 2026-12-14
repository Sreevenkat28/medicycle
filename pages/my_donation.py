import streamlit as st
from components.cards import status_badge
from components.common import render_demo_banner, render_footer
from data.repository import list_organizations
from data.seed import DEMO_MANAGE_CODE, DEMO_REFERENCE
from services import donation_service as svc
from services.expiry import band, describe
from services.geo import sort_by_distance
from services.workflow import allowed_next, status_label


def _act(fn, *args):
    result = fn(st.session_state["mydon_ref"], st.session_state["mydon_code"], *args)
    st.session_state["mydon_flash"] = result
    st.rerun()


def show():
    render_demo_banner()
    st.title("My Donation")
    st.write("Look up a donation with its reference code and private manage code.")

    flash = st.session_state.pop("mydon_flash", None)
    if flash:
        if flash["ok"]:
            st.success(flash["message"])
        else:
            for e in flash["errors"]:
                st.error(e)

    with st.form("lookup_form"):
        ref = st.text_input("Reference code", value=st.session_state.get("mydon_ref", ""), key="mydon_ref_input",
                            placeholder="DON-XXXXXXXX")
        code = st.text_input("Manage code", value=st.session_state.get("mydon_code", ""), type="password",
                             key="mydon_code_input", placeholder="xxxxx-xxxxx")
        looked = st.form_submit_button("Find my donation", type="primary")
    if looked:
        st.session_state["mydon_ref"], st.session_state["mydon_code"] = ref, code
    with st.expander("Want to try it? Use the guided demo donation"):
        st.write("Reference: `%s` • Manage code: `%s`  (fictional sample)" % (DEMO_REFERENCE, DEMO_MANAGE_CODE))

    if not st.session_state.get("mydon_ref"):
        render_footer()
        return
    result = svc.lookup_donation(st.session_state["mydon_ref"], st.session_state.get("mydon_code", ""))
    if not result["ok"]:
        for e in result["errors"]:
            st.error(e)
        render_footer()
        return

    d, org, events = result["donation"], result["organization"], result["events"]
    with st.container(border=True):
        st.subheader(f"{d['medicine_name']} {d['strength']}".strip())
        status_badge(d["status"])
        st.markdown(
            f"- **Reference:** {d['reference_code']}\n"
            f"- **Form / quantity:** {d['dosage_form']} × {d['quantity']}\n"
            f"- **City:** {d['city']}\n"
            f"- **Expiry:** {describe(d['expiry_month'])} ({band(d['expiry_month'])})\n"
            f"- **Offered to:** {org['name'] + ' (' + org['city'] + ')' if org else '— nobody yet'}"
        )

    options = allowed_next(d["status"])
    if d["status"] == "LISTED":
        st.subheader("Offer to an organization")
        orgs = sort_by_distance(list_organizations(), d["city"])
        by_id = {o["id"]: o for o in orgs}
        chosen = st.selectbox("Organization", list(by_id), key="mydon_offer_org",
                              format_func=lambda i: f"{by_id[i]['name']} — {by_id[i]['city']} "
                                                    f"({by_id[i]['distance_km']} km; needs {by_id[i]['min_months_to_expiry']}+ months)")
        if st.button("Offer this donation", type="primary", key="mydon_offer"):
            _act(svc.offer_donation, chosen)
    if d["status"] == "DECLINED":
        st.info("The organization declined. You can list it again and offer it elsewhere.")
        if st.button("List it again", key="mydon_relist"):
            _act(svc.relist_donation)
    if "WITHDRAWN" in options and st.button("Withdraw this donation", key="mydon_withdraw"):
        _act(svc.withdraw_donation)
    if d["status"] == "ACCEPTED":
        st.info("The organization will arrange any handover with you itself. MediCycle does not.")

    st.subheader("History")
    st.dataframe(
        [{"When (UTC)": e["created_at"][:16].replace("T", " "),
          "From": status_label(e["old_status"]) if e["old_status"] else "—",
          "To": status_label(e["new_status"]), "By": e["actor_label"], "Note": e["note"]} for e in events],
        width="stretch", hide_index=True,
    )
    render_footer()


show()
