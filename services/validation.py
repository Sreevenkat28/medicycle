import re
from datetime import date

from services.expiry import add_months, is_expired, parse_month_end
from services.geo import CITY_NAMES
from services.workflow import URGENCIES

DOSAGE_FORMS = ["Tablet", "Capsule", "Syrup / liquid", "Cream / ointment", "Drops", "Sachet / powder", "Inhaler", "Other"]
MAX_NAME = 80
MAX_STRENGTH = 30
MAX_NOTE = 160
MAX_QUANTITY = 10000

# Every one must be ticked. These are donor declarations, not safety assessments.
DECLARATIONS = {
    "sealed": "The medicine is unopened and its packaging is intact.",
    "room_temp": "It does not need refrigeration or special storage.",
    "not_controlled": "It is not a controlled substance or narcotic.",
    "not_recalled": "It is not damaged or recalled.",
}

_EMAIL_RE = re.compile(r"\S+@\S+")
_LONG_DIGITS_RE = re.compile(r"\d[\d\s().-]{6,}\d")
_EXPIRY_RE = re.compile(r"\d{4}-(0[1-9]|1[0-2])")


def looks_personal(text):
    return bool(_EMAIL_RE.search(text or "") or _LONG_DIGITS_RE.search(text or ""))


def _check_text(value, label, max_len, errors, required=True):
    value = (value or "").strip()
    if not value:
        if required:
            errors.append(f"Enter {label}.")
        return
    if len(value) > max_len:
        errors.append(f"Keep {label} under {max_len} characters.")
    elif looks_personal(value):
        errors.append(f"{label[0].upper() + label[1:]} looks like it contains contact details. Remove them.")


def validate_donation(medicine_name, strength, dosage_form, quantity, city,
                      expiry_month, declarations, today=None):
    """Return a list of user-facing errors (empty = valid)."""
    today = today or date.today()
    errors = []
    _check_text(medicine_name, "the medicine name", MAX_NAME, errors)
    _check_text(strength, "the strength", MAX_STRENGTH, errors, required=False)
    if dosage_form not in DOSAGE_FORMS:
        errors.append("Choose a valid form from the list.")
    if not isinstance(quantity, int) or isinstance(quantity, bool) or not 1 <= quantity <= MAX_QUANTITY:
        errors.append(f"Quantity must be a whole number from 1 to {MAX_QUANTITY}.")
    if city not in CITY_NAMES:
        errors.append("Choose a city from the list.")
    expiry = (expiry_month or "").strip()
    if not _EXPIRY_RE.fullmatch(expiry):
        errors.append("Enter the expiry month in YYYY-MM format.")
    elif is_expired(expiry, today):
        errors.append("This item is already past its expiry month, so it cannot be listed.")
    elif parse_month_end(expiry) > add_months(today, 12 * 15):
        errors.append("That expiry date looks too far ahead. Check it and try again.")
    declarations = declarations or {}
    for key, text in DECLARATIONS.items():
        if not declarations.get(key):
            errors.append(f"Please confirm: {text}")
    return errors


def validate_request(medicine_name, quantity_needed, urgency, note):
    errors = []
    _check_text(medicine_name, "the medicine name", MAX_NAME, errors)
    if not isinstance(quantity_needed, int) or isinstance(quantity_needed, bool) \
            or not 1 <= quantity_needed <= MAX_QUANTITY:
        errors.append(f"Quantity needed must be a whole number from 1 to {MAX_QUANTITY}.")
    if urgency not in URGENCIES:
        errors.append("Choose a valid urgency.")
    _check_text(note, "the note", MAX_NOTE, errors, required=False)
    return errors
