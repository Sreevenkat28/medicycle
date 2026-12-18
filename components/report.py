"""Problem report / return request form, shared by the vendor and organization pages."""
import streamlit as st

from services import issue_service
from services.workflow import ISSUE_CATEGORIES, ISSUE_KINDS, RETURNABLE


def _report(account_id, donation_id, role, prefix):
    g = st.session_state.get
    res = issue_service.report(account_id, donation_id, role, g(f"{prefix}_kind"), g(f"{prefix}_cat"),
                               g(f"{prefix}_desc", ""))
    if res["ok"]:
        st.session_state[f"{prefix}_desc"] = ""
    st.session_state["ven_items_flash" if role == "vendor" else "org_flash"] = res


def report_form(account_id, item, role, prefix):
    """Shared by vendor and organization pages."""
    kinds = ["problem"] + (["return"] if item["status"] in RETURNABLE else [])
    with st.expander("Report a problem or request a return"):
        st.radio("What do you need?", kinds, key=f"{prefix}_kind", horizontal=True,
                 format_func=lambda k: ISSUE_KINDS[k])
        st.selectbox("Category", ISSUE_CATEGORIES, key=f"{prefix}_cat")
        st.text_area("Describe it", key=f"{prefix}_desc", max_chars=300, height=80,
                     placeholder="e.g. The batch was recalled, or the box was damaged.")
        st.button("Send to admin", key=f"{prefix}_send", on_click=_report,
                  args=(account_id, item["id"], role, prefix))
