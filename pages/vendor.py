"""Vendor page: list medicine to give away (free), follow each item, report problems, request returns."""
import re

import streamlit as st

from components import ui
from components.report import report_form
from components.session import current_account, has_role
from data import repository
from services import donation_service as svc
from services.expiry import is_expired
from services.geo import CITY_NAMES, DEFAULT_CITY, distance_text, sort_by_distance
from services.photos import MAX_PHOTOS
from services.validation import DECLARATIONS, DOSAGE_FORMS
from services.workflow import ISSUE_KINDS

_EXP = re.compile(r"\d{4}-(0[1-9]|1[0-2])")
FORM_KEYS = ["ven_medicine", "ven_strength", "ven_expiry", "ven_batch", "ven_maker", "ven_photos"]


def _photos_from(key):
    files = st.session_state.get(key) or []
    return [f.getvalue() for f in files]


def _submit(account_id):
    g = st.session_state.get
    decl = {k: bool(g(f"ven_decl_{k}")) for k in DECLARATIONS}
    res = svc.submit_item(account_id, g("ven_medicine", ""), g("ven_strength", ""), g("ven_form", DOSAGE_FORMS[0]),
                          int(g("ven_quantity", 1)), g("ven_city"), g("ven_expiry", ""), decl,
                          _photos_from("ven_photos"), g("ven_batch", ""), g("ven_maker", ""))
    if res["ok"]:
        res["message"] = (f"Submitted {res['reference_code']}. An admin will check the details and photos, then "
                          "it goes into stock. Follow it under My items.")
        for k in FORM_KEYS + [f"ven_decl_{k}" for k in DECLARATIONS]:
            st.session_state.pop(k, None)
        st.session_state["ven_upload_round"] = g("ven_upload_round", 0) + 1  # resets the uploader
    st.session_state["ven_flash"] = res


def _preview(medicine, strength, form_type, quantity, expiry, decl, n_photos):
    with st.container(border=True):
        st.caption("LIVE PREVIEW · YOUR CARD")
        name = f"{medicine.strip() or 'Your medicine'} {strength.strip()}".strip()
        ui.card_title(name, f"{quantity} × {form_type}")
        done = sum(bool(v) for v in decl.values())
        ui.chips(ui.chip(f"{done}/{len(decl)} checks", "teal" if done == len(decl) else "warn"),
                 ui.chip(f"{n_photos} photo{'s' if n_photos != 1 else ''}", "teal" if n_photos else "warn"))
        exp = expiry.strip()
        if _EXP.fullmatch(exp):
            if is_expired(exp):
                st.error("Already expired — it can't be listed.", icon=":material/block:")
            else:
                ui.expiry_panel(exp)
        else:
            st.caption("Add the expiry month (YYYY-MM) to see how long it has left.")
        steps = done + bool(medicine.strip()) + bool(_EXP.fullmatch(exp)) + bool(n_photos)
        st.progress(min(1.0, steps / (len(decl) + 3)),
                    text="Ready to submit" if steps == len(decl) + 3 else "Fill in the details")


def list_tab(account):
    hint = st.session_state.get("ven_hint_org")
    if hint:
        org = repository.get_organization(hint)
        if org:
            st.info(f"You want to give to **{org['name']}**. List your item first — once an admin approves it, "
                    "you can offer it to them under My items.", icon=":material/volunteer_activism:")
    left, right = st.columns([1.35, 1], gap="large")
    st.session_state.setdefault("ven_city", DEFAULT_CITY)
    with left, st.container(key="donation_card"):
        st.markdown('<div class="mc-card-head"><small>DONATION CARD</small><div>Tell us about your medicine</div>'
                    '<span>Free donation · checked by an admin before it goes into stock</span></div>',
                    unsafe_allow_html=True)
        st.markdown("##### 1 · Where is it?")
        st.selectbox("City", CITY_NAMES, key="ven_city", help="Type to search.")
        st.markdown("##### 2 · What is it?")
        medicine = st.text_input("Medicine name", key="ven_medicine", max_chars=80, placeholder="e.g. Paracetamol")
        a, b = st.columns(2)
        strength = a.text_input("Strength (optional)", key="ven_strength", max_chars=30, placeholder="e.g. 500 mg")
        form_type = b.selectbox("Form", DOSAGE_FORMS, key="ven_form")
        a, b = st.columns(2)
        quantity = a.number_input("Quantity (packs)", 1, 10000, 1, key="ven_quantity")
        expiry = b.text_input("Expiry month", key="ven_expiry", placeholder="YYYY-MM, e.g. 2027-08")
        a, b = st.columns(2)
        a.text_input("Batch / lot number (optional)", key="ven_batch", max_chars=40,
                     help="Printed near the expiry date. Helps if there's ever a recall.")
        b.text_input("Manufacturer (optional)", key="ven_maker", max_chars=80)
        st.markdown("##### 3 · Photos")
        files = st.file_uploader(
            f"Add 1–{MAX_PHOTOS} photos of the sealed pack. Make sure the expiry date is readable.",
            type=["jpg", "jpeg", "png", "webp"], accept_multiple_files=True,
            key=f"ven_photos_{st.session_state.get('ven_upload_round', 0)}")
        st.session_state["ven_photos"] = files
        st.caption("Cover any pharmacy label with a patient's name before taking the photo.")
        st.markdown("##### 4 · Quick check")
        decl = {k: st.toggle(text, key=f"ven_decl_{k}") for k, text in DECLARATIONS.items()}
    with right:
        _preview(medicine, strength, form_type, int(quantity), expiry, decl, len(files or []))
        ui.not_approval_notice()
        st.button("Submit for admin check", type="primary", key="ven_submit", width="stretch",
                  on_click=_submit, args=(account["id"],))
        ui.flash("ven_flash")


