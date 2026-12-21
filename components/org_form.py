"""The organization details form, shared by sign-up and the Organization page."""
import streamlit as st

from services.geo import CITY_NAMES, DEFAULT_CITY


def org_fields(prefix):
    st.text_input("Organization name", key=f"{prefix}_org_name", max_chars=80)
    st.session_state.setdefault(f"{prefix}_org_city", DEFAULT_CITY)
    st.selectbox("City", CITY_NAMES, key=f"{prefix}_org_city")
    st.text_area("What you do (one or two sentences)", key=f"{prefix}_org_desc", max_chars=300, height=80)
    st.text_area("What medicines you can accept", key=f"{prefix}_org_accepts", max_chars=300, height=80)
    a, b = st.columns(2)
    a.text_input("Website (optional)", key=f"{prefix}_org_site", placeholder="https://")
    b.number_input("Min. months before expiry", 0, 36, 3, key=f"{prefix}_org_months")


def org_from_state(prefix):
    g = st.session_state.get
    return {"name": g(f"{prefix}_org_name", ""), "city": g(f"{prefix}_org_city"),
            "description": g(f"{prefix}_org_desc", ""), "accepts": g(f"{prefix}_org_accepts", ""),
            "website": g(f"{prefix}_org_site", ""), "min_months": int(g(f"{prefix}_org_months", 0))}
