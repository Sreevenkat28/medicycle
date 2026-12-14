"""Cross-page jumps. Buttons use on_click callbacks; app.py performs the switch."""
import streamlit as st


def goto(path):
    st.session_state["_goto"] = path


def prepare_donate(org_id=None, city=None, request=None):
    st.session_state.pop("donate_request_id", None)
    if city:
        st.session_state["donate_city"] = city
    if org_id:
        st.session_state["donate_org"] = org_id
    if request:
        st.session_state["donate_request_id"] = request["id"]
        st.session_state["donate_medicine"] = request["medicine_name"]
        st.session_state["donate_org"] = request["organization_id"]
    goto("pages/donate.py")
