"""Expiry-date tracking. Dates are informational; MediCycle never judges suitability."""
import calendar
from datetime import date

BAND_EXPIRED = "✕ Expired"
BAND_30 = "▲ Within 30 days"
BAND_90 = "◆ Within 90 days"
BAND_180 = "◇ Within 180 days"
BAND_LATER = "● More than 180 days"
BANDS = [BAND_EXPIRED, BAND_30, BAND_90, BAND_180, BAND_LATER]


def parse_month_end(expiry_month):
    """'YYYY-MM' -> last day of that month (items are usable through the printed month)."""
    year, month = (int(p) for p in expiry_month.split("-"))
    return date(year, month, calendar.monthrange(year, month)[1])


def days_left(expiry_month, today=None):
    return (parse_month_end(expiry_month) - (today or date.today())).days


def is_expired(expiry_month, today=None):
    return days_left(expiry_month, today) < 0


def band(expiry_month, today=None):
    d = days_left(expiry_month, today)
    if d < 0:
        return BAND_EXPIRED
    if d <= 30:
        return BAND_30
    if d <= 90:
        return BAND_90
    if d <= 180:
        return BAND_180
    return BAND_LATER


def add_months(d, months):
    index = d.month - 1 + months
    year, month = d.year + index // 12, index % 12 + 1
    return date(year, month, min(d.day, calendar.monthrange(year, month)[1]))


def meets_min_months(expiry_month, min_months, today=None):
    """True if the item expires no sooner than `min_months` from today."""
    today = today or date.today()
    return parse_month_end(expiry_month) >= add_months(today, min_months)


def months_from_now(n, today=None):
    """'YYYY-MM' string n months ahead of today (used for seed data)."""
    d = add_months(today or date.today(), n)
    return f"{d.year:04d}-{d.month:02d}"


def describe(expiry_month, today=None):
    d = days_left(expiry_month, today)
    if d < 0:
        return f"{expiry_month} — expired {-d} days ago"
    return f"{expiry_month} — {d} days left"
