"""Pure summaries for dashboards (no database access)."""
from collections import defaultdict

from services.expiry import BANDS, band, days_left


def summarize(available, open_requests, today=None):
    """`available`: LISTED donations (dicts). `open_requests`: OPEN request dicts."""
    by_medicine, by_city, by_band = defaultdict(int), defaultdict(int), {b: 0 for b in BANDS}
    for d in available:
        by_medicine[d["medicine_name"].strip().title()] += d["quantity"]
        by_city[d["city"]] += d["quantity"]
        by_band[band(d["expiry_month"], today)] += d["quantity"]
    soon = sum(d["quantity"] for d in available if 0 <= days_left(d["expiry_month"], today) <= 90)
    return {
        "listings": len(available),
        "units": sum(d["quantity"] for d in available),
        "medicines": len(by_medicine),
        "expiring_90": soon,
        "open_requests": len(open_requests),
        "by_medicine": dict(sorted(by_medicine.items(), key=lambda kv: -kv[1])),
        "by_city": dict(sorted(by_city.items(), key=lambda kv: -kv[1])),
        "by_band": by_band,
    }
