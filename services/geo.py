"""City list with approximate centre coordinates, and distance helper."""
import math

CITIES = {
    "Hyderabad": (17.3850, 78.4867),
    "Bengaluru": (12.9716, 77.5946),
    "Chennai": (13.0827, 80.2707),
    "Mumbai": (19.0760, 72.8777),
    "Delhi": (28.6139, 77.2090),
    "Pune": (18.5204, 73.8567),
    "Kolkata": (22.5726, 88.3639),
    "Visakhapatnam": (17.6868, 83.2185),
}
CITY_NAMES = list(CITIES)


def distance_km(a, b):
    """Great-circle distance between (lat, lon) pairs, in km (haversine)."""
    lat1, lon1, lat2, lon2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 6371.0 * 2 * math.asin(math.sqrt(h))


def sort_by_distance(orgs, city):
    """Return copies of org dicts with distance_km from the city centre, nearest first."""
    origin = CITIES[city]
    out = []
    for o in orgs:
        d = dict(o)
        d["distance_km"] = round(distance_km(origin, (o["lat"], o["lon"])), 1)
        out.append(d)
    return sorted(out, key=lambda o: (o["distance_km"], o["name"]))
