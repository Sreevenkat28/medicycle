import streamlit as st
from components.common import render_demo_banner, render_footer, render_not_approval_notice
from data.repository import get_request, list_organizations
from services.donation_service import register_donation
from services.geo import CITY_NAMES, sort_by_distance
from services.validation import DECLARATIONS, DOSAGE_FORMS

NONE = 0


def show():
    render_demo_banner()
    st.title("Register a Donation")
    st.write(
        "Tell us about an unused, unopened medicine. It will be listed as available, and you can offer "
        "it to an organization now or later. Do not enter personal information."
    )
    render_not_approval_notice()

    request = None
    request_id = st.session_state.get("donate_request_id")
    if request_id:
        request = get_request(request_id)
        if request and request["status"] == "OPEN":
            st.session_state.setdefault("donate_medicine", request["medicine_name"])
            st.session_state["donate_org"] = request["organization_id"]
            st.info(f"You are offering against **{request['organization_name']}**'s request for "
                    f"**{request['medicine_name']}** ({request['quantity_needed']} needed).")
            if st.button("Clear this request link", key="donate_clear_request"):
                for k in ("donate_request_id", "donate_org"):
                    st.session_state.pop(k, None)
                st.rerun()
        else:
            st.session_state.pop("donate_request_id", None)
            request = None

    city = st.selectbox("Your city", CITY_NAMES, key="donate_city",
                        help="Organizations are listed nearest first from this city's centre.")
    orgs = sort_by_distance(list_organizations(), city)
    org_options = [NONE] + [o["id"] for o in orgs]
    org_by_id = {o["id"]: o for o in orgs}

    with st.form("donate_form"):
        medicine = st.text_input("Medicine name", key="donate_medicine", max_chars=80,
                                 placeholder="e.g. Paracetamol")
        strength = st.text_input("Strength (optional)", key="donate_strength", max_chars=30,
                                 placeholder="e.g. 500 mg")
        form_type = st.selectbox("Form", DOSAGE_FORMS, key="donate_form_type")
        quantity = st.number_input("Quantity (packs / strips / bottles)", min_value=1, max_value=10000,
                                   value=1, step=1, key="donate_quantity")
        expiry = st.text_input("Expiry month (YYYY-MM)", key="donate_expiry", placeholder="2027-08",
                               help="As printed on the pack. Expired items cannot be listed.")
        st.markdown("**Please confirm all of the following:**")
        decl = {k: st.checkbox(text, key=f"donate_decl_{k}") for k, text in DECLARATIONS.items()}
        org_id = st.selectbox(
            "Offer it to an organization now (optional)", org_options, key="donate_org",
            format_func=lambda i: "Just list it for now — I'll choose later" if i == NONE else
            f"{org_by_id[i]['name']} — {org_by_id[i]['city']} ({org_by_id[i]['distance_km']} km)",
        )
        submitted = st.form_submit_button("Register donation", type="primary")

    if submitted:
        result = register_donation(
            medicine, strength, form_type, int(quantity), city, expiry, decl,
            organization_id=org_id or None,
            request_id=request["id"] if request and org_id == request["organization_id"] else None,
        )
        if not result["ok"]:
            for err in result["errors"]:
                st.error(err)
        else:
            st.session_state.pop("donate_request_id", None)
            st.session_state["mydon_ref"] = result["reference_code"]
            st.session_state["mydon_code"] = result["manage_code"]
            st.success(f"Donation registered. Reference: {result['reference_code']}")
            st.warning(
                "Save your **manage code** now — it is shown only once and is the only way to withdraw "
                "or change this donation."
            )
            st.code(f"Reference:   {result['reference_code']}\nManage code: {result['manage_code']}")
            st.info("Registered is not accepted. If you offered it to an organization, they now decide.")
            st.page_link("pages/my_donation.py", label="Go to My Donation", icon=":material/search:")
    render_footer()


show()
