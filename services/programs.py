"""Fictional sample directory entries (DEMO ONLY)."""

SAMPLE_PROGRAMS = [
    {
        "name": "Sample Community Program A",
        "description": "Fictional example entry used to demonstrate directory layout.",
        "area": "Sample Service Area North",
        "review": "FICTIONAL SAMPLE — NOT VERIFIED",
    },
    {
        "name": "Sample Community Program B",
        "description": "Fictional example entry used to demonstrate search and filtering.",
        "area": "Sample Service Area Central",
        "review": "FICTIONAL SAMPLE — NOT VERIFIED",
    },
]


def service_areas(programs=None):
    programs = SAMPLE_PROGRAMS if programs is None else programs
    return sorted({p["area"] for p in programs})


def search_programs(query="", area=None, programs=None):
    """Filter by name/description/area text and optional exact service area."""
    programs = SAMPLE_PROGRAMS if programs is None else programs
    query = (query or "").strip().lower()
    results = []
    for p in programs:
        if area and p["area"] != area:
            continue
        haystack = " ".join([p["name"], p["description"], p["area"]]).lower()
        if query and query not in haystack:
            continue
        results.append(p)
    return results
