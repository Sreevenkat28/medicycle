"""Donation and request status models."""

DONATION_STATUSES = ["LISTED", "PENDING", "ACCEPTED", "DECLINED", "COMPLETED", "WITHDRAWN", "EXPIRED"]

DONATION_TRANSITIONS = {
    "LISTED": {"PENDING", "WITHDRAWN", "EXPIRED"},
    "PENDING": {"ACCEPTED", "DECLINED", "WITHDRAWN", "EXPIRED"},
    "ACCEPTED": {"COMPLETED", "WITHDRAWN", "EXPIRED"},
    "DECLINED": {"LISTED", "WITHDRAWN", "EXPIRED"},
    "COMPLETED": set(),
    "WITHDRAWN": set(),
    "EXPIRED": set(),
}
ACTIVE_STATUSES = ["LISTED", "PENDING", "ACCEPTED"]  # still in play; subject to auto-expiry

STATUS_SYMBOLS = {
    "LISTED": "◆", "PENDING": "◐", "ACCEPTED": "➜", "DECLINED": "✕",
    "COMPLETED": "■", "WITHDRAWN": "○", "EXPIRED": "▼",
}
STATUS_MEANING = {
    "LISTED": "Registered and visible as available. No organization has been asked yet.",
    "PENDING": "Offered to an organization, which has not decided yet.",
    "ACCEPTED": "The organization has said it will take this item. Handover is arranged by them, outside MediCycle.",
    "DECLINED": "The organization declined. The donor can offer it elsewhere.",
    "COMPLETED": "The organization has recorded that the item was received.",
    "WITHDRAWN": "The donor withdrew the item.",
    "EXPIRED": "The expiry month passed, so the item was removed automatically.",
}

REQUEST_STATUSES = ["OPEN", "FULFILLED", "CLOSED"]
URGENCIES = ["Low", "Normal", "High"]


def status_label(status):
    return f"{STATUS_SYMBOLS.get(status, '•')} {status.replace('_', ' ')}"


def allowed_next(status):
    return [s for s in DONATION_STATUSES if s in DONATION_TRANSITIONS.get(status, set())]