def _act(fn, *args, flash="ven_items_flash"):
    st.session_state[flash] = fn(*args)


def _offer(account_id, donation_id):
    org_id = st.session_state.get(f"ven_offer_{donation_id}")
    st.session_state["ven_items_flash"] = svc.offer_item(account_id, donation_id, org_id)


def _resubmit(account_id, item_id):
    g = st.session_state.get
    p = f"ven_fix_{item_id}"
    decl = {k: True for k in DECLARATIONS} if g(f"{p}_confirm") else {}
    st.session_state["ven_items_flash"] = svc.resubmit_item(
        account_id, item_id, g(f"{p}_medicine", ""), g(f"{p}_strength", ""), g(f"{p}_form"), int(g(f"{p}_qty", 1)),
        g(f"{p}_city"), g(f"{p}_expiry", ""), decl, _photos_from(f"{p}_photos"), g(f"{p}_batch", ""),
        g(f"{p}_maker", ""))


def _fix_form(account_id, d):
    p = f"ven_fix_{d['id']}"
    with st.expander("Fix and resubmit"):
        for key, value in (("medicine", d["medicine_name"]), ("strength", d["strength"]), ("expiry", d["expiry_month"]),
                           ("batch", d["batch_number"]), ("maker", d["manufacturer"]), ("form", d["dosage_form"]),
                           ("qty", d["quantity"]), ("city", d["city"])):
            st.session_state.setdefault(f"{p}_{key}", value)
        a, b = st.columns(2)
        a.text_input("Medicine name", key=f"{p}_medicine", max_chars=80)
        b.text_input("Strength", key=f"{p}_strength", max_chars=30)
        a, b = st.columns(2)
        a.selectbox("Form", DOSAGE_FORMS, key=f"{p}_form")
        b.number_input("Quantity", 1, 10000, key=f"{p}_qty")
        a, b = st.columns(2)
        a.text_input("Expiry month", key=f"{p}_expiry")
        b.selectbox("City", CITY_NAMES, key=f"{p}_city")
        a, b = st.columns(2)
        a.text_input("Batch / lot", key=f"{p}_batch", max_chars=40)
        b.text_input("Manufacturer", key=f"{p}_maker", max_chars=80)
        files = st.file_uploader("New photos (optional — leave empty to keep the current ones)",
                                 type=["jpg", "jpeg", "png", "webp"], accept_multiple_files=True,
                                 key=f"{p}_upload")
        st.session_state[f"{p}_photos"] = files
        st.checkbox("I confirm it's still sealed, needs no refrigeration, isn't controlled and isn't recalled.",
                    key=f"{p}_confirm")
        st.button("Resubmit for admin check", key=f"{p}_go", type="primary",
                  on_click=_resubmit, args=(account_id, d["id"]))


