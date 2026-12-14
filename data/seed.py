"""Optional fictional sample inquiries so the demo dashboard is not empty."""
import logging
from datetime import datetime, timezone

from data import repository
from services.review_service import change_status

logger = logging.getLogger(__name__)

SAMPLES = [
    ("Fictional sample alpha", "Sample Community Program A", "1–5 (demo)", "2031-03", []),
    ("Fictional sample bravo", "Sample Community Program B", "6–10 (demo)", "2030-11", ["UNDER_REVIEW"]),
    ("Fictional sample charlie", "Sample Community Program A", "11+ (demo)", "2032-01", ["UNDER_REVIEW", "REFERRED"]),
]


def seed_sample_inquiries():
    """Insert fictional sample inquiries once, only if the table is empty."""
    if repository.list_demo_inquiries():
        return
    for i, (label, program, qty, expiry, steps) in enumerate(SAMPLES, start=1):
        inquiry_id = repository.create_demo_inquiry({
            "reference_code": f"DEMO-SAMPLE{i:02d}",
            "sample_label": label,
            "program_name": program,
            "quantity_band": qty,
            "expiry_month": expiry,
            "packaging_note": "Fictional unopened example",
            "created_at": datetime.now(timezone.utc).isoformat(),
        })
        for step in steps:
            change_status(inquiry_id, step, "Seeded demo action")
    logger.info("Seeded %d fictional sample inquiries", len(SAMPLES))
