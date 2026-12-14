"""Demo status model (section 9.3). Statuses describe the demo workflow only."""

STATUSES = ["NEW", "UNDER_REVIEW", "REFERRED", "DECLINED", "CLOSED"]

TRANSITIONS = {
    "NEW": {"UNDER_REVIEW", "DECLINED", "CLOSED"},
    "UNDER_REVIEW": {"REFERRED", "DECLINED", "CLOSED"},
    "REFERRED": {"CLOSED"},
    "DECLINED": {"CLOSED"},
    "CLOSED": set(),
}

# Text label plus a distinct shape — never colour alone.
STATUS_SYMBOLS = {
    "NEW": "◆",
    "UNDER_REVIEW": "◐",
    "REFERRED": "➜",
    "DECLINED": "✕",
    "CLOSED": "■",
}

STATUS_MEANING = {
    "NEW": "Created from the demo form.",
    "UNDER_REVIEW": "Demo record opened for administrative review.",
    "REFERRED": "Demo record marked as referred to an imaginary program.",
    "DECLINED": "Demo record not progressed.",
    "CLOSED": "Demo workflow complete.",
}


def status_label(status):
    return f"{STATUS_SYMBOLS.get(status, '•')} {status.replace('_', ' ')}"


def allowed_next(status):
    """Allowed next statuses, in canonical order."""
    nxt = TRANSITIONS.get(status, set())
    return [s for s in STATUSES if s in nxt]