def items_tab(account):
    ui.flash("ven_items_flash")
    items = repository.list_donations(vendor_id=account["id"])
    if not items:
        st.info("You haven't listed anything yet. Use the List an item tab.")
        return
    counts = {}
    for d in items:
        counts[d["status"]] = counts.get(d["status"], 0) + 1
    ui.tiles([(counts.get("SUBMITTED", 0), "awaiting admin check", True), (counts.get("LISTED", 0), "in stock", False),
              (counts.get("ACCEPTED", 0) + counts.get("PENDING", 0), "offered or claimed", False),
              (counts.get("COMPLETED", 0), "received", False)])
    st.write("")
    verified = sort_by_distance([o for o in repository.list_organizations(source="member", verification="verified")],
                                DEFAULT_CITY)
    for d in items:
        with st.container(border=True):
            ui.card_title(f"{d['medicine_name']} {d['strength']}".strip(),
                          f"{d['reference_code']} · {d['quantity']} × {d['dosage_form']} · {d['city']}")
            ui.chips(ui.expiry_chip(d["expiry_month"]),
                     ui.chip(f"With {d['organization_name']}", "teal") if d["organization_name"] else "")
            ui.status_stepper(d["status"])
            if d["status"] == "REJECTED" and d["review_note"]:
                st.warning(f"Admin note: {d['review_note']}", icon=":material/rate_review:")
            with st.expander("Details, expiry & photos"):
                details = svc.item_details(account["id"], d["id"], "vendor")
                if details["ok"]:
                    ui.product_info(details["item"])
                    ui.expiry_panel(d["expiry_month"])
                    ui.photo_strip(details["photos"])
                    for i in details["issues"]:
                        st.markdown(f"**{ISSUE_KINDS[i['kind']]}** · {i['category']} · **{i['status'].title()}**"
                                    + (f" — admin: {i['admin_note']}" if i["admin_note"] else ""))
                    for e in details["events"]:
                        st.caption(f"{e['created_at'][:16].replace('T', ' ')} UTC · {e['new_status'].title()} · "
                                   f"{e['actor_label']} — {e['note']}")
            if d["status"] == "LISTED":
                orgs = sort_by_distance(verified, d["city"])
                by_id = {o["id"]: o for o in orgs}
                if by_id:
                    hint = st.session_state.get("ven_hint_org")
                    if hint in by_id and f"ven_offer_{d['id']}" not in st.session_state:
                        st.session_state[f"ven_offer_{d['id']}"] = hint
                    a, b = st.columns([3, 1], vertical_alignment="bottom")
                    a.selectbox("Offer it to a verified organization", list(by_id), key=f"ven_offer_{d['id']}",
                                format_func=lambda i: f"{by_id[i]['name']} · {distance_text(by_id[i])}")
                    b.button("Offer", key=f"ven_offer_btn_{d['id']}", type="primary", width="stretch",
                             on_click=_offer, args=(account["id"], d["id"]))
                else:
                    st.caption("In stock. Verified organizations can claim it from the stock list.")
            if d["status"] == "DECLINED":
                st.button("Put back in stock", key=f"ven_relist_{d['id']}",
                          on_click=_act, args=(svc.relist_item, account["id"], d["id"]))
            if d["status"] == "REJECTED":
                _fix_form(account["id"], d)
            if d["status"] in ("SUBMITTED", "LISTED", "PENDING", "ACCEPTED", "DECLINED"):
                st.button("Withdraw", key=f"ven_withdraw_{d['id']}",
                          on_click=_act, args=(svc.withdraw_item, account["id"], d["id"]))
            if d["status"] not in ("WITHDRAWN", "EXPIRED", "RETURNED"):
                report_form(account["id"], d, "vendor", f"ven_rep_{d['id']}")


def reports_tab(account):
    issues = repository.list_issues(reporter_id=account["id"])
    if not issues:
        st.info("No reports yet. Use “Report a problem or request a return” on any of your items.")
        return
    st.dataframe([{"Item": f"{i['medicine_name']} ({i['reference_code']})", "Type": ISSUE_KINDS[i["kind"]],
                   "Category": i["category"], "Status": i["status"].title(), "Admin note": i["admin_note"] or "—",
                   "Sent": i["created_at"][:10]} for i in issues], width="stretch", hide_index=True)


def show():
    ui.strip()
    account = current_account()
    ui.hero("Vendor", "Give it a second life.",
            "List medicine you no longer need. An admin checks it, then verified organizations can claim it. Free — "
            "nothing is sold.", small=True)
    if not has_role(account, "vendor"):
        st.info("Sign in with a vendor account to list medicine.", icon=":material/lock:")
        st.button("Sign in or create an account", key="ven_go_signin", type="primary",
                  on_click=lambda: st.session_state.update(_goto="pages/account.py"))
        ui.footer()
        return
    t1, t2, t3 = st.tabs(["List an item", "My items", "My reports"])
    with t1:
        list_tab(account)
    with t2:
        items_tab(account)
    with t3:
        reports_tab(account)
    ui.footer()


show()
