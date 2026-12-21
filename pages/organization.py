"""Organization page: claim admin-checked medicine from stock, answer offers, record receipt, post needs."""
import streamlit as st

from components import ui
from components.report import report_form
from components.org_form import org_fields, org_from_state
from components.session import current_account, has_role
from data import repository
from services import auth_service, donation_service, ngo_service
from services.expiry import BANDS, band
from services.workflow import URGENCIES, status_label

ALL = "All"


def _do(fn, *args, note_key=None):
    if note_key:
        args = args + (st.session_state.get(note_key, ""),)
    st.session_state["org_flash"] = fn(*args)


def _post_request(account_id):
    g = st.session_state.get
    st.session_state["org_flash"] = ngo_service.create_request(
        account_id, g("org_req_med", ""), int(g("org_req_qty", 1)), g("org_req_urg", "Normal"), g("org_req_note", ""))


def _item_card(account, d, actions):
    with st.container(border=True):
        ui.card_title(f"{d['medicine_name']} {d['strength']}".strip(),
                      f"{d['quantity']} × {d['dosage_form']} · {d['city']} · {d['reference_code']}")
        ui.chips(ui.expiry_chip(d["expiry_month"]), ui.chip("Checked by admin", "teal"))
        with st.expander("Details, expiry & photos"):
            details = donation_service.item_details(account["id"], d["id"], "organization")
            if details["ok"]:
                ui.product_info(details["item"])
                ui.expiry_panel(d["expiry_month"])
                ui.photo_strip(details["photos"])
        actions(d)


def stock_tab(account, org):
    stock = repository.list_donations(["LISTED"])
    a, b, c = st.columns([1.4, 1, 1])
    query = a.text_input("Search medicine", key="org_stock_q").strip().lower()
    city = b.selectbox("City", [ALL] + sorted({d["city"] for d in stock}), key="org_stock_city")
    exp_band = c.selectbox("Time left", [ALL] + BANDS, key="org_stock_band")
    rows = [d for d in stock if (not query or query in d["medicine_name"].lower())
            and (city == ALL or d["city"] == city) and (exp_band == ALL or band(d["expiry_month"]) == exp_band)]
    st.caption(f"{len(rows)} item(s) in stock. Every item was checked by an admin, including its photos. Claiming "
               "means your organization will take it and arrange the handover with the vendor.")
    if not rows:
        st.info("Nothing in stock matches. Post a request so vendors know what you need.")

    def claim(d):
        st.text_input("Note for the vendor (optional)", key=f"org_claim_note_{d['id']}", max_chars=160,
                      placeholder="e.g. Drop-off at our clinic reception, Mon–Fri 9–5")
        st.button("Claim this item", key=f"org_claim_{d['id']}", type="primary", width="stretch", on_click=_do,
                  args=(ngo_service.claim_item, account["id"], d["id"]), kwargs={"note_key": f"org_claim_note_{d['id']}"})

    for start in range(0, len(rows), 2):
        cols = st.columns(2)
        for col, d in zip(cols, rows[start:start + 2]):
            with col:
                _item_card(account, d, claim)


def offers_tab(account, org, incoming):
    if not incoming:
        st.info("No offers waiting for a decision.")

    def decide(d):
        st.text_input("Note (optional)", key=f"org_note_{d['id']}", max_chars=160)
        a, b = st.columns(2)
        a.button("Accept", key=f"org_accept_{d['id']}", type="primary", width="stretch", on_click=_do,
                 args=(ngo_service.respond_to_donation, account["id"], d["id"], "accept"),
                 kwargs={"note_key": f"org_note_{d['id']}"})
        b.button("Decline", key=f"org_decline_{d['id']}", width="stretch", on_click=_do,
                 args=(ngo_service.respond_to_donation, account["id"], d["id"], "decline"),
                 kwargs={"note_key": f"org_note_{d['id']}"})

    for d in incoming:
        _item_card(account, d, decide)


def claimed_tab(account, org, accepted):
    if not accepted:
        st.info("Nothing claimed and awaiting handover.")

    def receive(d):
        st.button("Record as received", key=f"org_complete_{d['id']}", type="primary", on_click=_do,
                  args=(ngo_service.respond_to_donation, account["id"], d["id"], "complete", "Receipt recorded"))
        report_form(account["id"], d, "organization", f"org_rep_{d['id']}")

    for d in accepted:
        _item_card(account, d, receive)


