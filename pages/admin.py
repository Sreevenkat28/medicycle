"""Admin page: nothing goes into stock until an admin has checked its details and photos."""
import streamlit as st

from components import ui
from components.session import current_account, has_role
from data import repository
from services import admin_service, auth_service, donation_service
from services.auth_service import roles_of
from services.workflow import ISSUE_KINDS, status_label

CHECKLIST = ["Pack looks sealed and undamaged", "Expiry date is readable and matches the form",
             "Medicine name and strength match the photo", "No personal details (patient name, address) visible",
             "Not a controlled substance; no refrigeration needed"]


def _do(fn, *args, note_key=None):
    if note_key:
        args = args + (st.session_state.get(note_key, ""),)
    st.session_state["adm_flash"] = fn(*args)


def review_tab(account):
    queue = repository.list_donations(["SUBMITTED"])
    if not queue:
        st.success("All caught up — nothing waiting for a check.", icon=":material/task_alt:")
        return
    st.caption("Approve only when every point on the checklist holds. Rejections need a note; the vendor sees it.")
    for d in reversed(queue):  # oldest first
        details = donation_service.item_details(account["id"], d["id"], "admin")
        with st.container(border=True):
            ui.card_title(f"{d['medicine_name']} {d['strength']}".strip(),
                          f"{d['reference_code']} · from {d['vendor_name']} · submitted {d['created_at'][:10]}")
            left, right = st.columns([1.1, 1], gap="large")
            with left:
                ui.photo_strip(details["photos"] if details["ok"] else [], caption="Vendor photos")
            with right:
                ui.product_info(d)
                ui.expiry_panel(d["expiry_month"])
                checks = [st.checkbox(c, key=f"adm_chk_{d['id']}_{i}") for i, c in enumerate(CHECKLIST)]
                st.text_input("Note (required to reject)", key=f"adm_note_{d['id']}", max_chars=300)
                a, b = st.columns(2)
                a.button("Approve into stock", key=f"adm_approve_{d['id']}", type="primary", width="stretch",
                         disabled=not all(checks), on_click=_do,
                         args=(admin_service.approve_item, account["id"], d["id"]),
                         kwargs={"note_key": f"adm_note_{d['id']}"})
                b.button("Reject", key=f"adm_reject_{d['id']}", width="stretch", on_click=_do,
                         args=(admin_service.reject_item, account["id"], d["id"]),
                         kwargs={"note_key": f"adm_note_{d['id']}"})


def stock_tab(account):
    stock = repository.list_donations(["LISTED"])
    if not stock:
        st.info("Stock is empty.")
        return
    st.dataframe([{"Ref": d["reference_code"], "Medicine": f"{d['medicine_name']} {d['strength']}".strip(),
                   "Qty": d["quantity"], "City": d["city"], "Expiry": d["expiry_month"],
                   "Batch": d["batch_number"] or "—", "Vendor": d["vendor_name"]} for d in stock],
                 width="stretch", hide_index=True)
    with st.expander("Take an item out of stock"):
        by_id = {d["id"]: d for d in stock}
        st.selectbox("Item", list(by_id), key="adm_delist_item",
                     format_func=lambda i: f"{by_id[i]['reference_code']} · {by_id[i]['medicine_name']}")
        st.text_input("Reason (the vendor sees it)", key="adm_delist_note", max_chars=300)
        st.button("Remove from stock", key="adm_delist", on_click=lambda: _do(
            admin_service.reject_item, account["id"], st.session_state.get("adm_delist_item"),
            st.session_state.get("adm_delist_note", "")))


def issues_tab(account):
    issues = repository.list_issues(status="OPEN")
    if not issues:
        st.success("No open reports or return requests.", icon=":material/task_alt:")
    for i in issues:
        with st.container(border=True):
            ui.card_title(f"{ISSUE_KINDS[i['kind']]}: {i['category']}",
                          f"{i['medicine_name']} ({i['reference_code']}) · from {i['reporter_name']} "
                          f"({i['reporter_role']}) · item is {status_label(i['donation_status'])}")
            ui.card_body(i["description"])
            details = donation_service.item_details(account["id"], i["donation_id"], "admin")
            if details["ok"]:
                with st.expander("Item details & photos"):
                    ui.product_info(details["item"])
                    ui.photo_strip(details["photos"])
            approve_label = "Approve return" if i["kind"] == "return" else "Confirm problem"
            st.text_input("Note (required)", key=f"adm_issue_note_{i['id']}", max_chars=300)
            a, b = st.columns(2)
            a.button(approve_label, key=f"adm_issue_ok_{i['id']}", type="primary", width="stretch", on_click=_do,
                     args=(admin_service.resolve_issue, account["id"], i["id"], True),
                     kwargs={"note_key": f"adm_issue_note_{i['id']}"})
            b.button("Close without action", key=f"adm_issue_no_{i['id']}", width="stretch", on_click=_do,
                     args=(admin_service.resolve_issue, account["id"], i["id"], False),
                     kwargs={"note_key": f"adm_issue_note_{i['id']}"})
    closed = [i for i in repository.list_issues() if i["status"] != "OPEN"]
    if closed:
        with st.expander(f"Closed ({len(closed)})"):
            st.dataframe([{"Item": i["reference_code"], "Type": ISSUE_KINDS[i["kind"]], "Outcome": i["status"].title(),
                           "Note": i["admin_note"]} for i in closed], width="stretch", hide_index=True)


