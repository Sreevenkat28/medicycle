import re

import streamlit as st

from components import ui
from data.repository import get_request, list_organizations
from data.seed import DEMO_MANAGE_CODE, DEMO_REFERENCE
from services import donation_service as svc
from services.expiry import band, describe, is_expired
from services.geo import CITY_NAMES, sort_by_distance
from services.validation import DECLARATIONS, DOSAGE_FORMS

NONE = 0
_EXP = re.compile(r"\d{4}-(0[1-9]|1[0-2])")


def _preview(medicine, strength, form_type, quantity, expiry, decl, org):
    with st.container(border=True):
        st.caption("LIVE PREVIEW")
        name = f"{medicine.strip() or 'Your medicine'} {strength.strip()}".strip()
        ui.card_title(name, f"{quantity} × {form_type}")
        parts = []
        if _EXP.fullmatch(expiry.strip()):
            parts.append(ui.chip("Already expired — can't be listed", "danger") if is_expired(expiry.strip())
                         else ui.expiry_chip(expiry.strip()))
        else:
            parts.append(ui.chip("Expiry: add YYYY-MM"))
        done = sum(bool(v) for v in decl.values())
        parts.append(ui.chip(f"{done}/{len(decl)} confirmations", "teal" if done == len(decl) else "warn"))
        ui.chips(*parts)
        if org:
            st.markdown(f"**Offering to** {org['name']}  \n{org['city']} · {org['distance_km']:g} km · "
                        f"needs {org['min_months_to_expiry']}+ months before expiry")
        else:
            st.markdown("**Not offered yet** — it will be listed as available.")
        st.progress(min(1.0, (done + bool(medicine.strip()) + bool(_EXP.fullmatch(expiry.strip()))) / (len(decl) + 2)),
                    text="Ready to register" if done == len(decl) and medicine.strip() and _EXP.fullmatch(expiry.strip())
                    else "Fill in the details")


def register_tab():
    request = None
    if st.session_state.get("donate_request_id"):
        request = get_request(st.session_state["donate_request_id"])
        if not request or request["status"] != "OPEN":
            st.session_state.pop("donate_request_id", None)
            request = None
    if request:
        c1, c2 = st.columns([4, 1])
        c1.info(f"Answering **{request['organization_name']}**'s request for **{request['medicine_name']}** "
                f"({request['quantity_needed']} needed).", icon=":material/volunteer_activism:")
        c2.button("Unlink", key="donate_clear_request", width="stretch",
                  on_click=lambda: st.session_state.pop("donate_request_id", None))

    left, right = st.columns([1.35, 1], gap="large")
    with left:
        st.markdown("##### 1 · Where are you?")
        city = st.selectbox("City", CITY_NAMES, key="donate_city")
        st.markdown("##### 2 · What are you donating?")
        medicine = st.text_input("Medicine name", key="donate_medicine", max_chars=80, placeholder="e.g. Paracetamol")
        a, b = st.columns(2)
        strength = a.text_input("Strength (optional)", key="donate_strength", max_chars=30, placeholder="e.g. 500 mg")
        form_type = b.selectbox("Form", DOSAGE_FORMS, key="donate_form_type")
        a, b = st.columns(2)
        quantity = a.number_input("Quantity (packs)", 1, 10000, 1, key="donate_quantity")
        expiry = b.text_input("Expiry month", key="donate_expiry", placeholder="YYYY-MM, e.g. 2027-08")
        st.markdown("##### 3 · Quick check")
        decl = {k: st.toggle(text, key=f"donate_decl_{k}") for k, text in DECLARATIONS.items()}
        st.markdown("##### 4 · Who should get it?")
        orgs = sort_by_distance(list_organizations(), city)
        by_id = {o["id"]: o for o in orgs}
        org_id = st.selectbox(
            "Organization (optional)", [NONE] + [o["id"] for o in orgs], key="donate_org",
            format_func=lambda i: "Decide later — just list it" if i == NONE else
            f"{by_id[i]['name']} · {by_id[i]['city']} · {by_id[i]['distance_km']:g} km",
        )
    with right:
        _preview(medicine, strength, form_type, int(quantity), expiry, decl, by_id.get(org_id))
        ui.not_approval_notice()
        submitted = st.button("Register donation", type="primary", key="donate_submit", width="stretch")

    if submitted:
        result = svc.register_donation(
            medicine, strength, form_type, int(quantity), city, expiry, decl,
            organization_id=org_id or None,
            request_id=request["id"] if request and org_id == request["organization_id"] else None,
        )
        if not result["ok"]:
            with right:
                for err in result["errors"]:
                    st.error(err, icon=":material/error:")
        else:
            st.session_state.pop("donate_request_id", None)
            st.session_state["track_ref"] = result["reference_code"]
            st.session_state["track_code"] = result["manage_code"]
            st.session_state["mydon_ref"] = result["reference_code"]
            st.session_state["mydon_code"] = result["manage_code"]
            with right:
                st.success(f"Registered. Reference {result['reference_code']}", icon=":material/check_circle:")
                st.warning("Save your manage code — it's shown only once.", icon=":material/key:")
                st.code(f"Reference    {result['reference_code']}\nManage code  {result['manage_code']}")
                st.caption("Open the Track tab above to follow it.")


