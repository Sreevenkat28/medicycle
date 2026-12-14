import re

ALLOWED_QUANTITY_BANDS = ["1–5 (demo)", "6–10 (demo)", "11+ (demo)"]
ALLOWED_PACKAGING = [
    "Fictional unopened example",
    "Fictional packaging example — review required",
]
MAX_LABEL_LENGTH = 60
MAX_NOTE_LENGTH = 120

_EMAIL_RE = re.compile(r"\S+@\S+")
_LONG_DIGITS_RE = re.compile(r"\d[\d\s().-]{6,}\d")


def looks_personal(text):
    """Cheap guard: reject text resembling an email address or phone number."""
    return bool(_EMAIL_RE.search(text) or _LONG_DIGITS_RE.search(text))


def validate_demo_inquiry(
    sample_label, program_name, quantity_band,
    expiry_month, packaging_note, fictional_acknowledged,
    valid_program_names=None,
):
    """Return a list of user-facing error strings (empty list = valid)."""
    errors = []
    label = (sample_label or "").strip()
    program = (program_name or "").strip()
    expiry = (expiry_month or "").strip()

    if not label:
        errors.append("Enter a fictional sample label.")
    elif len(label) > MAX_LABEL_LENGTH:
        errors.append(f"Keep the sample label under {MAX_LABEL_LENGTH} characters.")
    elif looks_personal(label):
        errors.append(
            "The sample label looks like it may contain contact details. "
            "Use a made-up label only."
        )

    if not program:
        errors.append("Choose a sample program.")
    elif valid_program_names is not None and program not in valid_program_names:
        errors.append("That program is not available. Please choose from the list.")

    if quantity_band not in ALLOWED_QUANTITY_BANDS:
        errors.append("Choose a valid demo quantity band.")
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", expiry):
        errors.append("Enter the expiry month in YYYY-MM format.")
    if packaging_note not in ALLOWED_PACKAGING:
        errors.append("Choose a valid demo packaging description.")
    if not fictional_acknowledged:
        errors.append("Confirm that all entered information is fictional.")
    return errors
