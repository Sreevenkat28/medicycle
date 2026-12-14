"""Pure helpers for filtering directory entries (dicts from the repository)."""


def service_areas(programs):
    return sorted({p["service_area"] for p in programs})


def search_programs(programs, query="", area=None):
    """Filter by text in name/description/service area and an optional exact area."""
    query = (query or "").strip().lower()
    results = []
    for p in programs:
        if area and p["service_area"] != area:
            continue
        haystack = " ".join([p["name"], p["description"], p["service_area"]]).lower()
        if query and query not in haystack:
            continue
        results.append(p)
    return results
