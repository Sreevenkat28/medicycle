import logging
import sqlite3
from datetime import datetime, timezone

from data import repository
from services.inquiry_service import UNAVAILABLE_MESSAGE, UNEXPECTED_MESSAGE

logger = logging.getLogger(__name__)

DEMO_ACTOR = "DEMO_ADMIN"
MAX_NOTE_LENGTH = 120


def change_status(inquiry_id, new_status, note):
    """Apply a demo status change. Returns {"ok": bool, "message": str}."""
    note = (note or "").strip() or "Demo review action"
    if len(note) > MAX_NOTE_LENGTH:
        return {"ok": False, "message": f"Keep the note under {MAX_NOTE_LENGTH} characters."}
    try:
        repository.update_demo_status(
            inquiry_id, new_status, DEMO_ACTOR, note,
            datetime.now(timezone.utc).isoformat(),
        )
    except ValueError as exc:
        return {"ok": False, "message": str(exc)}
    except sqlite3.Error:
        logger.exception("Database error while updating demo status")
        return {"ok": False, "message": UNAVAILABLE_MESSAGE}
    except Exception:
        logger.exception("Unexpected error while updating demo status")
        return {"ok": False, "message": UNEXPECTED_MESSAGE}
    return {"ok": True, "message": f"Demo status updated to {new_status.replace('_', ' ')}."}