def orgs_tab(account):
    orgs = repository.list_organizations(source="member")
    if not orgs:
        st.info("No organizations have signed up yet.")
    for o in sorted(orgs, key=lambda o: o["verification"] != "pending"):
        with st.container(border=True):
            ui.card_title(o["name"], f"{o['region']} · {o['verification'].title()}")
            ui.card_body(o["description"])
            st.caption(f"Accepts: {o['accepts']}" + (f" · Website: {o['website']}" if o["website"] else ""))
            st.text_input("Note (required to reject)", key=f"adm_org_note_{o['id']}", max_chars=300)
            a, b = st.columns(2)
            if o["verification"] != "verified":
                a.button("Verify", key=f"adm_org_ok_{o['id']}", type="primary", width="stretch", on_click=_do,
                         args=(admin_service.set_org_verification, account["id"], o["id"], "verified"),
                         kwargs={"note_key": f"adm_org_note_{o['id']}"})
            if o["verification"] != "rejected":
                b.button("Reject", key=f"adm_org_no_{o['id']}", width="stretch", on_click=_do,
                         args=(admin_service.set_org_verification, account["id"], o["id"], "rejected"),
                         kwargs={"note_key": f"adm_org_note_{o['id']}"})


def _issue_code(account):
    target = st.session_state.get("adm_reset_target")
    res = auth_service.issue_reset_code(account["id"], target)
    st.session_state["adm_reset_result"] = res


def _give_role(account):
    g = st.session_state.get
    st.session_state["adm_role_flash"] = admin_service.give_role(account["id"], g("adm_role_target"),
                                                                 g("adm_role_role"))


def accounts_tab(account):
    accounts = repository.list_accounts()
    st.dataframe([{"Username": a["username"], "Name": a["display_name"],
                   "Roles": ", ".join(roles_of(a)), "Joined": a["created_at"][:10]}
                  for a in accounts], width="stretch", hide_index=True)
    others = {a["id"]: f"{a['username']} · {a['display_name']}" for a in accounts if not a["is_admin"]}
    if others:
        ui.section("Add a role", "Give an account a second role.",
                   "People only get the pages for their own role, and only you can add another one.")
        ui.flash("adm_role_flash")
        a, b, c = st.columns([3, 2, 1], vertical_alignment="bottom")
        a.selectbox("Account", list(others), format_func=others.get, key="adm_role_target")
        b.selectbox("Role", ["vendor", "organization"], format_func=str.capitalize, key="adm_role_role")
        c.button("Add role", key="adm_role_btn", width="stretch", on_click=_give_role, args=(account,))
    ui.section("Password help", "For someone who forgot their password and lost their recovery code.")
    st.caption("Only do this after you're sure who you're talking to. The code works once, for 24 hours, and "
               "lets them set a new password. Hand it over privately.")
    people = {a["id"]: f"{a['username']} · {a['display_name']}" for a in accounts if not a["is_admin"]}
    if not people:
        st.caption("No accounts yet.")
        return
    a, b = st.columns([3, 1], vertical_alignment="bottom")
    a.selectbox("Account", list(people), format_func=people.get, key="adm_reset_target")
    b.button("Make reset code", key="adm_reset_btn", width="stretch", on_click=_issue_code, args=(account,))
    res = st.session_state.pop("adm_reset_result", None)
    if res and res["ok"]:
        st.success(res["message"])
        st.code(res["code"], language=None)
    elif res:
        st.error(" ".join(res["errors"]))


def show():
    ui.strip()
    account = current_account()
    ui.hero("Admin", "Keep MediCycle safe.", "Check every item before it goes into stock, verify organizations, "
            "and handle problems and returns.", small=True)
    if not has_role(account, "admin"):
        st.error("Only admins can open this page.", icon=":material/lock:")
        ui.footer()
        return
    ui.flash("adm_flash")
    counts = repository.count_by_status()
    open_issues = repository.list_issues(status="OPEN")
    pending_orgs = repository.list_organizations(source="member", verification="pending")
    ui.tiles([(counts.get("SUBMITTED", 0), "items to check", True), (counts.get("LISTED", 0), "in stock", False),
              (len(open_issues), "open reports & returns", False), (len(pending_orgs), "organizations to verify", False)])
    st.write("")
    tabs = st.tabs([f"Review queue ({counts.get('SUBMITTED', 0)})", "Stock",
                    f"Issues & returns ({len(open_issues)})", f"Organizations ({len(pending_orgs)})", "Accounts"])
    with tabs[0]:
        review_tab(account)
    with tabs[1]:
        stock_tab(account)
    with tabs[2]:
        issues_tab(account)
    with tabs[3]:
        orgs_tab(account)
    with tabs[4]:
        accounts_tab(account)
    ui.footer()


show()
