"""Cross-page jumps. Buttons use on_click callbacks; app.py performs the switch."""
import streamlit as st


def goto(path):
    st.session_state["_goto"] = path


def prepare_donate(org_id=None, city=None, request=None):
    """Send a would-be vendor to the vendor page, remembering who they want to give to."""
    if city:
        st.session_state["ven_city"] = city
    if org_id:
        st.session_state["ven_hint_org"] = org_id
    if request:
        st.session_state["ven_medicine"] = request["medicine_name"]
        st.session_state["ven_hint_org"] = request["organization_id"]
    goto("pages/vendor.py")
