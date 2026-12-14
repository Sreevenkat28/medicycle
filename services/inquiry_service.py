import logging
import sqlite3
from datetime import datetime, timezone
from uuid import uuid4

from data.repository import create_demo_inquiry, list_programs
from services.validation import validate_demo_inquiry

logger = logging.getLogger(__name__)

UNAVAILABLE_MESSAGE = "The demo service is temporarily unavailable. Try again later."
UNEXPECTED_MESSAGE = "Something went wrong. No submission confirmation was created."


def submit_demo_inquiry(
    sample_label, program_name, quantity_band,
    expiry_month, packaging_note, fictional_acknowledged,
):
    """Validate and store a fictional inquiry. Never logs form contents."""
    try:
        program_names = {p["name"] for p in list_programs()}
        errors = validate_demo_inquiry(
            sample_label, program_name, quantity_band,
            expiry_month, packaging_note, fictional_acknowledged,
            valid_program_names=program_names,
        )
        if errors:
            logger.info("Demo inquiry rejected by validation (%d errors)", len(errors))
            return {"ok": False, "errors": errors}

        created_at = datetime.now(timezone.utc).isoformat()
        for _ in range(3):  # retry on the (very unlikely) reference-code collision
            reference_code = "DEMO-" + uuid4().hex[:8].upper()
            record = {
                "reference_code": reference_code,
                "sample_label": sample_label.strip(),
                "program_name": program_name.strip(),
                "quantity_band": quantity_band,
                "expiry_month": expiry_month.strip(),
                "packaging_note": packaging_note,
                "created_at": created_at,
            }
            try:
                create_demo_inquiry(record)
            except sqlite3.IntegrityError:
                logger.warning("Reference code collision; retrying")
                continue
            logger.info("Demo inquiry created: %s", reference_code)
            return {"ok": True, "reference_code": reference_code}
        return {"ok": False, "errors": [UNEXPECTED_MESSAGE]}
    except sqlite3.Error:
        logger.exception("Database error while creating demo inquiry")
        return {"ok": False, "errors": [UNAVAILABLE_MESSAGE]}
    except Exception:
        logger.exception("Unexpected error while creating demo inquiry")
        return {"ok": False, "errors": [UNEXPECTED_MESSAGE]}
