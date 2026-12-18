"""Donation, request and issue status models.

Life of an item:
    SUBMITTED ──admin approves──▶ LISTED (in stock) ──org claims──▶ ACCEPTED ──received──▶ COMPLETED
        │                           │  └─vendor offers─▶ PENDING ──org accepts─┘
        └─admin rejects─▶ REJECTED  │                     └─org declines─▶ DECLINED ─relist─▶ LISTED
                                    └─admin delists─▶ REJECTED
    An approved return request moves an item to RETURNED. Vendors can withdraw before handover.
    Active items whose expiry month passes become EXPIRED automatically.
"""

DONATION_STATUSES = ["SUBMITTED", "LISTED", "PENDING", "ACCEPTED", "DECLINED", "COMPLETED",
                     "REJECTED", "WITHDRAWN", "RETURNED", "EXPIRED"]

DONATION_TRANSITIONS = {
    "SUBMITTED": {"LISTED", "REJECTED", "WITHDRAWN", "EXPIRED"},
    "LISTED": {"PENDING", "ACCEPTED", "REJECTED", "WITHDRAWN", "RETURNED", "EXPIRED"},
    "PENDING": {"ACCEPTED", "DECLINED", "WITHDRAWN", "RETURNED", "EXPIRED"},
    "ACCEPTED": {"COMPLETED", "WITHDRAWN", "RETURNED", "EXPIRED"},
    "DECLINED": {"LISTED", "WITHDRAWN", "EXPIRED"},
    "REJECTED": {"SUBMITTED"},
    "COMPLETED": {"RETURNED"},
    "WITHDRAWN": set(),
    "RETURNED": set(),
    "EXPIRED": set(),
}
ACTIVE_STATUSES = ["SUBMITTED", "LISTED", "PENDING", "ACCEPTED"]  # subject to auto-expiry
IN_STOCK = "LISTED"
RETURNABLE = {"LISTED", "PENDING", "ACCEPTED", "COMPLETED"}

STATUS_SYMBOLS = {
    "SUBMITTED": "◇", "LISTED": "◆", "PENDING": "◐", "ACCEPTED": "➜", "DECLINED": "✕",
    "COMPLETED": "■", "REJECTED": "⊘", "WITHDRAWN": "○", "RETURNED": "↩", "EXPIRED": "▼",
}
STATUS_NAMES = {
    "SUBMITTED": "Awaiting admin check", "LISTED": "In stock", "PENDING": "Offered", "ACCEPTED": "Claimed",
    "DECLINED": "Declined", "COMPLETED": "Received", "REJECTED": "Not approved", "WITHDRAWN": "Withdrawn",
    "RETURNED": "Returned", "EXPIRED": "Expired",
}
STATUS_MEANING = {
    "SUBMITTED": "Waiting for an admin to check the details and photos before it goes into stock.",
    "LISTED": "Approved by an admin and in stock. Verified organizations can claim it.",
    "PENDING": "Offered to one organization, which has not decided yet.",
    "ACCEPTED": "An organization will take it and arranges the handover with the vendor, outside MediCycle.",
    "DECLINED": "The organization declined. The vendor can put it back in stock.",
    "COMPLETED": "The organization recorded that the item was received.",
    "REJECTED": "An admin did not approve it. Read the note, fix the details and resubmit.",
    "WITHDRAWN": "The vendor withdrew the item.",
    "RETURNED": "An admin approved a return. Any physical return happens outside MediCycle.",
    "EXPIRED": "The expiry month passed, so the item was removed automatically.",
}

REQUEST_STATUSES = ["OPEN", "FULFILLED", "CLOSED"]
URGENCIES = ["Low", "Normal", "High"]

ISSUE_KINDS = {"problem": "Report a problem", "return": "Request a return"}
ISSUE_CATEGORIES = ["Wrong details", "Damaged packaging", "Expiry problem", "Recall notice", "Not as described",
                    "Other"]
ISSUE_STATUSES = ["OPEN", "RESOLVED", "REJECTED"]


def status_name(status):
    return STATUS_NAMES.get(status, status.title())


def status_label(status):
    return f"{STATUS_SYMBOLS.get(status, '•')} {status_name(status)}"


def allowed_next(status):
    return [s for s in DONATION_STATUSES if s in DONATION_TRANSITIONS.get(status, set())]
