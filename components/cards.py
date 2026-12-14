import streamlit as st

from services.expiry import band, describe
from services.workflow import STATUS_MEANING, status_label


def status_badge(status):
    """Text label plus a shape, with its meaning — never colour alone."""
    st.markdown(f"**{status_label(status)}** — {STATUS_MEANING.get(status, '')}")


def org_card(org, open_requests=0, show_distance=True):
    with st.container(border=True):
        st.subheader(org["name"])
        meta = f"{org['area']}, {org['city']}"
        if show_distance and "distance_km" in org:
            meta += f" • about {org['distance_km']} km from the selected city centre"
        st.caption(meta)
        st.write(org["description"])
        st.error(org["verification_label"], icon=":material/block:")
        with st.expander(f"Details for {org['name']}"):
            st.markdown(
                f"- **Says it accepts:** {org['accepts']}\n"
                f"- **Needs at least:** {org['min_months_to_expiry']} months before expiry (sample rule)\n"
                f"- **Open requests:** {open_requests}\n"
                f"- **Last reviewed:** {org['last_reviewed']} (fictional)\n"
                "- **Contact:** placeholder only — no real contact details exist\n"
                "- **Source:** fictional seed data created for this demonstration"
            )


def donation_rows(donations, today=None, include_org=False):
    rows = []
    for d in donations:
        row = {
            "Reference": d["reference_code"],
            "Medicine": f"{d['medicine_name']} {d['strength']}".strip(),
            "Form": d["dosage_form"],
            "Qty": d["quantity"],
            "City": d["city"],
            "Expiry": describe(d["expiry_month"], today),
            "Expiry band": band(d["expiry_month"], today),
            "Status": status_label(d["status"]),
        }
        if include_org:
            row["Organization"] = d.get("organization_name") or "—"
        rows.append(row)
    return rows
