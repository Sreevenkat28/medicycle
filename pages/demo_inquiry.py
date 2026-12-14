import streamlit as st
from components.common import render_demo_banner, render_footer, render_not_acceptance_notice
from data.repository import list_programs
from services.inquiry_service import submit_demo_inquiry
from services.validation import ALLOWED_PACKAGING, ALLOWED_QUANTITY_BANDS


def show():
    render_demo_banner()
    st.title("Demo Inquiry")
    st.write(
        "This form exists only to demonstrate form validation and workflow. "
        "Use made-up values. Do not enter information about real medicines or people."
    )
    render_not_acceptance_notice()

    program_names = [p["name"] for p in list_programs()]

    with st.form("demo_inquiry_form"):
        sample_label = st.text_input(
            "Fictional sample label",
            key="inquiry_sample_label",
            help="Use a made-up label, not a real medicine name.",
            max_chars=60,
        )
        program_name = st.selectbox("Sample program", program_names, key="inquiry_program")
        quantity_band = st.selectbox("Quantity band", ALLOWED_QUANTITY_BANDS, key="inquiry_quantity")
        expiry_month = st.text_input(
            "Fictional expiry month (YYYY-MM)",
            key="inquiry_expiry",
            placeholder="2030-06",
            help="Descriptive only. MediCycle draws no conclusion from this date.",
        )
        packaging_note = st.selectbox(
            "Fictional packaging description", ALLOWED_PACKAGING, key="inquiry_packaging"
        )
        acknowledged = st.checkbox(
            "I confirm that every value entered is fictional.", key="inquiry_ack"
        )
        submitted = st.form_submit_button("Submit demo inquiry", type="primary")

    if submitted:
        result = submit_demo_inquiry(
            sample_label, program_name, quantity_band,
            expiry_month, packaging_note, acknowledged,
        )
        if not result["ok"]:
            for error in result["errors"]:
                st.error(error)
        else:
            st.success(f"Demo inquiry created. Reference: {result['reference_code']}")
            st.warning(
                "This is a local demonstration record only. No medicine has "
                "been accepted, assessed, or approved for transfer."
            )
            st.page_link(
                "pages/demo_review_queue.py",
                label="See it in the demo review queue",
                icon=":material/rule:",
            )
    render_footer()


show()