def _act(fn, *arg_keys):
    """Button callback: runs before the page re-renders, so the page always shows fresh state."""
    args = [st.session_state.get(k) for k in arg_keys]
    st.session_state["mydon_flash"] = fn(st.session_state["mydon_ref"], st.session_state["mydon_code"], *args)


def _find():
    st.session_state["mydon_ref"] = st.session_state.get("track_ref", "")
    st.session_state["mydon_code"] = st.session_state.get("track_code", "")


def track_tab():
    flash = st.session_state.pop("mydon_flash", None)
    if flash:
        if flash["ok"]:
            st.success(flash["message"], icon=":material/check_circle:")
        else:
            for e in flash["errors"]:
                st.error(e)
    _, mid, _ = st.columns([1, 2, 1])
    with mid:
        a, b = st.columns(2)
        a.text_input("Reference code", key="track_ref", placeholder="DON-XXXXXXXX")
        b.text_input("Manage code", key="track_code", type="password", placeholder="xxxxx-xxxxx")
        st.button("Find my donation", type="primary", key="track_find", width="stretch", on_click=_find)
        st.caption(f"Just exploring? Try reference `{DEMO_REFERENCE}` with code `{DEMO_MANAGE_CODE}`.")

    if not st.session_state.get("mydon_ref"):
        return
    result = svc.lookup_donation(st.session_state["mydon_ref"], st.session_state.get("mydon_code", ""))
    if not result["ok"]:
        with mid:
            for e in result["errors"]:
                st.error(e)
        return
    d, org, events = result["donation"], result["organization"], result["events"]
    with st.container(border=True):
        ui.card_title(f"{d['medicine_name']} {d['strength']}".strip(),
                      f"{d['reference_code']} · {d['quantity']} × {d['dosage_form']} · {d['city']}")
        ui.chips(ui.expiry_chip(d["expiry_month"]),
                 ui.chip(f"Offered to {org['name']}", "teal") if org else ui.chip("Not offered yet"))
        ui.status_stepper(d["status"])

        if d["status"] == "LISTED":
            orgs = sort_by_distance(list_organizations(), d["city"])
            by_id = {o["id"]: o for o in orgs}
            a, b = st.columns([3, 1], vertical_alignment="bottom")
            a.selectbox("Offer it to", list(by_id), key="mydon_offer_org",
                                 format_func=lambda i: f"{by_id[i]['name']} · {by_id[i]['distance_km']:g} km · "
                                                       f"needs {by_id[i]['min_months_to_expiry']}+ months")
            b.button("Offer", type="primary", key="mydon_offer", width="stretch",
                     on_click=_act, args=(svc.offer_donation, "mydon_offer_org"))
        if d["status"] == "DECLINED":
            st.info("The organization declined. List it again to offer it elsewhere.")
            st.button("List it again", key="mydon_relist", on_click=_act, args=(svc.relist_donation,))
        if d["status"] == "ACCEPTED":
            st.info("Accepted — the organization will arrange the handover with you. MediCycle doesn't.")
        if d["status"] in ("LISTED", "PENDING", "ACCEPTED", "DECLINED"):
            st.button("Withdraw donation", key="mydon_withdraw", on_click=_act, args=(svc.withdraw_donation,))

        with st.expander("Full history"):
            for e in events:
                st.markdown(f"**{e['new_status'].title()}** · {e['created_at'][:16].replace('T', ' ')} UTC · "
                            f"{e['actor_label']} — {e['note']}")


def show():
    ui.strip()
    ui.hero("Donate", "Donate a medicine.", "List it in under a minute. Track it any time.", small=True)
    t1, t2 = st.tabs(["Register a donation", "Track my donation"])
    with t1:
        register_tab()
    with t2:
        track_tab()
    ui.footer()


show()