def requests_tab(account, org):
    mine = repository.list_requests(org_id=org["id"])
    left, right = st.columns([1, 1.3], gap="large")
    with left, st.form("org_request_form"):
        st.markdown("##### Post a new request")
        st.text_input("Medicine needed", key="org_req_med", max_chars=80)
        st.number_input("Quantity needed", 1, 10000, 10, key="org_req_qty")
        st.select_slider("Urgency", URGENCIES, value="Normal", key="org_req_urg")
        st.text_input("Note (optional)", key="org_req_note", max_chars=160)
        st.form_submit_button("Post request", type="primary", width="stretch", on_click=_post_request,
                              args=(account["id"],))
    with right:
        if not mine:
            st.info("You have not posted any requests.")
        for r in mine:
            with st.container(border=True):
                ui.card_title(r["medicine_name"], f"{r['quantity_needed']} needed · {r['urgency']} urgency")
                ui.chips(ui.chip(r["status"].title(), "teal" if r["status"] == "OPEN" else ""))
                if r["status"] == "OPEN":
                    a, b = st.columns(2)
                    a.button("Mark fulfilled", key=f"org_req_ful_{r['id']}", width="stretch", on_click=_do,
                             args=(ngo_service.set_request_status, account["id"], r["id"], "FULFILLED"))
                    b.button("Close", key=f"org_req_close_{r['id']}", width="stretch", on_click=_do,
                             args=(ngo_service.set_request_status, account["id"], r["id"], "CLOSED"))


def _set_up(account_id):
    st.session_state["org_flash"] = auth_service.set_up_org(account_id, org_from_state("org_setup"))


def show():
    ui.strip()
    account = current_account()
    ui.hero("Organization", "Medicine your people need.",
            "Claim admin-checked medicine, answer offers, and tell vendors what you need.", small=True)
    if not has_role(account, "organization"):
        st.info("Sign in with an organization account.", icon=":material/lock:")
        st.button("Sign in or create an account", key="org_go_signin", type="primary",
                  on_click=lambda: st.session_state.update(_goto="pages/account.py"))
        ui.footer()
        return
    org = repository.get_organization_for_account(account["id"])
    if org is None:
        ui.flash("org_flash")
        _, mid, _ = st.columns([1, 2, 1])
        with mid.container(border=True):
            ui.card_title("Set up your organization", "Needed before you can claim medicine or post requests")
            org_fields("org_setup")
            st.button("Save organization", key="org_setup_btn", type="primary", width="stretch", on_click=_set_up,
                      args=(account["id"],))
        ui.footer()
        return
    ui.flash("org_flash")
    st.markdown(f"**{ui.escape(org['name'])}** · {ui.escape(org['region'])}")
    if org["verification"] == "pending":
        st.warning("An admin is verifying your organization. Until then you can look around, but you can't claim "
                   "items, accept offers or post requests.", icon=":material/hourglass_top:")
    elif org["verification"] == "rejected":
        st.error(f"Your organization wasn't verified. Admin note: {org['verification_note'] or '—'}",
                 icon=":material/block:")
    incoming = repository.list_donations(["PENDING"], org_id=org["id"])
    accepted = repository.list_donations(["ACCEPTED"], org_id=org["id"])
    ui.tiles([(len(repository.list_donations(["LISTED"])), "items in stock", True),
              (len(incoming), "offers waiting", False), (len(accepted), "awaiting handover", False),
              (f"{org['min_months_to_expiry']}+ mo", "minimum shelf life you accept", False)])
    st.write("")
    t1, t2, t3, t4, t5 = st.tabs(["Stock", f"Offers ({len(incoming)})", f"Claimed ({len(accepted)})", "Requests",
                                  "History"])
    with t1:
        stock_tab(account, org)
    with t2:
        offers_tab(account, org, incoming)
    with t3:
        claimed_tab(account, org, accepted)
    with t4:
        requests_tab(account, org)
    with t5:
        allmine = repository.list_donations(org_id=org["id"])
        if allmine:
            st.dataframe([{"Medicine": f"{d['medicine_name']} {d['strength']}".strip(), "Qty": d["quantity"],
                           "City": d["city"], "Expiry": d["expiry_month"], "Status": status_label(d["status"])}
                          for d in allmine], width="stretch", hide_index=True)
        else:
            st.info("Nothing yet.")
    ui.footer()


show()
